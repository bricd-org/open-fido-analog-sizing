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
* ``junction`` -- of each width's Cdd and Css, the part one diffusion strip
  carries (its area and outer sidewall), from the same transistor drawn as three
  fingers: a junction is ``strips * S + fingers * G`` (G: the gate-edge sidewall),
  so one finger gives S + G, three give 2 S + 3 G. A finger plan's shared strips
  (:mod:`.fingers`) save that part of every finger beyond its strip count.

Every width here is a *finger* width: ngspice bins and scales a multi-finger
transistor by W/nf, so nf fingers of width w are nf transistors of width w but
for their shared strips.

**Over temperature** (``temps``, for a project that sweeps it): the shift
again at each of the temperature tables' temperatures, against the table at
that temperature, on three of the VDS points -- the bins' temperature
coefficients (kt1, ute, ua1) are their own, so a 20 um finger does not drift as
the 5 um table does. The model adds the shift's change from the nominal
temperature to the nominal shift.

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
from ..pdk import SKY130
from .fingers import geometry
from .lut import resolve, table_at, temperature_weights

VDS = (0.1, 0.2, 0.35, 0.6, 0.9, 1.3, 1.7)   # V, |VDS| points: dense where tails sit, up to a diode at VDD
VSB_DEFAULT = (0.0, 0.3)     # V, |VSB| points
VGS_AT = 0.5                 # V, the |VDS| at which the inversion levels' VGS are set
#: GM and GMB too: the shift makes the current right, but where the bins differ in
#: more than threshold (mobility, slope -- short L) gm/ID at the shifted VGS is off
#: by several percent (5 % for a 21 um x 0.5 um 5 V PMOS)
FACTORS = ("GDS", "GM", "GMB", "CGS", "CGD", "CGB", "CDD", "CSS")
#: ... and the transcapacitances, for a table that has them (lut.TRANSCAPS)
FACTORS_TRANSCAP = ("CDG", "CSG", "CDS", "CSD")
#: The operating-point values each table quantity is built from are the PDK's
#: (:attr:`analog_sizing.pdk.Pdk.composition`): for sky130's BSIM4 the gm/ID starter
#: kit's convention (intrinsic + overlap, + junction for Cdd and Css), checked
#: against the tables at W = 5 um -- (probe, sign) pairs, summed.
COMPOSITION = SKY130.composition
#: What a characterization holds and how it is measured. A saved one is reused only at
#: this format: bump it whenever a change to this module would measure the same sweep
#: differently, or a build would reuse the old measurement as if nothing had changed.
#: 2: the GM/GMB factors and the junction capacitances (format 1 had neither).
FORMAT = 2


def _format(old: dict) -> int:
    """The format of a saved characterization; one saved before the stamp is 2 if it
    holds every factor format 2 measures, else 1."""
    if "format" in old:
        return int(old["format"])
    factors = old.get("factors") or {}
    return 2 if all(q in factors for q in FACTORS) and "junction" in old else 1
LEVELS = {"nfet": (6.0, 12.0, 20.0), "pfet": (5.0, 9.0, 13.0)}   # gm/ID, S/A
WIDTH_RANGE = SKY130.width_range  # um
SELF_CHECK_V = 0.003         # V: the largest shift allowed at the table's own width


def width_bins(model: str, container: Container) -> list[float]:
    """The model card's width bin edges in um, from the PDK (a PDK whose model is
    not binned: the edges it gives the characterization)."""
    pdk, device = resolve(model)
    if pdk.width_edges is not None:
        return list(pdk.width_edges)
    name = pdk.model(device)
    path = f"{container.pdk_root.rstrip('/')}/{pdk.name}/libs.tech/combined/continuous/models_fet/{name}.spice"
    text = container.run_script(f"cat {path} 2>/dev/null", check=False).stdout
    edges = {round(float(v) * 1e6, 6) for v in re.findall(r"\bw(?:min|max)\s*=\s*([0-9.]+e[+-]?\d+)", text, re.I)}
    edges = sorted(e for e in edges if e > 0)
    return edges or list(pdk.width_range)


