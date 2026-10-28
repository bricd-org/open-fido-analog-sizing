"""Stage 1, step 3: group the primitives into a hierarchy, and write its small-signal levels.

    python src/stage1_hierarchy/build-hierarchy.py 5t-ota                          # by the rules
    python src/stage1_hierarchy/build-hierarchy.py 5t-ota --grouping grouping.json # as decided

Writes results/<design>/<design>_differential_primitives.spice (level 0),
<design>_differential.spice (every level above it) and hierarchy.json. The
grouping rules and the models: README.md.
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

from netlist import (GND, GROUND, PRIMITIVES, REPO, RESULTS, Element, Subckt, comment,
                     primitive_model, read_subckt, read_subckts, shown)

AMPLIFIER = PRIMITIVES / "transconductance-amplifier-ssm.spice"
ABSTRACT = "abstract_model.spice"
IDENTIFIER = re.compile(r"[A-Za-z_]\w*")
TWIN = re.compile(r"\{([A-Za-z_]\w*)\}")  # a value naming the symbol it stands for
MANIFEST = "primitives.json"
HIERARCHY = "hierarchy.json"
MODE = "differential"
ASSUMES = "inputs purely differential: Vinn = -Vinp"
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

    @property
    def name(self) -> str:
        return self.element.name


def unique(nodes) -> list[str]:
    return list(dict.fromkeys(nodes))


def first_level(out: Path, manifest: dict, grounded: set[str]) -> tuple[list[Unit], dict]:
    """Level 1's units, the primitives and passives, and the netlist's subcircuits."""
    subckts = {s.name: s for s in read_subckts(out / manifest["netlist"])}
    category = {i["instance"]: i["category"] for i in manifest["instances"]}
    units = []
    for e in subckts[manifest["subckt"]].elements:
        if e.kind != "X":
            units.append(Unit(e, "passive"))
            continue
        definition = subckts[e.rest[0]]
        node = dict(zip((p.lower() for p in definition.ports), e.nodes))
        unit = Unit(e, category.get(e.name, ""))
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


def connected(parts: dict[str, set[str]]) -> bool:
    """Whether parts, each a set of nodes, form one piece through the nodes they share."""
    names = list(parts)
    if not names:
        return True
    reached, frontier = {names[0]}, [names[0]]
    while frontier:
        here = parts[frontier.pop()]
        for other in names:
            if other not in reached and parts[other] & here:
                reached.add(other)
                frontier.append(other)
    return len(reached) == len(names)


def check_decision(decision: dict, units: list[Unit], grounded: set[str]) -> list[str]:
    """What is wrong with a decided grouping of level 1's `units`. It is held only to what
    the flow needs: one gm core per amplifier, every gm core in one, members connected,
    nothing in two places. Not to the rules amplifiers() and cascades() group by."""
    errors: list[str] = []
    by_name = {u.name: u for u in units}

    def nodes(u: Unit) -> set[str]:
        return {n for n in u.element.nodes if n.lower() not in grounded}

    amps = decision.get("amplifiers", [])
    names = [a["name"] for a in amps]
    for name in {n for n in names if names.count(n) > 1}:
        errors.append(f"amplifier {name}: named twice")
    for name in set(names) & set(by_name):
        errors.append(f"amplifier {name}: a level-1 unit is already called that")
    owner: dict[str, str] = {}
    reach: dict[str, set[str]] = {}  # an amplifier's nodes, for the multi-stage check
    for a in amps:
        what = f"amplifier {a['name']}"
        core = by_name.get(a["core"])
        if core is None:
            errors.append(f"{what}: its core {a['core']} is not a level-1 unit "
                          f"({', '.join(by_name)})")
            continue
        if core.kind != GM:
            errors.append(f"{what}: its core {a['core']} is a {core.kind or 'unclassified'} "
                          f"unit, not a {GM}")
        parts = {a["core"]: nodes(core)}
        for m in a["members"]:
            u = by_name.get(m)
            if u is None:
                errors.append(f"{what}: {m} is not a level-1 unit ({', '.join(by_name)})")
            elif u.kind == GM:
                errors.append(f"{what}: {m} is a second {GM}; an amplifier has one core, so "
                              f"it is the core of an amplifier of its own")
            else:
                parts[m] = nodes(u)
        for m in [a["core"], *a["members"]]:
            if m in owner:
                errors.append(f"{m} is in amplifier {owner[m]} and amplifier {a['name']}")
            owner[m] = a["name"]
        if not connected(parts):
            errors.append(f"{what}: its members {', '.join(parts)} do not all connect, "
                          f"through nodes off the rails, to one another")
        reach[a["name"]] = set().union(*parts.values())
    for u in units:
        if u.kind == GM and u.name not in owner:
            errors.append(f"{u.name} is a {GM} but the core of no amplifier")

    placed: dict[str, int] = {}
    for k, group in enumerate(decision.get("multistage", []), 1):
        what = f"multi-stage group {k} ({' '.join(group)})"
        stages = [g for g in group if g in reach]
        if len(stages) < 2:
            errors.append(f"{what}: holds {len(stages)} amplifier(s); a multi-stage "
                          f"amplifier holds two or more")
        parts = {}
        for g in group:
            if g in reach:
                parts[g] = reach[g]
            elif g in owner:
                errors.append(f"{what}: {g} is inside amplifier {owner[g]}; name the "
                              f"amplifier instead")
            elif g in by_name:
                parts[g] = nodes(by_name[g])
            else:
                errors.append(f"{what}: {g} is neither an amplifier nor a level-1 unit")
            if g in placed:
                errors.append(f"{g} is in multi-stage groups {placed[g]} and {k}")
            placed[g] = k
        if not connected(parts):
            errors.append(f"{what}: its parts do not all connect to one another")
    return errors


def decided(decision: dict, level: int, levels: list[list[Unit]]) -> list[list[Unit]]:
    """The groups a decided grouping makes at `level`: its amplifiers at level 2, its
    multi-stage groups at level 3, nothing above."""
    units = levels[-1]
    if level == 2:
        by_name = {u.name: u for u in units}
        return [[by_name[a["core"]], *(by_name[m] for m in a["members"])]
                for a in decision.get("amplifiers", [])]
    if level == 3:
        first = {u.name: u for u in levels[0]}
        name_of: dict[str, Unit] = {}  # a decided name -> its unit at level 2
        for a in decision.get("amplifiers", []):
            leaves = {a["core"], *a["members"]}
            name_of[a["name"]] = next(u for u in units if set(u.members) == leaves)
        for name, u in first.items():  # a level-1 unit no amplifier took
            key = u.element.rest[0] if u.element.kind == "X" else u.name
            match = [v for v in units if not v.members and
                     (v.element.rest[0] if v.element.kind == "X" else v.name) == key]
            if match:
                name_of[name] = match[0]
        return [[name_of[g] for g in group] for group in decision.get("multistage", [])]
    return []


def groupings(levels: list[dict]) -> set[frozenset[str]]:
    """Every group a hierarchy forms, as the level-1 units in it, from its levels as
    hierarchy.json records them; for comparing two groupings of the same circuit."""
    def key(u: dict) -> str:
        return u.get("subckt") or u["instance"]

    previous = {u["instance"]: frozenset([key(u)]) for u in levels[0]["top"]}
    by_key = {key(u): frozenset([key(u)]) for u in levels[0]["top"]}
    found = set()
    for level in levels[1:]:
        current = {}
        for u in level["top"]:
            if u.get("members"):
                leaves = frozenset().union(*(previous[m] for m in u["members"]))
                found.add(leaves)
            else:
                leaves = by_key.get(key(u), frozenset([key(u)]))
            current[u["instance"]] = leaves
            by_key[key(u)] = leaves
        previous = current
    return found


def amplifier_type(inputs: list[str], outputs: list[str], stages: int, what: str) -> str:
    """``differential-input-single-output-amplifier``, ``two-stage-`` in front if so."""
    def side(nodes: list[str], end: str) -> str:
        if len(nodes) not in (1, 2):
            raise SystemExit(f"{what}: {len(nodes)} {end}s ({', '.join(nodes) or 'none'}); "
                             f"an amplifier has one or two")
        return f"{'single' if len(nodes) == 1 else 'differential'}-{end}"
    stage = f"{STAGES.get(stages, stages)}-stage-" if stages > 1 else ""
    return f"{stage}{side(inputs, 'input')}-{side(outputs, 'output')}-amplifier"


def short_name(kind: str) -> str:
    """``diso_amplifier`` for a differential-input-single-output-amplifier, and so on."""
    found = re.fullmatch(r"(?:(\w+)-stage-)?(single|differential)-input-"
                         r"(single|differential)-output-amplifier", kind)
    if not found:
        return kind.replace("-", "_")
    stage, inputs, outputs = found.groups()
    return (f"{stage}_stage_" if stage else "") + f"{inputs[0]}i{outputs[0]}o_amplifier"


def regroup(units: list[Unit], groups: list[list[Unit]], circuit_ports: list[str],
            grounded: set[str], taken: set[str], circuit: str,
            whole: bool = False, join: bool = True) -> list[Unit]:
    """The next level's units: each group as one, the rest as they were; `whole` makes
    the one group the root, on the circuit's own ports. `join` lets a unit no group took
    join the one group holding every node it touches; a decided grouping does not."""
    def touched(us) -> set[str]:
        return {n for u in us for n in u.element.nodes if n.lower() not in grounded}

    # What no group took joins the one group holding every node it touches.
    grouped = {u.name for g in groups for u in g}
    joined = join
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
    made: dict[str, Unit] = {}
    for g, (kind, ports, inputs, outputs) in zip(groups, kinds):
        seen[kind] += 1
        base = f"{circuit}_root" if kind == "circuit" else short_name(kind)
        name, n = base + (f"_{seen[kind]}" if counts[kind] > 1 else ""), 1
        while name in taken:  # a name a level below already has
            n += 1
            name = f"{base}_{n}"
        taken.add(name)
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
            new = Unit(Element(f"X{k}", new.element.nodes, new.element.rest, call=True),
                       new.kind, new.inputs, new.outputs, new.tail, new.members)
        top.append(new)
    return top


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


@dataclass
class Call:
    """A subcircuit call at the top of a small-signal level."""
    name: str          # X1, X2, ...
    subckt: str
    ports: list[str]   # the subcircuit's, in order
    nodes: list[str]   # the node on each
    about: str = ""    # said after the ports in the comment above it
    under: list[str] = field(default_factory=list)  # the port one level down each one is
    open: list[str] = field(default_factory=list)   # its ports left open, on nodes of their own

    def line(self) -> str:
        return " ".join([self.name, *self.nodes, self.subckt])

    def note(self) -> str:
        pins = ", ".join(f"{p} = {n}" for p, n in zip(self.ports, self.nodes))
        return f"* {self.name} = {self.subckt}: {pins}" + (f"; {self.about}" if self.about else "")


@dataclass
class View:
    """The circuit at one level of its small-signal model."""
    definitions: dict[str, list[str]] = field(default_factory=dict)  # name -> its .subckt block
    top: list[Call | Element] = field(default_factory=list)          # calls and passives


def place(ports: list[str], call: Call, what: str) -> tuple[list[str], list[str]]:
    """The port of `call` each of `ports` goes to, by name (else by place), and the
    ports of `call` none of them names."""
    named = {p.lower(): p for p in call.ports}
    if all(p.lower() in named or p.lower() in GROUND for p in ports):
        wanted = {p.lower() for p in ports} | GROUND
        return ([named.get(p.lower(), GND) for p in ports],
                [p for p in call.ports if p.lower() not in wanted])
    if len(ports) == len(call.ports):
        return list(call.ports), []
    raise SystemExit(f"{what}: its ports {' '.join(ports)} do not name those of {call.name} = "
                     f"{call.subckt}, {' '.join(call.ports)}, nor line up with them")


def polarity(nodes: list[str], core: Call) -> list[str]:
    """Two nodes as p then n, by the gm core's port names on them; else as they are."""
    side = {n: p[-1].lower() for p, n in zip(core.ports, core.nodes) if n in nodes}
    if len(nodes) == 2 and (side.get(nodes[0]) == "n" or side.get(nodes[1]) == "p"):
        return nodes[::-1]
    return nodes


