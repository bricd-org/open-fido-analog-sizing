"""The transistors' side of stage 2: the lookup tables, the small-signal elements they
give, the DC operating point that places each transistor in them, and the design
space sampled through all three.

A design is a choice of, per group of transistors sharing a VGS, a length and that
VGS, and of every drain current the circuit leaves free. The operating point follows
from those, every transistor's elements from its operating point and the tables, and
every level above from stage 1's equations. The method: README.md.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np
import sympy
from pygmid import Lookup
from scipy.interpolate import interpn

from analog_sizing.config import get_config

from region import (PRIMITIVES, REPO, RESULTS, TOPOLOGIES, Ladder, Setup, inputs, load_json,
                    out_dir, owner, read_subckt, shown)

LUTS = REPO / "lookup_tables" / "sky130_lookup"
PDK_PREFIX = "sky130_fd_pr__"          # sky130_fd_pr__nfet_01v8 is the table nfet_01v8.mat
QUANTITIES = ("ID", "GM", "GMB", "GDS", "CGS", "CGD", "CGB", "CDD", "CSS")
WINDOW_MARGIN = 1   # VGS steps either side of a group's window, where other groups move its bias
CHUNK = 50000       # designs evaluated at once
HIGH = ("DD", "CC")  # a rail named VDD, AVDD, VCC, ... is the supply; any other is 0 V


class Table:
    """One device type's lookup table, read by PyGMID: L, VGS, VDS, VSB, at one W."""

    def __init__(self, name: str):
        path = LUTS / f"{name}.mat"
        if not path.is_file():
            raise SystemExit(f"no lookup table for {name}: {shown(path)}")
        self.name = name
        self.lut = Lookup(str(path))
        self.axes = tuple(np.asarray(self.lut[k], dtype=float) for k in ("L", "VGS", "VDS", "VSB"))
        self.width = float(self.lut["W"])  # um, the width every column was swept at
        self._data: dict[str, np.ndarray] = {}

    @property
    def lengths(self) -> np.ndarray:
        return self.axes[0]

    @property
    def vgs(self) -> np.ndarray:
        return self.axes[1]

    def per_amp(self, L, vgs, vds, vsb) -> dict[str, np.ndarray]:
        """Every quantity per amp of drain current at each point, and ID_W, the current per
        um of width: linear between grid points and exact on them, NaN off the table.
        Designs put L and VGS on the grid, so only VDS and VSB are interpolated. The ratios
        are interpolated, not the quantities, as PyGMID does, so that a width sized with
        PyGMID's lookup('ID_W', GM_ID=...) is this one."""
        if not self._data:
            ids = np.asarray(self.lut["ID"], dtype=float)
            with np.errstate(all="ignore"):
                for q in QUANTITIES[1:]:
                    ratio = np.asarray(self.lut[q], dtype=float) / ids
                    ratio[~np.isfinite(ratio)] = 0.0  # as PyGMID does
                    self._data[q] = ratio
            self._data["ID_W"] = ids / self.width
        L, vgs, vds, vsb = np.broadcast_arrays(L, vgs, vds, vsb)
        xi = np.column_stack([a.ravel() for a in (L, vgs, vds, vsb)])
        return {q: interpn(self.axes, v, xi, bounds_error=False, fill_value=np.nan).reshape(L.shape)
                for q, v in self._data.items()}


