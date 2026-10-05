"""Find the primitives a circuit is built from, and rebuild it out of them.

Reads a topology's ``circuit.spice`` and the ``circuit_model.spice`` of every
primitive under ``primitives/``, which files them by role as
``primitives/<category>/<primitive>/`` (``load-structure/pmos-current-mirror-load``),
finds where each primitive's transistors sit in the circuit, picks the matches
that cover every transistor exactly once, and writes under ``results/<design>/``:

    <design>_primitives.spice   the primitives: one subcircuit per instance,
                                holding the circuit's own transistor lines,
                                sizes and models included
    <design>_level-1.spice      level 1 of the circuit's hierarchy: it includes
                                the primitives, and its .subckt calls them -- X1,
                                X2, ... -- on the circuit's original nodes;
                                electrically the same circuit
    primitives.json             the connectivity: every instance's name and
                                subcircuit, its primitive and category, which
                                circuit transistor plays each of its transistors,
                                and the circuit node behind each port

Nothing about a primitive is copied: its models stay in its folder under
primitives/, which primitives.json names, for the later steps to read there.
build-hierarchy.py (STEP 2) groups level 1 into the levels above it.

A match maps the primitive's transistors onto circuit transistors of the same
polarity, and its nodes onto circuit nodes one-to-one, terminal by terminal. A
rail port (VDD, VSS, ...) has to land on a circuit rail, and a node internal to
the primitive on one that nothing outside the match touches. Among the covers,
the one whose port names agree most with the circuit's node names wins: a diff
pair matches either way round, and this puts its Vinp on the circuit's Vinp.

Resistors, capacitors and inductors outside every primitive stay in the
rebuilt circuit as they were, and are listed in primitives.json for
merge_models.py to carry across; any other element is an error.

    python primitives/extract-primitives.py 5t-ota    # a topology, by name or path
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path

from analog_sizing.fsutil import write_text

from netlist import (GROUND, RAILS, RESULTS, Element, Subckt, comment, read_subckt, shown,
                     topology)

PRIMITIVES = Path(__file__).parent
MODEL = "circuit_model.spice"
MANIFEST = "primitives.json"


@dataclass
class Match:
    folder: Path                 # the primitive's folder under primitives/
    pattern: Subckt              # its circuit model
    transistors: dict[str, str]  # primitive transistor -> circuit transistor
    nodes: dict[str, str]        # primitive node, lower case -> circuit node

    @property
    def primitive(self) -> str:
        return self.folder.name

    @property
    def category(self) -> str:
        """The role it is filed under, such as ``load-structure``; '' if none."""
        return self.folder.parent.relative_to(PRIMITIVES).as_posix().strip(".")

    @property
    def devices(self) -> set[str]:
        return set(self.transistors.values())

    @property
    def agreement(self) -> int:
        """How many of its ports land on a circuit node of the same name."""
        return sum(self.nodes[p.lower()].lower() == p.lower() for p in self.pattern.ports)

    def port(self, name: str) -> str:
        return self.nodes[name.lower()]


def matches(folder: Path, circuit: Subckt, rails: set[str]) -> list[Match]:
    """Every way the transistors of the primitive in `folder` sit in the circuit."""
    pattern = read_subckt(folder / MODEL)
    if not pattern.elements or any(e.kind != "M" or e.polarity is None
                                   for e in pattern.elements):
        raise SystemExit(f"{shown(folder / MODEL)}: a primitive's circuit model may "
                         f"hold only NMOS and PMOS transistors")
    wired = {n.lower() for e in pattern.elements for n in e.nodes}
    loose = [p for p in pattern.ports if p.lower() not in wired]
    if loose:
        raise SystemExit(f"{shown(folder / MODEL)}: port {', '.join(loose)} connects "
                         f"to no transistor")
    have = [e for e in circuit.elements if e.kind == "M"]
    ports = {p.lower() for p in pattern.ports}
    grounded = rails | GROUND
    found: list[Match] = []

    def fits(transistors: dict[str, str], nodes: dict[str, str]) -> bool:
        inside = set(transistors.values())
        for a, b in nodes.items():
            if a in grounded and b.lower() not in grounded:
                return False  # a rail port off the circuit's rails
            if a not in ports and (
                    b.lower() in {p.lower() for p in circuit.ports}
                    or any(b.lower() in (n.lower() for n in e.nodes)
                           for e in circuit.elements if e.name not in inside)):
                return False  # an internal node that reaches outside the match
        return True

    def place(k: int, transistors: dict[str, str], nodes: dict[str, str]) -> None:
        if k == len(pattern.elements):
            if fits(transistors, nodes):
                found.append(Match(folder, pattern, transistors, nodes))
            return
        t = pattern.elements[k]
        for c in have:
            if c.polarity != t.polarity or c.name in transistors.values():
                continue
            new, taken = dict(nodes), {n.lower() for n in nodes.values()}
            for a, b in zip((n.lower() for n in t.nodes), c.nodes):
                if a in new:
                    if new[a].lower() != b.lower():
                        break
                elif b.lower() in taken:
                    break  # two primitive nodes on one circuit node
                else:
                    new[a] = b
                    taken.add(b.lower())
            else:
                place(k + 1, {**transistors, t.name: c.name}, new)

    place(0, {}, {})
    return found


def cover(found: list[Match], transistors: list[str]) -> list[Match] | None:
    """The matches that use every transistor exactly once, best named first."""
    best: tuple[int, list[Match]] | None = None

    def search(chosen: list[Match], used: set[str]) -> None:
        nonlocal best
        left = [t for t in transistors if t not in used]
        if not left:
            score = sum(m.agreement for m in chosen)
            if best is None or score > best[0]:
                best = (score, chosen)
            return
        for m in found:
            if left[0] in m.devices and not m.devices & used:
                search([*chosen, m], used | m.devices)

    search([], set())
    return best[1] if best else None


def instance_names(chosen: list[Match]) -> list[str]:
    """``nmos_differential_pair``, numbered ``_1``, ``_2`` when a primitive recurs."""
    count, seen = Counter(m.primitive for m in chosen), Counter()
    names = []
    for m in chosen:
        seen[m.primitive] += 1
        base = m.primitive.replace("-", "_")
        names.append(f"{base}_{seen[m.primitive]}" if count[m.primitive] > 1 else base)
    return names


def instance_subckt(m: Match, name: str, circuit: Subckt) -> list[str]:
    """The instance as a subcircuit: the primitive's ports, the circuit's transistors."""
    lines_of = {e.name: e for e in circuit.elements}
    lines = [f".subckt {name} {' '.join(m.pattern.ports)}"]
    for t in m.pattern.elements:
        c = lines_of[m.transistors[t.name]]
        lines.append(Element(c.name, t.nodes, c.rest).line())  # wired to the ports
    return [*lines, f".ends {name}"]


def primitives_netlist(circuit: Subckt, path: Path, chosen: list[Match],
                       names: list[str]) -> str:
    """The circuit's primitives, one subcircuit per instance, for its levels to include."""
    lines = comment(f"The primitives .subckt {circuit.name} of {shown(path)} is built from: "
                    f"one subcircuit per instance, holding the circuit's own transistors. "
                    f"Written by extract-primitives.py for the levels of its hierarchy to "
                    f"include; regenerate it, do not edit it.")
    for m, name in zip(chosen, names):
        roles = ", ".join(f"{c} as {t}" for t, c in m.transistors.items())
        lines += ["", f"* {name}: {shown(m.folder)}, with {roles}",
                  *instance_subckt(m, name, circuit)]
    return "\n".join(lines) + "\n"