def renamed(text: str, roles: dict[str, str]) -> str:
    """`text` with the primitive's transistors renamed to the circuit's: C2_M1 -> C2_XM3."""
    def rename(m: re.Match) -> str:
        element, _, role = m.group(0).partition("_")
        return f"{element}_{roles[role]}" if role in roles else m.group(0)
    return IDENTIFIER.sub(rename, text)


def transistor_level(design: str, units: list[Unit], subckts: dict[str, Subckt],
                     instances: dict[str, dict], circuit_ports: list[str], rails: set[str]
                     ) -> tuple[View, list[str], dict[str, str]]:
    """Level 0: every block built from its primitive's model, transistors renamed; also
    the ports, and the pairs' tails (node -> pair)."""
    view, tails, blocks = View(), {}, {}
    for u in units:
        if u.element.kind != "X":
            continue
        block, inst = subckts[u.element.rest[0]], instances[u.name]
        path = primitive_model(design, inst["primitive"])
        if not path.is_file():
            raise SystemExit(f"{shown(path)}: not found; run netlist-gen.py {design} first")
        model, roles = read_subckt(path), inst["transistors"]
        devices = {e.name: e for e in block.elements}
        elements, mirror = [], {}
        for e in model.elements:
            new = Element(renamed(e.name, roles), [renamed(n, roles) for n in e.nodes],
                          [renamed(t, roles) for t in e.rest])
            twin = TWIN.fullmatch(new.rest[-1]) if new.rest else None
            if twin:  # a mirror image, taking its twin's value: the same device or nothing
                mine, theirs = new.name.partition("_")[2], twin.group(1).partition("_")[2]
                if sorted(t.lower() for t in devices[mine].rest) != \
                        sorted(t.lower() for t in devices[theirs].rest):
                    raise SystemExit(
                        f"{u.name} = {block.name}: {shown(path)} takes {mine} to be the mirror "
                        f"image of {theirs}, but the circuit sizes them differently:\n"
                        f"  {devices[mine].line()}\n  {devices[theirs].line()}")
                mirror[mine] = theirs
            elements.append(new)
        # Ports the model lacks went to GND: rails, and a pair's tail (a virtual ground).
        kept = {p.lower() for p in model.ports}
        on_gnd = [p for p in block.ports if p.lower() not in kept]
        for port, node in zip(block.ports, u.element.nodes):
            if port in on_gnd and port.lower() not in rails | GROUND:
                tails[node] = u.name
        blocks[u.name] = (block, model.ports, elements, mirror, on_gnd, path)
    grounded = rails | GROUND | {n.lower() for n in tails}

    def on_top(node: str) -> str:
        return GND if node.lower() in grounded else node

    for u in units:
        if u.element.kind != "X":
            nodes = [on_top(n) for n in u.element.nodes]
            if len({n.lower() for n in nodes}) > 1:  # not if both its ends are on GND now
                view.top.append(Element(u.name, nodes, u.element.rest))
            continue
        block, ports, elements, mirror, on_gnd, path = blocks[u.name]
        node = {p.lower(): n for p, n in zip(block.ports, u.element.nodes)}
        nodes = [GND if p.lower() in GROUND else on_top(node[p.lower()]) for p in ports]
        view.top.append(Call(u.name, block.name, ports, nodes))
        roles = ", ".join(f"{c} as {t}" for t, c in instances[u.name]["transistors"].items())
        grounds = [p if p.lower() in rails else f"{p} (virtual ground)" for p in on_gnd]
        lines = [f"* {block.name}: {path.relative_to(RESULTS / design).as_posix()}, with {roles}"
                 + (f"; {', '.join(grounds)} on GND" if grounds else ""),
                 f".subckt {block.name} {' '.join(ports)}"]
        devices, owner = {e.name: e for e in block.elements}, None
        for e in elements:  # each transistor's elements under its line in the circuit
            mine = e.name.partition("_")[2]
            if mine != owner and mine in devices:
                lines.append(f"* {devices[mine].line()}"
                             + (f"  (mirror image of {mirror[mine]}: same values)"
                                if mine in mirror else ""))
                owner = mine
            lines.append(e.line())
        view.definitions[block.name] = [*lines, f".ends {block.name}"]
    return view, unique(on_top(p) for p in circuit_ports), tails


