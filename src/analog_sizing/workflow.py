"""The automation loop: hand-drawn schematic in, sized schematic out.

The intended flow is headless. A human draws a testbench in the Xschem GUI and
saves it under the input directory (``topologies/`` by default). From there
everything is scripted::

    from analog_sizing import Design

    d = Design("example_ota_5t")                 # topologies/example_ota_5t.sch
    print(d.sizes())                     # what the drawing currently says

    for trial in candidates:
        d.set_sizes(trial)               # {"M1": {"W": 12, "L": 0.5}, ...}
        res = d.simulate()               # re-netlist + ngspice, headless
        score(res)

    sized = d.save()                     # results/example_ota_5t/example_ota_5t_sized.sch

At the end the user opens ``sized`` in the Xschem GUI and sees the schematic
they drew, with the optimizer's dimensions filled in.

Every artifact of a run lands in one directory so it can be inspected::

    results/example_ota_5t/
        example_ota_5t_sized.sch      the schematic, with current sizes  (open this)
        example_ota_5t_sized.spice    netlist generated from it
        example_ota_5t_sized.raw      simulation output
        example_ota_5t_sized.log      ngspice log
        sizes.json            sizes applied, and the ones they replaced
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Mapping, Sequence

from .config import Config, get_config
from .container import Container
from .ngspice import Ngspice, SimResult
from .schematic import Instance, Schematic, SchematicError, format_value
from .xschem import Xschem

__all__ = ["Design", "DesignError", "list_designs"]


class DesignError(RuntimeError):
    """Raised when a design cannot be located or its run directory is unusable."""


def _find_schematic(reference: str | Path, cfg: Config) -> Path:
    """Resolve a design reference to a ``.sch`` path.

    Accepts a bare design name (``example_ota_5t``), a path relative to the repo root,
    or an absolute path.
    """
    ref = Path(reference)
    candidates: list[Path] = []
    if ref.is_absolute():
        candidates.append(ref)
    else:
        candidates += [cfg.repo_root / ref, cfg.input_dir / ref]
    if ref.suffix != ".sch":
        candidates += [c.with_suffix(".sch") for c in list(candidates)]
        candidates += [cfg.input_dir / f"{ref}.sch"]
    for candidate in candidates:
        if candidate.is_file():
            return candidate.resolve()
    available = ", ".join(p.stem for p in sorted(cfg.input_dir.glob("*.sch"))) or "none"
    raise DesignError(
        f"no schematic matching {reference!r}.\n"
        f"Looked under {cfg.input_dir}. Available designs: {available}"
    )


def list_designs(config: Config | None = None) -> list[Path]:
    """Every ``.sch`` a user has dropped into the input directory."""
    cfg = config or get_config()
    if not cfg.input_dir.is_dir():
        return []
    return sorted(cfg.input_dir.glob("*.sch"))


@dataclass
class RunArtifacts:
    """Files produced for one design, all in its run directory."""

    directory: Path
    schematic: Path
    netlist: Path | None = None
    rawfile: Path | None = None
    logfile: Path | None = None
    sizes: Path | None = None


class Design:
    """A schematic under automation.

    The source schematic in the input directory is **never modified**. Sizes are
    applied to a working copy in the run directory, and that copy is what gets
    netlisted, simulated, and handed back to the user to open.
    """

    def __init__(
        self,
        schematic: str | Path,
        *,
        name: str | None = None,
        config: Config | None = None,
        container: Container | None = None,
    ) -> None:
        self.cfg = config or get_config()
        self.source = _find_schematic(schematic, self.cfg)
        self.name = name or self.source.stem
        self.container = container or Container(self.cfg)
        self.xschem = Xschem(self.container, self.cfg)
        self.ngspice = Ngspice(self.container, self.cfg)

        self.schematic = Schematic(self.source)
        self._applied: dict[str, dict[str, str]] = {}
        self._original: dict[str, dict[str, str]] = self.schematic.sizes()

    # ------------------------------------------------------------------
    # locations
    # ------------------------------------------------------------------
    @property
    def workdir(self) -> Path:
        """Run directory holding every artifact for this design."""
        return self.cfg.output_dir / self.name

    @property
    def sized_path(self) -> Path:
        """Where the sized schematic is written -- the file the user opens."""
        return self.workdir / f"{self.name}{self.cfg.workflow.sized_suffix}.sch"

    # ------------------------------------------------------------------
    # inspection
    # ------------------------------------------------------------------
    @property
    def devices(self) -> list[Instance]:
        """Sizable devices found in the drawing."""
        return self.schematic.devices

    def sizes(self) -> dict[str, dict[str, str]]:
        """Current sizing parameters, as they would be written out."""
        return self.schematic.sizes()

    def original_sizes(self) -> dict[str, dict[str, str]]:
        """Sizes as drawn by the user, before any automation."""
        return dict(self._original)

    def describe(self) -> str:
        """Human-readable summary of the sizable devices."""
        if not self.devices:
            return f"{self.name}: no sizable devices found in {self.source.name}"
        width = max(len(d.name) for d in self.devices)
        lines = [f"{self.name}  ({self.source})"]
        for d in self.devices:
            params = " ".join(f"{k}={v}" for k, v in d.size().items())
            lines.append(f"  {d.name:<{width}}  {d.model or d.symbol:<28} {params}")
        return "\n".join(lines)

    # ------------------------------------------------------------------
    # sizing
    # ------------------------------------------------------------------
    def set_sizes(self, sizes: Mapping[str, Mapping[str, object]]) -> None:
        """Apply ``{instance: {param: value}}`` to the working schematic.

        Calling this repeatedly is fine; each call starts from the user's
        original drawing, so a sizing loop never accumulates stale edits.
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
        """Discard applied sizes and go back to the user's drawing."""
        self.schematic = Schematic(self.source)
        self._applied = {}

    @property
    def applied_sizes(self) -> dict[str, dict[str, str]]:
        return {inst: dict(params) for inst, params in self._applied.items()}

    # ------------------------------------------------------------------
    # artifacts
    # ------------------------------------------------------------------
    def save(self, path: str | Path | None = None) -> Path:
        """Write the sized schematic. This is the file the user opens at the end."""
        target = self.cfg.check_writable(path if path else self.sized_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        written = self.schematic.save(target)
        self._write_sizes_record()
        return written

    def _write_sizes_record(self) -> None:
        record = {
            "design": self.name,
            "source": str(self.source),
            "sized_schematic": str(self.sized_path),
            "written": datetime.now().isoformat(timespec="seconds"),
            "original_sizes": self._original,
            "applied_sizes": self._applied,
            "final_sizes": self.sizes(),
        }
        self.workdir.mkdir(parents=True, exist_ok=True)
        (self.workdir / "sizes.json").write_text(
            json.dumps(record, indent=2), encoding="utf-8", newline="\n"
        )

    def netlist(self, *, flat: bool = False) -> Path:
        """Save the sized schematic and netlist it headlessly."""
        sch = self.save()
        return self.xschem.netlist(sch, outdir=self.workdir, flat=flat)

    def simulate(
        self,
        *,
        flat: bool = False,
        args: Sequence[str] = (),
        check: bool = True,
    ) -> SimResult:
        """Netlist the sized schematic and run it through ngspice.

        The schematic must carry its own simulator directives (an Xschem code
        block with ``.control ... .endc``), which is how a testbench drawn in
        the GUI normally works.
        """
        netlist = self.netlist(flat=flat)
        return self.ngspice.run(
            netlist,
            rawfile=self.workdir / f"{netlist.stem}.raw",
            workdir=self.workdir,
            args=args,
            check=check,
        )

    def artifacts(self) -> RunArtifacts:
        """Paths of everything this design has produced so far."""
        stem = self.sized_path.stem
        def existing(suffix: str) -> Path | None:
            path = self.workdir / f"{stem}{suffix}"
            return path if path.is_file() else None

        return RunArtifacts(
            directory=self.workdir,
            schematic=self.sized_path,
            netlist=existing(".spice"),
            rawfile=existing(".raw"),
            logfile=existing(".log"),
            sizes=(self.workdir / "sizes.json") if (self.workdir / "sizes.json").is_file() else None,
        )

    def open(self, *, source: bool = False) -> Path:
        """Open the result in the Xschem GUI so the user can look at it.

        This is the one deliberately interactive step; ``source=True`` opens the
        original drawing instead of the sized output.
        """
        target = self.source if source else self.sized_path
        if not target.is_file():
            raise DesignError(
                f"{target} does not exist yet -- run save()/simulate() first."
            )
        self.xschem.open(target)
        return target

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return (
            f"Design({self.name!r}, devices={len(self.devices)}, "
            f"applied={len(self._applied)}, workdir={self.workdir})"
        )
