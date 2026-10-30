"""Stage 2, step 0, the systematic way: the design space swept, not sampled.

    python src/stage2_feasible-region/gmid-sweep.py 5t-ota [--gain-db 40] [--gmid-points 24]

A drop-in replacement for design-space.py. It writes the same two files to the same
place -- design-space.json and designs.npz -- so level-ranges.py, gmid-ranges.py and
verify.py run on its output unchanged.

The difference is what a design is. design-space.py draws (L, VGS, I_free) at random
and tests the specs afterwards; most draws miss. This script takes (gm/ID, L) per
group from a grid, looks VGS up, and *solves* for the current the GBW spec demands.
Three facts about stage 1's equations make that exact -- see METHOD.md:

  * A0 has degree 0 in the drain current: the gain does not depend on it at all.
  * wgbw is a Moebius function of the current scale, so wgbw = w has one root.
  * that root needs no new algebra: evaluate wgbw at load=0 (the self-loading
    ceiling c) and at load=CL (a reference point w0), both at any reference
    current I0, and the current that lands wgbw on w is

        I = I0 * (w / (c - w)) * ((c - w0) / w0)

The sweep runs in two phases, because the performance does not depend on every
group. Phase A sweeps only the groups whose transistors reach stage 1's equations --
the 5T OTA's pair and load -- solving the current and applying the gain and PM specs
there. Phase B crosses the survivors with the remaining groups, whose gm/ID and L
enter only through the DC walk and the power. The sampler draws all groups jointly
and pays the product of their yields.

Everything after the solve is the existing code: the candidates go through
Space.evaluate, so every realizability rule is the one design-space.py already
applies, and designs.npz reloads through realizable() with nothing dropped.
"""

from __future__ import annotations

import argparse
import itertools
import sys

import numpy as np
import sympy
from scipy.interpolate import interpn

from devices import DESIGNS, Designs, Space, Table, bias, save_designs
from region import (SPACE, Ladder, meets, out_dir, rounded, save_json, setup, shown, span)

SPEC_FLAGS = {"gain_db": "min", "gbw_mhz": "min", "pm_deg": "min", "power_uw": "max"}
VGS_ROUNDS = 2       # Aitken rounds per group, three lookups each; see resolve()
REFERENCE_A = 1e-5   # the current the ratios are first evaluated at; the solve removes it
ROWS = 40000         # rows inverted or evaluated at once
INSET = 1e-3         # how far inside its window a group's gm/ID axis stops; see axes()


# ----------------------------------------------------------------------
# gm/ID -> VGS, the inversion pygmid's lookupVGS cannot vectorise
# ----------------------------------------------------------------------
def ratio(table: Table, name: str, L, vgs, vds, vsb) -> np.ndarray:
    """One table quantity per amp of drain current, at each point. Table.per_amp
    interpolates all nine; the inversion below needs only GM, many times over."""
    if not table._data:                       # noqa: SLF001 - Table gains a public ratio()
        table.per_amp(table.lengths[0], table.vgs[0], 0.5, 0.0)
    L, vgs, vds, vsb = np.broadcast_arrays(L, vgs, vds, vsb)
    xi = np.column_stack([a.ravel() for a in (L, vgs, vds, vsb)])
    return interpn(table.axes, table._data[name], xi,          # noqa: SLF001
                   bounds_error=False, fill_value=np.nan).reshape(L.shape)