def abstract_level(zero: View, instances: dict[str, dict]) -> View:
    """Level 1: every primitive replaced by the abstract model in its folder."""
    view = View()
    for item in zero.top:
        if not isinstance(item, Call):
            view.top.append(item)
            continue
        path = REPO / instances[item.name]["library"] / ABSTRACT
        if not path.is_file():
            raise SystemExit(f"{shown(path)}: not found; {item.name} = {item.subckt} needs it")
        model = read_subckt(path)
        under, left = place(model.ports, item, shown(path))
        node = {p.lower(): n for p, n in zip(item.ports, item.nodes)}
        view.top.append(Call(item.name, item.subckt, model.ports,
                             [node.get(p.lower(), GND) for p in under],
                             f"{', '.join(left)} left open" if left else "", under))
        view.definitions[item.subckt] = [
            f"* {item.subckt}: the abstract model of {shown(path.parent)}",
            f".subckt {item.subckt} {' '.join(model.ports)}",
            *(e.line() for e in model.elements),
            f".ends {item.subckt}"]
    return view


def amplifier_level(units: list[Unit], one: View,
                    ground: set[str]) -> tuple[View | None, str]:
    """Level 2: every amplifier as transconductance-amplifier-ssm.spice; or None, and why
    not. `ground`: the nodes on GND in differential mode, in lower case."""
    model = read_subckt(AMPLIFIER)
    port = {p.lower(): p for p in model.ports}
    if sorted(port) != sorted(["gnd", "vinp", "vinn", "ioutp", "ioutn"]):
        raise SystemExit(f"{shown(AMPLIFIER)}: its ports are {' '.join(model.ports)}, "
                         f"not GND, Vinp, Vinn, Ioutp and Ioutn")
    calls = {c.name: c for c in one.top if isinstance(c, Call)}
    by_subckt = {c.subckt: c for c in calls.values()}
    passives = {e.name: e for e in one.top if isinstance(e, Element)}
    view = View()
    for u in units:
        name = u.element.rest[0] if u.element.kind == "X" else u.name
        if u.members:
            cores = [calls[m] for m, kind in u.members.items() if kind == GM]
            if len(cores) != 1:
                return None, f"{u.name} = {name} holds {len(cores)} gm cores, not one"
            if not (1 <= len(u.inputs) <= 2 and 1 <= len(u.outputs) <= 2):
                return None, (f"{u.name} = {name} has {len(u.inputs)} inputs and "
                              f"{len(u.outputs)} outputs, not one or two of each")
            # A single input on Vinn (Vinp on GND), a single output on Ioutp (Ioutn open).
            opened = f"{port['ioutn']}_{u.name}"
            vinp, vinn = polarity(u.inputs, cores[0]) if len(u.inputs) == 2 else \
                (GND, u.inputs[0])
            ioutp, ioutn = [*polarity(u.outputs, cores[0]), opened][:2]
            on = {"gnd": GND, "vinp": vinp, "vinn": vinn, "ioutp": ioutp, "ioutn": ioutn}
            nodes = [GND if on[p.lower()].lower() in ground else on[p.lower()]
                     for p in model.ports]
            single = [(end, how) for end, how, count in
                      (("input", f"{port['vinp']} on GND", len(u.inputs)),
                       ("output", f"{port['ioutn']} open", len(u.outputs))) if count == 1]
            about = (f"one {' and one '.join(e for e, _ in single)}, so "
                     f"{' and '.join(h for _, h in single)}") if single else ""
            view.top.append(Call(u.name, name, model.ports, nodes, about,
                                 open=[port["ioutn"]] if ioutn == opened else []))
            members = [(calls.get(m) or passives.get(m), kind) for m, kind in u.members.items()]
            view.definitions[name] = [
                f"* {name}: {AMPLIFIER.name}, for level 1's",
                *(f"*   {item.line()}   ({kind})" for item, kind in members if item),
                f"* inputs {', '.join(u.inputs)}; outputs {', '.join(u.outputs)}",
                f".subckt {name} {' '.join(model.ports)}",
                *(e.line() for e in model.elements),
                f".ends {name}"]
        elif u.element.kind == "X":  # a primitive no amplifier took
            c = by_subckt[name]
            view.top.append(Call(u.name, c.subckt, c.ports, c.nodes, c.about))
            view.definitions[name] = one.definitions[name]
        elif u.name in passives:     # not if both its ends went to GND
            view.top.append(passives[u.name])
    return view, ""