def level_one(circuit: Subckt, path: Path, chosen: list[Match], names: list[str],
              passives: list[Element], primitives: str) -> str:
    """Level 1: the circuit's .subckt, calling its primitives on its original nodes."""
    lines = [*comment(f".subckt {circuit.name} of {shown(path)} at level 1 of its hierarchy: "
                      f"the circuit rebuilt from the primitives in {primitives}, on its "
                      f"original nodes. Written by extract-primitives.py; regenerate it, do "
                      f"not edit it."),
             f'.include "{primitives}"',
             "", f".subckt {circuit.name} {' '.join(circuit.ports)}"]
    for k, (m, name) in enumerate(zip(chosen, names), 1):
        lines.append(f"* X{k} = {name}: "
                     + ", ".join(f"{p} = {m.port(p)}" for p in m.pattern.ports))
        lines.append(f"X{k} {' '.join(m.port(p) for p in m.pattern.ports)} {name}")
    lines += [e.line() for e in passives]
    return "\n".join([*lines, f".ends {circuit.name}"]) + "\n"


def extract(arg: str, rails: set[str]) -> Path:
    """Write the primitives, level 1 and ``primitives.json``; return level 1."""
    design, path = topology(arg)
    circuit = read_subckt(path)
    transistors = [e.name for e in circuit.elements if e.kind == "M"]
    unknown = [e.name for e in circuit.elements if e.kind == "M" and e.polarity is None]
    if unknown:
        raise SystemExit(f"{shown(path)}: {', '.join(unknown)}: cannot tell NMOS from PMOS")
    passives = [e for e in circuit.elements if e.kind != "M"]
    other = [e.name for e in passives if e.kind not in "RCL"]
    if other:
        raise SystemExit(f"{shown(path)}: {', '.join(other)}: only transistors, R, C and "
                         f"L are handled")

    found = []
    for folder in sorted(p.parent for p in PRIMITIVES.rglob(MODEL)):
        found += matches(folder, circuit, rails)
    alone = [t for t in transistors if not any(t in m.devices for m in found)]
    if alone:
        raise SystemExit(f"{shown(path)}: {', '.join(alone)} fit no primitive")
    chosen = cover(found, transistors)
    if chosen is None:
        raise SystemExit(f"{shown(path)}: the matches overlap, and none of their "
                         f"combinations uses every transistor exactly once")
    order = {t: i for i, t in enumerate(transistors)}
    chosen.sort(key=lambda m: min(order[t] for t in m.devices))
    names = instance_names(chosen)

    out = RESULTS / design
    out.mkdir(parents=True, exist_ok=True)
    primitives = write_text(out / f"{design}_primitives.spice",
                            primitives_netlist(circuit, path, chosen, names))
    netlist = write_text(out / f"{design}_level-1.spice",
                         level_one(circuit, path, chosen, names, passives, primitives.name))
    records = [{"instance": f"X{k}", "subckt": name, "primitive": m.primitive,
                "category": m.category, "library": shown(m.folder),
                "transistors": m.transistors,
                "ports": {p: m.port(p) for p in m.pattern.ports}}
               for k, (m, name) in enumerate(zip(chosen, names), 1)]

    manifest = {"design": design, "circuit": shown(path), "subckt": circuit.name,
                "primitives": primitives.name, "netlist": netlist.name,
                "ports": circuit.ports, "rails": sorted(rails), "instances": records,
                "passives": [{"name": e.name, "nodes": e.nodes, "rest": e.rest}
                             for e in passives]}
    written = write_text(out / MANIFEST, json.dumps(manifest, indent=2) + "\n")

    print(f"{design}: {shown(path)}, {len(transistors)} transistors, "
          f"{len(found)} matches found")
    width = max(map(len, names))
    roles = max(len(m.category) for m in chosen)
    for k, (m, name) in enumerate(zip(chosen, names), 1):
        devices = ", ".join(f"{c} = {t}" for t, c in m.transistors.items())
        ports = ", ".join(f"{p} = {m.port(p)}" for p in m.pattern.ports)
        print(f"  X{k}  {name:<{width}}  {m.category:<{roles}}  {devices}  ({ports})")
    if passives:
        print(f"  passives  {', '.join(e.name for e in passives)}")
    print(f"  wrote {shown(primitives)}, {shown(netlist)} and {shown(written)}")
    return netlist


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("topology", help="a topology, by name (5t-ota) or path")
    parser.add_argument("--rails", type=lambda v: v.split(","), default=RAILS,
                        metavar="VDD,VSS,...",
                        help="the circuit's rails; 0 and GND always are "
                             "(default: %(default)s)")
    args = parser.parse_args(argv[1:])
    extract(args.topology, {r.lower() for r in args.rails})
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
