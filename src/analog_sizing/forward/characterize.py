"""Level 0, refined -- each transistor at its own width.

The lookup tables were swept at one width (W = 5 um). sky130's model cards are
**binned**: six width bins (edges 0.42, 0.55, 1, 3, 5, 7 um) by eight length
bins, each with its own parameters, interpolated in 1/W and 1/L inside the bin
and discontinuous at its edges. A transistor of another width is therefore not
the table's transistor, by up to tens of mV of threshold, and no smooth law in W
captures the jumps.

So the flow measures it. One SPICE operating-point run per device type places a
transistor at every width of a grid that samples **each bin separately** (its
lower edge, interior points, just below its upper edge), at every length the
project uses, at three inversion levels, three drain-source voltages and two
source-bulk voltages (the bins differ in DIBL and body effect too). Against the
table at the same VGS/VDS/VSB, each one gives:

* ``dvth``    -- the VGS shift that makes the table carry SPICE's current;
* ``factors`` -- SPICE's gds, Cgs, Cgd, Cgb, Cdd and Css over the (shifted)
  table's: output conductance and capacitances are binned too, and junction
  sidewall capacitance follows the perimeter 2(W + 0.29), not W.

The model then interpolates both in 1/W *within* a bin, never across an edge,
linearly in VGS, VDS and VSB, and exactly in L. The bin edges are read from the
PDK, not assumed.
"""

from __future__ import annotations

import json
import re
import shlex
from pathlib import Path

import numpy as np

from ..container import Container
from .lut import PDK_PREFIX, table

VDS = (0.1, 0.2, 0.35, 0.6, 0.9, 1.3, 1.7)   # V, |VDS| points: dense where tails sit, up to a diode at VDD
VSB_DEFAULT = (0.0, 0.3)     # V, |VSB| points
VGS_AT = 0.5                 # V, the |VDS| at which the inversion levels' VGS are set
FACTORS = ("GDS", "CGS", "CGD", "CGB", "CDD", "CSS")
#: The BSIM4 operating-point values each table quantity is built from -- the gm/ID
#: starter kit's convention (intrinsic + overlap, + junction for Cdd and Css),
#: checked against the tables at W = 5 um: (probe, sign) pairs, summed.
COMPOSITION = {
    "GDS": (("gds", 1),),
    "CGS": (("cgs", -1), ("cgso", 1)),
    "CGD": (("cgd", -1), ("cgdo", 1)),
    "CGB": (("cgb", -1), ("cgbo", 1)),
    "CDD": (("cdd", 1), ("cgdo", 1), ("capbd", 1)),
    "CSS": (("css", 1), ("cgso", 1), ("capbs", 1)),
}
PROBES = sorted({p for parts in COMPOSITION.values() for p, _ in parts})
LEVELS = {"nfet": (6.0, 12.0, 20.0), "pfet": (5.0, 9.0, 13.0)}   # gm/ID, S/A
WIDTH_RANGE = (0.42, 500.0)  # um
SELF_CHECK_V = 0.003         # V: the largest shift allowed at the table's own width


def width_bins(model: str, container: Container) -> list[float]:
    """The model card's width bin edges in um, from the PDK."""
    name = model if model.startswith(PDK_PREFIX) else PDK_PREFIX + model
    path = f"{container.pdk_path}/libs.tech/combined/continuous/models_fet/{name}.spice"
    text = container.run_script(f"cat {path} 2>/dev/null", check=False).stdout
    edges = {round(float(v) * 1e6, 6) for v in re.findall(r"\bw(?:min|max)\s*=\s*([0-9.]+e[+-]?\d+)", text, re.I)}
    edges = sorted(e for e in edges if e > 0)
    return edges or [WIDTH_RANGE[0], WIDTH_RANGE[1]]


def width_grid(edges: list[float]) -> list[np.ndarray]:
    """Per bin inside WIDTH_RANGE, the widths to characterize: its lower edge,
    interior points, and just below its upper edge (which is the next bin's)."""
    lo_all, hi_all = WIDTH_RANGE
    cuts = sorted({lo_all, hi_all, *[e for e in edges if lo_all < e < hi_all]})
    bins = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        n = 3 if b / a < 4 else 7
        g = np.geomspace(a, b, n)
        if b < hi_all:
            g[-1] = b * (1 - 1e-4)
        bins.append(g)
    return bins