def blocks_of(views: list[View], amplifiers: list[Unit], primitives: list[Unit],
              instances: dict[str, dict], files: list[str], circuit: str,
              ground: set[str]) -> dict[str, dict]:
    """Every block's record for mna-solve.py and verify.py, from the top level down."""
    blocks, parent, path = {}, {}, {}
    calls = {c.name: c for c in views[1].top if isinstance(c, Call)}
    passives = {e.name: e for e in views[1].top if isinstance(e, Element)}
    cores = {u.name: u for u in primitives if u.kind == GM}
    if len(views) > 2:
        tops = {c.name: c for c in views[2].top if isinstance(c, Call)}
        path = {c.subckt: [c.name] for c in tops.values()}  # what the top level calls
        for u in amplifiers:
            if not u.members:
                continue
            amp, made = tops[u.name], []
            for m in u.members:  # as level 1 wires them
                if m in calls:
                    made.append({"instance": m, "subckt": calls[m].subckt,
                                 "nodes": calls[m].nodes})
                    parent[calls[m].subckt] = amp.subckt
                    path[calls[m].subckt] = [amp.name, m]
                elif m in passives:
                    e = passives[m]
                    made.append({"instance": m, "element": [e.name, *e.nodes, *e.rest]})
            pair = [p for p in amp.ports if p.lower() in ("vinp", "vinn")] \
                if len(u.inputs) == 2 else []
            core = next(cores[m] for m in u.members if m in cores)
            rest = [n for n in core.outputs if n not in u.outputs and n.lower() not in ground]
            blocks[amp.subckt] = {"level": 2, "path": path[amp.subckt], "parent": circuit,
                                  "netlist": files[1], "made_of_netlist": files[1],
                                  "made_of": made,
                                  "ports": {p: n for p, n in zip(amp.ports, amp.nodes)
                                            if p not in amp.open},
                                  "open": {p: rest[0] if len(rest) == 1 else None
                                           for p in amp.open},
                                  "differential_inputs": pair}
    zero = {c.name: c for c in views[0].top if isinstance(c, Call)}
    for c in calls.values():  # each primitive, as its level-0 block
        z = zero[c.name]
        blocks[c.subckt] = {"level": 1, "path": path.get(c.subckt, [c.name]),
                            "parent": parent.get(c.subckt, circuit),
                            "netlist": files[1], "made_of_netlist": files[0],
                            "made_of": [{"instance": c.name, "subckt": z.subckt,
                                         "nodes": z.ports}],
                            "ports": dict(zip(c.ports, c.under)),
                            "transistors": list(instances[c.name]["transistors"].values())}
    return blocks


