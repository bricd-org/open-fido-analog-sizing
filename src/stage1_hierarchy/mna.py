"""Symbolic MNA, shared by mna-solve.py and tf-solve.py: networks of R, C, L and G elements,
reduced to their port equations by SymMNA and SymPy."""

from __future__ import annotations

import json
import re
import sys
import warnings
from dataclasses import dataclass, field
from typing import Callable

import sympy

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
LINEAR = "RCLG"
TWIN = re.compile(r"\{([A-Za-z_]\w*)\}")  # a value naming the symbol it stands for

s = sympy.Symbol("s")  # SymMNA's Laplace variable


@dataclass
class Element:
    name: str          # unique in its network; its first letter is its kind
    nodes: list[str]   # lower case
    symbol: str        # the symbol it stands for

    @property
    def kind(self) -> str:
        return self.name[0].upper()


@dataclass
class Network:
    name: str
    elements: list[Element] = field(default_factory=list)
    symbols: list[str] = field(default_factory=list)  # every element's, in order

    @property
    def nodes(self) -> set[str]:
        return {n for e in self.elements for n in e.nodes}

    def add(self, line: Line, nodes: list[str], within: str = "") -> None:
        """Add an element on `nodes`, standing for <name>_<within>, or the {symbol} it names."""
        if line.name[0].upper() not in LINEAR:
            raise SystemExit(f"{self.name}: {line.name} is not an R, C, L or G element")
        tail = f"_{within}" if within else ""
        named = TWIN.fullmatch(line.rest[0]) if line.rest else None
        symbol = (named.group(1) if named else line.name) + tail
        self.symbols.append(symbol)
        nodes = [GND if n.lower() in GROUND else n.lower() for n in nodes]
        a, b, *control = nodes
        if a == b or (control and control[0] == control[1]):
            return  # shorted end to end, or controlled by nothing: it has nothing to do
        self.elements.append(Element(line.name + tail, nodes, symbol))


def symmna_symbol(name: str) -> sympy.Symbol:
    """The symbol SymMNA makes for an element: ``C1_M2 -> C1_m2``, ``G1_M2 -> g1_m2``."""
    name = name.capitalize()
    return sympy.Symbol(name.lower() if name[0] == "G" else name)


def port_equations(net: Network, ports: list[str],
                   symbol: Callable[[str], sympy.Symbol] = sympy.Symbol) -> sympy.Matrix:
    """``Y(s)`` of ``i = Y v`` at `ports`, GND the reference.

    `symbol` gives the symbol an element stands for, from its name.
    """
    # SymMNA wants nodes numbered 0..N (0 the reference) and a value it then ignores.
    index = {GND: 0}
    for node in (n for e in net.elements for n in e.nodes):
        index.setdefault(node, max(index.values()) + 1)
    lines = [" ".join([e.name, *(str(index[n]) for n in e.nodes), "1"])
             for e in net.elements]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # pandas deprecations raised inside SymMNA
        _, _, _, A, X, _ = SymMNA.smna("\n".join(lines) + "\n")

    rename = {}
    for e in net.elements:
        key = symmna_symbol(e.name)
        if key in rename:
            raise SystemExit(f"{net.name}: two elements both become {key} in SymMNA")
        rename[key] = symbol(e.symbol)
    stray = A.free_symbols - set(rename) - {s}
    if stray:
        raise SystemExit(f"{net.name}: SymMNA produced unexpected symbols {stray}")
    A = A.xreplace(rename)

    # Y = A_pp - A_pq A_qq^-1 A_qp, through the adjugate: one flat fraction per entry.
    p = [X.index(sympy.Symbol(f"v{index[port]}")) for port in ports]
    q = [k for k in range(len(X)) if k not in p]
    y = A.extract(p, p)
    if q:
        det = A.extract(q, q).det(method="berkowitz")
        if sympy.cancel(det) == 0:
            raise SystemExit(f"{net.name}: singular network (a floating node?)")
        y -= A.extract(p, q) * A.extract(q, q).adjugate(method="berkowitz") \
            * A.extract(q, p) / det
    return y.applyfunc(sympy.cancel)


def tidy(expr: sympy.Expr) -> sympy.Expr:
    """The shortest of a few equivalent forms of `expr`."""
    expr = sympy.cancel(expr)
    forms = [expr, sympy.factor(expr), sympy.simplify(expr)]
    # As a polynomial in each symbol in turn, pulling a lone term out of a fraction.
    forms += [sympy.apart(expr, x) for x in sorted(expr.free_symbols, key=str)]
    return min(forms, key=sympy.count_ops)


def hierarchy_of(design: str) -> dict:
    """The design's hierarchy.json, as build-hierarchy.py wrote it."""
    path = RESULTS / design / HIERARCHY
    if not path.is_file():
        raise SystemExit(f"{shown(path)}: not found; run build-hierarchy.py {design} first")
    return json.loads(path.read_text(encoding="utf-8"))


def path(record: dict) -> str:
    """A block's instances from the top level down, as a symbol's tail: X1_X2."""
    return "_".join(record["path"])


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
