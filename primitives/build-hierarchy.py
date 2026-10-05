"""Group a circuit's primitives into amplifiers, and amplifiers into multi-stage ones.

STEP 2 of the primitives flow. Reads ``results/<design>/<design>_level-1.spice``,
the circuit rebuilt from the primitives in ``<design>_primitives.spice`` by
extract-primitives.py, with the ``primitives.json`` beside it for every
primitive's category, and builds the circuit's hierarchy a level at a time, up
to its root, writing a netlist for every level:

    <design>_level-2.spice   the primitives grouped into amplifiers
    <design>_level-3.spice   the amplifiers grouped into multi-stage amplifiers,
    ...                      and so on up to the root
    hierarchy.json           every level: each instance's type, what it groups,
                             its ports, inputs and outputs; and which is the root

Level 2. Every gm-structure primitive is the core of an amplifier: the nodes on
its transistors' gates are the amplifier's inputs, those on their drains its
outputs and those on their sources, rails aside, its tail. A load-structure or
bias-structure primitive joins the amplifier whose outputs or tail it reaches --
never through its inputs, which belong to whatever drives them, so a first
stage's load stays out of the second stage it feeds.

Level 3. Amplifiers in cascade, one's output another's input, are grouped into a
multi-stage amplifier, from its first stage's inputs to its last stage's
outputs.

The levels go on until a single subcircuit is left at the top, its ports
exactly the circuit's own: the root of the hierarchy. A circuit that is one
amplifier, like the 5T OTA, reaches it at level 2. Where the rules above stop
short of it -- two amplifiers that are not in cascade, a capacitor across the
rails, a port nothing touches -- one last level gathers everything left into a
single subcircuit on the circuit's ports, typed as its amplifier when it holds
just one, and as a plain ``circuit``, ``<circuit>_root``, when it does not.

A group's ports are the nodes it shares with the rest of the circuit, in the
circuit's port order, and its type follows from its inputs and from the outputs
it exposes:

    single-input-single-output-amplifier              one input,  one output
    differential-input-single-output-amplifier        two inputs, one output
    differential-input-differential-output-amplifier  two inputs, two outputs

with ``two-stage-`` and so on in front of a multi-stage one. Whatever no group
takes -- a bias primitive two amplifiers share, a capacitor between stages --
stays at the top of its level, and joins a group at a later level once every
node it touches is that group's.

Each level's netlist is the whole circuit: it includes the primitives, as level
1 does, and holds every subcircuit of the levels above them up to its own, then
the circuit's own .subckt calling its top-level instances X1, X2, ... It does
not include the level below, which defines the circuit's .subckt too: ngspice
keeps the first of two definitions and ignores the other, so the level would
simulate as the one below. Flattened, every level is the same circuit.

    python primitives/build-hierarchy.py 5t-ota
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

from analog_sizing.fsutil import write_text

from netlist import GROUND, RESULTS, Element, comment, read_subckts, shown

MANIFEST = "primitives.json"
HIERARCHY = "hierarchy.json"
GM, LOAD, BIAS = "gm-structure", "load-structure", "bias-structure"
STAGES = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}


@dataclass
class Unit:
    """One instance at the top of a level: a subcircuit call, or a passive."""
    element: Element                                       # its line at this level
    kind: str                         # a primitive's category, a group's type, "passive"
    inputs: list[str] = field(default_factory=list)        # an amplifier's input nodes
    outputs: list[str] = field(default_factory=list)       # and its output nodes
    tail: list[str] = field(default_factory=list)          # a gm core's source nodes
    members: dict[str, str] = field(default_factory=dict)  # one level down: name -> kind
    note: str = ""                                         # the comment above its line

    @property
    def name(self) -> str:
        return self.element.name


def unique(nodes) -> list[str]:
    return list(dict.fromkeys(nodes))


def level_one(out: Path, manifest: dict, grounded: set[str]) -> tuple[list[Unit], dict]:
    """Level 1's top-level units, and every subcircuit it defines or includes."""
    path = out / manifest["netlist"]
    subckts = {s.name: s for s in read_subckts(path)}
    category = {i["instance"]: i["category"] for i in manifest["instances"]}
    units = []
    for e in subckts[manifest["subckt"]].elements:
        if e.kind != "X":
            units.append(Unit(e, "passive"))
            continue
        definition = subckts[e.rest[0]]
        node = dict(zip((p.lower() for p in definition.ports), e.nodes))
        unit = Unit(e, category.get(e.name, ""),
                    note=f"{e.name} = {e.rest[0]}: " + ", ".join(
                        f"{p} = {n}" for p, n in zip(definition.ports, e.nodes)))
        if unit.kind == GM:
            def on(terminal: int) -> list[str]:
                ends = (t.nodes[terminal].lower() for t in definition.elements if t.kind == "M")
                return [node[n] for n in ends if n in node and node[n].lower() not in grounded]
            drains = on(0)
            unit.outputs = unique(drains)
            unit.inputs = unique(n for n in on(1) if n not in drains)
            unit.tail = unique(on(2))
        units.append(unit)
    return units, subckts