def width_grid(edges: list[float], width_range=WIDTH_RANGE) -> list[np.ndarray]:
    """Per bin inside ``width_range``, the widths to characterize: its lower edge,
    interior points, and just below its upper edge (which is the next bin's)."""
    lo_all, hi_all = width_range
    cuts = sorted({lo_all, hi_all, *[e for e in edges if lo_all < e < hi_all]})
    bins = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        n = 3 if b / a < 4 else 7
        g = np.geomspace(a, b, n)
        if b < hi_all:
            g[-1] = b * (1 - 1e-4)
        bins.append(g)
    return bins


def _device(name, d, g, b, model, L, W, nf=1, pdk=SKY130):
    """A transistor of nf fingers, each W wide, source at ground: sky130's with
    Xschem's geometry, another PDK's as its own device line writes it."""
    if pdk is not SKY130:
        return pdk.device_line(name, [d, g, "0", b], model, L, W * nf, nf, 1)
    x = geometry(W * nf, nf, 1)
    return (f"{name} {d} {g} 0 {b} {model} L={L:.6g} W={x['W']:.6g} nf={nf} ad={x['ad']:.6g} as={x['as']:.6g} "
            f"pd={x['pd']:.6g} ps={x['ps']:.6g} nrd={x['nrd']:.6g} nrs={x['nrs']:.6g} sa=0 sb=0 sd=0 mult=1 m=1")


#: the finger count whose junctions, against one finger's, split a strip's part from the gate edge's
JUNCTION_NF = 3


def _shift(tbl, li, v, vds, vsb, js):
    """The VGS shift that makes ``tbl`` carry current density ``js``, by bisection."""
    lo, hi = np.full(js.size, -0.3), np.full(js.size, 0.3)
    for _ in range(50):                            # current falls as the shift grows
        mid = 0.5 * (lo + hi)
        below = tbl.current_density(li, v - mid, vds, vsb) < js
        hi = np.where(below, mid, hi)
        lo = np.where(below, lo, mid)
    return 0.5 * (lo + hi)


def _same_sweep(old: dict, model, lengths, vds, vsb, corner, temp_c, temps, vgs) -> bool:
    """Whether an earlier characterization was made for this one's inputs: the
    same device, lengths, VDS and VSB grids, corner and temperatures, and the same
    tables (their VGS at each level, which a changed table moves), measured by this
    module's current :data:`FORMAT`."""
    def close(a, b, atol=1e-6):
        a, b = np.asarray(a, float), np.asarray(b, float)
        return a.shape == b.shape and np.allclose(a, b, rtol=0, atol=atol)
    told = (old.get("temperature") or {}).get("temps") or []
    return (_format(old) == FORMAT and old.get("model") == model and old.get("corner", "tt") == corner
            and close(old.get("lengths", []), lengths) and close(old.get("vds", []), vds)
            and close(old.get("vsb", []), vsb) and close([old.get("temp_c", 27.0)], [temp_c])
            and close(told, temps) and close(old.get("vgs", []), vgs, atol=1e-5))


