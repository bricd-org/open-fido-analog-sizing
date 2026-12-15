"""The simulation loop for one project: sizes in, SPICE measurements out.

A project is a folder of user content and generated results::

    projects/5t-ota-zoom/
        project.yaml           interface, conditions, specs, design variables
        topology/ota_5t.sch    the circuit alone -- ports, devices, default sizes
        topology/ota_5t.sym    its symbol, the port list testbenches connect to
        testbenches/*.sch      the measurement setups this project uses
        results/               everything generated (sim/, forward/, inverse/)

Testbenches know nothing about the circuit; :mod:`analog_sizing.connector`
binds the two at netlist level using ``project.yaml``'s interface.

Everything after the drawing is headless::

    from analog_sizing import Design

    d = Design("5t-ota-zoom")
    d.set_sizes({"M1": {"W": 16, "L": 0.5}})
    m = d.measure()                     # {"gain_db": 36.0, "gbw_mhz": 63.1, ...}
    sized = d.save()                    # projects/5t-ota-zoom/results/sim/ota_5t_sized.sch

Every artifact of a simulation run lands in one directory::

    projects/5t-ota-zoom/results/sim/
        ota_5t_sized.sch / .sym       the circuit with current sizes (open this)
        diso_amp_AC.spice             the combined deck actually simulated
        diso_amp_AC.log / .raw        ngspice output
        sizes.json                    sizes applied, and the ones they replaced
        measurements.json             what each testbench reported
        plots/diso_amp_AC.png         annotated measurement plots
"""

from __future__ import annotations

import json
import shutil
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Mapping, Sequence

from dataclasses import replace

from . import pdk as pdks
from .config import Config, get_config
from .connector import (
    ConnectorError,
    TopologyConfig,
    build_deck,
    parse_measurements,
    symbol_pins,
)
from .container import Container
from .fsutil import write_text
from .ngspice import Ngspice, SimResult
from .schematic import Instance, Schematic, SchematicError, format_value
from .units import unit_for
from .xschem import Xschem

__all__ = ["Design", "DesignError", "TestbenchRun", "list_projects", "PROJECT_FILE"]

#: The one file every project folder carries.
PROJECT_FILE = "project.yaml"


class DesignError(RuntimeError):
    """Raised when a project folder is missing, incomplete or unusable."""


def list_projects(config: Config | None = None) -> list[Path]:
    """Every project folder (one holding a project.yaml) under projects/."""
    cfg = config or get_config()
    if not cfg.projects_dir.is_dir():
        return []
    return sorted(
        p for p in cfg.projects_dir.iterdir()
        if p.is_dir() and (p / PROJECT_FILE).is_file()
    )


@dataclass
class TestbenchRun:
    """One testbench applied to one set of sizes."""

    testbench: str
    deck: Path
    result: SimResult
    measurements: dict[str, float] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return self.result.ok and bool(self.measurements)

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"TestbenchRun({self.testbench!r}, {self.measurements})"


