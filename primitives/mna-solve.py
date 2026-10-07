"""Derive one block's element values from the level of the hierarchy below it.

    python primitives/mna-solve.py 5t-ota diso_amplifier       # a design, one of its blocks
    python primitives/mna-solve.py 5t-ota diso_amplifier -v    # and the level below's equations

A block is a subcircuit of a design's small-signal model as build-hierarchy.py
writes it: an amplifier at level 2, a primitive at level 1, both in
<design>_differential.spice. Its elements -- transconductance-amplifier-ssm.spice
for an amplifier, the abstract model for a primitive -- are the unknowns. What
they must reproduce is the block as the level below builds it: an amplifier is
its primitives' level-1 subcircuits, wired as level 1 wires them; a primitive
is its level-0 block in <design>_differential_primitives.spice, made of its
transistors' small-signal elements. The differential section of hierarchy.json
says, for every block, its path -- the instances from the top level down to it
-- where its model is, what it is made of, and which node of that each of its
ports is.

Every element stands for a symbol. Above level 0 that is <element>_<path>: C1
of diso_amplifier, instance X1 at the top, is C1_X1, and C1 of
nmos_differential_pair, X2 within it, is C1_X1_X2. Every block names its own
elements C1, C2, ..., and an instance name recurs from level to level -- X1 is
the amplifier at level 2 and the load at level 1 -- but a path does not. At
level 0 a symbol is the element's own name, which netlist-gen.py made
<element>_<transistor>: C2_XM3. A value written {name} stands for the symbol
name instead, which is how a mirror image takes its twin's values. So a block's
values are expressions in the symbols of the level below, and following them
down the hierarchy ends at the transistors.

Method. SymMNA builds each network's modified nodal equations A x = z, and
SymPy reduces them to the block's signal ports, eliminating every other node
voltage and branch current (a Schur complement):

    i = Y(s) v - J(s)

where v holds the port voltages and i the currents driven into the ports.
Ports on GND are the reference, in the model as in the network it stands for:
a single-input amplifier has its Vinp there. In differential mode a block with
a differential input is driven purely differentially -- Vinp at +vd/2, Vinn at
-vd/2 -- so v follows from vd and the other ports' own voltages, the drives.
Each port's current is then matched per drive, at s = 0 and in its slope there,
to first order in s; and so is each port's Norton current at s = 0.

A port left open, like a single-output amplifier's Ioutn, is a node of the
model's own, so it reaches the other ports only through the model. Where it
stands for a node of the level below -- an amplifier's open Ioutn, the output
its gm core drives that is not the amplifier's -- the model is matched there
too, with every port shorted: that is what fixes the elements on it.

A model need not meet every condition. They are taken in order -- values at
s = 0 before slopes; for each, a port's own drive, then the coupling into an
input, then into any other port; those at an open port last -- and one that
contradicts those before it is left unmatched, and reported with what it
leaves over. An element with nothing to do -- shorted, or controlled by nothing
-- has no value. One that no condition fixes -- in parallel with another, or
reaching the ports only at higher order -- is taken as absent: 0 for a
capacitor or a source, infinite for a resistor.

The values go into results/<design>/<design>_differential_equations.json, a
tree that follows the hierarchy: the circuit, its blocks, and under each the
blocks it is made of, down to each primitive's transistors and the symbols
their elements stand for -- every block under its instance name, so a symbol's
path is where to find its block. run.py calls this once per block, from the top
level down; each call rewrites the tree from hierarchy.json, keeping what the
earlier calls solved.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import warnings
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import sympy

from analog_sizing.fsutil import write_text

from netlist import RESULTS, Element as Line, read_subckts, shown

try:
    import SymMNA
except ImportError:
    sys.exit(
        "SymMNA is not installed. It is a single file, not on PyPI: put SymMNA.py\n"
        "from https://github.com/Tiburonboy/SymMNA on the Python path, e.g. in\n"
        "this environment's site-packages."
    )

HIERARCHY = "hierarchy.json"
MODE = "differential"   # the analysis build-hierarchy.py writes the blocks for
GND = "gnd"             # the small-signal reference; nodes are lower case here
GROUND = {GND, "0"}
LINEAR = "RCLVIEGFH"
TWIN = re.compile(r"\{([A-Za-z_]\w*)\}")  # a value naming the symbol it stands for
ABSENT = {"R": sympy.oo, "L": sympy.oo}   # an element taken as absent is open; any other, 0
NAMING = ("Each block's values are expressions in the symbols of what it is made of. A "
          "symbol is <element>_<path>, the path being the instances from the top level down "
          "to the block holding the element, as the tree nests them: C1_X1 is C1 of X1, "
          "C1_X1_X2 is C1 of X2 within X1. At level 0 each element keeps the name "
          "netlist-gen.py gave it after its transistor: C2_XM3. A value of null is an "
          "element with nothing to do in the block, shorted or controlled by nothing; one "
          "listed as free is fixed by no condition, and taken as absent: 0, or oo for a "
          "resistor.")

s = sympy.Symbol("s")    # SymMNA's Laplace variable
vd = sympy.Symbol("vd")  # a purely differential input's drive: Vinp at +vd/2, Vinn at -vd/2


@dataclass
class Element:
    name: str          # unique in its network; its first letter is its kind
    nodes: list[str]   # lower case
    symbol: str        # the symbol it stands for
    control: str = ""  # F, H: the voltage source carrying the controlling current

    @property
    def kind(self) -> str:
        return self.name[0].upper()


@dataclass
class Network:
    name: str
    elements: list[Element] = field(default_factory=list)
    symbols: list[str] = field(default_factory=list)  # every element's, in order
    idle: list[str] = field(default_factory=list)     # those with nothing to do here

    @property
    def nodes(self) -> set[str]:
        return {n for e in self.elements for n in e.nodes}

    def add(self, line: Line, nodes: list[str], within: str = "") -> None:
        """Add a netlist element on `nodes`, standing for <name>_<within> -- its own
        name when `within` is empty -- or for the symbol its value names, likewise."""
        kind = line.name[0].upper()
        if kind not in LINEAR:
            raise SystemExit(f"{self.name}: {line.name} is not a linear element "
                             f"(allowed: {', '.join(LINEAR)})")
        tail = f"_{within}" if within else ""
        values = line.rest[1:] if kind in "FH" else line.rest
        named = TWIN.fullmatch(values[0]) if values else None
        symbol = (named.group(1) if named else line.name) + tail
        self.symbols.append(symbol)
        nodes = [GND if n.lower() in GROUND else n.lower() for n in nodes]
        a, b, *control = nodes
        if kind in "RCLG" and (a == b or (kind == "G" and control[0] == control[1])):
            self.idle.append(symbol)  # shorted end to end, or controlled by nothing
            return
        self.elements.append(Element(line.name + tail, nodes, symbol,
                                     line.rest[0] + tail if kind in "FH" else ""))


@dataclass
class Derivation:
    block: str
    record: dict                                 # its entry in hierarchy.json
    signal: list[tuple[str, str]]                # (model port, node one level down), off GND
    voltage: dict[str, sympy.Expr]               # each signal port's voltage, in the drives
    y: sympy.Matrix                              # the level below's i = Y v - J there
    j: sympy.Matrix
    values: dict[str, sympy.Expr | None]         # symbol -> expression; None if unused
    free: list[str]                              # left free, so taken as absent
    unmatched: list[str]                         # contradicting the conditions before them
    missing: list[str]                           # terms the model has no element for
    exact: bool
    transistors: dict[str, dict[str, str]]       # a primitive's: element -> symbol, each


def symmna_symbol(name: str) -> sympy.Symbol:
    """The symbol SymMNA makes for an element.

    It capitalizes every netlist line, lower-cases controlled-source gains and
    renames E to Ea (``E`` is Euler's number in SymPy): ``G1_M2 -> g1_m2``.
    """
    name = name.capitalize()
    if name[0] == "E":
        name = "Ea" + name[1:]
    return sympy.Symbol(name.lower() if name[0] in "EFGH" else name)


def port_equations(net: Network, ports: list[str],
                   symbol: Callable[[str], sympy.Symbol] = sympy.Symbol,
                   ) -> tuple[sympy.Matrix, sympy.Matrix]:
    """``(Y(s), J(s))`` of ``i = Y v - J`` at `ports`, GND the reference.

    `symbol` gives the symbol an element stands for, from its name.
    """
    # SymMNA wants integer nodes numbered 0..N, 0 being the reference, and a
    # number on every line; the value itself never enters the symbolic matrices.
    index = {GND: 0}
    for node in (n for e in net.elements for n in e.nodes):
        index.setdefault(node, max(index.values()) + 1)
    lines = [" ".join([e.name, *(str(index[n]) for n in e.nodes),
                       *([e.control] if e.control else []), "1"])
             for e in net.elements]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # pandas deprecations raised inside SymMNA
        _, _, _, A, X, Z = SymMNA.smna("\n".join(lines) + "\n")
    Z = sympy.Matrix(Z)

    rename = {}
    for e in net.elements:
        key = symmna_symbol(e.name)
        if key in rename:
            raise SystemExit(f"{net.name}: two elements both become {key} in SymMNA")
        rename[key] = symbol(e.symbol)
    stray = (A.free_symbols | Z.free_symbols) - set(rename) - {s}
    if stray:
        raise SystemExit(f"{net.name}: SymMNA produced unexpected symbols {stray}")
    A, Z = A.xreplace(rename), Z.xreplace(rename)

    # Keep the port voltages (p) and eliminate everything else (q):
    #   Y = A_pp - A_pq A_qq^-1 A_qp,   J = z_p - A_pq A_qq^-1 z_q
    # through the adjugate, which keeps every entry one flat fraction.
    p = [X.index(sympy.Symbol(f"v{index[port]}")) for port in ports]
    q = [k for k in range(len(X)) if k not in p]
    y, j = A.extract(p, p), Z.extract(p, [0])
    if q:
        det = A.extract(q, q).det(method="berkowitz")
        if sympy.cancel(det) == 0:
            raise SystemExit(f"{net.name}: singular network (a floating node?)")
        adjugate = A.extract(q, q).adjugate(method="berkowitz")
        y -= A.extract(p, q) * adjugate * A.extract(q, p) / det
        j -= A.extract(p, q) * adjugate * Z.extract(q, [0]) / det
    return y.applyfunc(sympy.cancel), j.applyfunc(sympy.cancel)


def at_zero(expr: sympy.Expr, order: int) -> sympy.Expr:
    """The `order`-th derivative in s of `expr`, at s = 0."""
    value = sympy.cancel(sympy.diff(expr, s, order) if order else expr).subs(s, 0)
    if value.has(sympy.zoo, sympy.oo, sympy.nan):
        raise SystemExit(f"a port equation has a pole at s = 0: {expr}")
    return value


def tidy(expr: sympy.Expr) -> sympy.Expr:
    """The shortest of a few equivalent forms of `expr`."""
    expr = sympy.cancel(expr)
    forms = [expr, sympy.factor(expr), sympy.simplify(expr)]
    # Written as a polynomial in each symbol in turn: this is what pulls a lone
    # term out of a fraction, e.g. C3_M2 + C4_M2*(...)/(...).
    forms += [sympy.apart(expr, x) for x in sorted(expr.free_symbols, key=str)]
    return min(forms, key=sympy.count_ops)


def in_powers_of_s(expr: sympy.Expr) -> str:
    """`expr` as (polynomial in s) / (polynomial in s), coefficients factored."""
    num, den = sympy.fraction(sympy.cancel(expr))
    num, den = (sympy.collect(sympy.expand(p), s, sympy.factor) for p in (num, den))
    return str(num) if den == 1 else f"({num}) / ({den})"


def hierarchy_of(design: str) -> dict:
    """The design's hierarchy.json, as build-hierarchy.py wrote it."""
    path = RESULTS / design / HIERARCHY
    if not path.is_file():
        raise SystemExit(f"{shown(path)}: not found; run build-hierarchy.py {design} first")
    return json.loads(path.read_text(encoding="utf-8"))


def path(record: dict) -> str:
    """A block's instances from the top level down, as a symbol's tail: X1_X2."""
    return "_".join(record["path"])


def reference(design: str, name: str, records: dict) -> Network:
    """Block `name` as the level below builds it."""
    record = records[name]
    defs = {d.name: d for d in read_subckts(RESULTS / design / record["made_of_netlist"])}
    net = Network(f"{name}, as level {record['level'] - 1} builds it")
    for part in record["made_of"]:
        if "element" in part:  # a passive the level below has on its own, within the block
            line = part["element"]
            net.add(Line(line[0], line[1:3], line[3:]), line[1:3], path(record))
            continue
        sub = defs[part["subckt"]]
        node = {p.lower(): n for p, n in zip(sub.ports, part["nodes"])}
        tail = path(records[part["subckt"]]) if record["level"] > 1 else ""  # level 0's own
        for e in sub.elements:
            net.add(e, [node.get(n.lower(), f"{part['instance']}.{n}") for n in e.nodes],
                    tail)
    return net


def model(design: str, name: str, record: dict) -> Network:
    """Block `name`'s own elements, its ports on GND where the level below has them."""
    defs = {d.name: d for d in read_subckts(RESULTS / design / record["netlist"])}
    if name not in defs:
        raise SystemExit(f"{record['netlist']}: no .subckt {name}")
    on_gnd = {p.lower() for p, n in record["ports"].items() if n.lower() in GROUND}
    net = Network(name)
    for e in defs[name].elements:
        net.add(e, [GND if n.lower() in on_gnd else n for n in e.nodes], path(record))
    return net


def derive(design: str, name: str) -> Derivation:
    """Solve block `name`'s elements from the level below it."""
    records = hierarchy_of(design)[MODE]["blocks"]
    if name not in records:
        raise SystemExit(f"{name}: no such block; {shown(RESULTS / design / HIERARCHY)} has "
                         f"{', '.join(records)}")
    record = records[name]
    below = reference(design, name, records)
    own = model(design, name, record)
    signal = [(p, n) for p, n in record["ports"].items() if n.lower() not in GROUND]
    for p, n in signal:
        if n.lower() not in below.nodes:
            raise SystemExit(f"{name}: its port {p} is on {n}, which nothing at level "
                             f"{record['level'] - 1} connects to")
        if p.lower() not in own.nodes:
            raise SystemExit(f"{name}: none of its elements connects to its port {p}")

    unknowns = {e.symbol: sympy.Dummy(e.symbol) for e in own.elements}
    y_r, j_r = port_equations(below, [n.lower() for _, n in signal])
    y_m, j_m = port_equations(own, [p.lower() for p, _ in signal], unknowns.__getitem__)

    # The drives: vd for a differential input, every other port's own voltage.
    pair = [p for p in record.get("differential_inputs", []) if p in dict(signal)]
    voltage, drives = {}, []
    if len(pair) == 2:
        voltage[pair[0]], voltage[pair[1]] = vd / 2, -vd / 2
        drives.append(vd)
    for p, _ in signal:
        if p not in voltage:
            voltage[p] = sympy.Symbol(f"v({p})")
            drives.append(voltage[p])
    T = sympy.Matrix([[sympy.diff(voltage[p], d) for d in drives] for p, _ in signal])
    c_r, c_m = (y_r * T).applyfunc(sympy.cancel), (y_m * T).applyfunc(sympy.cancel)

    # The conditions, in the order they are kept in when they contradict each other.
    conditions = []
    for k, (p, _) in enumerate(signal):
        for i, d in enumerate(drives):
            role = 0 if T[k, i] != 0 else (1 if p in pair else 2)
            for order in (0, 1):
                conditions.append(((order, role),
                                   f"i({p}) per {d}, {('value', 'slope')[order]} at s = 0",
                                   at_zero(c_m[k, i], order), at_zero(c_r[k, i], order)))
        conditions.append(((0, 0), f"J({p}) at s = 0", at_zero(j_m[k], 0), at_zero(j_r[k], 0)))

    # A port left open, matched as the node it stands for one level down, with every
    # port shorted -- after every condition at the ports the block is wired by.
    for o, there in record.get("open", {}).items():
        if not there or there.lower() not in below.nodes or o.lower() not in own.nodes:
            continue
        names = [*(p for p, _ in signal), o]
        y_ro, _ = port_equations(below, [*(n.lower() for _, n in signal), there.lower()])
        y_mo, _ = port_equations(own, [p.lower() for p in names], unknowns.__getitem__)
        last = len(names) - 1
        for a, b in [(last, k) for k in range(len(names))] + [(k, last) for k in range(last)]:
            for order in (0, 1):
                conditions.append(((2 + order, 0 if a == b else 1),
                                   f"{o} as {there}: i({names[a]}) per v({names[b]}), "
                                   f"{('value', 'slope')[order]} at s = 0",
                                   at_zero(y_mo[a, b], order), at_zero(y_ro[a, b], order)))
    conditions.sort(key=lambda c: c[0])

    symbols = set(unknowns.values())
    equations, missing = [], []
    for _, label, m, t in conditions:
        if m.free_symbols & symbols:
            equations.append((label, sympy.Eq(m, t)))
        elif sympy.cancel(m - t) != 0:
            missing.append(f"{label}: {tidy(t)}")
    used = [x for x in unknowns.values() if any(eq.has(x) for _, eq in equations)]

    def solve(eqs: list) -> list[dict]:
        return sympy.solve([eq for _, eq in eqs], used, dict=True)

    solutions, unmatched = solve(equations), []
    if not solutions:  # contradictory: keep each condition only if it agrees with those before
        kept = []
        for label, eq in equations:
            if solve([*kept, (label, eq)]):
                kept.append((label, eq))
            else:
                unmatched.append((label, eq))
        solutions = solve(kept)
    if len(solutions) != 1:
        raise SystemExit(f"{name}: {len(solutions)} sets of values meet the conditions:\n  "
                         + "\n  ".join(str(eq) for _, eq in equations))
    # What no condition fixes is taken as absent: 0, or an open resistor.
    kind = {e.symbol: e.kind for e in own.elements}
    free = [x for x in unknowns.values() if x not in solutions[0]]
    zeros = {x: sympy.S.Zero for x in free if kind[x.name] not in ABSENT}
    opens = [x for x in free if kind[x.name] in ABSENT]

    def settle(v: sympy.Expr) -> sympy.Expr:
        """`v` with the free elements absent: the zeros first, so no 0 * oo arises,
        then each open one as a limit."""
        v = sympy.sympify(v).xreplace(zeros)
        for x in opens:
            if v.has(x):
                v = sympy.limit(v, x, sympy.oo)
        return sympy.cancel(v)

    solution = {x: settle(v) for x, v in solutions[0].items()}
    exact = all(sympy.cancel(settle(m.xreplace(solution)) - t) == 0
                for m, t in [*zip(c_m, c_r), *zip(j_m, j_r)])
    values = {}
    for symbol in own.symbols:
        x = unknowns.get(symbol)
        values[symbol] = None if x is None else (
            tidy(solution[x]) if x in solution else zeros.get(x, sympy.oo))
    level = record["level"] - 1
    left = [f"{label}: model - level {level} = "
            f"{tidy(settle(eq.lhs.xreplace(solution)) - eq.rhs)}" for label, eq in unmatched]
    transistors = {}
    if level == 0:  # what each transistor's elements stand for
        for t in record.get("transistors", []):
            transistors[t] = {e.name: e.symbol for e in below.elements
                              if e.name.partition("_")[2] == t}
    return Derivation(name, record, signal, voltage, y_r, j_r, values,
                      [x.name for x in free], left, missing, exact, transistors)


def report(d: Derivation, verbose: bool = False) -> None:
    r = d.record
    print(f"{d.block}: level {r['level']}, in {r['netlist']}; "
          f"from level {r['level'] - 1}, in {r['made_of_netlist']}")
    grounded = [p for p, n in r["ports"].items()
                if n.lower() in GROUND and p.lower() not in GROUND]
    print("  ports   " + ", ".join(p if p == n else f"{p} = {n}" for p, n in d.signal)
          + (f"; {', '.join(grounded)} on GND" if grounded else ""))
    drive = [f"{p} = {v}" for p, v in d.voltage.items() if v.has(vd)]
    if drive:
        print(f"  drive   purely differential: {', '.join(drive)}")
    if verbose:
        names = [p for p, _ in d.signal]
        print(f"\n  level {r['level'] - 1}'s port equations, i = Y v - J:")
        for i, a in enumerate(names):
            for k, b in enumerate(names):
                print(f"    y[{a},{b}] = {in_powers_of_s(d.y[i, k])}")
        for i, a in enumerate(names):
            print(f"    J[{a}] = {in_powers_of_s(d.j[i])}")
    print()
    width = max(map(len, d.values))
    for symbol, value in d.values.items():
        why = ("   (free: no condition fixes it, so taken as absent)" if symbol in d.free else
               "   (idle: shorted, or controlled by nothing)" if value is None else "")
        print(f"  {symbol:<{width}} = {'-' if value is None else value}{why}")
    print()
    print("  exact at every frequency" if d.exact else "  matched to first order in s")
    for item in d.unmatched:
        print(f"  unmatched: {item}")
    for item in d.missing:
        print(f"  no element for {item}")


def store(design: str, d: Derivation) -> Path:
    """Put block `d`'s values into the design's equations tree, keeping the rest."""
    hierarchy = hierarchy_of(design)
    records, circuit = hierarchy[MODE]["blocks"], hierarchy[MODE]["subckt"]
    target = RESULTS / design / f"{design}_{MODE}_equations.json"
    solved: dict[str, dict] = {}
    if target.is_file():  # what earlier calls solved, for the blocks there still are
        def collect(nodes: dict) -> None:
            for node in nodes.values():
                if isinstance(node, dict) and node.get("block") in records:
                    solved[node["block"]] = node
                    collect(node.get("made_of", {}))
        collect(json.loads(target.read_text(encoding="utf-8")).get(circuit, {}))
    r = d.record
    solved[d.block] = {
        "netlist": r["netlist"], "made_of_netlist": r["made_of_netlist"], "ports": r["ports"],
        "drive": ", ".join(f"{p} = {v}" for p, v in d.voltage.items() if v.has(vd)) or None,
        "values": {k: None if v is None else str(v) for k, v in d.values.items()},
        "free": d.free, "unmatched": d.unmatched, "missing": d.missing, "exact": d.exact,
        **({"made_of": d.transistors} if d.transistors else {})}
    children: dict[str, list[str]] = {}
    for b, rec in records.items():
        children.setdefault(rec["parent"], []).append(b)

    def node(b: str) -> dict:
        """Block `b` in the tree, under its own instance name: what it is, its values,
        and what it is made of."""
        rec, done = records[b], solved.get(b, {"values": None})
        entry = {"block": b, "level": rec["level"],
                 **{k: v for k, v in done.items() if k not in ("block", "level", "made_of")}}
        if children.get(b):  # its blocks, and any passive it took in, by instance
            made = {records[c]["path"][-1]: node(c) for c in children[b]}
            made |= {p["instance"]: {"element": " ".join(p["element"]),
                                     "symbol": f"{p['instance']}_{path(rec)}"}
                     for p in rec["made_of"] if "element" in p}
        else:  # a primitive's transistors, and what each one's elements stand for
            made = done.get("made_of") or {t: None for t in rec.get("transistors", [])}
        entry["made_of"] = made
        return entry

    tree = {"design": design, "mode": MODE, "assumes": hierarchy[MODE]["assumes"],
            "naming": NAMING,
            circuit: {records[b]["path"][-1]: node(b) for b in children.get(circuit, [])}}
    return write_text(target, json.dumps(tree, indent=2) + "\n")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("design", help="the design under results/ (5t-ota)")
    parser.add_argument("block", help="one of its blocks, as hierarchy.json names them "
                                      "(diso_amplifier)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="also print the level below's port equations")
    args = parser.parse_args(argv[1:])
    d = derive(args.design, args.block)
    report(d, args.verbose)
    print(f"  wrote {shown(store(args.design, d))}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
