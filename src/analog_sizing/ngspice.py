"""Run ngspice inside the container and bring the results back to the host."""

from __future__ import annotations

import re
import shlex
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np

from .config import Config, get_config
from .container import Container, ExecResult
from .fsutil import write_text
from .rawfile import RawPlot, read_raw

__all__ = ["Ngspice", "NgspiceError", "SimResult"]


class NgspiceError(RuntimeError):
    """Raised when an ngspice run fails or produces no usable output."""


_ERROR_RE = re.compile(r"^\s*(Error|fatal|ERROR)\b.*", re.MULTILINE)

#: seconds one ngspice run may take before GNU ``timeout`` stops it (exit 124). A
#: transient whose time step collapses (CS3's startup, on a PDK diode's femtosecond
#: series-resistance node) otherwise creeps for hours; a stopped run reports no
#: measurements, so its specs read as unverified rather than met.
DECK_TIMEOUT_S = 600
TIMEOUT_EXIT = 124


@dataclass
class SimResult:
    """Outcome of one ngspice invocation."""

    netlist: Path
    rawfile: Path
    logfile: Path
    returncode: int
    stdout: str
    stderr: str
    plots: list[RawPlot] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.returncode == 0 and bool(self.plots)

    @property
    def plot(self) -> RawPlot:
        """The last plot in the raw file (the most recent analysis)."""
        if not self.plots:
            raise NgspiceError(
                f"no plots were produced.\n--- ngspice log ---\n{self.log_tail()}"
            )
        return self.plots[-1]

    def by_name(self, plotname: str) -> RawPlot:
        for p in self.plots:
            if p.plotname.lower().startswith(plotname.lower()):
                return p
        raise KeyError(
            f"no plot named {plotname!r}; have: {[p.plotname for p in self.plots]}"
        )

    def __getitem__(self, name: str) -> np.ndarray:
        return self.plot[name]

    def __contains__(self, name: object) -> bool:
        return bool(self.plots) and name in self.plot

    def to_dict(self) -> dict[str, np.ndarray]:
        return self.plot.to_dict()

    def errors(self) -> list[str]:
        return _ERROR_RE.findall(self.stdout + "\n" + self.stderr)

    def log_tail(self, lines: int = 40) -> str:
        text = (self.stdout + "\n" + self.stderr).strip().splitlines()
        return "\n".join(text[-lines:])

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return (
            f"SimResult({self.netlist.name!r}, rc={self.returncode}, "
            f"plots={[p.plotname for p in self.plots]})"
        )


class Ngspice:
    """Batch-mode ngspice driver.

    >>> sim = Ngspice()
    >>> res = sim.run("simulations/testbenches/nfet_op.spice")
    >>> res["v(d)"]
    """

    def __init__(
        self,
        container: Container | None = None,
        config: Config | None = None,
    ) -> None:
        self.cfg = config or get_config()
        self.container = container or Container(self.cfg)

    # ------------------------------------------------------------------
    def run(
        self,
        netlist: str | Path,
        *,
        rawfile: str | Path | None = None,
        workdir: str | Path | None = None,
        args: Sequence[str] = (),
        env: Mapping[str, str] | None = None,
        check: bool = True,
        keep_log: bool = True,
    ) -> SimResult:
        """Run a netlist file in batch mode and parse its raw output.

        Parameters
        ----------
        netlist:
            Path to a ``.spice``/``.cir`` netlist, absolute or relative to the
            repository root.
        rawfile:
            Where to write the raw output. Defaults to ``<netlist stem>.raw``
            inside ``sim.workdir``.
        workdir:
            Directory ngspice runs in (affects relative ``.include`` paths).
            Defaults to the netlist's own directory.
        """
        netlist = self._resolve(netlist)
        if not netlist.is_file():
            raise NgspiceError(f"netlist not found: {netlist}")

        out_dir = self.cfg.sim_workdir
        out_dir.mkdir(parents=True, exist_ok=True)
        raw_path = self.cfg.check_writable(
            rawfile if rawfile else out_dir / f"{netlist.stem}.raw"
        )
        raw_path.parent.mkdir(parents=True, exist_ok=True)
        log_path = raw_path.with_suffix(".log")
        run_dir = Path(workdir) if workdir else netlist.parent
        from .pdk import PDKS

        if self.cfg.pdk.name in PDKS:          # a PDK whose models ngspice must load first
            PDKS[self.cfg.pdk.name].prepare(run_dir)
        c = self.container
        argv = [
            "timeout", str(DECK_TIMEOUT_S),
            self.cfg.tools.ngspice,
            "-b",
            "-r", c.to_container(raw_path),
            "-o", c.to_container(log_path),
            *args,
            c.to_container(netlist),
        ]
        if raw_path.exists():
            raw_path.unlink()

        res: ExecResult = c.run(argv, workdir=run_dir, env=env, check=False)
        stdout, stderr = res.stdout, res.stderr
        if res.returncode == TIMEOUT_EXIT:
            stderr += f"\nngspice stopped after {DECK_TIMEOUT_S} s (DECK_TIMEOUT_S)\n"
        if keep_log and log_path.is_file():
            stdout = log_path.read_text(encoding="utf-8", errors="replace") + stdout

        plots = read_raw(raw_path) if raw_path.is_file() else []
        result = SimResult(
            netlist=netlist,
            rawfile=raw_path,
            logfile=log_path,
            returncode=res.returncode,
            stdout=stdout,
            stderr=stderr,
            plots=plots,
        )
        if check and not result.ok:
            raise NgspiceError(
                f"ngspice run failed for {netlist.name} "
                f"(exit {result.returncode}, {len(plots)} plots)\n"
                f"command: {shlex.join(argv)}\n"
                f"--- log ---\n{result.log_tail()}"
            )
        return result

    def run_source(
        self,
        netlist_text: str,
        *,
        name: str = "inline",
        **kwargs,
    ) -> SimResult:
        """Write ``netlist_text`` to ``sim.workdir`` and simulate it.

        Handy for programmatically generated netlists during sizing loops.
        """
        out_dir = self.cfg.sim_workdir
        out_dir.mkdir(parents=True, exist_ok=True)
        path = self.cfg.check_writable(out_dir / f"{name}.spice")
        write_text(path, netlist_text)
        kwargs.setdefault("workdir", out_dir)
        return self.run(path, **kwargs)

    def version(self) -> str:
        res = self.container.run([self.cfg.tools.ngspice, "-v"], check=False)
        return (res.stdout or res.stderr).strip()

    # ------------------------------------------------------------------
    def _resolve(self, path: str | Path) -> Path:
        return self.cfg.resolve(path)
