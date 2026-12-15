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
* every ratio in the form that is smooth in (VGS, VSB), then linearly in VDS.
  gm/ID, gds/ID and the thermal noise per amp are smooth as they stand. A
  capacitance per amp is not: in weak inversion the current changes by a decade
  per ~0.1 V of VSB, so C/ID does too, and a straight line between two grid
  points of it lands far off (2x, between VSB = 0 and 0.4 V of the 5 V nfet).
  A capacitance is interpolated per width (C/W = C/ID x ID/W) and divided by the
  interpolated density; flicker noise, ~ID^2/W, as SFL/ID / (ID/W). The
  exponent of the density each quantity carries is :data:`DENSITY_POWER`.

A table swept with BSIM's non-reciprocal capacitances (:data:`TRANSCAPS`, see
:mod:`.techsweep`) carries them as four more ratios; ``Table.transcap`` says so,
and the small-signal model then stamps the full capacitance matrix. A table
with ``ISUB`` -- the current from drain to bulk (impact ionization, GIDL) --
gives it as a density of its own (``Table.has_isub``), ``exp`` of a trilinear
interpolation of its logarithm: it is exponential in VDS as well as VGS.

pfet tables are in magnitudes (VSG, VSD, VBS), as PyGMID writes them.

**Temperature.** The tables are swept at 27 C. Where ``<device>_temp.npz``
sits beside one (:func:`.techsweep.sweep_temperatures`), its currents -- ID and
ISUB on the table's own grid at a set of temperatures -- give
:func:`table_at` the transistor at any temperature: ``log(ID/W)`` and
``log(ISUB/W)`` as a cubic through the four nearest temperatures (straight
beyond the ends), interpolated in voltage as above. The small-signal ratios
stay the table's: a temperature sweep needs the DC solution only.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np

from ..config import get_config

#: Ratios to the drain current that the small-signal model and noise need.
RATIOS = ("GM", "GMB", "GDS", "CGS", "CGD", "CGB", "CDD", "CSS", "STH", "SFL")
#: The rest of BSIM's capacitance matrix, in tables swept with it (:mod:`.techsweep`)
TRANSCAPS = ("CDG", "CSG", "CDS", "CSD")
#: How each ratio scales with the current density ID/W at a fixed geometry:
#: ``ratio / (ID/W)**p`` is what is smooth to interpolate in (VGS, VSB).
#: 0 -- per amp already (gm, gds, the shot/thermal noise); -1 -- a capacitance,
#: a per-width quantity; +1 -- flicker noise, ~gm^2 / (W L).
DENSITY_POWER = {"GM": 0, "GMB": 0, "GDS": 0, "CGS": -1, "CGD": -1, "CGB": -1, "CDD": -1,
                 "CSS": -1, "STH": 0, "SFL": 1, "CDG": -1, "CSG": -1, "CDS": -1, "CSD": -1}
PDK_PREFIX = "sky130_fd_pr__"
_TINY = 1e-30
#: A/um: below this current density a table's gm/ID is leakage, not the channel.
#: sky130's 5 V nfet climbs back from ~17 to ~28 S/A under VGS ~ 0.3 V, at
#: densities of 1e-14 A/um; the 1.8 V tables just plateau there.
J_FLOOR = 1e-10


#: C, the temperature the tables are swept at (ngspice's default)
TABLE_TEMP = 27.0


#: the process corner the tables in a PDK's own folder are at; another corner's
#: tables sit in a subfolder named for it (``sky130_lookup/ss/nfet_01v8.mat``),
#: swept on the reference table's grid (``asz tables <device> --corner ss``)
REFERENCE_CORNER = "tt"


def table_dir(pdk=None, corner: str = REFERENCE_CORNER) -> Path:
    """Where a PDK's tables are (default sky130's) -- at ``corner``."""
    from ..pdk import DEFAULT

    base = get_config().repo_root / "lookup_tables" / (pdk or DEFAULT).tables
    return base if corner == REFERENCE_CORNER else base / corner


def resolve(model: str):
    """(PDK, table name) of a model name -- ``sky130_fd_pr__nfet_01v8``,
    ``nfet_01v8`` (sky130's, short) or ``sg13_lv_nmos``."""
    from ..pdk import SKY130, pdk_of

    low = model.lower()
    p = pdk_of(low) or (SKY130 if pdk_of(PDK_PREFIX + low) is SKY130 else None)
    if p is None:
        raise ValueError(f"{model!r} is no PDK's transistor")
    return p, p.device(low)


@lru_cache(maxsize=None)
def table(model: str, corner: str = REFERENCE_CORNER) -> "Table":
    """The table for a PDK model name (``sky130_fd_pr__nfet_01v8``, ``nfet_01v8``,
    ``sg13_lv_nmos``), at a process corner."""
    p, device = resolve(model)
    return Table(device, p, corner)


