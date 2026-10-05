"""Merge the abstract models of a circuit's primitives into the circuit's own.

Reads ``results/<design>/primitives.json``, written by extract-primitives.py,
and for every instance it lists, its primitive's ``abstract_model.spice`` and
the ``abstract_values.json`` that ``solve.py --write`` left beside it, in the
primitive's folder under ``primitives/``. Writes:

    results/<design>/<design>_abstract.spice    the circuit's abstract model
    results/<design>/<design>_equations.json    what each of its elements is

Each instance's abstract model goes in with its ports on the circuit nodes
recorded for it and its reference on GND, the small-signal ground, where the
circuit's rails go too; a node internal to it gets one copy per instance. Its
elements are renamed ``<element>_<instance>`` (``C12_pmos_current_mirror``).
Their values go into the equations file with the primitive's transistors
renamed to the circuit's: the NMOS mirror's ``R1_M1`` becomes ``R1_XM6``, XM6
being the transistor that plays its M1. The file also says what every template
element is.

A primitive whose values take one transistor's for another's -- the diff pair's
M2 is M1's mirror image -- is only merged where the two circuit transistors
behind them are identical: same cell, same sizes.

A primitive port its abstract model leaves out is not connected by it. The diff
pair's tail, a virtual ground in its differential-mode model, carries none of
the pair's elements, so the merged model is the circuit's differential-mode
view.

    python primitives/merge_models.py 5t-ota
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

from analog_sizing.fsutil import write_text

from netlist import GND, GROUND, REPO, RESULTS, Element, read_subckt, shown

PRIMITIVES = Path(__file__).parent
TEMPLATE = PRIMITIVES / "MOSFET-ssm.spice"
MANIFEST = "primitives.json"
ABSTRACT = "abstract_model.spice"
SMALL_SIGNAL = "small_signal_model.spice"
VALUES = "abstract_values.json"

SYMBOL = re.compile(r"\{([A-Za-z_]\w*)\}")  # a value naming the symbol it stands for
IDENTIFIER = re.compile(r"[A-Za-z_]\w*")


def legend(template: Path) -> dict[str, str]:
    """What each template element is, by the transistor terminals it joins."""
    meaning = {}
    for e in read_subckt(template).elements:
        if e.kind == "G":
            d, s, cp, cn = e.nodes
            meaning[e.name] = f"VCCS from {d} to {s}, controlled by V({cp}) - V({cn})"
        else:
            meaning[e.name] = f"{e.kind} between {e.nodes[0]} and {e.nodes[1]}"
    return meaning


def twins(small_signal: Path) -> dict[str, str]:
    """The transistors that take another's values there: ``{"M2": "M1"}``."""
    found = {}
    for e in read_subckt(small_signal).elements:
        named = SYMBOL.fullmatch(e.rest[-1]) if e.rest else None
        if named and "_" in e.name and "_" in named.group(1):
            found[e.name.split("_", 1)[1]] = named.group(1).split("_", 1)[1]
    return found


def in_circuit(expression: str, roles: dict[str, str]) -> str:
    """`expression` with the primitive's transistor symbols renamed to the circuit's."""
    def rename(m: re.Match) -> str:
        element, _, role = m.group(0).partition("_")
        return f"{element}_{roles[role]}" if role in roles else m.group(0)
    return IDENTIFIER.sub(rename, expression)