def element_quantities() -> dict[str, tuple[Callable[[dict], np.ndarray], int]]:
    """mosfet-ssm.spice's elements, each as the table quantity it stands for per amp of
    drain current, and the power of the drain current it scales with: +1 for a C or a G,
    -1 for an R."""
    ssm = read_subckt(PRIMITIVES / "mosfet-ssm.spice")
    caps = {frozenset("GB"): lambda q: q["CGB"], frozenset("GS"): lambda q: q["CGS"],
            frozenset("GD"): lambda q: q["CGD"],
            frozenset("DB"): lambda q: q["CDD"] - q["CGD"],   # Cdd holds Cgd and Cdb
            frozenset("SB"): lambda q: q["CSS"] - q["CGS"]}   # Css holds Cgs and Csb
    out: dict[str, tuple[Callable, int]] = {}
    for e in ssm.elements:
        nodes = [n.upper() for n in e.nodes]
        if e.kind == "C" and frozenset(nodes) in caps:
            out[e.name] = (caps[frozenset(nodes)], 1)
        elif e.kind == "R" and set(nodes) == {"D", "S"}:
            out[e.name] = (lambda q: 1.0 / q["GDS"], -1)
        elif e.kind == "G" and nodes[:2] == ["D", "S"] and nodes[2:] == ["G", "S"]:
            out[e.name] = (lambda q: q["GM"], 1)
        elif e.kind == "G" and nodes[:2] == ["D", "S"] and nodes[2:] == ["B", "S"]:
            out[e.name] = (lambda q: q["GMB"], 1)
        else:
            raise SystemExit(f"{shown(PRIMITIVES / 'mosfet-ssm.spice')}: {e.name} "
                             f"{' '.join(e.nodes)}: no table quantity stands for it")
    return out


# ----------------------------------------------------------------------
# the DC operating point
# ----------------------------------------------------------------------
@dataclass
class Transistor:
    name: str
    d: str
    g: str
    s: str
    b: str
    model: str   # sky130_fd_pr__nfet_01v8
    sign: int    # +1 for an nfet, -1 for a pfet: VGS of a pfet is read as VSG

    @property
    def table(self) -> str:
        return self.model.removeprefix(PDK_PREFIX)

    def line(self, length: float, width: float, copies: int = 1) -> str:
        """Its instance line: `copies` devices of L and W in parallel, each with the drain
        and source areas the tables were swept with, so the junction capacitances agree."""
        nodes = " ".join((self.d, self.g, self.s, self.b))
        area, perimeter, squares = 0.29 * width, 2 * (width + 0.29), 0.29 / width
        return (f"{self.name} {nodes} {self.model} L={length:g} W={width:g} nf=1 "
                f"ad={area:.6g} as={area:.6g} pd={perimeter:.6g} ps={perimeter:.6g} "
                f"nrd={squares:.6g} nrs={squares:.6g} sa=0 sb=0 sd=0 mult={copies} m={copies}")


@dataclass
class Bias:
    """The circuit's DC operating point, in the design's variables: one VGS per group,
    and the drain currents KCL leaves free."""
    subckt: str
    ports: list[str]
    transistors: dict[str, Transistor]
    nodes: dict[str, sympy.Expr]         # every node's voltage
    groups: dict[str, list[str]]         # a VGS symbol -> the transistors sharing it, and L
    vgs: dict[str, sympy.Expr]           # per transistor, |VGS|
    vds: dict[str, sympy.Expr]           # |VDS|
    vsb: dict[str, sympy.Expr]           # |VSB|
    current: dict[str, sympy.Expr]       # each drain current, and each bias port's
    free: list[str]                      # the currents KCL leaves free
    supply_current: sympy.Expr           # what the high rail delivers
    bias_ports: dict[str, str]           # a port a bias current drives -> the rail it draws from
    outputs: list[str] = field(default_factory=list)

    def group_of(self, t: str) -> str:
        return next(g for g, members in self.groups.items() if t in members)

    def as_json(self) -> dict:
        return {
            "nodes": {n: str(v) for n, v in self.nodes.items()},
            "groups": {g: {"transistors": m, "share": "VGS and L"} for g, m in self.groups.items()},
            "transistors": {t: {"model": x.model, "VGS": str(self.vgs[t]), "VDS": str(self.vds[t]),
                                "VSB": str(self.vsb[t]), "ID": str(self.current[t])}
                            for t, x in self.transistors.items()},
            "bias_ports": {p: {"from": rail, "current": str(self.current[f"I_{p}"])}
                           for p, rail in self.bias_ports.items()},
            "free_currents": self.free,
            "supply_current": str(self.supply_current),
        }


