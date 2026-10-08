"""Stage 1, step 2: each primitive's small-signal model, in differential mode.

    python src/stage1_hierarchy/netlist-gen.py 5t-ota    # every primitive the design uses

Writes results/<design>/primitive-models/<primitive>_DM.spice from the primitive's
circuit_model.spice and primitives/mosfet-ssm.spice. The rules: README.md.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

from analog_sizing.fsutil import write_text

from netlist import (GND, GROUND, MODELS, MOSFET, PRIMITIVES, REPO, RESULTS, Element, Subckt,
                     comment, primitive_model, read_subckt, shown)

CIRCUIT = "circuit_model.spice"
MANIFEST = "primitives.json"
MODE = "DM"  # differential mode
TEMPLATE = PRIMITIVES / "mosfet-ssm.spice"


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


def signature(e: Element) -> tuple[str, list[str]]:
    """What a mirror image must share: the kind, model and values, in any order."""
    return e.kind, sorted(t.lower() for t in e.rest)


def mirror_nodes(e: Element, f: Element, node: dict[str, str]) -> dict[str, str] | None:
    """The new node pairings that make transistor `f` the mirror image of `e`, or None."""
    if signature(e) != signature(f):
        return None
    extra: dict[str, str] = {}
    for a, b in zip((n.lower() for n in e.nodes), (n.lower() for n in f.nodes)):
        image = node.get(a, extra.get(a))
        if image is None and b not in node and b not in extra:
            extra[a], extra[b] = b, a  # an internal node, seen for the first time
        elif image != b:
            return None
    return extra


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

    # Place an element whose image is certain, or the only candidate, one at a time.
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


def expand(circuit: Subckt, template: Subckt, twin: dict[str, str]) -> list[Element]:
    """Step 1: every transistor replaced by a renamed copy of the template, a mirror
    image's copies taking the values of its twin's."""
    terminals = [p.lower() for p in template.ports]
    elements = []
    for e in circuit.elements:
        first = twin.get(e.name)
        connect = {t: n for t, n in zip(MOSFET, e.nodes) if t in terminals}
        origin = e.line() + (f"  (mirror image of {first}: same values)" if first else "")
        for t in template.elements:
            rest = [f"{{{t.name}_{first}}}"] if first else t.rest
            nodes = [copied_node(n, connect, e.name) for n in t.nodes]
            elements.append(Element(f"{t.name}_{e.name}", nodes, list(rest), origin))
    return elements


def ground_fixed(ports: list[str], elements: list[Element], rails: set[str],
                 virtual: set[str]) -> tuple[list[str], list[Element], list[str]]:
    """Step 2: the rails, and any virtual ground, tied to GND."""
    fixed = rails | GROUND | virtual
    # Ports come first, so a node keeps the spelling of the port it is.
    spelling: dict[str, str] = {}
    for n in [*ports, *(n for e in elements for n in e.nodes)]:
        spelling.setdefault(n.lower(), n)
    name = {k: GND if k in fixed else n for k, n in spelling.items()}
    notes = [f"{n} -> {GND}" + (" (virtual ground)" if k in virtual else "")
             for k, n in spelling.items() if k in fixed and n != GND]
    kept = [Element(e.name, [name[n.lower()] for n in e.nodes], e.rest, e.origin)
            for e in elements]
    return [name[p.lower()] for p in ports], kept, notes


def prune(elements: list[Element]) -> tuple[list[Element], list[str]]:
    """Step 3: drop elements that can no longer do anything."""
    kept, notes = [], []
    for e in elements:
        a, b, *control = (n.lower() for n in e.nodes)
        if a == b:
            notes.append(f"{e.name} (both ends on {e.nodes[0]})")
        elif e.kind == "G" and control[0] == control[1]:
            notes.append(f"{e.name} (controlled by {e.nodes[2]} to itself)")
        else:
            kept.append(e)
    return kept, notes


def generate(folder: Path, rails: set[str], path: Path) -> Path:
    """Write the small-signal model of the primitive in `folder` to `path`; return it."""
    circuit = read_subckt(folder / CIRCUIT)
    sym = find_symmetry(circuit)
    virtual = sym.axis - rails - GROUND

    elements = expand(circuit, read_subckt(TEMPLATE), sym.twin if sym.found else {})
    ports, elements, grounded = ground_fixed(circuit.ports, elements, rails, virtual)
    elements, removed = prune(elements)

    # Ports now on one node (VSS and a virtual ground, both on GND) are listed once.
    merged: dict[str, list[str]] = {}
    for original, port in zip(circuit.ports, ports):
        merged.setdefault(port, []).append(original)
    ports = list(merged)
    shared = [f"{port} = {', '.join(names)}" for port, names in merged.items() if len(names) > 1]

    pairs = ", ".join(f"{p}/{n}" for p, n in sym.pairs)
    lines = comment(f"Small-signal model, in differential mode, of .subckt {circuit.name} in "
                    f"{shown(folder / CIRCUIT)}, written by netlist-gen.py from "
                    f"{TEMPLATE.name}. Regenerate it; do not edit it.")
    if sym.found:
        lines += comment(f"The circuit is symmetric in {pairs}, so the nodes on its axis are "
                         f"virtual grounds and mirror images are equal.")
    lines.append(f".subckt ssm {' '.join(ports)}")
    origin = ""
    for e in elements:
        if e.origin and e.origin != origin:
            lines.append(f"* {e.origin}")
        origin = e.origin
        lines.append(e.line())
    lines.append(".ends ssm")
    path.parent.mkdir(parents=True, exist_ok=True)
    out = write_text(path, "\n".join(lines) + "\n")

    transistors = [e.name for e in circuit.elements if e.kind == "M"]
    print(f"{folder.name}: {CIRCUIT} -> {path.name}")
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
    print(f"  wrote {shown(out)} ({len(elements)} elements)")
    return out


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("design", help="the design under results/ (5t-ota)")
    args = parser.parse_args(argv[1:])

    manifest = RESULTS / args.design / MANIFEST
    if not manifest.is_file():
        raise SystemExit(f"{shown(manifest)}: not found; run extract-primitives.py "
                         f"{args.design} first")
    record = json.loads(manifest.read_text(encoding="utf-8"))
    rails = {r.lower() for r in record["rails"]}
    folders = dict.fromkeys(REPO / i["library"] for i in record["instances"])
    written = {generate(folder, rails, primitive_model(args.design, folder.name, MODE)).name
               for folder in folders}

    # A model of a primitive the design no longer uses is out of date.
    for stale in (RESULTS / args.design / MODELS).glob(f"*_{MODE}.spice"):
        if stale.name not in written:
            stale.unlink()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
