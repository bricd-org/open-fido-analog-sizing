"""Generate a primitive's small-signal model from its circuit model.

Reads ``<primitive>/circuit_model.spice`` and the transistor template
``primitives/MOSFET-ssm.spice``, and writes ``<primitive>/small_signal_model.spice``
for ``solve.py``, in three steps:

1. Every transistor (an ``M`` line: D G S B, then the model) is replaced by a
   copy of the template, whose ports are matched to the transistor's terminals
   by name. Each copied element is renamed ``<element>_<transistor>``, so ``C3``
   of ``M2`` becomes ``C3_M2``, and a comment above each copy repeats the
   transistor line it replaced.
2. Fixed voltages become small-signal ground. Supply rails (nodes named VDD,
   VSS, ...; see ``--rails``) are tied to ``GND``, and every independent DC
   voltage source is short-circuited, merging its two nodes -- into GND when
   either of them is a rail.
3. Elements left with nothing to do are removed: two-terminal elements whose
   ends now sit on one node (a capacitor shorted end to end), and VCCSs whose
   controlling nodes are one node (zero control voltage) or whose output is.

Ports that end up on one node -- every rail and virtual ground lands on GND --
are listed once, so the small-signal ports need not line up by position with
the circuit's; ``solve.py`` matches them by name.

A differential circuit gets two more rules. Its ports pair up by name -- the
same name ending in p and in n, like ``Vinp``/``Vinn`` -- and when swapping
every pair maps the whole circuit onto itself:

- the nodes the swap leaves in place, such as the pair's common source, are
  virtual grounds in differential mode, so step 2 ties them to GND as well;
- mirror-image elements are equal: the first of each pair keeps its symbols
  and its twin takes them as its value, so ``C1_M2 Vinn GND {C1_M1}`` is the
  same symbol as ``C1_M1`` to ``solve.py``.

Independent current sources are kept: ``solve.py`` carries them through to the
abstract model's I elements.

    python primitives/netlist-gen.py                    # every primitive
    python primitives/netlist-gen.py nmos-diff-pair     # one, by name or path
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

from analog_sizing.fsutil import write_text

PRIMITIVES = Path(__file__).parent
CIRCUIT = "circuit_model.spice"
SMALL_SIGNAL = "small_signal_model.spice"
TEMPLATE = PRIMITIVES / "MOSFET-ssm.spice"

GND = "GND"
GROUND = {"0", "gnd"}  # SPICE's own names for ground: always ground
RAILS = ["VDD", "VSS", "VCC", "VEE", "AVDD", "AVSS", "DVDD", "DVSS"]

# Nodes each element connects. Whatever follows them (values, a model name,
# parameters, an F/H controlling source) is carried along untouched.
NODE_COUNT = {"M": 4, "R": 2, "C": 2, "L": 2, "V": 2, "I": 2, "E": 4, "G": 4, "F": 2, "H": 2}
MOSFET = ("d", "g", "s", "b")  # an M line's terminals, in SPICE order

# A voltage source carrying any of these is a signal, not a fixed voltage.
SIGNAL = re.compile(r"(?i)(ac|sin|pulse|pwl|exp|sffm|am)\b")


@dataclass
class Element:
    name: str
    nodes: list[str]                               # as written
    rest: list[str] = field(default_factory=list)  # everything after the nodes
    origin: str = ""                               # the transistor line it came from

    @property
    def kind(self) -> str:
        return self.name[0].upper()

    def line(self) -> str:
        return " ".join([self.name, *self.nodes, *self.rest])


@dataclass
class Subckt:
    name: str
    ports: list[str]
    elements: list[Element] = field(default_factory=list)


@dataclass
class Symmetry:
    """A differential circuit's mirror symmetry: swapping its p and n ports."""
    pairs: list[tuple[str, str]]                        # (p, n) ports, as written
    node: dict[str, str] = field(default_factory=dict)  # lower-case node -> its mirror
    twin: dict[str, str] = field(default_factory=dict)  # element -> the one it equals
    unmatched: list[str] = field(default_factory=list)  # elements with no mirror image

    @property
    def found(self) -> bool:
        return bool(self.pairs) and not self.unmatched

    @property
    def axis(self) -> set[str]:
        """The nodes the swap leaves in place: virtual grounds in differential mode."""
        return {n for n, m in self.node.items() if n == m} if self.found else set()