def bias(design: str, setup: Setup, ladder: Ladder) -> Bias:
    """Walk the circuit from its rails and inputs to every node, a VGS at a time, and solve
    KCL for its drain currents. The rules: README.md."""
    circuit = read_subckt(TOPOLOGIES / design / "circuit.spice")
    prims = load_json(RESULTS / design / "primitives.json", "stage 1")
    hierarchy = load_json(RESULTS / design / "hierarchy.json", "stage 1")
    rails = [p for p in circuit.ports if p.lower() in prims["rails"]]
    high = [p for p in rails if any(h in p.upper() for h in HIGH)]
    if len(high) != 1:
        raise SystemExit(f"{design}: expected one supply rail among {rails}, found {high}")
    root = hierarchy["root"]
    top = next(x for lv in hierarchy["levels"] if lv["level"] == root["level"]
               for x in lv["top"] if x["instance"] == root["instance"])
    inputs, outputs = top.get("inputs", []), top.get("outputs", [])
    stray = [p for p in circuit.ports
             if p not in rails + inputs + outputs and p not in setup.bias]
    if stray:
        raise SystemExit(f"{design}: port {', '.join(stray)} is no rail, input or output; name "
                         f"the rail its bias current draws from under bias: in {shown(setup.path)}")

    ts: dict[str, Transistor] = {}
    for e in circuit.elements:
        if e.kind != "M" or e.polarity is None:
            raise SystemExit(f"{design}: {e.name}: stage 2 handles transistors only")
        ts[e.name] = Transistor(e.name, *e.nodes, e.rest[0], 1 if e.polarity == "n" else -1)

    vdd, vcm = sympy.Symbol("VDD_V"), sympy.Symbol("VCM_V")
    V: dict[str, sympy.Expr] = {r: (vdd if r in high else sympy.S.Zero) for r in rails}
    V.update({n: vcm for n in inputs})
    twins = {**ladder.twins, **{b: a for a, b in ladder.twins.items()}}
    vgs: dict[str, sympy.Expr] = {}
    moved = True
    while moved:
        moved = False
        for t in ts.values():
            if t.name not in vgs:
                if t.s in V and t.g in V:      # a mirror's output: its VGS is set for it
                    vgs[t.name] = sympy.simplify(t.sign * (V[t.g] - V[t.s]))
                elif t.s in V and t.g == t.d:  # diode-connected: it sets its own gate
                    vgs[t.name] = sympy.Symbol(f"vgs_{t.name}")
                    V[t.g] = V[t.s] + t.sign * vgs[t.name]
                elif t.g in V and t.s not in V:  # a follower or a pair: it sets its source
                    vgs[t.name] = sympy.Symbol(f"vgs_{t.name}")
                    V[t.s] = V[t.g] - t.sign * vgs[t.name]
                else:
                    continue
                moved = True
            twin = ts.get(twins.get(t.name, ""))
            if t.d not in V and twin and twin.d in V and twin.d != t.d:
                V[t.d] = V[twin.d]  # balanced, a high-impedance drain sits at its twin's
                moved = True
    nodes = {n for t in ts.values() for n in (t.d, t.g, t.s, t.b)}
    loose = sorted(nodes - set(V))
    if loose or set(ts) - set(vgs):
        raise SystemExit(f"{design}: the DC walk does not reach node {', '.join(loose)}"
                         if loose else f"{design}: no VGS for {', '.join(set(ts) - set(vgs))}")

    groups: dict[str, list[str]] = {}
    for t, x in vgs.items():
        if not isinstance(x, sympy.Symbol):
            raise SystemExit(f"{design}: {t}'s VGS is {x}, not one group's; stage 2 handles "
                             f"transistors that share a VGS, or set their own")
        groups.setdefault(str(x), []).append(t)
    for g, members in groups.items():
        if len({ts[t].model for t in members}) > 1:
            raise SystemExit(f"{design}: {', '.join(members)} share a VGS but not a model")

    # KCL at every node but the rails and the inputs, drain currents positive into the
    # drain of an nfet and out of the drain of a pfet; twins carry equal currents.
    I = {t: sympy.Symbol(f"I_{t}") for t in ts}
    I.update({p: sympy.Symbol(f"I_{p}") for p in setup.bias})
    unknowns = [I[p] for p in setup.bias] + [I[t] for t in ts]
    equations = []
    for n in sorted(nodes - set(rails) - set(inputs)):
        into = sum(t.sign * I[t.name] * ((n == t.s) - (n == t.d)) for t in ts.values())
        equations.append(into + (I[n] if n in setup.bias else 0))
    equations += [I[a] - I[b] for a, b in ladder.twins.items() if a in ts and b in ts]
    solved = sympy.linsolve(equations, unknowns)
    if not solved:
        raise SystemExit(f"{design}: KCL has no solution")
    solution = dict(zip(unknowns, next(iter(solved))))
    free = sorted({str(s) for v in solution.values() for s in v.free_symbols})
    current = {str(k)[2:] if str(k)[2:] in ts else str(k): v for k, v in solution.items()}
    # what the rail delivers is what flows out of it: the opposite of what flows into it
    supply = sum(-t.sign * solution[I[t.name]] * ((t.s == high[0]) - (t.d == high[0]))
                 for t in ts.values())
    supply += sum(solution[I[p]] for p, rail in setup.bias.items() if rail == high[0])

    return Bias(
        subckt=circuit.name, ports=circuit.ports, transistors=ts,
        nodes={n: V[n] for n in sorted(V)}, groups=groups, vgs=vgs,
        vds={t: sympy.simplify(x.sign * (V[x.d] - V[x.s])) for t, x in ts.items()},
        vsb={t: sympy.simplify(x.sign * (V[x.s] - V[x.b])) for t, x in ts.items()},
        current=current, free=free, supply_current=sympy.simplify(supply),
        bias_ports=dict(setup.bias), outputs=outputs)