class Design:
    """A project's circuit under simulation.

    The drawings in ``projects/<name>/topology/`` are **never modified**. Sizes
    are applied to a working copy in ``results/sim/``, and that copy is what
    gets netlisted, simulated, and handed back to the user to open.

    ``name`` is the project (``5t-ota-zoom``); ``cell`` is the topology's file stem
    (``ota_5t``), which names its netlist subcircuit and the sized copy.
    """

    def __init__(
        self,
        name: str | Path,
        *,
        config: Config | None = None,
        container: Container | None = None,
    ) -> None:
        self.cfg = config or get_config()
        self.folder = self._find_folder(name)
        self.name = self.folder.name
        self.topology = TopologyConfig.load(self.folder / PROJECT_FILE)
        # a project on another PDK (project.yaml's ``pdk:``): its symbols, its models
        raw = TopologyConfig.raw(self.folder / PROJECT_FILE)
        project_pdk = raw.get("pdk")
        if project_pdk and project_pdk != self.cfg.pdk.name:
            self.cfg = replace(self.cfg, pdk=replace(self.cfg.pdk, name=str(project_pdk)))
        #: what the framework knows of this project's PDK
        self.pdk = pdks.get(self.cfg.pdk.name)
        #: fixes to the PDK's models this project asks for (``pdk_fixes:``; pdk.FIXES)
        self.pdk_fixes = tuple(str(f) for f in (raw.get("pdk_fixes") or ()))
        unknown = set(self.pdk_fixes) - set(pdks.FIXES)
        if unknown:
            raise DesignError(f"{self.name}: unknown pdk_fixes {sorted(unknown)}; known: {list(pdks.FIXES)}")
        self.topology_dir = self.folder / "topology"
        self.testbench_dir = self.folder / "testbenches"
        self.source = self._find_schematic()
        self.cell = self.source.stem
        self.symbol = self.source.with_suffix(".sym")
        if not self.symbol.is_file():
            raise DesignError(
                f"{self.topology_dir} has no {self.cell}.sym -- a topology needs "
                "its symbol, that is the port list testbenches connect to."
            )
        self.ports = symbol_pins(self.symbol)

        self.container = container or Container(self.cfg)
        self.xschem = Xschem(
            self.container, self.cfg,
            library_dirs=(self.topology_dir, self.testbench_dir, self.folder),
        )
        self.ngspice = Ngspice(self.container, self.cfg)

        self.schematic = Schematic(self.source)
        self._applied: dict[str, dict[str, str]] = {}
        self._original: dict[str, dict[str, str]] = self.schematic.sizes()
        self._last: dict[str, TestbenchRun] = {}

    def _find_folder(self, name: str | Path) -> Path:
        ref = Path(name)
        for candidate in (self.cfg.projects_dir / ref, self.cfg.repo_root / ref, ref):
            if (candidate / PROJECT_FILE).is_file():
                return candidate.resolve()
        available = ", ".join(p.name for p in list_projects(self.cfg)) or "none"
        raise DesignError(
            f"no project matching {name!r} (a folder holding {PROJECT_FILE}).\n"
            f"Looked under {self.cfg.projects_dir}. Available: {available}"
        )

    def _find_schematic(self) -> Path:
        """``topology/<cell>.sch``: the file project.yaml names, or the only one."""
        raw = TopologyConfig.raw(self.folder / PROJECT_FILE)
        named = raw.get("topology")
        if named:
            path = self.topology_dir / f"{Path(str(named)).stem}.sch"
            if not path.is_file():
                raise DesignError(f"project.yaml names topology {named!r}: no {path}")
            return path
        found = sorted(self.topology_dir.glob("*.sch"))
        if len(found) != 1:
            raise DesignError(
                f"{self.topology_dir} must hold exactly one .sch, or project.yaml "
                f"must name it under 'topology:'; found {[p.name for p in found]}"
            )
        return found[0]

    # ------------------------------------------------------------------
    # locations
    # ------------------------------------------------------------------
    @property
    def results_dir(self) -> Path:
        """Everything this project generates: results/sim, forward, inverse."""
        return self.cfg.check_writable(self.folder / "results")

    @property
    def workdir(self) -> Path:
        """Run directory of the simulation loop: decks, logs, the sized copy."""
        return self.results_dir / "sim"

    @property
    def plot_dir(self) -> Path:
        """Where measurement plots for this project are written."""
        return self.cfg.check_writable(self.workdir / "plots")

    @property
    def sized_path(self) -> Path:
        """Where the sized circuit is written -- the file the user opens."""
        return self.workdir / f"{self.cell}{self.cfg.workflow.sized_suffix}.sch"

    def testbench_path(self, testbench: str) -> Path:
        path = self.testbench_dir / f"{testbench}.sch"
        if not path.is_file():
            available = ", ".join(
                sorted(p.stem for p in self.testbench_dir.glob("*.sch"))
            ) or "none"
            raise DesignError(
                f"no testbench {testbench!r} in {self.testbench_dir}.\n"
                f"project.yaml asks for it via interface/analyses. Available: {available}"
            )
        return path

    @property
    def testbenches(self) -> list[str]:
        """Testbench names this project's project.yaml selects."""
        return self.topology.testbench_names()


    # ------------------------------------------------------------------
    # inspection
    # ------------------------------------------------------------------
    @property
    def devices(self) -> list[Instance]:
        return self.schematic.devices

    @property
    def bias(self) -> list[Instance]:
        """Internal bias sources and references.

        Biasing belongs to the circuit, not to the testbench, so these live in
        the topology. They are tunable exactly like device sizes -- 
        ``set_sizes({"I0": {"value": "30u"}})`` -- which lets a sizing loop
        choose the operating current alongside the geometry.
        """
        return [
            inst for inst in self.schematic.instances
            if not inst.is_device and inst.get("value") is not None
        ]

    def sizes(self) -> dict[str, dict[str, str]]:
        return self.schematic.sizes()

    def original_sizes(self) -> dict[str, dict[str, str]]:
        return dict(self._original)

    def describe(self) -> str:
        lines = [
            f"{self.name}  ({self.folder})",
            f"  interface  : {self.topology.interface.input} in, "
            f"{self.topology.interface.output} out "
            f"({self.topology.interface.kind})",
            f"  ports      : {', '.join(self.ports)}",
        ]
        unconnected = self.topology.interface.unconnected
        if unconnected:
            lines.append(
                f"  not wired  : {', '.join(unconnected)} "
                f"(testbench ports this circuit does not have)"
            )
        lines.append(f"  testbenches: {', '.join(self.testbenches) or 'none'}")
        if self.devices:
            width = max(len(d.name) for d in self.devices)
            lines.append("  devices    :")
            for d in self.devices:
                params = " ".join(f"{k}={v}" for k, v in d.size().items())
                lines.append(
                    f"    {d.name:<{width}}  {d.model or d.symbol:<24} {params}"
                )
        else:
            lines.append("  devices    : none found (nothing carries both W and L)")
        if self.bias:
            width = max(len(b.name) for b in self.bias)
            lines.append("  bias       :")
            for b in self.bias:
                lines.append(
                    f"    {b.name:<{width}}  {b.symbol.rsplit('/', 1)[-1]:<24} "
                    f"value={b.get('value')}"
                )
        if self.topology.specs:
            lines.append("  specs      :")
            for key, bound in self.topology.specs.items():
                limits = " ".join(f"{k}={v}" for k, v in bound.items())
                lines.append(f"    {key:<12} {limits}")
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # sizing
    # ------------------------------------------------------------------
    def set_sizes(self, sizes: Mapping[str, Mapping[str, object]]) -> None:
        """Apply ``{instance: {param: value}}`` to the working circuit.

        Each call starts from the user's original drawing and re-applies the
        accumulated changes, so a long loop never drifts.
        """
        merged: dict[str, dict[str, str]] = {
            inst: dict(params) for inst, params in self._applied.items()
        }
        for inst, params in sizes.items():
            merged.setdefault(inst, {}).update(
                {key: format_value(value) for key, value in params.items()}
            )
        fresh = Schematic(self.source)
        for inst, params in merged.items():
            if inst not in fresh:
                known = ", ".join(d.name for d in fresh.devices) or "none"
                raise SchematicError(
                    f"{self.source.name} has no instance {inst!r}; devices: {known}"
                )
            for key, value in params.items():
                fresh.set(inst, key, value)
        self.schematic = fresh
        self._applied = merged

    def reset_sizes(self) -> None:
        self.schematic = Schematic(self.source)
        self._applied = {}

    @property
    def applied_sizes(self) -> dict[str, dict[str, str]]:
        return {inst: dict(params) for inst, params in self._applied.items()}

    # ------------------------------------------------------------------
    # artifacts
    # ------------------------------------------------------------------
    def save(self, path: str | Path | None = None) -> Path:
        """Write the sized circuit (and its symbol). The file the user opens."""
        target = self.cfg.check_writable(path if path else self.sized_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        written = self.schematic.save(target)
        shutil.copyfile(self.symbol, target.with_suffix(".sym"))
        self._write_records()
        return written

    def _write_records(self) -> None:
        self.workdir.mkdir(parents=True, exist_ok=True)
        write_text(
            self.workdir / "sizes.json",
            json.dumps(
                {
                    "design": self.name,
                    "source": str(self.source),
                    "sized_schematic": str(self.sized_path),
                    "written": datetime.now().isoformat(timespec="seconds"),
                    "original_sizes": self._original,
                    "applied_sizes": self._applied,
                    "final_sizes": self.sizes(),
                },
                indent=2,
            ),
        )
        if self._last:
            write_text(
                self.workdir / "measurements.json",
                json.dumps(
                    {
                        "design": self.name,
                        "conditions": dict(self.topology.conditions),
                        "measurements": {
                            tb: run.measurements for tb, run in self._last.items()
                        },
                        "specs": {
                            k: dict(v) for k, v in self.topology.specs.items()
                        },
                        "specs_met": self.topology.check_specs(self.measurements()),
                        "units": {
                            key: (unit_for(key).symbol if unit_for(key) else "")
                            for key in self.measurements()
                        },
                    },
                    indent=2,
                ),
            )

    # ------------------------------------------------------------------
    # simulation
    # ------------------------------------------------------------------
    def _lib_line(self) -> str:
        corner = str(self.topology.conditions.get("corner", "tt"))
        if self.pdk is pdks.SKY130:
            pdk = self.cfg.pdk.name
            if not self.pdk_fixes:
                return f".lib $PDK_ROOT/{pdk}/libs.tech/{self.cfg.pdk.model_library} {corner}"
            # a fixed copy of the PDK's library (pdk.FIXES), and the flag the forward model
            # reads for the xhigh_po temperature coefficients
            lib = pdks.fixed_library(self.pdk_fixes, self.container, pdk, self.cfg.pdk.model_library)
            flag = f".param {pdks.XHIGH_PO_TC_PARAM}=1\n" if "xhigh_po_tc" in self.pdk_fixes else ""
            return flag + f".lib {self.container.to_container(lib)} {corner}"
        if self.pdk_fixes:
            raise DesignError(f"{self.name}: pdk_fixes {list(self.pdk_fixes)} are for sky130A")
        return "\n".join(self.pdk.lib_lines(corner))

    def build_deck(self, testbench: str) -> Path:
        """Netlist the sized circuit and the testbench, and connect them."""
        sized = self.save()
        topo_netlist = self.xschem.netlist(sized, outdir=self.workdir)
        tb_netlist = self.xschem.netlist(
            self.testbench_path(testbench), outdir=self.workdir
        )

        conditions = dict(self.topology.conditions)
        temperature = conditions.pop("temp", None)
        conditions.pop("corner", None)

        deck_text = build_deck(
            testbench_netlist=tb_netlist.read_text(encoding="utf-8", errors="replace"),
            topology_netlist=topo_netlist.read_text(encoding="utf-8", errors="replace"),
            topology_pins=self.ports,
            interface=self.topology.interface,
            params=conditions,
            lib_line=self._lib_line(),
            temperature=temperature,
            title=f"{self.name} on {testbench}",
        )
        deck = self.cfg.check_writable(self.workdir / f"{testbench}.spice")
        return write_text(deck, deck_text)

    def run(self, testbench: str, *, check: bool = True) -> TestbenchRun:
        """Build and simulate one testbench against the current sizes."""
        deck = self.build_deck(testbench)
        result = self.ngspice.run(
            deck,
            rawfile=self.workdir / f"{testbench}.raw",
            workdir=self.workdir,
            check=False,
        )
        run = TestbenchRun(
            testbench=testbench,
            deck=deck,
            result=result,
            measurements=parse_measurements(result.stdout + "\n" + result.stderr),
        )
        self._last[testbench] = run
        if check and not run.ok:
            raise ConnectorError(
                f"{self.name} on {testbench}: no measurements came back "
                f"(exit {result.returncode}).\n"
                f"--- ngspice log ---\n{result.log_tail()}"
            )
        return run

    def run_all(self, *, check: bool = True) -> dict[str, TestbenchRun]:
        """Run every testbench project.yaml selects."""
        runs = {tb: self.run(tb, check=check) for tb in self.testbenches}
        self._write_records()
        return runs

    def measure(self, *, check: bool = True) -> dict[str, float]:
        """Run every testbench and return all measurements merged."""
        self.run_all(check=check)
        return self.measurements()

    def measurements(self) -> dict[str, float]:
        """Everything the most recent runs reported, merged."""
        out: dict[str, float] = {}
        for run in self._last.values():
            out.update(run.measurements)
        return out

    def specs_met(self) -> dict[str, bool]:
        return self.topology.check_specs(self.measurements())

    def meets_specs(self) -> bool:
        verdict = self.specs_met()
        return bool(verdict) and all(verdict.values())

    # ------------------------------------------------------------------
    def plot(self, *, dpi: int = 200) -> list[Path]:
        """Plot every analysis that has a plotter, into ``plot_dir``.

        Uses the results already in hand, so call it after ``run_all()``.
        """
        from .plotting import plot_design

        return plot_design(self, dpi=dpi)

    def open(self, *, source: bool = False) -> Path:
        """Open the result in the Xschem GUI. The one interactive step."""
        target = self.source if source else self.sized_path
        if not target.is_file():
            raise DesignError(f"{target} does not exist yet -- run save() first.")
        self.xschem.open(target)
        return target

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return (
            f"Design({self.name!r}, devices={len(self.devices)}, "
            f"testbenches={self.testbenches}, workdir={self.workdir})"
        )