def _device(name, d, g, model, L, W):
    area, perim, sq = 0.29 * W, 2 * (W + 0.29), 0.29 / W
    return (f"{name} {d} {g} 0 0 {model} L={L:.6g} W={W:.6g} nf=1 ad={area:.6g} as={area:.6g} "
            f"pd={perim:.6g} ps={perim:.6g} nrd={sq:.6g} nrs={sq:.6g} sa=0 sb=0 sd=0 mult=1 m=1")


def characterize(model: str, lengths, container: Container, workdir: Path,
                 corner: str = "tt", temp_c: float = 27.0, vds=None, vsb=None) -> dict:
    """Run the sweep for one device type; return its correction tables.
    ``vds``: the |VDS| points (default :data:`VDS`) -- denser for a circuit whose
    metrics hang on how current changes with VDS (a regulator's line regulation).
    ``vsb``: the |VSB| points (default :data:`VSB_DEFAULT`) -- wider for a transistor whose
    body sits far from its source (a 5 V PMOS pair on VDD)."""
    VDS_ = tuple(vds) if vds else VDS
    VSB = tuple(vsb) if vsb else VSB_DEFAULT
    model = model if model.startswith(PDK_PREFIX) else PDK_PREFIX + model
    t = table(model)
    pfet = "pfet" in model
    sign = -1.0 if pfet else 1.0
    levels = LEVELS["pfet" if pfet else "nfet"]
    lengths = sorted({float(L) for L in lengths})
    bins = width_grid(width_bins(model, container))
    widths = np.concatenate(bins)
    lis = [int(t.length_index(L)) for L in lengths]
    vgs = np.array([[float(t.vgs_for_gm_id(li, g, VGS_AT, 0.0)) for g in levels] for li in lis])

    # one deck per length, run in parallel: ngspice's per-device lookups in a
    # .control block grow with the square of the device count
    workdir.mkdir(parents=True, exist_ok=True)
    stem = model.removeprefix(PDK_PREFIX)
    for old in workdir.glob(f"{stem}_L*.spice*"):
        old.unlink()
    index = []
    decks = []
    for a, L in enumerate(lengths):
        for j, vd in enumerate(VDS_):
            lines = [f"* {model}: width characterization at L = {L:g} um, |VDS| = {vd:g} V",
                     f".lib $PDK_ROOT/sky130A/libs.tech/combined/sky130.lib.spice {corner}",
                     f".temp {temp_c:g}", f"Vd d 0 {sign * vd:.6g}"]
            lines += [f"Vb{s} b{s} 0 {-sign * v:.6g}" for s, v in enumerate(VSB)]
            lines += [f"Vg{k} g{k} 0 {sign * vgs[a, k]:.6g}" for k in range(len(levels))]
            local = []
            for b, W in enumerate(widths):
                for k in range(len(levels)):
                    for s in range(len(VSB)):
                        n = len(local)
                        lines.append(f"Vm{n} d dm{n} 0")
                        lines.append(_device(f"XC{n}", f"dm{n}", f"g{k}", model, L, W).replace(
                            f" 0 0 {model}", f" 0 b{s} {model}"))
                        local.append((a, b, k, j, s))
            lines += [".control", "op"]
            for n in range(len(local)):
                lines += [f"let i{n} = i(vm{n})", f"echo MEAS i{n} $&i{n}"]
                for q in PROBES:
                    lines += [f"let {q}{n} = @m.xc{n}.m{model}[{q}]", f"echo MEAS {q}{n} $&{q}{n}"]
            lines += ["quit 0", ".endc", ".end"]
            deck = workdir / f"{stem}_L{a:02d}_D{j}.spice"
            deck.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
            decks.append((deck, local))
            index += local
    jobs = max(1, int(container.run_script("nproc", check=False).stdout.strip() or 4))
    script = (f"ls {stem}_L*.spice | xargs -P {jobs} -I{{}} sh -c "
              + shlex.quote("ngspice -b {} > {}.out 2>&1"))
    container.run_script(script, workdir=workdir, check=False)
    values = {}
    for deck, local in decks:
        out = Path(f"{deck}.out")
        text = out.read_text(errors="replace") if out.is_file() else ""
        found = {m.group(1): float(m.group(2)) for m in
                 re.finditer(r"MEAS\s+(\w+)\s+([-+0-9.eE]+)", text)}
        for n, key in enumerate(local):
            raw = {q: found.get(f"{q}{n}", np.nan) for q in PROBES}
            values[key] = [found.get(f"i{n}", np.nan)] + [
                sum(sign * raw[q] for q, sign in COMPOSITION[name]) for name in FACTORS]
    measured = np.array([values[key] for key in index], dtype=float)     # (n, 1 + factors)

    idx = np.array(index)
    i_s = measured[:, 0]
    li = np.array(lis)[idx[:, 0]]
    W = widths[idx[:, 1]]
    v = vgs[idx[:, 0], idx[:, 2]]
    vds = np.array(VDS_)[idx[:, 3]]
    vsb = np.array(VSB)[idx[:, 4]]
    js = np.abs(i_s) / W
    ok = np.isfinite(js) & (js > 0)
    lo, hi = np.full(js.size, -0.3), np.full(js.size, 0.3)
    for _ in range(50):                            # current falls as the shift grows
        mid = 0.5 * (lo + hi)
        below = t.current_density(li, v - mid, vds, vsb) < js
        hi = np.where(below, mid, hi)
        lo = np.where(below, lo, mid)
    dv = np.where(ok, 0.5 * (lo + hi), np.nan)
    r = t.ratios(li, v - np.nan_to_num(dv), vds, vsb)
    factors = {}
    with np.errstate(all="ignore"):
        for c, q in enumerate(FACTORS, start=1):
            s = np.abs(measured[:, c])
            f = s / (np.abs(r[q]) * np.abs(i_s))
            factors[q] = np.where(ok & np.isfinite(f) & (f > 0), f, np.nan)
    if np.isnan(dv).mean() > 0.2:
        raise RuntimeError(f"width characterization of {model} failed; see {workdir}/{stem}_L*.spice.out")
    shape = (len(lengths), widths.size, len(levels), len(VDS_), len(VSB))
    where = tuple(idx.T)          # each value to its (L, W, level, VDS, VSB) cell -- decks are not in that order

    def place(values, fill):
        grid = np.full(shape, fill)
        grid[where] = np.where(np.isfinite(values), values, fill)
        return grid.tolist()

    result = {"model": model, "lengths": lengths, "gm_id_levels": list(levels), "vgs": vgs.tolist(),
              "vds": list(VDS_), "vsb": list(VSB), "bins": [g.tolist() for g in bins],
              "dvth": place(dv, 0.0), "factors": {q: place(f, 1.0) for q, f in factors.items()}}
    # Self-check: at the table's own width the transistor *is* the table's, so the
    # shift must vanish there (VSB = 0; small residue is VGS interpolation).
    at_table = np.flatnonzero(np.isclose(widths, t.width))
    if at_table.size:
        worst = np.abs(np.asarray(result["dvth"])[:, at_table[0], :, :, 0]).max()
        if worst > SELF_CHECK_V:
            raise RuntimeError(f"{model}: the characterization does not reproduce the table at "
                               f"W = {t.width:g} um (|dVth| up to {1e3 * worst:.1f} mV)")
    return result