def amplifiers(units: list[Unit], grounded: set[str]) -> list[list[Unit]]:
    """Level 2's groups: each gm core, with the loads and biases on its outputs or tail."""
    cores = [u for u in units if u.kind == GM]
    groups = {c.name: [c] for c in cores}
    for u in units:
        if u.kind in (LOAD, BIAS):
            touched = {n for n in u.element.nodes if n.lower() not in grounded}
            reach = [c for c in cores if touched & {*c.outputs, *c.tail}]
            if len(reach) == 1:
                groups[reach[0].name].append(u)
    return list(groups.values())


def cascades(units: list[Unit]) -> list[list[Unit]]:
    """The groups above level 2: amplifiers chained output to input."""
    amps = [u for u in units if u.inputs]
    parent = {u.name: u.name for u in amps}

    def find(name: str) -> str:
        while parent[name] != name:
            name = parent[name]
        return name

    for a in amps:
        for b in amps:
            if a is not b and set(a.outputs) & set(b.inputs):
                parent[find(a.name)] = find(b.name)
    chains: dict[str, list[Unit]] = {}
    for u in amps:
        chains.setdefault(find(u.name), []).append(u)
    return [chain for chain in chains.values() if len(chain) > 1]


def amplifier_type(inputs: list[str], outputs: list[str], stages: int, what: str) -> str:
    """``differential-input-single-output-amplifier``, ``two-stage-`` in front if so."""
    def side(nodes: list[str], end: str) -> str:
        if len(nodes) not in (1, 2):
            raise SystemExit(f"{what}: {len(nodes)} {end}s ({', '.join(nodes) or 'none'}); "
                             f"an amplifier has one or two")
        return f"{'single' if len(nodes) == 1 else 'differential'}-{end}"
    stage = f"{STAGES.get(stages, stages)}-stage-" if stages > 1 else ""
    return f"{stage}{side(inputs, 'input')}-{side(outputs, 'output')}-amplifier"


def regroup(units: list[Unit], groups: list[list[Unit]], circuit_ports: list[str],
            grounded: set[str], taken: set[str], circuit: str,
            whole: bool = False) -> tuple[list[Unit], dict[str, list[str]]]:
    """The next level: its top-level units, and the new groups' definitions.

    `whole` makes the one group in `groups` the root, on the circuit's own ports.
    """
    def touched(us) -> set[str]:
        return {n for u in us for n in u.element.nodes if n.lower() not in grounded}

    # What no group took joins the one group holding every node it touches.
    grouped = {u.name for g in groups for u in g}
    joined = True
    while joined:
        joined = False
        for u in units:
            homes = [g for g in groups
                     if u.name not in grouped and touched([u]) and touched([u]) <= touched(g)]
            if len(homes) == 1:
                homes[0].append(u)
                grouped.add(u.name)
                joined = True
    order = {u.name: i for i, u in enumerate(units)}
    for g in groups:
        g.sort(key=lambda u: order[u.name])

    kinds = []
    for g in groups:
        outside = touched(u for u in units if u not in g)
        inside = unique(n for u in g for n in u.element.nodes if n.lower() not in GROUND)
        ports = list(circuit_ports) if whole else \
            [n for n in circuit_ports if n in inside] + \
            [n for n in inside if n not in circuit_ports and n in outside]
        # The group's amplifiers: at level 2 its gm core, above that its stages.
        amps = [u for u in g if u.inputs]
        produced = {n for a in amps for n in a.outputs}
        consumed = {n for a in amps for n in a.inputs}
        inputs = unique(n for a in amps for n in a.inputs
                        if n not in produced and n in ports)
        outputs = unique(n for a in amps for n in a.outputs
                         if n not in consumed and n in ports)
        if not whole:
            kind = amplifier_type(inputs, outputs, max(len(amps), 1),
                                  " + ".join(u.name for u in g))
        elif len(amps) == 1:
            kind = amps[0].kind    # the root: one amplifier and what it needs around it
        else:
            kind = "circuit"       # the root: no amplifier, or several side by side
        kinds.append((kind, ports, inputs, outputs))

    counts, seen = Counter(k[0] for k in kinds), Counter()
    blocks: dict[str, list[str]] = {}
    made: dict[str, Unit] = {}
    for g, (kind, ports, inputs, outputs) in zip(groups, kinds):
        seen[kind] += 1
        base = f"{circuit}_root" if kind == "circuit" else kind.replace("-", "_")
        name, n = base + (f"_{seen[kind]}" if counts[kind] > 1 else ""), 1
        while name in taken:  # a name a level below already has
            n += 1
            name = f"{base}_{n}"
        taken.add(name)
        members = ", ".join(f"{u.name} ({u.kind})" for u in g)
        lines = [f"* {name}: {members}",
                 f"* inputs {', '.join(inputs)}; outputs {', '.join(outputs)}",
                 f".subckt {name} {' '.join(ports)}"]
        for u in g:
            lines += [*([f"* {u.note}"] if u.note else []), u.element.line()]
        blocks[name] = [*lines, f".ends {name}"]
        made[g[0].name] = Unit(Element("X", ports, [name], call=True), kind, inputs, outputs,
                               members={u.name: u.kind for u in g})  # numbered below

    # The new top: each group where its first member was, the rest as they were.
    top, k = [], 0
    for u in units:
        if u.name in grouped and u.name not in made:
            continue
        new = made.get(u.name, u)
        if new.element.kind == "X":
            k += 1
            about = (f"inputs {', '.join(new.inputs)}; outputs {', '.join(new.outputs)}"
                     if u.name in made else f"{new.kind}, {u.name} one level down")
            new = Unit(Element(f"X{k}", new.element.nodes, new.element.rest, call=True),
                       new.kind, new.inputs, new.outputs, new.tail, new.members,
                       note=f"X{k} = {new.element.rest[0]}: {about}")
        top.append(new)
    return top, blocks