def vgs_for_gmid(table: Table, L, target, vds, vsb) -> np.ndarray:
    """The |VGS| that puts a transistor at `target` gm/ID, at its own L, VDS and VSB.

    gm/ID rises with VGS to a peak in weak inversion and falls after it; the design
    space lives on the falling branch, so the inverse is single-valued there. NaN
    where the point is off the table, or where the branch never reaches the target
    (the target is above the largest gm/ID that L, VDS and VSB can produce)."""
    L, target, vds, vsb = (np.asarray(a, dtype=float).ravel() for a in (L, target, vds, vsb))
    out = np.empty(L.size)
    grid = table.vgs
    for start in range(0, L.size, ROWS):
        s = slice(start, start + ROWS)
        g = ratio(table, "GM", L[s, None], grid[None, :], vds[s, None], vsb[s, None])

        off = np.isnan(g).all(axis=1)         # VDS or VSB outside the sweep
        g = np.where(off[:, None], 0.0, g)
        peak = np.nanargmax(np.where(np.isnan(g), -np.inf, g), axis=1)
        after = np.arange(grid.size)[None, :] >= peak[:, None]
        falling = np.where(after & ~np.isnan(g), g, np.inf)    # before the peak: never chosen

        reached = falling <= target[s, None]
        j = np.argmax(reached, axis=1)        # the first step at or below the target
        ok = reached.any(axis=1) & (j > peak) & ~off

        rows = np.arange(g.shape[0])
        prev = np.maximum(j - 1, 0)
        hi, lo = falling[rows, prev], falling[rows, j]          # hi > target >= lo
        with np.errstate(invalid="ignore", divide="ignore"):
            frac = (hi - target[s]) / (hi - lo)
            v = grid[prev] + frac * (grid[j] - grid[prev])
        out[s] = np.where(ok & np.isfinite(v), v, np.nan)
    return out