def read_subckt(path: Path) -> Subckt:
    """The one ``.subckt`` in a netlist, keeping spelling and values."""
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
                ports.append(token)
            found.append(Subckt(tokens[1], ports))
            inside = True
        elif word == ".ends":
            inside = False
        elif inside and not word.startswith("."):
            name, kind = tokens[0], tokens[0][0].upper()
            if kind not in NODE_COUNT:
                raise SystemExit(f"{path}: {name}: unsupported element "
                                 f"(allowed: {', '.join(NODE_COUNT)})")
            count = NODE_COUNT[kind]
            if len(tokens) < 1 + count + (kind in "FH"):
                raise SystemExit(f"{path}: {name}: too few fields")
            found[-1].elements.append(Element(name, tokens[1:1 + count], tokens[1 + count:]))

    if len(found) != 1:
        raise SystemExit(f"{path}: expected one .subckt, found {len(found)}")
    return found[0]


def signature(e: Element) -> tuple[str, list[str]]:
    """What a mirror image must share: the kind, model and values, in any order."""
    rest = e.rest[1:] if e.kind in "FH" else e.rest  # minus the controlling source
    return e.kind, sorted(t.lower() for t in rest)


def mirror_nodes(e: Element, f: Element, node: dict[str, str]) -> dict[str, str] | None:
    """The new node pairings that make `f` the mirror image of `e`, or None."""
    if signature(e) != signature(f):
        return None
    # A two-terminal passive is the same element either way round.
    for target in ([f.nodes, f.nodes[::-1]] if e.kind in "RCL" else [f.nodes]):
        extra: dict[str, str] = {}
        for a, b in zip((n.lower() for n in e.nodes), (n.lower() for n in target)):
            image = node.get(a, extra.get(a))
            if image is None and b not in node and b not in extra:
                extra[a], extra[b] = b, a  # an internal node, seen for the first time
            elif image != b:
                break
        else:
            return extra
    return None


def find_symmetry(circuit: Subckt) -> Symmetry:
    """Pair the p and n ports, then find every element's mirror image."""
    names = {p.lower(): p for p in circuit.ports}
    pairs = [(p, names[p.lower()[:-1] + "n"]) for p in circuit.ports
             if p.lower().endswith("p") and p.lower()[:-1] + "n" in names]
    sym = Symmetry(pairs)
    if not pairs:
        return sym
    sym.node = {p: p for p in names}
    for p, n in pairs:
        sym.node[p.lower()], sym.node[n.lower()] = n.lower(), p.lower()

    # Place one element at a time: one whose image is certain (its nodes already
    # paired) or the only candidate, which pairs up its internal nodes.
    mirror: list[tuple[Element, Element]] = []
    unmatched = list(circuit.elements)
    placed = True
    while unmatched and placed:
        placed = False
        for e in unmatched:
            options = [(f, extra) for f in unmatched
                       if (extra := mirror_nodes(e, f, sym.node)) is not None]
            certain = [o for o in options if not o[1]]
            if certain or len(options) == 1:
                f, extra = (certain or options)[0]
                sym.node.update(extra)
                mirror.append((e, f))
                unmatched = [u for u in unmatched if u is not e and u is not f]
                placed = True
                break
    sym.unmatched = [e.name for e in unmatched]

    # The first of each pair, in circuit order, keeps its values.
    order = {id(e): i for i, e in enumerate(circuit.elements)}
    for e, f in mirror:
        if e is not f:
            first, second = sorted((e, f), key=lambda x: order[id(x)])
            sym.twin[second.name] = first.name
    return sym


def copied_node(node: str, connect: dict[str, str], owner: str) -> str:
    """Where a template node lands in the copy made for transistor `owner`."""
    key = node.lower()
    if key in connect:
        return connect[key]        # a port: the transistor's terminal
    if key in GROUND:
        return node
    return f"{node}_{owner}"       # internal to the template: one per copy