class DeviceTables:
    """The characterization of every device type, as the model's corrections:
    ``dvth(model, W, L, vgs, vds, vsb)`` (V) and ``factor(model, q, ...)`` for
    q in :data:`FACTORS`. Vectorised: each point's width cell is found once and
    every (VGS, VDS, VSB) column is gathered in one indexed read."""

    def __init__(self, data: dict[str, dict]):
        self.data = data
        self._prep = {}
        for model, d in data.items():
            widths = np.concatenate([np.asarray(b) for b in d["bins"]])
            order = np.argsort(1.0 / widths)          # interpolation needs rising x = 1/W
            vgs = np.asarray(d["vgs"])
            arrays = {"dvth": np.asarray(d["dvth"]),
                      **{q: np.asarray(f) for q, f in d.get("factors", {}).items()}}
            # The levels rise in gm/ID, so VGS *falls* along them; interpolation needs
            # a rising grid, so flip that axis (axis 2 of (L, W, level, VDS, VSB)).
            if vgs[0, 0] > vgs[0, -1]:
                vgs = vgs[:, ::-1]
                arrays = {k: v[:, :, ::-1] for k, v in arrays.items()}
            self._prep[model] = dict(
                lengths=np.asarray(d["lengths"]), x=1.0 / widths[order], vgs=vgs,
                vds=np.asarray(d["vds"]), vsb=np.asarray(d["vsb"]),
                **{k: np.ascontiguousarray(v[:, order]) for k, v in arrays.items()})

    def _interp(self, model, which, W, L, vgs, vds, vsb):
        p = self._prep.get(model)
        W = np.asarray(W, float)
        if p is None or which not in p:
            return np.zeros_like(W) if which == "dvth" else np.ones_like(W)
        shape = W.shape
        W = W.ravel()
        L, vgs, vds, vsb = (np.broadcast_to(np.asarray(q, float), shape).ravel()
                            for q in (L, vgs, vds, vsb))
        x, arr = p["x"], p[which]                                   # arr: (L, W, k, j, s)
        a = np.abs(p["lengths"][:, None] - L[None, :]).argmin(axis=0)
        xw = 1.0 / np.clip(W, 1.0 / x.max(), 1.0 / x.min())      # outside the grid: its end
        i = np.clip(np.searchsorted(x, xw) - 1, 0, x.size - 2)
        tw = np.clip((xw - x[i]) / (x[i + 1] - x[i]), 0.0, 1.0)[:, None, None, None]
        per = arr[a, i] * (1.0 - tw) + arr[a, i + 1] * tw            # (n, k, j, s): width done
        return _trilinear(per, p["vgs"][a], vgs, p["vds"], vds, p["vsb"], vsb).reshape(shape)

    def dvth(self, model, W, L, vgs, vds, vsb):
        return self._interp(model, "dvth", W, L, vgs, vds, vsb)

    def factor(self, model, q, W, L, vgs, vds, vsb):
        # Where the table's own value is ~0 (deep triode, the grid's corners) the
        # ratio is huge but meaningless; clip so interpolation cannot amplify it.
        return np.clip(self._interp(model, q, W, L, vgs, vds, vsb), 0.25, 4.0)

    def to_json(self) -> dict:
        return self.data

    @classmethod
    def load(cls, path: Path) -> "DeviceTables":
        return cls(json.loads(path.read_text(encoding="utf-8")))