# ----------------------------------------------------------------------
# the sweep
# ----------------------------------------------------------------------
class Sweep:
    """The design space as a grid of (gm/ID, L) per group, with the current solved."""

    def __init__(self, space: Space, points: int):
        self.space, self.dc, self.setup = space, space.dc, space.setup
        self.ladder, self.points = space.ladder, points
        self.order = self._order()
        self.signal = self._signal_groups()
        self.rest = [g for g in self.order if g not in self.signal]

    # -- which group must be resolved before which ---------------------
    def _needs(self, g: str) -> set[str]:
        """The groups whose VGS this group's own VDS or VSB depends on."""
        t = self.dc.transistors[self.dc.groups[g][0]]
        moved = self.dc.vds[t.name].free_symbols | self.dc.vsb[t.name].free_symbols
        return {str(s) for s in moved if str(s) in self.dc.groups} - {g}

    def _order(self) -> list[str]:
        """The groups, each after the ones its bias depends on. The DC walk the README
        describes is a DAG; a cycle would mean two groups set each other's bias, which
        the walk does not support and this cannot resolve."""
        done, out, left = set(), [], list(self.dc.groups)
        while left:
            ready = [g for g in left if self._needs(g) <= done]
            if not ready:
                raise SystemExit(f"{shown(self.setup.path)}: the groups {', '.join(left)} "
                                 f"bias each other; the DC walk cannot be resolved in one pass")
            out += ready
            done.update(ready)
            left = [g for g in left if g not in done]
        return out

    def _signal_groups(self) -> list[str]:
        """The groups whose transistors reach the performance equations. The rest -- the
        5T OTA's tail mirror -- enter only through the DC walk and the power, so they are
        swept after the specs have thinned the grid."""
        inside = {str(x) for t in self.ladder.pushed_down(0).values()
                  for x in sympy.sympify(t).free_symbols if str(x) in self.ladder.symbols}
        drives = {t for t in self.dc.transistors if any(s.endswith("_" + t) for s in inside)}
        return [g for g in self.order
                if any(m in drives or self.ladder.twins.get(m) in drives
                       for m in self.dc.groups[g])]

    # -- the grid ------------------------------------------------------
    def axes(self, g: str) -> tuple[np.ndarray, np.ndarray]:
        """A group's gm/ID and length axes: its type's window, and the table's own
        lengths inside space.length_um.

        The gm/ID axis stops just inside the window. Space.evaluate rejects a transistor
        whose gm/ID is outside it, and the inversion lands on its target to about 3e-4
        at worst, so a point asked for exactly at the edge can come back a hair outside
        and be thrown away. INSET is larger than that residual and far smaller than
        anything that matters physically."""
        table = self.space.table_of(g)
        t = self.dc.transistors[self.dc.groups[g][0]]
        low, high = self.setup.gmid[t.table]
        edge = INSET * (high - low)
        lo, hi = self.setup.length_um
        lengths = table.lengths[(table.lengths >= lo - 1e-9) & (table.lengths <= hi + 1e-9)]
        return np.linspace(low + edge, high - edge, self.points), lengths

    def grid(self, groups: list[str]) -> tuple[dict, dict]:
        """The full product of those groups' axes: gm/ID and L per group."""
        axes = []
        for g in groups:
            gmid, lengths = self.axes(g)
            axes += [gmid, lengths]
        flat = [m.ravel() for m in np.meshgrid(*axes, indexing="ij")]
        return ({g: flat[2 * i] for i, g in enumerate(groups)},
                {g: flat[2 * i + 1] for i, g in enumerate(groups)})

    # -- the operating point -------------------------------------------
    def resolve(self, groups: list[str], gmid: dict, length: dict, known: dict) -> dict:
        """Per group in `groups`, the VGS its gm/ID asks for, in bias order.

        VDS and VSB come from the groups already resolved, so a group is looked up once
        its own bias is known. Where a group's VDS or VSB depends on its own VGS -- a
        diode, or a pair whose source it sets -- the lookup is re-run on its own result,
        as Example 3.12 does by hand.

        Re-running alone converges slowly here: the 5T OTA's pair sets both its own VDS
        and, through its source, its own VSB, and the body effect leaves a contraction
        of about 0.36 per pass -- twenty passes for six digits. Three passes and an
        Aitken extrapolation give the same answer in six, because a linear contraction
        is exactly what Aitken removes."""
        n = len(next(iter(gmid.values())))
        vgs = {g: np.full(n, 0.5 * self.space.vdd) for g in self.dc.groups}
        vgs.update(known)
        for g in self.order:
            if g not in groups:
                continue
            t = self.dc.transistors[self.dc.groups[g][0]]
            table = self.space.tables[t.table]

            def step(v: np.ndarray) -> np.ndarray:
                V = self.space.voltages({**vgs, g: v})
                return vgs_for_gmid(table, length[g],
                                    gmid[g], t.sign * (V[t.d] - V[t.s]),
                                    t.sign * (V[t.s] - V[t.b]))

            v0 = vgs[g]
            for _ in range(VGS_ROUNDS):
                v1 = step(v0)
                v1 = np.where(np.isnan(v1), v0, v1)
                v2 = step(v1)
                v2 = np.where(np.isnan(v2), v1, v2)
                denom = v2 - 2 * v1 + v0
                with np.errstate(invalid="ignore", divide="ignore"):
                    extrapolated = v0 - (v1 - v0) ** 2 / denom
                v0 = np.where(np.abs(denom) > 1e-12, extrapolated, v2)
                v0 = np.where(np.isfinite(v0), v0, v2)
            final = step(v0)
            vgs[g] = np.where(np.isnan(final), np.nan, final)
        return vgs

    # -- the elements, per amp, at a reference current -------------------
    def pinned(self, groups: list[str], n: int) -> tuple[dict, dict]:
        """A single representative gm/ID and length for groups that are not being swept.

        Phase A needs every level-0 symbol to exist before the Ladder will evaluate --
        including the tail's, which stage 1 keeps but which cancel out of A0, wgbw and
        kft. Pinning them cannot move the performance; `--check-pin` proves it does not
        on the run's own data."""
        gmid, length = {}, {}
        for g in groups:
            axis, lengths = self.axes(g)
            gmid[g] = np.full(n, float(np.median(axis)))
            length[g] = np.full(n, float(lengths[len(lengths) // 2]))
        return gmid, length

    def level0(self, vgs: dict, length: dict, free: dict) -> dict[str, np.ndarray]:
        """Every level-0 symbol, with the free currents as given."""
        n = len(next(iter(free.values())))
        V = self.space.voltages(vgs)
        I = {k: np.broadcast_to(np.asarray(f(*free.values()), dtype=float), (n,))
             for k, f in self.space._current.items()}                    # noqa: SLF001
        out = {}
        for t, x in self.dc.transistors.items():
            g = self.dc.group_of(t)
            q = self.space.tables[x.table].per_amp(
                length[g], vgs[g], x.sign * (V[x.d] - V[x.s]), x.sign * (V[x.s] - V[x.b]))
            with np.errstate(all="ignore"):
                out.update({f"{e}_{t}": f(q) * I[t] ** power
                            for e, (f, power) in self.space.elements.items()
                            if f"{e}_{t}" in self.ladder.symbols})
        return out

    def solve_current(self, vgs: dict, length: dict, ratios: dict,
                      target_hz: float) -> tuple[np.ndarray, dict[str, np.ndarray]]:
        """The scale every free current takes so that gbw_mhz lands on `target_hz`, and
        the performance at the reference current (A0, which the scale cannot change).

        Scaling every free current by k scales every drain current by k, every G and C
        by k and every R by 1/k, so A0 is unchanged and both wgbw and kft are Moebius
        in k. Two calls to the Ladder give what that needs: the CL = 0 call is the
        self-loading ceiling c = N/D, where the k in numerator and denominator cancels,
        and the CL call is a reference point.

        The spec is on gbw_mhz, which stage 1 writes as wu, not wgbw:

            wu = wgbw * sqrt((1 - 1/A0**2) / (1 - kft**2))

        kft and wgbw are Moebius with the *same* denominator, so their ratio
        b = -kft/wgbw does not depend on the current either. Substituting kft = -b*wgbw
        and solving wu = W for wgbw gives

            wgbw = W / sqrt(1 - 1/A0**2 + (W*b)**2)

        so the target on wu becomes a target on wgbw in closed form, and the Moebius
        root then gives the current. No iteration anywhere."""
        n = len(next(iter(length.values())))
        free = {c: np.full(n, REFERENCE_A * r) for c, r in ratios.items()}
        level0 = self.level0(vgs, length, free)
        with np.errstate(all="ignore"):
            ceiling = self.ladder.evaluate(level0, 0.0)["wgbw"]          # c = N/D
            at_load = self.ladder.evaluate(level0, self.space.load)
            w0, A0, kft0 = at_load["wgbw"], at_load["A0"], at_load["kft"]
            b = -kft0 / w0                                   # current-independent
            W = 2 * np.pi * target_hz
            want = W / np.sqrt(1 - 1 / A0 ** 2 + (W * b) ** 2)           # the wgbw wu asks for
            scale = (want / (ceiling - want)) * ((ceiling - w0) / w0)
            scale = np.where((ceiling > want) & np.isfinite(scale) & (scale > 0),
                             scale, np.nan)
        return scale * REFERENCE_A, at_load

    # -- the whole step --------------------------------------------------
    def run(self, ratios: list[dict]) -> tuple[Designs, dict[str, int], int]:
        target = self.setup.guarded["gbw_mhz"]["min"] * 1e6
        dropped: dict[str, int] = {}
        gmid, length = self.grid(self.signal)
        on_grid = len(next(iter(gmid.values())))
        print(f"  phase A: {on_grid} points over {', '.join(self.signal)}")

        parts, evaluated = [], 0
        for ratios_i, rs in enumerate(ratios):
            kept = self._phase_a(gmid, length, rs, target, dropped)
            if kept is None:
                continue
            a_gmid, a_length, a_vgs, a_free, n_a = kept
            print(f"    ratio set {ratios_i + 1}/{len(ratios)}: {n_a} pass gain, PM and the "
                  f"GBW ceiling")
            part, n = self._phase_b(a_gmid, a_length, a_vgs, a_free, dropped)
            evaluated += n
            if part is not None and part.count:
                parts.append(part)
        evaluated += on_grid * len(ratios)
        if not parts:
            return Designs({}, {}, {}, {}, {}, {}, {"power_uw": np.empty(0)}), dropped, evaluated
        return Designs.join(parts), dropped, evaluated

    def _phase_a(self, gmid: dict, length: dict, ratios: dict, target: float, dropped: dict):
        """The signal groups alone: VGS, the solved current, the gain and PM specs.

        The other groups are pinned at one representative point so that every level-0
        symbol exists; they cancel out of the performance, and phase B sweeps them."""
        n = len(next(iter(gmid.values())))
        pin_gmid, pin_length = self.pinned(self.rest, n)
        gmid, length = {**gmid, **pin_gmid}, {**length, **pin_length}
        vgs = self.resolve(self.order, gmid, length, known={})
        alive = ~np.isnan([vgs[g] for g in self.signal]).any(axis=0)
        self._note(dropped, "no VGS reaches that gm/ID at that L, VDS and VSB",
                   int((~alive).sum()))
        if not alive.any():
            return None
        gmid = {g: v[alive] for g, v in gmid.items()}
        length = {g: v[alive] for g, v in length.items()}
        vgs = {g: v[alive] for g, v in vgs.items()}

        scale, perf = self.solve_current(vgs, length, ratios, target)
        reachable = np.isfinite(scale)
        self._note(dropped, "the GBW spec is above the point's self-loading ceiling",
                   int((~reachable).sum()))
        # the gain cannot be changed by the current, so it decides here
        ok = reachable.copy()
        for key, bound in self.setup.guarded.items():
            if key not in perf or key == "gbw_mhz":
                continue
            with np.errstate(invalid="ignore"):
                fails = np.zeros(ok.shape, dtype=bool)
                if "min" in bound:
                    fails |= ~(perf[key] >= bound["min"])
                if "max" in bound:
                    fails |= ~(perf[key] <= bound["max"])
            fails &= ok
            self._note(dropped, f"{key} misses the spec at the current the GBW asks for",
                       int(fails.sum()))
            ok &= ~fails
        if not ok.any():
            return None
        keep = np.flatnonzero(ok)
        return ({g: v[keep] for g, v in gmid.items()},
                {g: v[keep] for g, v in length.items()},
                {g: v[keep] for g, v in vgs.items()},
                {c: scale[keep] * r for c, r in ratios.items()}, keep.size)

    def _phase_b(self, gmid: dict, length: dict, vgs: dict, free: dict, dropped: dict):
        """The remaining groups crossed in, then every realizability rule from Space."""
        n = len(next(iter(gmid.values())))
        if not self.rest:
            designs, why = self.space.evaluate(length, vgs, free)
            for k, v in why.items():
                dropped[k] = dropped.get(k, 0) + v
            return designs, n

        r_gmid, r_length = self.grid(self.rest)
        m = len(next(iter(r_gmid.values())))
        parts, total = [], 0
        for start in range(0, m, max(1, ROWS // max(n, 1))):
            block = slice(start, start + max(1, ROWS // max(n, 1)))
            k = len(r_gmid[self.rest[0]][block])
            if not k:
                continue
            total += n * k
            tiled_known = {g: np.tile(v, k) for g, v in vgs.items()}
            tiled_gmid = {g: np.tile(v, k) for g, v in gmid.items()}
            tiled_len = {g: np.tile(v, k) for g, v in length.items()}
            tiled_free = {c: np.tile(v, k) for c, v in free.items()}
            tiled_gmid.update({g: np.repeat(v[block], n) for g, v in r_gmid.items()})
            tiled_len.update({g: np.repeat(v[block], n) for g, v in r_length.items()})

            full = self.resolve(self.rest, tiled_gmid, tiled_len, known=tiled_known)
            alive = ~np.isnan([full[g] for g in self.dc.groups]).any(axis=0)
            self._note(dropped, "no VGS reaches that gm/ID at that L, VDS and VSB",
                       int((~alive).sum()))
            if not alive.any():
                continue
            designs, why = self.space.evaluate(
                {g: v[alive] for g, v in tiled_len.items()},
                {g: v[alive] for g, v in full.items()},
                {c: v[alive] for c, v in tiled_free.items()})
            for key, v in why.items():
                dropped[key] = dropped.get(key, 0) + v
            if designs.count:
                parts.append(designs)
        return (Designs.join(parts) if parts else None), total

    @staticmethod
    def _note(dropped: dict, reason: str, count: int) -> None:
        if count > 0:
            dropped[reason] = dropped.get(reason, 0) + count


def transistor_spans(designs: Designs, mask: np.ndarray) -> dict:
    out = {}
    for t, o in designs.op.items():
        out[t] = {"L_um": sorted({rounded(x) for x in o["L_um"][mask]}),
                  **{k: span(v[mask]) for k, v in o.items() if k != "L_um"}}
    return out


def current_ratios(free: list[str], count: int) -> list[dict]:
    """The free currents as one scale, which the GBW spec sets, and the ratios between
    them, which it does not. The first free current carries the scale."""
    if len(free) == 1 or count <= 1:
        return [{c: 1.0 for c in free}]
    spread = np.geomspace(0.2, 5.0, count)
    return [{c: (1.0 if i == 0 else float(r[i - 1])) for i, c in enumerate(free)}
            for r in itertools.product(spread, repeat=len(free) - 1)]


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("design", help="a design stage 1 has run on: 5t-ota")
    for key, bound in SPEC_FLAGS.items():
        parser.add_argument(f"--{key.replace('_', '-')}", type=float, metavar=key.upper(),
                            help=f"the {key} spec's {bound}, overriding the yaml's")
    parser.add_argument("--gmid-points", type=int, default=24,
                        help="gm/ID steps across each type's window (default 24)")
    parser.add_argument("--ratios", type=int, default=5,
                        help="values swept for each free current's ratio to the first "
                             "(default 5); the first carries the scale the GBW spec sets")
    args = parser.parse_args(argv[1:])

    run = setup(args.design)
    overrides = {}
    for key, bound in SPEC_FLAGS.items():
        value = getattr(args, key)
        if value is not None:
            overrides[f"specs.{key}"] = {**run.specs.get(key, {}), bound: value}
    run = setup(args.design, overrides)

    ladder = Ladder(args.design)
    dc = bias(args.design, run, ladder)
    space = Space(run, ladder, dc)
    sweep = Sweep(space, args.gmid_points)
    ratios = current_ratios(dc.free, args.ratios)

    print(f"{args.design}: {shown(run.path)}")
    def listed(specs: dict) -> str:
        return ", ".join(f"{k} {' '.join(f'{b} {v:g}' for b, v in bound.items())}"
                         for k, bound in specs.items())
    print(f"specs: {listed(run.specs)}; the equations held to {listed(run.guarded)}")
    print(f"groups in bias order: {' -> '.join(sweep.order)}")
    print(f"the performance is driven by {', '.join(sweep.signal)}; "
          f"{', '.join(sweep.rest) or 'nothing'} follows")
    print(f"sweeping {args.gmid_points} gm/ID steps x the table's lengths per group, "
          f"{len(ratios)} current ratio set(s)")

    designs, dropped, evaluated = sweep.run(ratios)
    if not designs.count:
        print("no point of the grid is realizable", file=sys.stderr)
        for reason, count in sorted(dropped.items(), key=lambda kv: -kv[1])[:8]:
            print(f"  {count:>9} dropped: {reason}", file=sys.stderr)
        return 1

    feasible = meets(run.guarded, designs.values)
    folder = out_dir(args.design)
    save_designs(folder / DESIGNS, designs)
    save_json(folder / SPACE, {
        "design": args.design,
        "inputs": run.as_json(),
        "method": {
            "step": "gmid-sweep.py",
            "variables": "per group, gm/ID and L from a grid; VGS looked up, not drawn",
            "current": "solved from the GBW spec: I = I0*(w/(c-w))*((c-w0)/w0), c the "
                       "self-loading ceiling. See METHOD.md.",
            "gmid_points": args.gmid_points,
            "bias_order": sweep.order,
            "signal_groups": sweep.signal,
            "other_groups": sweep.rest,
        },
        "dc_model": {
            "assumes": "the inputs at VCM_V and balanced: twins carry equal currents, and a "
                       "drain nothing else sets sits at its twin's drain voltage. |VGS|, "
                       "|VDS| and |VSB|: a pfet's read as VSG, VSD and VBS. Transistors "
                       "sharing a VGS share L. Saturated means VDS >= 2/(gm/ID).",
            **dc.as_json()},
        "designs": {"evaluated": evaluated, "realizable": designs.count,
                    "meeting_specs": int(feasible.sum()),
                    "not_realizable": dict(sorted(dropped.items(), key=lambda kv: -kv[1])),
                    "kept_in": DESIGNS},
        "realizable": transistor_spans(designs, np.ones(designs.count, dtype=bool)),
    })

    print(f"designs: {evaluated} evaluated, {designs.count} realizable, "
          f"{int(feasible.sum())} meet the specs")
    for reason, count in sorted(dropped.items(), key=lambda kv: -kv[1])[:8]:
        print(f"  {count:>9} dropped: {reason}")
    got = designs.values["gbw_mhz"]
    print(f"  GBW over the kept designs: {got.min():.5f} .. {got.max():.5f} MHz "
          f"(solved for {run.guarded['gbw_mhz']['min']:g})")
    print(f"wrote {shown(folder / SPACE)}, {shown(folder / DESIGNS)}")
    if not feasible.any():
        print("no realizable design meets the specs", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
