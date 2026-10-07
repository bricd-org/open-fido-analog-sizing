"""Reader for ngspice ``.raw`` output files (binary and ASCII, real and complex).

Only numpy is required -- no ngspice bindings, so results written inside the
container are read directly from the host through the bind mount.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

__all__ = ["RawPlot", "read_raw"]


@dataclass
class RawPlot:
    """One plot (one analysis) inside a raw file."""

    title: str = ""
    date: str = ""
    plotname: str = ""
    flags: list[str] = field(default_factory=list)
    variables: list[str] = field(default_factory=list)
    units: list[str] = field(default_factory=list)
    data: np.ndarray = field(default_factory=lambda: np.empty((0, 0)))

    @property
    def complex(self) -> bool:
        return "complex" in self.flags

    @property
    def npoints(self) -> int:
        return int(self.data.shape[0])

    @property
    def sweep(self) -> str | None:
        """Name of the sweep variable (first column), e.g. ``time`` or ``frequency``."""
        return self.variables[0] if self.variables else None

    def _index(self, name: str) -> int:
        key = name.strip().lower()
        lowered = [v.lower() for v in self.variables]
        if key in lowered:
            return lowered.index(key)
        # tolerate v(out) <-> out and i(v1) <-> v1#branch spellings
        for i, var in enumerate(lowered):
            if var in (f"v({key})", f"i({key})", f"{key}#branch"):
                return i
            if key in (f"v({var})", f"i({var})"):
                return i
        raise KeyError(
            f"variable {name!r} not in plot {self.plotname!r}; available: {self.variables}"
        )

    def __contains__(self, name: object) -> bool:
        try:
            self._index(str(name))
        except KeyError:
            return False
        return True

    def __getitem__(self, name: str) -> np.ndarray:
        return self.data[:, self._index(name)]

    def get(self, name: str, default=None):
        try:
            return self[name]
        except KeyError:
            return default

    def unit(self, name: str) -> str:
        return self.units[self._index(name)]

    def to_dict(self) -> dict[str, np.ndarray]:
        return {v: self.data[:, i] for i, v in enumerate(self.variables)}

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return (
            f"RawPlot({self.plotname!r}, points={self.npoints}, "
            f"vars={len(self.variables)}, complex={self.complex})"
        )


def _decode(line: bytes) -> str:
    return line.decode("utf-8", errors="replace").strip()


def read_raw(path: str | Path) -> list[RawPlot]:
    """Parse an ngspice raw file into a list of :class:`RawPlot`.

    A raw file may hold several plots (e.g. one per analysis or per corner);
    they are returned in file order.
    """
    path = Path(path)
    raw = path.read_bytes()
    plots: list[RawPlot] = []
    pos = 0
    size = len(raw)

    while pos < size:
        plot = RawPlot()
        nvars = npoints = 0
        binary = False
        # ---- header ------------------------------------------------------
        while True:
            nl = raw.find(b"\n", pos)
            if nl == -1:
                if not plots:
                    raise ValueError(f"{path}: truncated raw file (no header end)")
                return plots
            line = _decode(raw[pos:nl])
            pos = nl + 1
            if not line:
                continue
            key, _, value = line.partition(":")
            key = key.strip().lower()
            value = value.strip()
            if key == "title":
                plot.title = value
            elif key == "date":
                plot.date = value
            elif key == "plotname":
                plot.plotname = value
            elif key == "flags":
                plot.flags = value.lower().split()
            elif key == "no. variables":
                nvars = int(value)
            elif key == "no. points":
                npoints = int(value)
            elif key == "variables":
                for _ in range(nvars):
                    nl = raw.find(b"\n", pos)
                    if nl == -1:
                        # An aborted analysis (a singular matrix) can stop the file
                        # here; carrying on from pos = 0 would re-read it forever.
                        raise ValueError(
                            f"{path}: truncated raw file (variable list of plot "
                            f"{plot.plotname!r})"
                        )
                    fields = _decode(raw[pos:nl]).split()
                    pos = nl + 1
                    # "<idx> <name> <unit> [extra...]"
                    plot.variables.append(fields[1] if len(fields) > 1 else "")
                    plot.units.append(fields[2] if len(fields) > 2 else "")
            elif key in ("binary", "values"):
                binary = key == "binary"
                break
            # "Command:", "Option:", ... are ignored

        # ---- data --------------------------------------------------------
        itemsize = 16 if plot.complex else 8
        if binary:
            nbytes = npoints * nvars * itemsize
            chunk = raw[pos : pos + nbytes]
            if len(chunk) < nbytes:
                raise ValueError(
                    f"{path}: truncated binary data in plot {plot.plotname!r}"
                )
            dtype = np.complex128 if plot.complex else np.float64
            plot.data = np.frombuffer(chunk, dtype=dtype).reshape(npoints, nvars).copy()
            pos += nbytes
        else:
            values = np.empty(
                (npoints, nvars), dtype=np.complex128 if plot.complex else np.float64
            )
            for row in range(npoints):
                for col in range(nvars):
                    nl = raw.find(b"\n", pos)
                    if nl == -1:
                        nl = size
                    fields = _decode(raw[pos:nl]).split()
                    pos = nl + 1
                    # first column of each row is prefixed with the point index
                    tokens = fields[1:] if col == 0 else fields
                    if plot.complex:
                        re, im = tokens[0].split(",")
                        values[row, col] = complex(float(re), float(im))
                    else:
                        values[row, col] = float(tokens[0])
            plot.data = values

        plots.append(plot)
        # skip any padding before the next plot header
        while pos < size and raw[pos : pos + 1] in (b"\n", b"\r"):
            pos += 1

    return plots