def render(header: str, sections: list[tuple[str, dict[str, list[str]]]],
           top: list[Call | Element], name: str, ports: list[str]) -> str:
    """A small-signal netlist: each section's subcircuits, then .subckt `name` on `top`."""
    lines = comment(header)
    for title, definitions in sections:
        if title and definitions:
            lines += ["", *comment(title)]
        for block in definitions.values():
            lines += ["", *block]
    touched = {n.lower() for item in top for n in item.nodes}
    lines += ["", f".subckt {name} {' '.join(ports)}"]
    lines += [f"* {p}: nothing at this level connects to it"
              for p in ports if p.lower() not in touched]
    for item in top:
        lines += [item.note(), item.line()] if isinstance(item, Call) else [item.line()]
    lines.append(f".ends {name}")
    return "\n".join(lines) + "\n"


def group(design: str, decision: dict | None = None) -> tuple[list[list[Unit]], dict, dict]:
    """The hierarchy's levels up to its root, each as its top-level units from level 1:
    grouped by the rules, amplifiers() then cascades(), or by `decision`, a decided
    grouping (README.md); with the manifest and the netlist's subcircuits."""
    out = RESULTS / design
    if not (out / MANIFEST).is_file():
        raise SystemExit(f"{shown(out / MANIFEST)}: not found; run "
                         f"extract-primitives.py {design} first")
    manifest = json.loads((out / MANIFEST).read_text(encoding="utf-8"))
    grounded = {r.lower() for r in manifest["rails"]} | GROUND
    circuit, netlist = manifest["subckt"], manifest["netlist"]

    units, subckts = first_level(out, manifest, grounded)
    if decision is not None:
        errors = check_decision(decision, units, grounded)
        if errors:
            raise SystemExit("the grouping does not hold:\n"
                             + "\n".join(f"  {e}" for e in errors))
    ports, taken = subckts[circuit].ports, set(subckts)
    levels = [units]  # each level's top-level units, from level 1
    print(f"{design}: {netlist}, level 1: "
          + ", ".join(f"{u.name} ({u.kind})" for u in units)
          + ("; grouped as decided" if decision is not None else ""))

    def is_root(units: list[Unit]) -> bool:
        """One subcircuit left at the top, on exactly the circuit's ports."""
        return (len(units) == 1 and units[0].element.kind == "X"
                and units[0].element.nodes == ports)

    while not is_root(levels[-1]):
        level = len(levels) + 1
        if decision is None:
            groups = amplifiers(levels[-1], grounded) if level == 2 else cascades(levels[-1])
        else:
            groups = decided(decision, level, levels)
        whole = not groups
        if whole:  # the grouping stops short of the root: gather what is left into it
            groups = [list(levels[-1])]
        levels.append(regroup(levels[-1], groups, ports, grounded, taken, circuit, whole,
                              join=decision is None))
        print(f"  level {level}: " + "; ".join(
            f"{u.name} = {u.element.rest[0]} ({', '.join(u.members)})"
            if u.members else u.name for u in levels[-1]))
    root = levels[-1][0]
    print(f"  root at level {len(levels)}: {root.name} = {root.element.rest[0]}, "
          f"on the circuit's ports {' '.join(root.element.nodes)}")
    return levels, manifest, subckts