def summary(units: list[Unit]) -> list[dict]:
    """A level's top-level units, for hierarchy.json."""
    entries = []
    for u in units:
        entry = {"instance": u.name, "kind": u.kind}
        if u.element.kind == "X":
            entry["subckt"] = u.element.rest[0]
            entry["nodes"] = u.element.nodes
        if u.members:
            entry["members"] = u.members
        if u.inputs:
            entry["inputs"], entry["outputs"] = u.inputs, u.outputs
        entries.append(entry)
    return entries


def build(design: str) -> list[Path]:
    """Write every level above level 1, up to the root, and hierarchy.json."""
    out = RESULTS / design
    if not (out / MANIFEST).is_file():
        raise SystemExit(f"{shown(out / MANIFEST)}: not found; run "
                         f"extract-primitives.py {design} first")
    manifest = json.loads((out / MANIFEST).read_text(encoding="utf-8"))
    grounded = set(manifest["rails"]) | GROUND
    circuit = manifest["subckt"]

    units, subckts = level_one(out, manifest, grounded)
    ports, defined = subckts[circuit].ports, set(subckts)
    levels = [{"level": 1, "netlist": manifest["netlist"], "top": summary(units)}]
    blocks: dict[str, list[str]] = {}  # the subcircuits above the primitives, so far
    written: list[Path] = []
    print(f"{design}: {manifest['netlist']}, level 1: "
          + ", ".join(f"{u.name} ({u.kind})" for u in units))

    def is_root(units: list[Unit]) -> bool:
        """One subcircuit left at the top, on exactly the circuit's ports."""
        return (len(units) == 1 and units[0].element.kind == "X"
                and units[0].element.nodes == ports)

    while not is_root(units):
        level = len(levels) + 1
        groups = amplifiers(units, grounded) if level == 2 else cascades(units)
        whole = not groups
        if whole:  # the rules stop short of the root: gather what is left into it
            groups = [list(units)]
        units, new = regroup(units, groups, ports, grounded, defined, circuit, whole)
        blocks.update(new)
        what = ("everything left at its top gathered into one subcircuit on its ports"
                if whole else "its primitives grouped into amplifiers" if level == 2
                else "its amplifiers grouped into multi-stage amplifiers")

        netlist = f"{design}_level-{level}.spice"
        lines = [*comment(f".subckt {circuit} of {manifest['circuit']} at level {level} of "
                          f"its hierarchy: {what}. Written by build-hierarchy.py; "
                          f"regenerate it, do not edit it."),
                 f'.include "{manifest["primitives"]}"']
        for block in blocks.values():
            lines += ["", *block]
        lines += ["", f".subckt {circuit} {' '.join(ports)}"]
        for u in units:
            lines += [*([f"* {u.note}"] if u.note else []), u.element.line()]
        lines.append(f".ends {circuit}")
        written.append(write_text(out / netlist, "\n".join(lines) + "\n"))
        levels.append({"level": level, "netlist": netlist, "top": summary(units)})
        print(f"  level {level}: " + "; ".join(
            f"{u.name} = {u.element.rest[0]} ({', '.join(u.members)})"
            if u.members else u.name for u in units))

    # A level an earlier run reached and this one does not is out of date.
    for stale in out.glob(f"{design}_level-*.spice"):
        number = re.fullmatch(rf"{re.escape(design)}_level-(\d+)\.spice", stale.name)
        if number and int(number.group(1)) > len(levels):
            stale.unlink()
    root = units[0]
    record = {"design": design, "circuit": manifest["circuit"], "subckt": circuit,
              "root": {"level": len(levels), "instance": root.name,
                       "subckt": root.element.rest[0], "kind": root.kind,
                       "ports": root.element.nodes},
              "levels": levels}
    written.append(write_text(out / HIERARCHY, json.dumps(record, indent=2) + "\n"))
    print(f"  root at level {len(levels)}: {root.name} = {root.element.rest[0]}, "
          f"on the circuit's ports {' '.join(root.element.nodes)}")
    print("  wrote " + ", ".join(shown(p) for p in written))
    return written


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("design", help="the design under results/ (5t-ota)")
    args = parser.parse_args(argv[1:])
    build(args.design)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