def _weights(grid, q):
    """Index and weight of q between the points of a rising grid, clamped at the
    ends. ``grid`` is 1-D, or 2-D with one row per point of ``q``."""
    grid = np.asarray(grid, float)
    if grid.shape[-1] == 1:
        return np.zeros(q.shape, int), np.zeros(q.shape)
    if grid.ndim == 1:
        i = np.clip(np.searchsorted(grid, q) - 1, 0, grid.size - 2)
        lo, hi = grid[i], grid[i + 1]
    else:
        i = np.clip((q[:, None] >= grid[:, 1:-1]).sum(axis=1), 0, grid.shape[1] - 2)
        r = np.arange(q.size)
        lo, hi = grid[r, i], grid[r, i + 1]
    return i, np.clip((q - lo) / (hi - lo), 0.0, 1.0)


def _trilinear(per, g1, q1, g2, q2, g3, q3):
    """per: (n, len g1, len g2, len g3) values; interpolate each row at (q1, q2, q3).
    g1 may be per row (n, len g1)."""
    r = np.arange(per.shape[0])
    i1, t1 = _weights(g1, q1)
    i2, t2 = _weights(g2, q2)
    i3, t3 = _weights(g3, q3)
    out = 0.0
    for d1, w1 in ((0, 1 - t1), (1, t1)):
        for d2, w2 in ((0, 1 - t2), (1, t2)):
            for d3, w3 in ((0, 1 - t3), (1, t3)):
                j1 = np.minimum(i1 + d1, per.shape[1] - 1)
                j2 = np.minimum(i2 + d2, per.shape[2] - 1)
                j3 = np.minimum(i3 + d3, per.shape[3] - 1)
                out = out + w1 * w2 * w3 * per[r, j1, j2, j3]
    return out