def as_twin(kind: str, rest: list[str], symbol: str) -> list[str]:
    """`rest` with the value replaced by ``{symbol}``, the symbol it stands for."""
    return [*rest[:1], f"{{{symbol}}}"] if kind in "FH" else [f"{{{symbol}}}"]


def expand(circuit: Subckt, template: Subckt, path: Path,
           twin: dict[str, str]) -> list[Element]:
    """Step 1: every transistor replaced by a renamed copy of the template.

    An element in `twin` takes the values of the element it names, a
    transistor's copies those of the other transistor's copies.
    """
    terminals = [p.lower() for p in template.ports]
    if not set(terminals) <= set(MOSFET) or len(set(terminals)) != len(terminals):
        raise SystemExit(f"{path}: the template's ports must be named D, G, S and B "
                         f"(any order), not {' '.join(template.ports)}")
    if any(t.kind == "M" for t in template.elements):
        raise SystemExit(f"{path}: the template cannot hold a transistor itself")

    elements = []
    for e in circuit.elements:
        first = twin.get(e.name)
        if e.kind != "M":
            # Independent sources keep their own values: a mirrored pair of
            # them is not one equal source.
            if first and e.kind not in "VI":
                e = Element(e.name, e.nodes, as_twin(e.kind, e.rest, first))
            elements.append(e)
            continue
        connect = {t: n for t, n in zip(MOSFET, e.nodes) if t in terminals}
        origin = e.line() + (f"  (mirror image of {first}: same values)" if first else "")
        for t in template.elements:
            rest = [f"{t.rest[0]}_{e.name}", *t.rest[1:]] if t.kind in "FH" else t.rest
            if first:
                rest = as_twin(t.kind, rest, f"{t.name}_{first}")
            nodes = [copied_node(n, connect, e.name) for n in t.nodes]
            elements.append(Element(f"{t.name}_{e.name}", nodes, list(rest), origin))

    names = [e.name.lower() for e in elements]
    clashes = sorted({e.name for e in elements if names.count(e.name.lower()) > 1})
    if clashes:
        raise SystemExit(f"{circuit.name}: generated names clash with the circuit's: "
                         f"{', '.join(clashes)}")
    return elements


def ground_fixed(ports: list[str], elements: list[Element], rails: set[str],
                 virtual: set[str]) -> tuple[list[str], list[Element], list[str]]:
    """Step 2: rails and virtual grounds tied to GND, fixed voltage sources shorted."""
    parent: dict[str, str] = {}  # union-find over lower-case node names

    def find(n: str) -> str:
        n = n.lower()
        while parent.get(n, n) != n:
            n = parent[n]
        return n

    kept, notes = [], []
    for e in elements:
        if e.kind == "V" and not any(SIGNAL.match(t) for t in e.rest):
            parent[find(e.nodes[0])] = find(e.nodes[1])
            notes.append(f"{e.name} shorted")
        else:
            kept.append(e)

    # Ports come first, so a merged node keeps the name of a port in it.
    spelling: dict[str, str] = {}
    for n in [*ports, *(n for e in elements for n in e.nodes)]:
        spelling.setdefault(n.lower(), n)
    groups: dict[str, list[str]] = {}
    for n in spelling:
        groups.setdefault(find(n), []).append(n)
    name = {}
    for members in groups.values():
        grounded = any(m in rails or m in GROUND or m in virtual for m in members)
        merged = GND if grounded else spelling[members[0]]
        for m in members:
            name[m] = merged
            if spelling[m] != merged:
                why = " (virtual ground)" if m in virtual else ""
                notes.append(f"{spelling[m]} -> {merged}{why}")

    kept = [Element(e.name, [name[n.lower()] for n in e.nodes], e.rest, e.origin)
            for e in kept]
    return [name[p.lower()] for p in ports], kept, notes


def prune(elements: list[Element]) -> tuple[list[Element], list[str]]:
    """Step 3: drop elements that can no longer do anything."""
    kept, notes = [], []
    for e in elements:
        a, b, *control = (n.lower() for n in e.nodes)
        if e.kind in "RCLIFG" and a == b:
            notes.append(f"{e.name} (both ends on {e.nodes[0]})")
        elif e.kind == "G" and control[0] == control[1]:
            notes.append(f"{e.name} (controlled by {e.nodes[2]} to itself)")
        else:
            kept.append(e)
    return kept, notes