# ----------------------------------------------------------------------
# the design space
# ----------------------------------------------------------------------
@dataclass
class Designs:
    """Realizable designs, every quantity at every level, one array entry per design."""
    group_length: dict[str, np.ndarray]   # per group, L in um
    group_vgs: dict[str, np.ndarray]      # per group, |VGS| in V
    free: dict[str, np.ndarray]           # every free current, A
    op: dict[str, dict[str, np.ndarray]]  # per transistor: L_um, VGS, VDS, VSB, ID, gmid, W_um, fT_Hz
    nodes: dict[str, np.ndarray]          # every node's voltage
    currents: dict[str, np.ndarray]       # every drain current, and each bias port's
    values: dict[str, np.ndarray]         # every level's symbols, the terms, the performance

    @property
    def count(self) -> int:
        return len(self.values["power_uw"])

    @staticmethod
    def join(parts: list["Designs"]) -> "Designs":
        def glue(ds: list[dict]) -> dict:
            return {k: (glue([d[k] for d in ds]) if isinstance(v, dict)
                        else np.concatenate([d[k] for d in ds])) for k, v in ds[0].items()}
        return Designs(*(glue([getattr(p, f) for p in parts]) for f in
                         ("group_length", "group_vgs", "free", "op", "nodes", "currents", "values")))