def characterize(model: str, lengths, container: Container, workdir: Path,
                 corner: str = "tt", temp_c: float = 27.0, vds=None, vsb=None, temps=None,
                 reuse: dict | None = None, levels=None) -> dict:
    """Run the sweep for one device type; return its correction tables.
    ``vds``: the |VDS| points (default :data:`VDS`) -- denser for a circuit whose
    metrics hang on how current changes with VDS (a regulator's line regulation).
    ``vsb``: the |VSB| points (default :data:`VSB_DEFAULT`) -- wider for a transistor whose
    body sits far from its source (a 5 V PMOS pair on VDD).
    ``temps``: temperatures (C) to measure the shift at too -- the temperature
    tables' own, for a project that sweeps temperature. ``reuse``: an earlier
    result for this device (a previous build's devices.json), returned as it is
    when it was measured for the same lengths, grids, corner and temperatures on
    the same tables, at the current :data:`FORMAT` -- the sweep is the build's
    slowest step."""
    VDS_ = tuple(vds) if vds else VDS
    VSB = tuple(vsb) if vsb else VSB_DEFAULT
    pdk, stem = resolve(model)
    model = pdk.model(stem)
    composition = pdk.composition
    t = table_at(model, temp_c, corner)
    temps = [float(x) for x in temps] if temps else []
    #: the VDS points the temperature decks take: the ends and the middle
    jT = sorted({0, len(VDS_) // 2, len(VDS_) - 1})
    pfet = pdk.is_pmos(model)
    sign = -1.0 if pfet else 1.0
    factor_q = FACTORS + (FACTORS_TRANSCAP if t.transcap else ())
    jd, js = pdk.junctions
    probes = sorted({p for q in factor_q for p, _ in composition[q]} | {jd, js})
    # A table with the drain-to-bulk current models it on its own, so the shift is
    # fitted to the channel's current (@m[id]), not the drain terminal's -- and a
    # PSP transistor's drain also carries gate leakage
    channel = t.has_isub or pdk is not SKY130
    if channel:
        probes = sorted(set(probes) | {pdk.channel})
    # ``levels``: the gm/ID levels (S/A) the shift is measured at, default LEVELS --
    # lower ones for a circuit with transistors in strong inversion (CS6's triode
    # resistor at ~2 S/A, beyond which the shift is extrapolated)
    levels = tuple(float(g) for g in levels) if levels else LEVELS["pfet" if pfet else "nfet"]
    lengths = sorted({float(L) for L in lengths})
    bins = width_grid(width_bins(model, container), pdk.width_range)
    widths = np.concatenate(bins)
    lis = [int(t.length_index(L)) for L in lengths]
    vgs = np.array([[float(t.vgs_for_gm_id(li, g, VGS_AT, 0.0)) for g in levels] for li in lis])
    if reuse is not None and _same_sweep(reuse, model, lengths, VDS_, VSB, corner, temp_c, temps, vgs):
        return reuse

    # one deck per length, run in parallel: ngspice's per-device lookups in a
    # .control block grow with the square of the device count
    workdir.mkdir(parents=True, exist_ok=True)
    pdk.prepare(workdir)
    libs = pdk.lib_lines(corner)
    for old in workdir.glob(f"{stem}_L*.spice*"):
        old.unlink()
    index = []
    decks = []
    tdecks = []          # (deck, temperature index, local)
    for a, L in enumerate(lengths):
        for j, vd in enumerate(VDS_):
            pair = []
            # one finger (everything), then three (their junctions only)
            for nf, wanted, tag in ((1, probes, ""), (JUNCTION_NF, (jd, js), f"_nf{JUNCTION_NF}")):
                lines = [f"* {model}: width characterization at L = {L:g} um, |VDS| = {vd:g} V, nf = {nf}",
                         *libs, f".temp {temp_c:g}", f"Vd d 0 {sign * vd:.6g}"]
                lines += [f"Vb{s} b{s} 0 {-sign * v:.6g}" for s, v in enumerate(VSB)]
                lines += [f"Vg{k} g{k} 0 {sign * vgs[a, k]:.6g}" for k in range(len(levels))]
                local = []
                for b, W in enumerate(widths):
                    for k in range(len(levels)):
                        for s in range(len(VSB)):
                            n = len(local)
                            lines.append(f"Vm{n} d dm{n} 0")
                            lines.append(_device(f"XC{n}", f"dm{n}", f"g{k}", f"b{s}", model, L, W, nf, pdk))
                            local.append((a, b, k, j, s))
                lines += [".control", "op"]
                for n in range(len(local)):
                    if nf == 1:
                        lines += [f"let i{n} = i(vm{n})", f"echo MEAS i{n} $&i{n}"]
                    for q in wanted:
                        lines += [f"let {q}{n} = {pdk.probe_of(f'xc{n}', model, q)}", f"echo MEAS {q}{n} $&{q}{n}"]
                lines += ["quit 0", ".endc", ".end"]
                deck = workdir / f"{stem}_L{a:02d}_D{j}{tag}.spice"
                deck.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
                pair.append(deck)
            decks.append((pair[0], pair[1], local))
            index += local
            if j in jT:
                for ti, T in enumerate(temps):
                    lines = [f"* {model}: width characterization at L = {L:g} um, |VDS| = {vd:g} V, T = {T:g} C",
                             *libs, f".temp {T:g}", f"Vd d 0 {sign * vd:.6g}"]
                    lines += [f"Vb{s} b{s} 0 {-sign * v:.6g}" for s, v in enumerate(VSB)]
                    lines += [f"Vg{k} g{k} 0 {sign * vgs[a, k]:.6g}" for k in range(len(levels))]
                    for n, (_, b, k, _, s) in enumerate(local):
                        lines.append(f"Vm{n} d dm{n} 0")
                        lines.append(_device(f"XC{n}", f"dm{n}", f"g{k}", f"b{s}", model, L, widths[b], 1, pdk))
                    lines += [".control", "op"]
                    for n in range(len(local)):
                        q = pdk.probe_of(f"xc{n}", model, pdk.channel) if channel else f"i(vm{n})"
                        lines += [f"let i{n} = {q}", f"echo MEAS i{n} $&i{n}"]
                    lines += ["quit 0", ".endc", ".end"]
                    deck = workdir / f"{stem}_L{a:02d}_D{j}_T{ti}.spice"
                    deck.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
                    tdecks.append((deck, ti, local))
    jobs = max(1, int(container.run_script("nproc", check=False).stdout.strip() or 4))
    script = (f"ls {stem}_L*.spice | xargs -P {jobs} -I{{}} sh -c "
              + shlex.quote("ngspice -b {} > {}.out 2>&1"))
    container.run_script(script, workdir=workdir, check=False)
    def read(deck):
        out = Path(f"{deck}.out")
        text = out.read_text(errors="replace") if out.is_file() else ""
        # a sweep point ngspice could not solve prints NAN or -NAN, and its warnings can
        # land inside a MEAS line ("MEAS cdd70 Warning from checkvalid ..."): NaN, not a number
        found = {}
        for m in re.finditer(r"MEAS\s+(\w+)\s+(\S+)", text):
            try:
                found[m.group(1)] = float(m.group(2))
            except ValueError:
                found[m.group(1)] = np.nan
        return found

    values, strips = {}, {}
    for deck, deck3, local in decks:
        found, found3 = read(deck), read(deck3)
        for n, key in enumerate(local):
            raw = {q: found.get(f"{q}{n}", np.nan) for q in probes}
            values[key] = [raw[pdk.channel] if channel else found.get(f"i{n}", np.nan)] + [
                sum(sign * raw[q] for q, sign in composition[name]) for name in factor_q]
            # one strip's junction (area + outer sidewall): 3 C(1) - C(3), drain and source
            strips[key] = [3 * abs(raw.get(q, np.nan)) - abs(found3.get(f"{q}{n}", np.nan))
                           for q in (jd, js)]
    measured = np.array([values[key] for key in index], dtype=float)     # (n, 1 + factors)
    strip = np.array([strips[key] for key in index], dtype=float)        # (n, 2)

    idx = np.array(index)
    i_s = measured[:, 0]
    li = np.array(lis)[idx[:, 0]]
    W = widths[idx[:, 1]]
    v = vgs[idx[:, 0], idx[:, 2]]
    vds = np.array(VDS_)[idx[:, 3]]
    vsb = np.array(VSB)[idx[:, 4]]
    js = np.abs(i_s) / W
    ok = np.isfinite(js) & (js > 0)
    dv = np.where(ok, _shift(t, li, v, vds, vsb, js), np.nan)
    r = t.ratios(li, v - np.nan_to_num(dv), vds, vsb)
    factors = {}
    with np.errstate(all="ignore"):
        for c, q in enumerate(factor_q, start=1):
            s = np.abs(measured[:, c])
            f = s / (np.abs(r[q]) * np.abs(i_s))
            factors[q] = np.where(ok & np.isfinite(f) & (f > 0), f, np.nan)
    # ... and that strip as a fraction of the finger's Cdd and Css
    junction = {}
    with np.errstate(all="ignore"):
        for c, (q, total) in enumerate((("JD", "CDD"), ("JS", "CSS"))):
            whole = np.abs(measured[:, 1 + factor_q.index(total)])
            f = strip[:, c] / whole
            junction[q] = np.where(ok & np.isfinite(f), np.clip(f, 0.0, 1.0), 0.0)
    if np.isnan(dv).mean() > 0.2:
        raise RuntimeError(f"width characterization of {model} failed; see {workdir}/{stem}_L*.spice.out")
    shape = (len(lengths), widths.size, len(levels), len(VDS_), len(VSB))
    where = tuple(idx.T)          # each value to its (L, W, level, VDS, VSB) cell -- decks are not in that order

    def place(values, fill):
        grid = np.full(shape, fill)
        grid[where] = np.where(np.isfinite(values), values, fill)
        return grid.tolist()

    result = {"format": FORMAT, "model": model, "lengths": lengths, "gm_id_levels": list(levels), "vgs": vgs.tolist(),
              "vds": list(VDS_), "vsb": list(VSB), "bins": [g.tolist() for g in bins], "temp_c": temp_c,
              "corner": corner,
              "dvth": place(dv, 0.0), "factors": {q: place(f, 1.0) for q, f in factors.items()},
              "junction": {q: place(f, 0.0) for q, f in junction.items()}}
    if temps:
        # the shift at each temperature, against the table there: (T, L, W, level, VDS of jT, VSB)
        tshape = (len(temps), len(lengths), widths.size, len(levels), len(jT), len(VSB))
        grid = np.zeros(tshape)
        for ti, T in enumerate(temps):
            rows, cur = [], []
            for deck, tj, local in tdecks:
                if tj != ti:
                    continue
                found = read(deck)
                for n, key in enumerate(local):
                    rows.append(key)
                    cur.append(found.get(f"i{n}", np.nan))
            ix = np.array(rows)
            cur = np.abs(np.array(cur, float))
            Wt = widths[ix[:, 1]]
            jst = cur / Wt
            okt = np.isfinite(jst) & (jst > 0)
            if (~okt).mean() > 0.2:
                raise RuntimeError(f"width characterization of {model} at {T:g} C failed; "
                                   f"see {workdir}/{stem}_L*_T{ti}.spice.out")
            dvt = _shift(table_at(model, T, corner), np.array(lis)[ix[:, 0]], vgs[ix[:, 0], ix[:, 2]],
                         np.array(VDS_)[ix[:, 3]], np.array(VSB)[ix[:, 4]], np.where(okt, jst, 1e-30))
            # a value missing: the nominal shift's change is taken as none there
            g = grid[ti]
            g[ix[:, 0], ix[:, 1], ix[:, 2], [jT.index(j) for j in ix[:, 3]], ix[:, 4]] = np.where(okt, dvt, np.nan)
        # where a node failed, the nominal temperature's shift (no change)
        sel, w = temperature_weights(temps, temp_c)
        nominal = sum(wk * np.nan_to_num(grid[k]) for k, wk in zip(sel, w))
        grid = np.where(np.isfinite(grid), grid, nominal[None])
        result["temperature"] = {"temps": temps, "vds": [VDS_[j] for j in jT], "dvth": grid.tolist()}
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
    ``dvth(model, W, L, vgs, vds, vsb)`` (V), ``factor(model, q, ...)`` for
    q in :data:`FACTORS` and ``junction(model, "JD" | "JS", ...)`` -- W a finger's. Vectorised: each point's width cell is found once and
    every (VGS, VDS, VSB) column is gathered in one indexed read."""

    def __init__(self, data: dict[str, dict]):
        self.data = data
        self._prep = {}
        for model, d in data.items():
            widths = np.concatenate([np.asarray(b) for b in d["bins"]])
            order = np.argsort(1.0 / widths)          # interpolation needs rising x = 1/W
            vgs = np.asarray(d["vgs"])
            arrays = {"dvth": np.asarray(d["dvth"]),
                      **{q: np.asarray(f) for q, f in d.get("factors", {}).items()},
                      **{q: np.asarray(f) for q, f in d.get("junction", {}).items()}}
            tdata = d.get("temperature")
            extra = {}
            if tdata:                     # the shift at each temperature: dT<i>, on its own VDS points
                for i, g in enumerate(np.asarray(tdata["dvth"])):
                    arrays[f"dT{i}"] = g
                extra = dict(temps=np.asarray(tdata["temps"], float), vds_t=np.asarray(tdata["vds"], float),
                             temp_c=float(d.get("temp_c", 27.0)))
            # The levels rise in gm/ID, so VGS *falls* along them; interpolation needs
            # a rising grid, so flip that axis (axis 2 of (L, W, level, VDS, VSB)).
            if vgs[0, 0] > vgs[0, -1]:
                vgs = vgs[:, ::-1]
                arrays = {k: v[:, :, ::-1] for k, v in arrays.items()}
            self._prep[model] = dict(
                lengths=np.asarray(d["lengths"]), x=1.0 / widths[order], vgs=vgs,
                vds=np.asarray(d["vds"]), vsb=np.asarray(d["vsb"]), **extra,
                **{k: np.ascontiguousarray(v[:, order]) for k, v in arrays.items()})

    def _interp(self, model, which, W, L, vgs, vds, vsb):
        p = self._prep.get(model)
        W = np.asarray(W, float)
        if p is None or which not in p:
            return np.zeros_like(W) if which in ("dvth", "JD", "JS") else np.ones_like(W)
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
        vds_axis = p["vds_t"] if which.startswith("dT") else p["vds"]
        return _trilinear(per, p["vgs"][a], vgs, vds_axis, vds, p["vsb"], vsb).reshape(shape)

    def dvth(self, model, W, L, vgs, vds, vsb, temp=None):
        """The VGS shift at finger width W; at ``temp`` (C), plus its change from
        the nominal temperature, where the characterization measured it."""
        base = self._interp(model, "dvth", W, L, vgs, vds, vsb)
        p = self._prep.get(model)
        if temp is None or p is None or "temps" not in p or abs(float(temp) - p["temp_c"]) < 1e-9:
            return base
        delta = 0.0
        for T, sign in ((float(temp), 1.0), (p["temp_c"], -1.0)):
            for k, wk in zip(*temperature_weights(p["temps"], T)):
                if wk:
                    delta = delta + sign * wk * self._interp(model, f"dT{k}", W, L, vgs, vds, vsb)
        return base + delta

    def factor(self, model, q, W, L, vgs, vds, vsb):
        # Where the table's own value is ~0 (deep triode, the grid's corners) the
        # ratio is huge but meaningless; clip so interpolation cannot amplify it.
        return np.clip(self._interp(model, q, W, L, vgs, vds, vsb), 0.25, 4.0)

    def junction(self, model, which, W, L, vgs, vds, vsb):
        """Of a finger's Cdd (``JD``) or Css (``JS``), the part one diffusion strip
        carries -- 0 for a characterization without it."""
        return np.clip(self._interp(model, which, W, L, vgs, vds, vsb), 0.0, 1.0)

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
