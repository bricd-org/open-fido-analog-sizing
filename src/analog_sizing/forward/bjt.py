"""Level 0 for bipolar transistors: the table :mod:`.bjtsweep` writes, read.

Voltages and currents are oriented (a forward-active transistor of either
polarity has VBE > 0, VBC <= 0, IC and IB > 0). The currents are ``exp`` of a
bilinear interpolation of their logarithm in (VBE, VBC) -- exact for the
exponential -- and linear in temperature; the small-signal quantities are
interpolated directly. Outside the grid the voltages are clamped (a junction
below the grid's lowest VBE carries next to nothing either way).
"""

from __future__ import annotations

from functools import lru_cache

import numpy as np

from .lut import PDK_PREFIX, table_dir

SMALL = ("GM", "GPI", "GMU", "GO", "CPI", "CMU", "CBX")
_TINY = 1e-30


@lru_cache(maxsize=None)
def bjt_table(model: str) -> "BjtTable":
    return BjtTable(model.removeprefix(PDK_PREFIX))


def is_bjt(model: str) -> bool:
    low = model.lower().removeprefix(PDK_PREFIX)
    return low.startswith(("pnp_", "npn_"))


class BjtTable:
    def __init__(self, device: str):
        path = table_dir() / f"{device}.npz"
        if not path.is_file():
            raise FileNotFoundError(f"no bipolar table for {device}: {path} (asz bjt-table {device})")
        d = np.load(path)
        self.device, self.path = device, path
        self.polarity = int(d["polarity"])
        self.vbe, self.vbc, self.temps = (np.asarray(d[k], float) for k in ("VBE", "VBC", "T"))
        with np.errstate(divide="ignore"):
            self._logic = np.log(np.maximum(np.asarray(d["IC"], float), _TINY))
            self._logib = np.log(np.maximum(np.asarray(d["IB"], float), _TINY))
        self._small = np.stack([np.asarray(d[q], float) for q in SMALL], axis=-1)

    @staticmethod
    def _frac(axis, x):
        step = axis[1] - axis[0]
        f = (np.clip(np.asarray(x, float), axis[0], axis[-1]) - axis[0]) / step
        i = np.clip(np.floor(f), 0, len(axis) - 2).astype(int)
        return i, f - i

    def _cells(self, vbe, vbc, temp):
        i, ti = self._frac(self.vbe, vbe)
        j, tj = self._frac(self.vbc, vbc)
        k, tk = self._frac(self.temps, temp)
        return (i, ti), (j, tj), (k, tk)

    def _interp(self, arr, vbe, vbc, temp):
        (i, ti), (j, tj), (k, tk) = self._cells(vbe, vbc, temp)
        out = 0.0
        for di, wi in ((0, 1 - ti), (1, ti)):
            for dj, wj in ((0, 1 - tj), (1, tj)):
                for dk, wk in ((0, 1 - tk), (1, tk)):
                    w = wi * wj * wk
                    out = out + (w[..., None] if arr.ndim == 4 else w) * arr[i + di, j + dj, k + dk]
        return out

    def currents(self, vbe, vbc, temp):
        """(IC, IB), oriented, for one transistor (multiply by m)."""
        return (np.exp(self._interp(self._logic, vbe, vbc, temp)),
                np.exp(self._interp(self._logib, vbe, vbc, temp)))

    def small_signal(self, vbe, vbc, temp) -> dict[str, np.ndarray]:
        acc = self._interp(self._small, vbe, vbc, temp)
        return {q: acc[..., n] for n, q in enumerate(SMALL)}