def merge(design: str) -> tuple[Path, Path]:
    """Write the circuit's abstract model and its equations; return both paths."""
    out = RESULTS / design
    if not (out / MANIFEST).is_file():
        raise SystemExit(f"{shown(out / MANIFEST)}: not found; run "
                         f"extract-primitives.py {design} first")
    manifest = json.loads((out / MANIFEST).read_text(encoding="utf-8"))
    circuit = {e.name: e for e in read_subckt(REPO / manifest["circuit"]).elements}
    grounded = set(manifest["rails"]) | GROUND

    def on_circuit(node: str) -> str:
        return GND if node.lower() in grounded else node

    ports = list(dict.fromkeys(on_circuit(p) for p in manifest["ports"]))
    name = f"{manifest['subckt']}_abs"
    lines = [f"* Abstract model of .subckt {manifest['subckt']} in {manifest['circuit']},",
             "* merged by merge_models.py from its primitives' abstract models. The",
             f"* element values are in {design}_equations.json. Regenerate it; do not edit it.",
             f".subckt {name} {' '.join(ports)}"]
    elements: dict[str, dict] = {}
    instances: dict[str, dict] = {}
    matched: dict[str, str] = {}
    notes: list[str] = []

    for inst in manifest["instances"]:
        tag, roles = inst["subckt"], inst["transistors"]
        library = REPO / inst["library"]
        for needed in (ABSTRACT, SMALL_SIGNAL, VALUES):
            if not (library / needed).is_file():
                raise SystemExit(f"{shown(library / needed)}: not found; run netlist-gen.py "
                                 f"and solve.py --write on {shown(library)} first")
        solved = json.loads((library / VALUES).read_text(encoding="utf-8"))
        abstract = read_subckt(library / ABSTRACT)

        # Values written for mirror-image transistors hold only where the
        # circuit's two are the same device.
        pairs = {roles[a]: roles[b] for a, b in twins(library / SMALL_SIGNAL).items()}
        for a, b in pairs.items():
            sized = [sorted(t.lower() for t in circuit[x].rest) for x in (a, b)]
            if sized[0] != sized[1]:
                raise SystemExit(f"{tag}: {inst['primitive']}'s values take {a} to be {b}'s "
                                 f"mirror image, but the circuit sizes them differently:\n"
                                 f"  {circuit[a].line()}\n  {circuit[b].line()}")
        matched.update(pairs)

        port = {p.lower(): on_circuit(n) for p, n in inst["ports"].items()}
        own = {p.lower() for p in abstract.ports}

        def place(node: str) -> str:
            key = node.lower()
            if key in GROUND:
                return GND
            if key in port:
                return port[key]
            if key in own:
                raise SystemExit(f"{shown(library / ABSTRACT)}: port {node} is not one of "
                                 f"{inst['primitive']}'s")
            return f"{node}_{tag}"  # internal to the abstract model: one per instance

        devices = ", ".join(f"{c} as {t}" for t, c in roles.items())
        lines.append(f"* {tag}: {inst['primitive']} with {devices}")
        for e in abstract.elements:
            control = [f"{e.rest[0]}_{tag}"] if e.kind in "FH" else []
            value = e.rest[len(control):len(control) + 1]
            named = SYMBOL.fullmatch(value[0]) if value else None
            symbol = named.group(1) if named else e.name
            nodes = [place(n) for n in e.nodes]
            merged = f"{e.name}_{tag}"
            lines.append(Element(merged, nodes, [*control, *([f"{{{symbol}_{tag}}}"]
                                                             if named else [])]).line())
            elements[merged] = {"instance": tag, "element": e.name, "nodes": nodes,
                                "symbol": f"{symbol}_{tag}",
                                "expression": in_circuit(solved["values"][symbol], roles)}

        used = {n.lower() for e in abstract.elements for n in e.nodes}
        unused = [p for p in inst["ports"] if p.lower() not in used | grounded]
        if unused:
            notes.append(f"{tag}: its abstract model leaves out "
                         + ", ".join(f"{p} ({inst['ports'][p]})" for p in unused))
        instances[tag] = {"primitive": inst["primitive"], "library": inst["library"],
                          "transistors": roles, "ports": inst["ports"],
                          "exact": solved["exact"], "notes": solved["notes"]}

    if manifest["passives"]:
        lines.append("* passives outside every primitive, as the circuit has them")
    for p in manifest["passives"]:
        nodes = [on_circuit(n) for n in p["nodes"]]
        lines.append(Element(p["name"], nodes).line())
        elements[p["name"]] = {"instance": None, "element": p["name"], "nodes": nodes,
                               "symbol": p["name"], "expression": p["name"],
                               "value": " ".join(p["rest"])}
    lines.append(f".ends {name}")

    spice = write_text(out / f"{design}_abstract.spice", "\n".join(lines) + "\n")
    record = {
        "circuit": manifest["circuit"],
        "abstract_model": shown(spice),
        "ground": "GND, the small-signal ground, stands for the rails: "
                  + ", ".join(p for p in manifest["ports"] if p.lower() in grounded),
        "symbols": {"template": shown(TEMPLATE), "meaning": legend(TEMPLATE),
                    "naming": "<template element>_<transistor>: C2_XM3 is the "
                              "template's C2 for transistor XM3"},
        "matched": matched,
        "elements": elements,
        "instances": instances,
        "notes": notes,
    }
    equations = write_text(out / f"{design}_equations.json",
                           json.dumps(record, indent=2) + "\n")

    print(f"{design}: {len(instances)} instances merged into .subckt {name} "
          f"({len(elements)} elements)")
    width = max(map(len, instances))
    for tag, inst in instances.items():
        verdict = "exact" if inst["exact"] else "low-frequency fit"
        print(f"  {tag:<{width}}  {verdict}, from {inst['library']}")
    if matched:
        print("  matched       " + ", ".join(f"{a} = {b}" for a, b in matched.items()))
    for note in notes:
        print(f"  note: {note}")
    print(f"  wrote {shown(spice)} and {shown(equations)}")
    return spice, equations


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("design", help="the design under results/ (5t-ota)")
    args = parser.parse_args(argv[1:])
    merge(args.design)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