def build(design: str, decision: dict | None = None) -> list[Path]:
    """Build the hierarchy up to its root, by the rules or as `decision` groups it; write its
    small-signal levels and hierarchy.json."""
    out = RESULTS / design
    levels, manifest, subckts = group(design, decision)
    rails = {r.lower() for r in manifest["rails"]}
    grounded = rails | GROUND
    circuit, netlist = manifest["subckt"], manifest["netlist"]
    ports = subckts[circuit].ports
    root = levels[-1][0]

    # The small-signal model, a level at a time.
    instances = {i["instance"]: i for i in manifest["instances"]}
    zero, model_ports, tails = transistor_level(design, levels[0], subckts, instances, ports,
                                                rails)
    views = [zero, abstract_level(zero, instances)]
    if len(levels) > 1:
        two, why = amplifier_level(levels[1], views[1],
                                   grounded | {n.lower() for n in tails})
        if two:
            views.append(two)
        else:
            print(f"  no {MODE} level 2: {why}")
    # Two netlists: level 0, then every level above it, the circuit built from the top one.
    name, top = f"{circuit}_{MODE}", len(views) - 1
    files = [f"{design}_{MODE}_primitives.spice", f"{design}_{MODE}.spice"]
    head = f".subckt {circuit} of {netlist} in {MODE} mode ({ASSUMES})"
    done = "Written by build-hierarchy.py; regenerate it, do not edit it."
    tail = " and ".join(f"{node}, the tail of {pair}" for node, pair in tails.items())
    what = [f"every primitive block built out of the model netlist-gen.py made of its "
            f"primitive, primitive-models/<primitive>_DM.spice, the primitive's transistors "
            f"renamed to the block's, <element>_<transistor>. The rails are on GND"
            + (f", and so is {tail}: a virtual ground in {MODE} mode" if tails else ""),
            f"every primitive replaced by the abstract model in its folder under "
            f"primitives/, its ports on the nodes of the same-named ports in {files[0]}",
            f"every amplifier replaced by {shown(AMPLIFIER)}, with Vinp and Vinn on its "
            f"inputs and Ioutp and Ioutn on its outputs -- a single input on Vinn with "
            f"Vinp on GND, a single output on Ioutp with Ioutn open"]
    titles = ["", "Level 1: every primitive, as the abstract model in its folder under "
                  "primitives/",
              f"Level 2: every amplifier, as {shown(AMPLIFIER)}"]
    written = [write_text(out / files[0], render(
        f"{head}, at level 0 of its hierarchy: {what[0]}. {done}",
        [("", zero.definitions)], zero.top, name, model_ports))]
    above = "; ".join(f"at level {k}, {what[k]}" for k in range(1, top + 1))
    sections, seen = [], set()
    for k in range(1, top + 1):  # each level's own subcircuits, once
        sections.append((titles[k], {n: b for n, b in views[k].definitions.items()
                                     if n not in seen}))
        seen |= set(views[k].definitions)
    written.append(write_text(out / files[1], render(
        f"{head}, every level of its hierarchy above the primitive blocks of {files[0]}, "
        f"as subcircuits: {above}. .subckt {name} is built from level {top}. {done}",
        sections, views[top].top, name, model_ports)))
    record = {"design": design, "circuit": manifest["circuit"], "netlist": netlist,
              "subckt": circuit,
              "root": {"level": len(levels), "instance": root.name,
                       "subckt": root.element.rest[0], "kind": root.kind,
                       "ports": root.element.nodes},
              "levels": [{"level": k, "top": summary(units)}
                         for k, units in enumerate(levels, 1)],
              **({"grouping": {"by": "decision", **decision}} if decision is not None else {}),
              MODE: {"assumes": ASSUMES, "subckt": name, "ports": model_ports,
                     "primitives": files[0], "netlist": files[1], "top_level": top,
                     "blocks": blocks_of(views, levels[1] if top == 2 else [], levels[0],
                                         instances, files, name,
                                         grounded | {n.lower() for n in tails})}}
    written.append(write_text(out / HIERARCHY, json.dumps(record, indent=2) + "\n"))
    print(f"  {MODE} mode: .subckt {name} {' '.join(model_ports)}, the rails"
          + "".join(f" and {node} (the tail of {pair})" for node, pair in tails.items())
          + " on GND")
    print("  wrote " + ", ".join(shown(p) for p in written))
    return written


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("design", help="the design under results/ (5t-ota)")
    parser.add_argument("--grouping", type=Path,
                        help="group as this decided grouping, a JSON file, instead of by the "
                             "rules (README.md)")
    args = parser.parse_args(argv[1:])
    decision = json.loads(args.grouping.read_text(encoding="utf-8")) if args.grouping else None
    build(args.design, decision)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
