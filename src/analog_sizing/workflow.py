"""The automation loop: drawn topology in, sized topology out.

A topology is a folder of user-drawn content::

    topologies/example_ota_5t/
        example_ota_5t.sch     the circuit alone -- ports, devices, default sizes
        example_ota_5t.sym     its symbol, the port list testbenches connect to
        config.yaml            interface, conditions and specifications

Standard testbenches live separately in ``testbenches/`` and know nothing about
any particular circuit; :mod:`analog_sizing.connector` binds the two at netlist
level using ``config.yaml``.

Everything after the drawing is headless::

    from analog_sizing import Design

    d = Design("example_ota_5t")
    for trial in candidates:
        d.set_sizes(trial)              # {"M1": {"W": 16, "L": 0.5}, ...}
        m = d.measure()                 # {"gain_db": 36.0, "gbw_hz": 6.3e7, ...}
        score(m)
    sized = d.save()                    # results/example_ota_5t/..._sized.sch

Every artifact of a run lands in one directory::

    results/example_ota_5t/
        example_ota_5t_sized.sch      the circuit with current sizes (open this)
        example_ota_5t_sized.sym      its symbol, copied so it opens standalone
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

from .config import Config, get_config
from .connector import (
    ConnectorError,
    TopologyConfig,
    build_deck,
    parse_measurements,
    symbol_pins,
)
from .container import Container
from .ngspice import Ngspice, SimResult
from .schematic import Instance, Schematic, SchematicError, format_value
from .units import unit_for
from .xschem import Xschem

__all__ = ["Design", "DesignError", "TestbenchRun", "list_designs"]


class DesignError(RuntimeError):
    """Raised when a topology folder is missing, incomplete or unusable."""


def list_designs(config: Config | None = None) -> list[Path]:
    """Every topology folder under the input directory."""
    cfg = config or get_config()
    if not cfg.input_dir.is_dir():
        return []
    return sorted(
        p for p in cfg.input_dir.iterdir()
        if p.is_dir() and (p / f"{p.name}.sch").is_file()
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
    """A topology under automation.

    The files in ``topologies/<name>/`` are **never modified**. Sizes are applied
    to a working copy in the run directory, and that copy is what gets netlisted,
    simulated, and handed back to the user to open.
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
        self.source = self.folder / f"{self.name}.sch"
        self.symbol = self.folder / f"{self.name}.sym"
        if not self.source.is_file():
            raise DesignError(f"{self.folder} has no {self.name}.sch")
        if not self.symbol.is_file():
            raise DesignError(
                f"{self.folder} has no {self.name}.sym -- a topology needs its "
                "symbol, that is the port list testbenches connect to."
            )
        self.topology = TopologyConfig.load(self.folder / "config.yaml")
        self.ports = symbol_pins(self.symbol)

        self.container = container or Container(self.cfg)
        self.xschem = Xschem(self.container, self.cfg)
        self.ngspice = Ngspice(self.container, self.cfg)

        self.schematic = Schematic(self.source)
        self._applied: dict[str, dict[str, str]] = {}
        self._original: dict[str, dict[str, str]] = self.schematic.sizes()
        self._last: dict[str, TestbenchRun] = {}

    def _find_folder(self, name: str | Path) -> Path:
        ref = Path(name)
        for candidate in (ref, self.cfg.repo_root / ref, self.cfg.input_dir / ref):
            if candidate.is_dir():
                return candidate.resolve()
        available = ", ".join(p.name for p in list_designs(self.cfg)) or "none"
        raise DesignError(
            f"no topology folder matching {name!r}.\n"
            f"Looked under {self.cfg.input_dir}. Available: {available}"
        )

    # ------------------------------------------------------------------
    # locations
    # ------------------------------------------------------------------
    @property
    def workdir(self) -> Path:
        """Run directory holding every artifact for this design."""
        return self.cfg.output_dir / self.name

    @property
    def plot_dir(self) -> Path:
        """Where measurement plots for this design are written."""
        return self.cfg.check_writable(self.workdir / "plots")

    @property
    def sized_path(self) -> Path:
        """Where the sized circuit is written -- the file the user opens."""
        return self.workdir / f"{self.name}{self.cfg.workflow.sized_suffix}.sch"

    def testbench_path(self, testbench: str) -> Path:
        path = self.cfg.testbench_dir / f"{testbench}.sch"
        if not path.is_file():
            available = ", ".join(
                sorted(p.stem for p in self.cfg.testbench_dir.glob("*.sch"))
            ) or "none"
            raise DesignError(
                f"no testbench {testbench!r} in {self.cfg.testbench_dir}.\n"
                f"config.yaml asks for it via interface/analyses. Available: {available}"
            )
        return path

    @property
    def testbenches(self) -> list[str]:
        """Testbench names this design's config.yaml selects."""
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
        (self.workdir / "sizes.json").write_text(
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
            encoding="utf-8",
            newline="\n",
        )
        if self._last:
            (self.workdir / "measurements.json").write_text(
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
                encoding="utf-8",
                newline="\n",
            )

    # ------------------------------------------------------------------
    # simulation
    # ------------------------------------------------------------------
    def _lib_line(self) -> str:
        corner = str(self.topology.conditions.get("corner", "tt"))
        pdk = self.cfg.pdk.name
        return (
            f".lib $PDK_ROOT/{pdk}/libs.tech/{self.cfg.pdk.model_library} {corner}"
        )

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
        deck.write_text(deck_text, encoding="utf-8", newline="\n")
        return deck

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
        """Run every testbench config.yaml selects."""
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
