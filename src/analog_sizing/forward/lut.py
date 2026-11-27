"""Level 0 -- the transistor, read from the gm/ID lookup tables.

The tables (``lookup_tables/sky130_lookup/<device>.mat``, generated once by
ngspice) hold every small-signal quantity of one transistor of width ``W_tab``
over a grid of L, VGS, VDS and VSB. As in Jespers & Murmann, they are used as
**ratios to the drain current**, which do not depend on width: a transistor of
any width at the same (L, VGS, VDS, VSB) has the same gm/ID, gds/ID, Cgg/ID,
and its current is ``W * ID/W``.

Everything here is vectorised over design points, with each point allowed its
own length. Lengths are never interpolated: a design's L is one of the table's
own lengths, given as an index. Voltages are interpolated:

* the current density as ``exp`` of a bilinear interpolation of ``log(ID/W)``
  in (VGS, VSB) -- exact for the exponential of weak inversion -- then linearly
  in VDS, so that it still goes to zero at VDS = 0;
* every ratio trilinearly, as PyGMID does.

pfet tables are in magnitudes (VSG, VSD, VBS), as PyGMID writes them.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np

from ..config import get_config

#: Ratios to the drain current that the small-signal model and noise need.
RATIOS = ("GM", "GMB", "GDS", "CGS", "CGD", "CGB", "CDD", "CSS", "STH", "SFL")
PDK_PREFIX = "sky130_fd_pr__"
_TINY = 1e-30
#: A/um: below this current density a table's gm/ID is leakage, not the channel.
#: sky130's 5 V nfet climbs back from ~17 to ~28 S/A under VGS ~ 0.3 V, at
#: densities of 1e-14 A/um; the 1.8 V tables just plateau there.
J_FLOOR = 1e-10


def table_dir() -> Path:
    return get_config().repo_root / "lookup_tables" / "sky130_lookup"


@lru_cache(maxsize=None)
def table(model: str) -> "Table":
    """The table for a PDK model name (``sky130_fd_pr__nfet_01v8`` or ``nfet_01v8``)."""
    return Table(model.removeprefix(PDK_PREFIX))


class Table:
    """One device type's lookup table."""

    def __init__(self, device: str):
        from pygmid import Lookup

        path = table_dir() / f"{device}.mat"
        if not path.is_file():
            raise FileNotFoundError(f"no lookup table for {device}: {path}")
        lk = Lookup(str(path))
        self.device = device
        self.path = path
        self.lengths = np.asarray(lk["L"], dtype=float).ravel()
        self.vgs = np.asarray(lk["VGS"], dtype=float).ravel()
        self.vds = np.asarray(lk["VDS"], dtype=float).ravel()
        self.vsb = np.asarray(lk["VSB"], dtype=float).ravel()
        self.width = float(np.asarray(lk["W"]).ravel()[0])   # um
        ids = np.asarray(lk["ID"], dtype=float)
        with np.errstate(all="ignore"):
            self._logj = np.log(np.maximum(ids / self.width, _TINY))
            ratios = []
            for q in RATIOS:
                r = np.asarray(lk[q], dtype=float) / ids
                r[~np.isfinite(r)] = 0.0
                ratios.append(r)
        self._ratios = np.stack(ratios, axis=-1)          # (L, VGS, VDS, VSB, Q)
        for axis in (self.vgs, self.vds, self.vsb):
            steps = np.diff(axis)
            if not np.allclose(steps, steps[0]):
                raise ValueError(f"{path}: voltage axes must be uniform")

    # ------------------------------------------------------------------
    def length_index(self, length) -> np.ndarray:
        """Index of the table length nearest each L (um)."""
        length = np.asarray(length, dtype=float)
        return np.abs(self.lengths[:, None] - length.ravel()[None, :]).argmin(0).reshape(length.shape)

    def lengths_in(self, lo: float, hi: float) -> np.ndarray:
        """The table's own lengths inside [lo, hi] um."""
        keep = (self.lengths >= lo - 1e-9) & (self.lengths <= hi + 1e-9)
        return self.lengths[keep]

    @staticmethod
    def _frac(axis: np.ndarray, x, extrapolate: bool = False):
        """Cell index and position inside it, along a uniform axis."""
        step = axis[1] - axis[0]
        f = (np.asarray(x, dtype=float) - axis[0]) / step
        i = np.clip(np.floor(f), 0, len(axis) - 2).astype(int)
        t = f - i
        t = np.clip(t, -0.5, 2.0) if extrapolate else np.clip(t, 0.0, 1.0)
        return i, t

    def _cells(self, li, vgs, vds, vsb):
        i, ti = self._frac(self.vgs, vgs)
        j, tj = self._frac(self.vds, vds)
        k, tk = self._frac(self.vsb, vsb, extrapolate=True)   # only 3 VSB points: extend
        return li, (i, ti), (j, tj), (k, tk)

    def current_density(self, li, vgs, vds, vsb) -> np.ndarray:
        """ID/W in A/um, for VDS >= 0 (magnitudes for a pfet)."""
        li, (i, ti), (j, tj), (k, tk) = self._cells(li, vgs, vds, vsb)
        out = 0.0
        for dj, wj in ((0, 1 - tj), (1, tj)):
            logj = 0.0
            for di, wi in ((0, 1 - ti), (1, ti)):
                for dk, wk in ((0, 1 - tk), (1, tk)):
                    logj = logj + wi * wk * self._logj[li, i + di, j + dj, k + dk]
            out = out + wj * np.exp(logj)
        return out

    def ratios(self, li, vgs, vds, vsb) -> dict[str, np.ndarray]:
        """Every quantity in :data:`RATIOS`, per amp of drain current."""
        li, (i, ti), (j, tj), (k, tk) = self._cells(li, vgs, vds, vsb)
        acc = 0.0
        for di, wi in ((0, 1 - ti), (1, ti)):
            for dj, wj in ((0, 1 - tj), (1, tj)):
                for dk, wk in ((0, 1 - tk), (1, tk)):
                    w = (wi * wj * wk)[..., None]
                    acc = acc + w * self._ratios[li, i + di, j + dj, k + dk]
        return {q: acc[..., n] for n, q in enumerate(RATIOS)}

    def gm_id(self, li, vgs, vds, vsb) -> np.ndarray:
        n = RATIOS.index("GM")
        li, (i, ti), (j, tj), (k, tk) = self._cells(li, vgs, vds, vsb)
        acc = 0.0
        for di, wi in ((0, 1 - ti), (1, ti)):
            for dj, wj in ((0, 1 - tj), (1, tj)):
                for dk, wk in ((0, 1 - tk), (1, tk)):
                    acc = acc + wi * wj * wk * self._ratios[li, i + di, j + dj, k + dk, n]
        return acc

    def gm_id_curve(self, li, vds, vsb) -> tuple[np.ndarray, np.ndarray]:
        """gm/ID over the table's VGS grid, (n, VGS), and the index of its peak --
        the highest gm/ID where the channel carries at least :data:`J_FLOOR`."""
        li, vds, vsb = (np.asarray(a).reshape(-1, 1) for a in np.broadcast_arrays(li, vds, vsb))
        grid = self.vgs[None, :]
        curve = self.gm_id(li, grid, vds, vsb)
        live = self.current_density(li, grid, vds, vsb) >= J_FLOOR
        live[:, -1] = True
        return curve, np.where(live, curve, -np.inf).argmax(axis=1)

    def gm_id_peak(self, li, vds, vsb) -> np.ndarray:
        """The largest gm/ID the transistor reaches (see :meth:`gm_id_curve`)."""
        curve, peak = self.gm_id_curve(li, vds, vsb)
        return curve[np.arange(curve.shape[0]), peak]

    def vgs_for_gm_id(self, li, gm_id, vds, vsb) -> np.ndarray:
        """The VGS at which the transistor reaches ``gm_id``: the strong-inversion
        side of the gm/ID peak, where gm/ID falls monotonically with VGS."""
        gm_id = np.asarray(gm_id, dtype=float)
        shape = np.broadcast(li, gm_id, vds, vsb).shape
        li, gm_id, vds, vsb = (np.broadcast_to(a, shape) for a in (li, gm_id, vds, vsb))
        curve, peak = self.gm_id_curve(li.reshape(-1), vds.reshape(-1), vsb.reshape(-1))
        target = gm_id.reshape(-1)
        out = np.empty(target.shape)
        for n in range(target.size):
            c = curve[n, peak[n]:]
            v = self.vgs[peak[n]:]
            # gm/ID falls along v: interpolate on the reversed (rising) arrays
            out[n] = np.interp(target[n], c[::-1], v[::-1])
        return out.reshape(shape)


    def vgs_for_density(self, li, density, vds, vsb) -> np.ndarray:
        """The VGS at which the transistor carries ``density`` (A/um): ID/W rises
        monotonically with VGS, so a plain interpolation in log(ID/W)."""
        density = np.asarray(density, dtype=float)
        shape = np.broadcast(li, density, vds, vsb).shape
        li, density, vds, vsb = (np.broadcast_to(a, shape).reshape(-1) for a in (li, density, vds, vsb))
        j = self.current_density(li[:, None], self.vgs[None, :], vds[:, None], vsb[:, None])
        logj = np.log(np.maximum(j, _TINY))
        out = np.array([np.interp(np.log(d), np.maximum.accumulate(row), self.vgs)
                        for d, row in zip(density, logj)])
        return out.reshape(shape)


def flicker_exponents(models, container=None) -> dict[str, float]:
    """Each model's flicker-noise exponent ``ef``, read from the PDK's model
    cards (the tables only hold the flicker noise at 1 Hz). sky130's
    nfet_01v8 has ef = 0.84, so treating its noise as 1/f would put the
    1 kHz density ~3x too low in power. Falls back to 1 where it cannot read it.
    """
    import re

    from ..container import Container

    c = container or Container()
    out: dict[str, float] = {}
    for model in sorted(set(models)):
        name = model if model.startswith(PDK_PREFIX) else PDK_PREFIX + model
        path = f"{c.pdk_path}/libs.tech/combined/continuous/models_fet/{name}.spice"
        res = c.run_script(f"cat {path} 2>/dev/null", check=False)
        values = re.findall(r"\bef\s*=\s*([0-9.]+(?:e[+-]?\d+)?)\b", res.stdout, re.I)
        values = [float(v) for v in values if 0.3 < float(v) < 3.0]
        out[model] = max(set(values), key=values.count) if values else 1.0
    return out