class Space:
    """One design's design space: its groups, the tables, and what makes a design realizable."""

    def __init__(self, setup: Setup, ladder: Ladder, dc: Bias):
        self.setup, self.ladder, self.dc = setup, ladder, dc
        self.elements = element_quantities()
        self.tables: dict[str, Table] = {}
        for t in dc.transistors.values():
            if t.table not in setup.gmid:
                raise SystemExit(f"{shown(setup.path)}: space.gmid has no window for {t.table}")
            self.tables.setdefault(t.table, Table(t.table))
        variables = [*map(sympy.Symbol, dc.groups), sympy.Symbol("VDD_V"), sympy.Symbol("VCM_V")]
        self._node = {n: sympy.lambdify(variables, v, "numpy") for n, v in dc.nodes.items()}
        currents = [sympy.Symbol(c) for c in dc.free]
        self._current = {k: sympy.lambdify(currents, v, "numpy") for k, v in dc.current.items()}
        self._supply = sympy.lambdify(currents, dc.supply_current, "numpy")
        self.vdd, self.vcm = setup.condition("VDD_V"), setup.condition("VCM_V")
        self.load = setup.condition(ladder.load + "_F")
        self.current_span = self._current_span()
        self.windows = self._windows()
        # the transistors whose elements reach the performance, twins and all
        driving = {owner(str(x)) for t in ladder.pushed_down(0).values()
                   for x in sympy.sympify(t).free_symbols if str(x) in ladder.symbols}
        self.signal = [t for t in dc.transistors if t in driving or ladder.twins.get(t) in driving]
        lo, hi = setup.length_um
        self.lengths = {g: np.flatnonzero((self.table_of(g).lengths >= lo - 1e-9)
                                          & (self.table_of(g).lengths <= hi + 1e-9)
                                          & (self.windows[g][1] >= self.windows[g][0]))
                        for g in dc.groups}
        empty = [g for g, i in self.lengths.items() if not i.size]
        if empty:
            raise SystemExit(f"{shown(setup.path)}: no length within {setup.length_um} puts "
                             f"{', '.join(dc.groups[g][0] for g in empty)} inside its gm/ID window")

    def table_of(self, group: str) -> Table:
        return self.tables[self.dc.transistors[self.dc.groups[group][0]].table]

    def voltages(self, vgs: dict[str, object]) -> dict[str, np.ndarray]:
        """Every node's voltage, for each group's VGS."""
        args = [*(vgs[g] for g in self.dc.groups), self.vdd, self.vcm]
        shape = np.broadcast_shapes(*(np.shape(a) for a in args))
        return {k: np.broadcast_to(np.asarray(f(*args), dtype=float), shape)
                for k, f in self._node.items()}

    def _windows(self) -> dict[str, tuple[np.ndarray, np.ndarray]]:
        """Per group and length, the first and last VGS step putting the group's first
        transistor inside its gm/ID window, at its own bias with the other groups mid-window,
        found three times over; widened by WINDOW_MARGIN where another group's VGS moves
        that bias. A group's VGS is drawn from it. Where none does, first > last."""
        dc = self.dc
        mid = {g: 0.5 * self.vdd for g in dc.groups}
        for _ in range(3):
            windows, centre = {}, {}
            for g, members in dc.groups.items():
                t = dc.transistors[members[0]]
                table = self.tables[t.table]
                L, v = np.meshgrid(table.lengths, table.vgs, indexing="ij")
                V = self.voltages({**mid, g: v})
                vds, vsb = t.sign * (V[t.d] - V[t.s]), t.sign * (V[t.s] - V[t.b])
                with np.errstate(all="ignore"):
                    ratio = table.per_amp(L, v, vds, vsb)["GM"]
                low, high = self.setup.gmid[t.table]
                first = np.full(len(table.lengths), len(table.vgs))
                last = np.full(len(table.lengths), -1)
                for i, row in enumerate(ratio):
                    if np.isnan(row).all():
                        continue
                    peak = int(np.nanargmax(row))  # past its peak, gm/ID falls as VGS rises
                    inside = np.flatnonzero((row[peak:] >= low) & (row[peak:] <= high)) + peak
                    if inside.size:
                        first[i], last[i] = inside[0], inside[-1]
                own = {sympy.Symbol(g), sympy.Symbol("VDD_V"), sympy.Symbol("VCM_V")}
                moved = (dc.vds[t.name].free_symbols | dc.vsb[t.name].free_symbols) - own
                margin = WINDOW_MARGIN if moved else 0
                found = last >= first
                windows[g] = (np.where(found, np.maximum(first - margin, 0), first),
                              np.where(found, np.minimum(last + margin, len(table.vgs) - 1), last))
                centre[g] = float(np.median(table.vgs[(first[found] + last[found]) // 2])) \
                    if found.any() else mid[g]
            mid = centre
        return windows

    def _current_span(self) -> dict[str, list[float]]:
        """Each free current's span, narrowed so that every drain current proportional to it
        alone stays inside the space's: I_XM5 within [2 uA, 100 uA] when ID_XM3 is I_XM5/2."""
        lo, hi = self.setup.current_a
        out = {c: [lo, hi] for c in self.dc.free}
        for t in self.dc.transistors:
            x = self.dc.current[t]
            if len(x.free_symbols) == 1:
                c = next(iter(x.free_symbols))
                k = sympy.simplify(x / c)
                if k.is_number and k > 0:
                    out[str(c)] = [max(out[str(c)][0], lo / float(k)), min(out[str(c)][1], hi / float(k))]
        for c, (a, b) in out.items():
            if a > b:
                raise SystemExit(f"{shown(self.setup.path)}: no {c} keeps every drain current "
                                 f"within space.current_a")
        return out

    def sample(self) -> tuple[Designs, dict[str, int]]:
        """Draw space.samples designs; keep the realizable ones, and say why the rest are not.
        The same seed draws the same designs."""
        rng = np.random.default_rng(self.setup.seed)
        parts, dropped = [], {}
        for start in range(0, self.setup.samples, CHUNK):
            n = min(CHUNK, self.setup.samples - start)
            length, vgs = {}, {}
            for g in self.dc.groups:
                table = self.table_of(g)
                li = rng.choice(self.lengths[g], n)
                first, last = self.windows[g]
                vi = first[li] + np.floor(rng.random(n) * (last[li] - first[li] + 1)).astype(int)
                length[g], vgs[g] = table.lengths[li], table.vgs[vi]
            free = {c: np.exp(rng.uniform(np.log(a), np.log(b), n))
                    for c, (a, b) in self.current_span.items()}
            part, why = self.evaluate(length, vgs, free)
            parts.append(part)
            for k, v in why.items():
                dropped[k] = dropped.get(k, 0) + v
        return Designs.join(parts), dropped

    def evaluate(self, length: dict, vgs: dict, free: dict) -> tuple[Designs, dict[str, int]]:
        """Designs from their variables: the operating point, every transistor's elements,
        every level above, the performance. Only the realizable ones come back; the counts
        say why the rest did not. Transistors are checked one after another, each on the
        designs the ones before it left."""
        s, dc = self.setup, self.dc
        n = len(next(iter(free.values())))
        V = self.voltages(vgs)
        I = {k: np.broadcast_to(np.asarray(f(*free.values()), dtype=float), (n,))
             for k, f in self._current.items()}
        alive, why = np.arange(n), {}
        op: dict[str, dict[str, np.ndarray]] = {}
        level0: dict[str, np.ndarray] = {}
        for t, x in dc.transistors.items():
            g = dc.group_of(t)
            table = self.tables[x.table]
            o = {"L_um": length[g][alive], "VGS": vgs[g][alive],
                 "VDS": x.sign * (V[x.d][alive] - V[x.s][alive]),
                 "VSB": x.sign * (V[x.s][alive] - V[x.b][alive]), "ID": I[t][alive]}
            q = table.per_amp(o["L_um"], o["VGS"], o["VDS"], o["VSB"])
            with np.errstate(all="ignore"):
                o["gmid"] = q["GM"]
                o["W_um"] = o["ID"] / q["ID_W"]
                o["fT_Hz"] = q["GM"] / (q["CGS"] + q["CGD"] + q["CGB"]) / (2 * np.pi)
                low, high = s.gmid[x.table]
                checks = {
                    f"{t}: off the table's VDS or VSB": ~np.isfinite(o["gmid"]) | ~(q["ID_W"] > 0),
                    f"{t}: gm/ID outside [{low:g}, {high:g}]": (o["gmid"] < low) | (o["gmid"] > high),
                    f"{t}: not saturated, VDS < 2/(gm/ID)": o["VDS"] < 2 / o["gmid"],
                    f"{t}: drain current outside the space":
                        (o["ID"] < s.current_a[0] * (1 - 1e-9)) | (o["ID"] > s.current_a[1] * (1 + 1e-9)),
                    f"{t}: width outside the space":
                        (o["W_um"] < s.width_um[0]) | (o["W_um"] > s.width_um[1]),
                }
                elements = {f"{e}_{t}": f(q) * o["ID"] ** power
                            for e, (f, power) in self.elements.items()
                            if f"{e}_{t}" in self.ladder.symbols}
            bad = np.zeros(alive.size, dtype=bool)
            for reason, fails in checks.items():
                fails = fails & ~bad
                if fails.any():
                    why[reason] = why.get(reason, 0) + int(fails.sum())
                bad |= fails
            keep = ~bad
            alive = alive[keep]
            for d in (op, level0):  # what the transistors before this one hold, cut to match
                for k, v in list(d.items()):
                    d[k] = {kk: vv[keep] for kk, vv in v.items()} if isinstance(v, dict) else v[keep]
            op[t] = {k: v[keep] for k, v in o.items()}
            level0.update({k: v[keep] for k, v in elements.items()})
        values = self.ladder.evaluate(level0, self.load) if alive.size else \
            {k: np.empty(0) for k in [*self.ladder.symbols, "gain_db", "gbw_mhz", "pm_deg"]}
        with np.errstate(all="ignore"):
            supply = np.asarray(self._supply(*(f[alive] for f in free.values())), dtype=float)
        values["power_uw"] = self.vdd * supply * 1e6 * np.ones(alive.size)

        # The small-signal model holds well below fT only: a transistor carrying the signal
        # must be ft_over_gbw times faster than the design's own unity-gain frequency.
        bad = np.zeros(alive.size, dtype=bool)
        with np.errstate(invalid="ignore"):
            loop = values["gbw_mhz"] * 1e6 * s.ft_over_gbw
            for t in self.signal:
                fails = (op[t]["fT_Hz"] < loop) & ~bad
                if fails.any():
                    reason = f"{t}: fT under {s.ft_over_gbw:g}x the design's unity-gain frequency"
                    why[reason] = why.get(reason, 0) + int(fails.sum())
                bad |= fails
        if bad.any():
            keep, alive = ~bad, alive[~bad]
            op = {t: {k: v[keep] for k, v in o.items()} for t, o in op.items()}
            values = {k: v[keep] for k, v in values.items()}
        return Designs({g: v[alive] for g, v in length.items()}, {g: v[alive] for g, v in vgs.items()},
                       {c: v[alive] for c, v in free.items()}, op, {k: v[alive] for k, v in V.items()},
                       {k: v[alive] for k, v in I.items()}, values), why


DESIGNS = "designs.npz"  # the realizable designs' variables, in results/<design>/feasible-region/


def save_designs(path: Path, designs: Designs) -> None:
    """Keep the realizable designs' variables, from which every step evaluates them again."""
    arrays = {f"L:{g}": v for g, v in designs.group_length.items()}
    arrays.update({f"VGS:{g}": v for g, v in designs.group_vgs.items()})
    arrays.update({f"I:{c}": v for c, v in designs.free.items()})
    path = get_config().check_writable(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, **arrays)


def realizable(design: str, setup: Setup | None = None) -> tuple[Space, Designs]:
    """The run's design space, and its realizable designs as design-space.py kept them."""
    setup = setup or inputs(design)
    ladder = Ladder(design)
    space = Space(setup, ladder, bias(design, setup, ladder))
    path = out_dir(design) / DESIGNS
    if not path.is_file():
        raise SystemExit(f"{shown(path)}: not found; run design-space.py first")
    with np.load(path) as kept:
        length = {g: kept[f"L:{g}"] for g in space.dc.groups}
        vgs = {g: kept[f"VGS:{g}"] for g in space.dc.groups}
        free = {c: kept[f"I:{c}"] for c in space.dc.free}
    designs, dropped = space.evaluate(length, vgs, free)
    if dropped:
        raise SystemExit(f"{shown(path)}: designs no longer realizable ({dropped}); the space "
                         f"or the tables changed since design-space.py: run it again")
    return space, designs