@lru_cache(maxsize=None)
def temperature_data(model: str, corner: str = REFERENCE_CORNER) -> dict | None:
    """A table's currents over temperature (``<device>_temp.npz``), or None."""
    p, device = resolve(model)
    path = table_dir(p, corner) / f"{device}_temp.npz"
    if not path.is_file():
        return None
    with np.load(path) as d:
        data = {k: d[k] for k in d.files}
    base = table(device, corner)
    for axis, mine in (("L", base.lengths), ("VGS", base.vgs), ("VDS", base.vds), ("VSB", base.vsb)):
        if data[axis].shape != mine.shape or not np.allclose(data[axis], mine):
            raise ValueError(f"{path}: its {axis} grid is not the table's")
    return data


def temperature_weights(nodes, temp_c: float) -> tuple[list[int], list[float]]:
    """Which nodes, and with what weights, give a value at ``temp_c``: a cubic
    (Lagrange) through the four nearest, a straight line beyond the ends."""
    nodes = np.asarray(nodes, float)
    n = nodes.size
    if n == 1:
        return [0], [1.0]
    if temp_c <= nodes[0] or temp_c >= nodes[-1]:
        a, b = (0, 1) if temp_c <= nodes[0] else (n - 2, n - 1)
        f = (temp_c - nodes[a]) / (nodes[b] - nodes[a])
        return [a, b], [1.0 - f, f]
    i = int(np.searchsorted(nodes, temp_c, side="right")) - 1
    lo = max(0, min(i - 1, n - 4))
    sel = list(range(lo, min(n, lo + 4)))
    w = [float(np.prod([(temp_c - nodes[m]) / (nodes[k] - nodes[m]) for m in sel if m != k])) for k in sel]
    return sel, w


def table_at(model: str, temp_c: float, corner: str = REFERENCE_CORNER):
    """The table for ``model`` at ``temp_c`` and a process corner: the table
    itself at its own temperature, or where it has no currents over temperature
    (then at 27 C, whatever ``temp_c``)."""
    return _table_at(resolve(model)[1], round(float(temp_c), 6), corner)


@lru_cache(maxsize=32)
def _table_at(device: str, temp_c: float, corner: str = REFERENCE_CORNER):
    base = table(device, corner)
    data = temperature_data(device, corner)
    if data is None or abs(temp_c - TABLE_TEMP) < 1e-9:
        return base
    sel, w = temperature_weights(data["TEMP"], temp_c)
    logj = sum(wk * data["LOGJ"][k].astype(float) for k, wk in zip(sel, w))
    logisub = (sum(wk * data["LOGISUB"][k].astype(float) for k, wk in zip(sel, w))
               if base.has_isub else None)
    return TableAtTemperature(base, logj, logisub, temp_c)