def generate(folder: Path, template_path: Path, rails: set[str]) -> Path:
    """Write ``<folder>/small_signal_model.spice``; return its path."""
    circuit = read_subckt(folder / CIRCUIT)
    template = read_subckt(template_path)
    sym = find_symmetry(circuit)
    virtual = sym.axis - rails - GROUND

    elements = expand(circuit, template, template_path, sym.twin if sym.found else {})
    ports, elements, grounded = ground_fixed(circuit.ports, elements, rails, virtual)
    elements, removed = prune(elements)

    # One entry per node: ports merged onto the same one (VSS and a virtual
    # ground, both on GND) collapse into the first of them.
    merged: dict[str, list[str]] = {}
    for original, port in zip(circuit.ports, ports):
        merged.setdefault(port, []).append(original)
    ports = list(merged)
    shared = [f"{port} = {', '.join(names)}" for port, names in merged.items() if len(names) > 1]

    pairs = ", ".join(f"{p}/{n}" for p, n in sym.pairs)
    lines = [f"* Small-signal model of .subckt {circuit.name} in {CIRCUIT}, written by",
             f"* netlist-gen.py from {template_path.name}. Regenerate it; do not edit it."]
    if sym.found:
        lines += [f"* Differential mode: the circuit is symmetric in {pairs}, so the",
                  "* nodes on its axis are virtual grounds and mirror images are equal."]
    lines.append(f".subckt ssm {' '.join(ports)}")
    origin = ""
    for e in elements:
        if e.origin and e.origin != origin:
            lines.append(f"* {e.origin}")
        origin = e.origin
        lines.append(e.line())
    lines.append(".ends ssm")
    out = write_text(folder / SMALL_SIGNAL, "\n".join(lines) + "\n")

    transistors = [e.name for e in circuit.elements if e.kind == "M"]
    print(f"{folder.name}: {CIRCUIT} -> {SMALL_SIGNAL}")
    if sym.found:
        twins = ", ".join(f"{second} = {first}" for second, first in sym.twin.items())
        print(f"  symmetric    {pairs}: {twins or 'no twins'}")
    elif sym.pairs:
        print(f"  symmetric    no: {pairs} pair up, but "
              f"{', '.join(sym.unmatched)} have no mirror image")
    print(f"  1. replaced  {', '.join(transistors) or 'no transistors'}")
    print(f"  2. fixed     {', '.join(grounded) or 'nothing'}")
    print(f"  3. removed   {', '.join(removed) or 'nothing'}")
    print(f"  ports        {' '.join(ports)}" + (f"  ({'; '.join(shared)})" if shared else ""))
    print(f"  wrote {out} ({len(elements)} elements)")
    return out


def primitive(arg: str) -> Path:
    """A primitive folder, given by path or by name (``nmos-diff-pair``)."""
    path = Path(arg)
    if not path.is_dir() and (PRIMITIVES / arg).is_dir():
        path = PRIMITIVES / arg
    if not (path / CIRCUIT).is_file():
        raise SystemExit(f"{path}: no {CIRCUIT}")
    return path


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("folders", nargs="*", type=primitive,
                        help="primitive folders or names (default: every one here)")
    parser.add_argument("--template", type=Path, default=TEMPLATE,
                        help="transistor small-signal template (default: %(default)s)")
    parser.add_argument("--rails", type=lambda v: v.split(","), default=RAILS,
                        metavar="VDD,VSS,...",
                        help="nodes held at a fixed voltage, tied to GND; 0 and GND "
                             "always are (default: %(default)s)")
    args = parser.parse_args(argv[1:])

    folders = args.folders or sorted(p.parent for p in PRIMITIVES.glob(f"*/{CIRCUIT}"))
    if not folders:
        raise SystemExit(f"no primitive folders found in {PRIMITIVES}")
    rails = {r.lower() for r in args.rails}
    for folder in folders:
        generate(folder, args.template, rails)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
