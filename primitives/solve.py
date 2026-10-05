"""Derive a primitive's abstract-model element values from its small-signal model.

A primitive folder (``primitives/pmos-current-mirror/``) holds three netlists:

    circuit_model.spice       the transistor-level circuit (not read here)
    small_signal_model.spice  its linear model, written by netlist-gen.py:
                              R, C, L, V, I, E, F, G, H only, every fixed
                              voltage tied to GND, and each element named
                              after the transistor it came from (C3_M2)
    abstract_model.spice      the simplified model to fill in, from the same
                              linear elements: an R and a C at each port, a C
                              and a VCCS between ports, ...

Element values written in the netlists are ignored. Every element stands for
the symbol of its own name, so each result is an expression in the small-signal
model's element names (``R1_M1``, ``G1_M2``, ``C3_M2``, ...) -- except one whose
value is written ``{name}``, which stands for the symbol ``name``. That is how
netlist-gen.py makes the mirror-image halves of a differential circuit equal
(``C1_M2 Vinn GND {C1_M1}``), and an abstract model can do the same.

Method. SymMNA builds each subcircuit's modified nodal equations A x = z, and
SymPy reduces them to the signal ports, eliminating every other node voltage
and branch current (a Schur complement). That leaves the port equations

    i = Y(s) v - J(s)

where v holds the port voltages, i the currents driven into the ports, Y(s) is
the short-circuit admittance matrix and J(s) the current the subcircuit's own
sources push into each port while every port is shorted.

The abstract elements are then solved for by matching the abstract model's port
equations to the small-signal model's, to first order in s:

    Y_ij(0) and dY_ij/ds at 0   every entry, the coupling terms included
    J_i(0)                      the DC Norton currents

The report says whether the match is exact at every frequency -- it is when the
small-signal Y(s) is itself first order in s, as when every small-signal node is
a port -- and lists any term the abstract model has no element for.

Ports are matched by name when every abstract port names a small-signal one:
in any order, leaving out any that are GND there (a virtual ground, say). A
small-signal signal port the abstract model leaves out is left open. Otherwise
ports are matched by position, as SPICE does. GND is the small-signal
reference, and the abstract ports matched to it are the abstract one.

``--write`` also saves the values, with the report's verdict and notes, to
``abstract_values.json`` beside the models, which is where merge_models.py
reads them from.

    python primitives/solve.py                                 # every primitive
    python primitives/solve.py primitives/pmos-current-mirror -v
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

try:
    import SymMNA
except ImportError:
    sys.exit(
        "SymMNA is not installed. It is a single file, not on PyPI: put SymMNA.py\n"
        "from https://github.com/Tiburonboy/SymMNA on the Python path, e.g. in\n"
        "this environment's site-packages."
    )

PRIMITIVES = Path(__file__).parent
SMALL_SIGNAL = "small_signal_model.spice"
ABSTRACT = "abstract_model.spice"
VALUES = "abstract_values.json"
GND = "gnd"  # where netlist-gen.py ties every fixed voltage (nodes are lower case here)

s = sympy.Symbol("s")  # SymMNA's Laplace variable

# Nodes each linear element connects. F and H then name the voltage source
# whose current controls them.
NODE_COUNT = {"R": 2, "C": 2, "L": 2, "V": 2, "I": 2, "E": 4, "G": 4, "F": 2, "H": 2}


@dataclass
class Element:
    name: str          # as written
    nodes: list[str]   # lower case; SPICE node names are case-insensitive
    control: str = ""  # F, H: the voltage source carrying the controlling current
    value: str = ""    # the field after the nodes, as written

    @property
    def kind(self) -> str:
        return self.name[0].upper()

    @property
    def symbol(self) -> str:
        """The symbol it stands for: its name, or the one its value names (``{C1_M1}``)."""
        named = re.fullmatch(r"\{([A-Za-z_]\w*)\}", self.value)
        return named.group(1) if named else self.name


@dataclass
class Subckt:
    name: str
    ports: list[str]                 # lower case, in .subckt order
    header: str                      # the .subckt line as written
    elements: list[Element] = field(default_factory=list)

    @property
    def nodes(self) -> set[str]:
        return {n for e in self.elements for n in e.nodes}


@dataclass
class Derivation:
    folder: Path
    small_signal: Subckt
    abstract: Subckt
    matched: str                   # how the ports were matched: "by name" / "by position"
    ports: list[tuple[str, str]]   # (abstract port, small-signal node), in order
    y: sympy.Matrix                # small-signal Y(s) at those ports
    j: sympy.Matrix                # small-signal Norton currents J(s)
    values: dict[str, sympy.Expr]  # abstract element -> its expression
    exact: bool                    # abstract Y(s), J(s) equal the small-signal ones
    notes: list[str]


def read_subckt(path: Path) -> Subckt:
    """The one ``.subckt`` in a netlist."""
    lines: list[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split(";")[0].strip()
        if line.startswith("+") and lines:
            lines[-1] += " " + line[1:]
        elif line and not line.startswith("*"):
            lines.append(line)

    found: list[Subckt] = []
    inside = False
    for line in lines:
        tokens = line.split()
        word = tokens[0].lower()
        if word == ".subckt":
            ports = []
            for token in tokens[2:]:
                if token.lower() == "params:" or "=" in token:
                    break
                ports.append(token.lower())
            found.append(Subckt(tokens[1], ports, line))
            inside = True
        elif word == ".ends":
            inside = False
        elif inside and not word.startswith("."):
            name, kind = tokens[0], tokens[0][0].upper()
            if kind not in NODE_COUNT:
                raise SystemExit(f"{path}: {name} is not a linear element "
                                 f"(allowed: {', '.join(NODE_COUNT)})")
            if not name.isidentifier():
                raise SystemExit(f"{path}: {name} cannot be a symbol name")
            count = NODE_COUNT[kind] + (kind in "FH")
            if len(tokens) < 1 + count:
                raise SystemExit(f"{path}: {name} needs {count} node/source fields")
            nodes = [t.lower() for t in tokens[1:1 + NODE_COUNT[kind]]]
            control = tokens[count] if kind in "FH" else ""
            value = tokens[1 + count] if len(tokens) > 1 + count else ""
            found[-1].elements.append(Element(name, nodes, control, value))

    if len(found) != 1:
        raise SystemExit(f"{path}: expected one .subckt, found {len(found)}")
    return found[0]


def symmna_symbol(name: str) -> sympy.Symbol:
    """The symbol SymMNA makes for an element.

    It capitalizes every netlist line, lower-cases controlled-source gains and
    renames E to Ea (``E`` is Euler's number in SymPy): ``G1_M2 -> g1_m2``.
    """
    name = name.capitalize()
    if name[0] == "E":
        name = "Ea" + name[1:]
    return sympy.Symbol(name.lower() if name[0] in "EFGH" else name)


def port_equations(ckt: Subckt, ground: set[str], ports: list[str],
                   symbol: Callable[[str], sympy.Symbol] = sympy.Symbol,
                   ) -> tuple[sympy.Matrix, sympy.Matrix]:
    """``(Y(s), J(s))`` of ``i = Y v - J`` at `ports`, every node in `ground` the reference.

    `symbol` gives the symbol an element stands for, from its name.
    """
    # SymMNA wants integer nodes numbered 0..N, 0 being the reference, and a
    # number on every line; the value itself never enters the symbolic matrices.
    index = dict.fromkeys(ground, 0)
    for node in (n for e in ckt.elements for n in e.nodes):
        index.setdefault(node, max(index.values()) + 1)
    lines = [" ".join([e.name, *(str(index[n]) for n in e.nodes),
                       *([e.control] if e.control else []), "1"])
             for e in ckt.elements]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # pandas deprecations raised inside SymMNA
        _, _, _, A, X, Z = SymMNA.smna("\n".join(lines) + "\n")
    Z = sympy.Matrix(Z)

    rename = {}
    for e in ckt.elements:
        key = symmna_symbol(e.name)
        if key in rename:
            raise SystemExit(f".subckt {ckt.name}: two elements both become {key} in SymMNA")
        rename[key] = symbol(e.symbol)
    stray = (A.free_symbols | Z.free_symbols) - set(rename) - {s}
    if stray:
        raise SystemExit(f".subckt {ckt.name}: SymMNA produced unexpected symbols {stray}")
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
            raise SystemExit(f".subckt {ckt.name}: singular network (a floating node?)")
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


def derive(folder: Path) -> Derivation:
    """Solve a primitive's two models and match their port equations."""
    folder = Path(folder)
    small_signal = read_subckt(folder / SMALL_SIGNAL)
    abstract = read_subckt(folder / ABSTRACT)
    if GND not in small_signal.nodes:
        raise SystemExit(f"{folder / SMALL_SIGNAL}: no GND node. netlist-gen.py ties "
                         f"every fixed voltage there; regenerate the model")

    # Match ports by name if the abstract ones all name small-signal ones, by
    # position otherwise. Those on GND in the small-signal model are the
    # abstract reference; the others are the signal ports.
    if set(abstract.ports) <= set(small_signal.ports):
        matched, pairs = "by name", [(p, p) for p in abstract.ports]
    elif len(abstract.ports) == len(small_signal.ports):
        matched, pairs = "by position", list(zip(abstract.ports, small_signal.ports))
    else:
        raise SystemExit(f"{folder}: the ports of .subckt {abstract.name} neither name "
                         f"ports of .subckt {small_signal.name} nor line up with them")
    ground = {a for a, n in pairs if n == GND} | {"0", GND}
    ports = [(a, n) for a, n in pairs if n != GND]
    left_open = [n for n in dict.fromkeys(small_signal.ports)
                 if n != GND and n not in {m for _, m in ports}]
    for a, n in ports:
        if n not in small_signal.nodes:
            raise SystemExit(f"{folder}: port {n} of .subckt {small_signal.name} "
                             f"connects to no element")
        if a not in abstract.nodes:
            raise SystemExit(f"{folder}: port {a} of .subckt {abstract.name} "
                             f"connects to no element")

    unknowns = {e.symbol: sympy.Dummy(e.symbol) for e in abstract.elements}
    y_t, j_t = port_equations(small_signal, {GND}, [n for _, n in ports])
    y_m, j_m = port_equations(abstract, ground, [a for a, _ in ports], unknowns.__getitem__)

    # Every Y entry is matched on its value and its slope at s = 0, every J
    # entry on its DC value. A condition with no abstract element in it either
    # holds already or is a term the abstract model has nothing to stand for.
    names = [a for a, _ in ports]
    entries = [(f"y[{a},{b}]", y_m[i, k], y_t[i, k])
               for i, a in enumerate(names) for k, b in enumerate(names)]
    conditions = [(f"{label}(0)", at_zero(m, 0), at_zero(t, 0)) for label, m, t in entries]
    conditions += [(f"{label}'(0)", at_zero(m, 1), at_zero(t, 1)) for label, m, t in entries]
    conditions += [(f"J[{a}](0)", at_zero(j_m[i], 0), at_zero(j_t[i], 0))
                   for i, a in enumerate(names)]
    symbols = set(unknowns.values())
    equations, missing = [], []
    for label, m, t in conditions:
        if m.free_symbols & symbols:
            equations.append(sympy.Eq(m, t))
        elif sympy.cancel(m - t) != 0:
            missing.append(f"{label} = {tidy(t)}")

    unused = [name for name, x in unknowns.items() if not any(eq.has(x) for eq in equations)]
    if unused:
        raise SystemExit(f"{folder}: {', '.join(unused)} never "
                         f"{'enters' if len(unused) == 1 else 'enter'} the port "
                         f"equations (both ends on the reference?)")
    solutions = sympy.solve(equations, list(symbols), dict=True)
    if len(solutions) != 1 or set(solutions[0]) != symbols:
        raise SystemExit(f"{folder}: no unique set of abstract values matches\n  "
                         + "\n  ".join(str(eq) for eq in equations))
    solution = solutions[0]
    values = {name: tidy(solution[x]) for name, x in unknowns.items()}
    exact = all(sympy.cancel(m.xreplace(solution) - t) == 0
                for m, t in [*zip(y_m, y_t), *zip(j_m, j_t)])

    notes = []
    if left_open:
        notes.append(f"{', '.join(left_open)} of .subckt {small_signal.name} "
                     f"{'is' if len(left_open) == 1 else 'are'} not in the abstract "
                     f"model, so left open")
    if missing:
        notes.append("the abstract model has no element for " + ", ".join(missing))
    currents = list(dict.fromkeys(e.symbol for e in abstract.elements if e.kind == "I"))
    if currents and not any(e.kind in "VI" for e in small_signal.elements):
        notes.append(f"the small-signal model has no independent sources, so "
                     f"{', '.join(currents)} {'is' if len(currents) == 1 else 'are'} 0")
    return Derivation(folder, small_signal, abstract, matched, ports, y_t, j_t,
                      values, exact, notes)


def report(d: Derivation, verbose: bool = False) -> None:
    print(d.folder.name)
    print(f"  small-signal  {d.small_signal.header}")
    print(f"  abstract      {d.abstract.header}")
    print("  ports         " + ", ".join(a if a == n else f"{a} = {n}" for a, n in d.ports)
          + f"  ({d.matched}, reference GND)")
    if verbose:
        names = [a for a, _ in d.ports]
        print("\n  small-signal port equations, i = Y v - J:")
        for i, a in enumerate(names):
            for k, b in enumerate(names):
                print(f"    y[{a},{b}] = {in_powers_of_s(d.y[i, k])}")
        for i, a in enumerate(names):
            print(f"    J[{a}] = {in_powers_of_s(d.j[i])}")
    print()
    width = max(map(len, d.values))
    for name, value in d.values.items():
        print(f"  {name:<{width}} = {value}")
    print()
    print("  exact at every frequency" if d.exact
          else "  matched to first order in s: a low-frequency fit")
    for note in d.notes:
        print(f"  note: {note}")
    print()


def write_values(d: Derivation) -> Path:
    """Save the derived values beside the models, for merge_models.py."""
    record = {
        "small_signal_model": SMALL_SIGNAL,
        "abstract_model": ABSTRACT,
        "ports": dict(d.ports),
        "exact": d.exact,
        "notes": d.notes,
        "values": {name: str(value) for name, value in d.values.items()},
    }
    return write_text(d.folder / VALUES, json.dumps(record, indent=2) + "\n")


def primitive(arg: str) -> Path:
    """A primitive folder, given by path or by name (``nmos-diff-pair``)."""
    path = Path(arg)
    if not path.is_dir() and (PRIMITIVES / arg).is_dir():
        path = PRIMITIVES / arg
    for name in (SMALL_SIGNAL, ABSTRACT):
        if not (path / name).is_file():
            raise SystemExit(f"{path}: no {name}")
    return path


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folders", nargs="*", type=primitive,
                        help="primitive folders or names (default: every one here)")
    parser.add_argument("-v", "--verbose", action="store_true",
                        help="also print the small-signal port equations")
    parser.add_argument("-w", "--write", action="store_true",
                        help=f"also save the values to <folder>/{VALUES}")
    args = parser.parse_args(argv[1:])

    folders = args.folders or sorted(
        p.parent for p in PRIMITIVES.glob(f"*/{SMALL_SIGNAL}")
        if (p.parent / ABSTRACT).is_file())
    if not folders:
        raise SystemExit(f"no primitive folders found in {PRIMITIVES}")
    for folder in folders:
        d = derive(folder)
        report(d, args.verbose)
        if args.write:
            print(f"  wrote {write_values(d)}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