class Table:
    """One device type's lookup table."""

    temp_c = TABLE_TEMP
    _vt = None                 # the threshold voltages, read when first asked for

    def __init__(self, device: str, pdk=None, corner: str = REFERENCE_CORNER):
        from pygmid import Lookup

        path = table_dir(pdk, corner) / f"{device}.mat"
        if not path.is_file():
            hint = "" if corner == REFERENCE_CORNER else (
                f" (sweep it with `asz tables {device} --corner {corner}`, then copy it there)")
            raise FileNotFoundError(f"no lookup table for {device} at {corner}: {path}{hint}")
        lk = Lookup(str(path))
        self.device = device
        self.path = path
        self.corner = corner
        self.lengths = np.asarray(lk["L"], dtype=float).ravel()
        self.vgs = np.asarray(lk["VGS"], dtype=float).ravel()
        self.vds = np.asarray(lk["VDS"], dtype=float).ravel()
        self.vsb = np.asarray(lk["VSB"], dtype=float).ravel()
        self.width = float(np.asarray(lk["W"]).ravel()[0])   # um
        ids = np.asarray(lk["ID"], dtype=float)
        with np.errstate(all="ignore"):
            self._logj = np.log(np.maximum(ids / self.width, _TINY))
            ratios = []
            self.quantities = RATIOS
            try:
                for q in TRANSCAPS:
                    lk[q]
                self.quantities = RATIOS + TRANSCAPS
            except ValueError:            # an older table: the reciprocal capacitances only
                pass
            for q in self.quantities:
                r = np.asarray(lk[q], dtype=float) / ids
                r[~np.isfinite(r)] = 0.0
                ratios.append(r)
        #: the full (non-reciprocal) capacitance matrix is in the table
        self.transcap = self.quantities != RATIOS
        #: the drain-to-bulk current is in the table (A/um, as log)
        try:
            isub = np.asarray(lk["ISUB"], dtype=float)
            with np.errstate(all="ignore"):
                self._logisub = np.log(np.maximum(np.abs(isub) / self.width, _TINY))
            self.has_isub = True
        except ValueError:
            self._logisub, self.has_isub = None, False
        self._power = np.array([DENSITY_POWER[q] for q in self.quantities], dtype=float)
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

    def threshold(self, li, vgs, vds, vsb) -> np.ndarray:
        """The threshold voltage (V, a magnitude) the sweep reported, trilinear."""
        if self._vt is None:
            from pygmid import Lookup
            self._vt = np.abs(np.asarray(Lookup(str(self.path))["VT"], dtype=float))
        li, (i, ti), (j, tj), (k, tk) = self._cells(li, vgs, vds, vsb)
        acc = 0.0
        for di, wi in ((0, 1 - ti), (1, ti)):
            for dj, wj in ((0, 1 - tj), (1, tj)):
                for dk, wk in ((0, 1 - tk), (1, tk)):
                    acc = acc + wi * wj * wk * self._vt[li, i + di, j + dj, k + dk]
        return acc

    def isub_density(self, li, vgs, vds, vsb) -> np.ndarray:
        """The drain-to-bulk current per width, A/um (impact ionization and GIDL;
        0 for a table without it)."""
        if not self.has_isub:
            return np.zeros(np.broadcast(li, vgs, vds, vsb).shape)
        li, (i, ti), (j, tj), (k, tk) = self._cells(li, vgs, vds, vsb)
        acc = 0.0
        for di, wi in ((0, 1 - ti), (1, ti)):
            for dj, wj in ((0, 1 - tj), (1, tj)):
                for dk, wk in ((0, 1 - tk), (1, tk)):
                    acc = acc + wi * wj * wk * self._logisub[li, i + di, j + dj, k + dk]
        return np.exp(acc)

    def ratios(self, li, vgs, vds, vsb) -> dict[str, np.ndarray]:
        """Every quantity in ``self.quantities`` (:data:`RATIOS`, and
        :data:`TRANSCAPS` if swept), per amp of drain current: each as
        ``ratio / J**p`` bilinearly in (VGS, VSB), times ``J**p`` at the point
        (J = ID/W interpolated as :meth:`current_density` does), then linearly
        in VDS. For p = 0 this is plain trilinear interpolation."""
        li, (i, ti), (j, tj), (k, tk) = self._cells(li, vgs, vds, vsb)
        p = self._power
        acc = 0.0
        for dj, wj in ((0, 1 - tj), (1, tj)):
            g = 0.0
            logj = 0.0
            for di, wi in ((0, 1 - ti), (1, ti)):
                for dk, wk in ((0, 1 - tk), (1, tk)):
                    w = wi * wk
                    lj = self._logj[li, i + di, j + dj, k + dk][..., None]
                    g = g + w[..., None] * self._ratios[li, i + di, j + dj, k + dk] * np.exp(-p * lj)
                    logj = logj + w[..., None] * lj
            acc = acc + wj[..., None] * g * np.exp(p * logj)
        return {q: acc[..., n] for n, q in enumerate(self.quantities)}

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


class TableAtTemperature:
    """A table's transistor at another temperature: its currents (ID/W, ISUB/W)
    from the temperature sweep; its axes and small-signal ratios the table's."""

    def __init__(self, base: Table, logj, logisub, temp_c: float):
        self.base = base
        self._logj = logj
        self._logisub = logisub
        self.temp_c = temp_c

    def __getattr__(self, name):
        return getattr(self.base, name)

    current_density = Table.current_density
    isub_density = Table.isub_density


def flicker_exponents(models, container=None) -> dict[str, float]:
    """Each model's flicker-noise exponent ``ef``, read from the PDK's model
    cards (the tables only hold the flicker noise at 1 Hz). sky130's
    nfet_01v8 has ef = 0.84, so treating its noise as 1/f would put the
    1 kHz density ~3x too low in power. Falls back to 1 where it cannot read it.
    """
    import re

    from ..container import Container

    c = container or Container()
    from ..pdk import SKY130

    out: dict[str, float] = {}
    for model in sorted(set(models)):
        p, _ = resolve(model)
        if p is not SKY130:              # PSP's flicker noise is 1/f
            out[model] = 1.0
            continue
        name = model if model.startswith(PDK_PREFIX) else PDK_PREFIX + model
        path = f"{c.pdk_root.rstrip('/')}/sky130A/libs.tech/combined/continuous/models_fet/{name}.spice"
        res = c.run_script(f"cat {path} 2>/dev/null", check=False)
        values = re.findall(r"\bef\s*=\s*([0-9.]+(?:e[+-]?\d+)?)\b", res.stdout, re.I)
        values = [float(v) for v in values if 0.3 < float(v) < 3.0]
        out[model] = max(set(values), key=values.count) if values else 1.0
    return out
