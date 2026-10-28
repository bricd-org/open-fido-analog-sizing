"""The hierarchy agent's toolbox: the only command hierarchy-agent.py lets it run.

    python src/stage1_hierarchy/hierarchy-tools.py <command> <topology> [options]

    library                    the primitive library: each primitive's role, circuit model, ports
    circuit         TOPOLOGY   the netlist, each transistor's polarity, and what touches each node
    candidates      TOPOLOGY   every placement the deterministic matcher finds, and the cover it
                               would pick  [--rails NODE ...]
    place           TOPOLOGY   check a decomposition against the matching rules and, if it passes,
                               write step 1's outputs
                               --rails NODE ... --instance PRIMITIVE M1=XM1 ...
    netlist-gen     TOPOLOGY   step 2: each primitive's small-signal model (netlist-gen.py)
    check-models    TOPOLOGY   step 2, checked: each model against its primitive's full
                               transistor-level small-signal model, numerically
    units           TOPOLOGY   level 1's units, the things step 3 groups: their nodes, and each
                               gm core's inputs (gates), outputs (drains) and tail (sources)
    group           TOPOLOGY   step 3 as decided: check a grouping and, if it holds, write the
                               levels  --amplifier NAME CORE [MEMBER ...] ...
                                       [--multistage AMP AMP [UNIT ...]] ...
    rule-grouping   TOPOLOGY   how build-hierarchy.py's rules would group level 1; writes nothing
    build-hierarchy TOPOLOGY   step 3 by the rules: group the primitives, write the levels
    show-hierarchy  TOPOLOGY   step 3's result, summarised from hierarchy.json
    check-level0    TOPOLOGY   step 3, checked: level 0 against the whole circuit's full
                               transistor-level small-signal model, numerically

Each one can also be run by hand. README.md, beside this file, says how the agent uses them.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

from netlist import (GROUND, MOSFET, PRIMITIVES, RAILS, REPO, RESULTS, Subckt,
                     primitive_model, read_subckt, read_subckts, shown, topology)

HERE = Path(__file__).parent


def _load(name: str, file: str):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    module = sys.modules[name] = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


xp = _load("extract_primitives", "extract-primitives.py")  # the matcher and the writer
bh = _load("build_hierarchy", "build-hierarchy.py")        # step 3, grouped either way

TEMPLATE = PRIMITIVES / "mosfet-ssm.spice"
ABSTRACT = "abstract_model.spice"
PATTERN_RAILS = {r.lower() for r in RAILS} | GROUND  # a primitive's rail ports, by name
TWIN = re.compile(r"\{([A-Za-z_]\w*)\}")
GND = "gnd"
# Dummy device values for the numeric checks, log-uniform as in verify.py: a small
# transistor's C, gm and ro. gmb is taken as a fifth of the same transistor's gm.
DUMMY = {"C": (1e-15, 1e-14), "G": (5e-5, 5e-4), "R": (2e4, 2e5), "L": (1e-9, 1e-8)}
GMB = 0.2
SEED = 1
FREQS = [1e3, 1e6, 1e8, 1e9, 1e10]
EXACT = 1e-9  # a relative error below this is numerical noise
SCALE = {"t": 1e12, "g": 1e9, "meg": 1e6, "k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9,
         "p": 1e-12, "f": 1e-15, "a": 1e-18}


# ----------------------------------------------------------------------
# inspecting
# ----------------------------------------------------------------------
def library() -> dict[str, tuple[Path, Subckt]]:
    """Every primitive, by its folder under primitives/: the folder and its circuit model."""
    entries = {}
    for model in sorted(PRIMITIVES.rglob(xp.MODEL)):
        entries[model.parent.relative_to(PRIMITIVES).as_posix()] = (model.parent,
                                                                     read_subckt(model))
    if not entries:
        raise SystemExit(f"{shown(PRIMITIVES)}: no primitive to match")
    return entries


def cmd_library(_args) -> int:
    parts = []
    for name, (folder, _) in library().items():
        abstract = folder / ABSTRACT
        ports = " ".join(read_subckt(abstract).ports) if abstract.is_file() else "(none yet)"
        parts.append(f"### {name}\n{xp.MODEL}:\n```spice\n"
                     f"{(folder / xp.MODEL).read_text(encoding='utf-8').strip()}\n```\n"
                     f"abstract model ports: {ports}")
    print("\n\n".join(parts))
    print("\nA primitive's rail ports are those named " + ", ".join(RAILS) + ", GND or 0.")
    return 0


def cmd_circuit(args) -> int:
    design, path = topology(args.topology)
    circuit = read_subckt(path)
    print(f"{design}: {shown(path)}\n")
    print(path.read_text(encoding="utf-8").strip())
    print(f"\nports: {' '.join(circuit.ports)}")
    print("transistors: " + ", ".join(f"{e.name} {e.polarity.upper()}MOS" if e.polarity
                                      else f"{e.name} ?" for e in circuit.elements
                                      if e.kind == "M"))
    touches: dict[str, list[str]] = {}
    spelling: dict[str, str] = {}
    for e in circuit.elements:
        ends = MOSFET if e.kind == "M" else [str(k + 1) for k in range(len(e.nodes))]
        for end, n in zip(ends, e.nodes):
            touches.setdefault(n.lower(), []).append(f"{e.name}.{end}")
            spelling.setdefault(n.lower(), n)
    ports = {p.lower() for p in circuit.ports}
    print("\nnode       touched by (d g s b: drain, gate, source, bulk)")
    for key, ends in touches.items():
        print(f"{spelling[key]:<10} {', '.join(ends)}" + ("   [port]" if key in ports else ""))
    return 0


def all_rails(given: list[str]) -> set[str]:
    return {r.lower() for r in RAILS} | {r.lower() for r in given}


def cmd_candidates(args) -> int:
    design, path = topology(args.topology)
    circuit = read_subckt(path)
    rails = all_rails(args.rails)
    found = []
    for folder in sorted(p.parent for p in PRIMITIVES.rglob(xp.MODEL)):
        found += xp.matches(folder, circuit, rails)
    print(f"{design}: rails taken as {', '.join(sorted(rails))}")
    print(f"{len(found)} placements pass the matching rules:")
    for k, m in enumerate(found, 1):
        roles = ", ".join(f"{t}={c}" for t, c in m.transistors.items())
        ports = ", ".join(f"{p}={m.port(p)}" for p in m.pattern.ports)
        print(f"  {k}. {m.category}/{m.primitive}: {roles}  ({ports})")
    transistors = [e.name for e in circuit.elements if e.kind == "M"]
    alone = [t for t in transistors if not any(t in m.devices for m in found)]
    if alone:
        print(f"no placement covers {', '.join(alone)}: no library primitive fits "
              f"{'it' if len(alone) == 1 else 'them'} under these rails")
        return 0
    chosen = xp.cover(found, transistors)
    if chosen is None:
        print("no combination of them uses every transistor exactly once")
    else:
        print("extract-primitives.py would pick: " + "; ".join(
            f"{m.category}/{m.primitive} " + ", ".join(f"{t}={c}" for t, c in
                                                      m.transistors.items()) for m in chosen))
    return 0


# ----------------------------------------------------------------------
# step 1
# ----------------------------------------------------------------------
def check(rails_given: list[str], instances: list[tuple[str, list[tuple[str, str]]]],
          circuit: Subckt, entries: dict) -> tuple[list, set[str], list[str]]:
    """A decomposition as matches, its rails, and every matching rule it breaks: the rules
    extract-primitives.py places a primitive by. `instances`: (primitive, [(role, device)])."""
    errors: list[str] = []
    devices = {e.name: e for e in circuit.elements if e.kind == "M"}
    spelled = {n.lower() for e in circuit.elements for n in e.nodes} | \
        {p.lower() for p in circuit.ports}
    ports = {p.lower() for p in circuit.ports}

    rails = set()
    for r in rails_given:
        if r.lower() in spelled:
            rails.add(r.lower())
        else:
            errors.append(f"rail {r}: the circuit has no such node")
    on_rail = rails | GROUND

    found, owner = [], {}
    for k, (primitive, pairs) in enumerate(instances, 1):
        what = f"instance {k} ({primitive})"
        if primitive not in entries:
            errors.append(f"{what}: no such primitive in the library ({', '.join(entries)})")
            continue
        folder, pattern = entries[primitive]
        roles = {t.name: t for t in pattern.elements}
        given: dict[str, str] = {}
        for role, dev in pairs:
            if role not in roles:
                errors.append(f"{what}: {role} is not a transistor of its circuit model "
                              f"({', '.join(roles)})")
            elif role in given:
                errors.append(f"{what}: {role} is given twice")
            elif dev not in devices:
                errors.append(f"{what}: {dev} is not a transistor of the circuit")
            else:
                given[role] = dev
        lacking = [r for r in roles if r not in given]
        if lacking:
            errors.append(f"{what}: no circuit transistor for {', '.join(lacking)}")
            continue
        if len(set(given.values())) < len(given):
            errors.append(f"{what}: one circuit transistor plays two of its transistors")
            continue

        nodes: dict[str, str] = {}  # primitive node, lower case -> circuit node
        taken: dict[str, str] = {}  # circuit node, lower case -> primitive node
        broken = False
        for role, dev in given.items():
            t, c = roles[role], devices[dev]
            if t.polarity != c.polarity:
                errors.append(f"{what}: {role} is {t.polarity.upper()}MOS, {dev} is "
                              f"{c.polarity.upper()}MOS")
                broken = True
                continue
            for terminal, a, b in zip(MOSFET, t.nodes, c.nodes):
                a_, b_ = a.lower(), b.lower()
                if a_ in nodes and nodes[a_].lower() != b_:
                    errors.append(f"{what}: {role}'s {terminal} puts its node {a} on {b}, "
                                  f"but it is already on {nodes[a_]}")
                    broken = True
                elif a_ not in nodes and b_ in taken:
                    errors.append(f"{what}: its nodes {taken[b_]} and {a} would both be on "
                                  f"{b}")
                    broken = True
                elif a_ not in nodes:
                    nodes[a_], taken[b_] = b, a
        if broken:
            continue

        inside = set(given.values())
        outside = {n.lower() for e in circuit.elements if e.name not in inside for n in e.nodes}
        pins = {p.lower() for p in pattern.ports}
        for a, b in nodes.items():
            if a in PATTERN_RAILS and b.lower() not in on_rail:
                errors.append(f"{what}: its rail port {a.upper()} is on {b}, which is not "
                              f"among the rails ({', '.join(sorted(rails)) or 'none'})")
            if a not in pins and (b.lower() in ports or b.lower() in outside):
                errors.append(f"{what}: its internal node {a} is on {b}, which reaches "
                              f"outside the instance")
        for dev in inside:
            if dev in owner:
                errors.append(f"{dev} is in instance {owner[dev]} and instance {k}")
            owner[dev] = k
        ordered = {t.name: given[t.name] for t in pattern.elements}
        found.append(xp.Match(folder, pattern, ordered, nodes))

    left = [t for t in devices if t not in owner]
    if left:
        errors.append(f"{', '.join(left)} {'is' if len(left) == 1 else 'are'} in no instance")
    return found, rails, errors


def cmd_place(args) -> int:
    design, path = topology(args.topology)
    circuit = read_subckt(path)
    _, passives = xp.parts(circuit, path)
    instances = []
    for spec in args.instance:
        primitive, pairs = spec[0], spec[1:]
        bad = [p for p in pairs if p.count("=") != 1]
        if bad:
            print(f"{primitive}: write each transistor as ROLE=DEVICE, e.g. M1=XM3, not "
                  f"{' '.join(bad)}")
            return 1
        instances.append((primitive, [tuple(p.split("=")) for p in pairs]))
    found, rails, errors = check(args.rails, instances, circuit, library())
    if errors:
        print("REJECTED; nothing was written:\n" + "\n".join(f"  {e}" for e in errors))
        return 1
    print(f"{design}: accepted, rails {', '.join(sorted(rails))}")
    xp.write(design, path, circuit, found, passives, all_rails(args.rails),
             {"extractor": {"script": "hierarchy-agent.py", "rails": sorted(rails)}})
    return 0


# ----------------------------------------------------------------------
# steps 2 and 3, run as they are
# ----------------------------------------------------------------------
def run_step(script: str, design: str) -> int:
    print(f"$ python {script} {design}", flush=True)
    return subprocess.run([sys.executable, str(HERE / script), design]).returncode


def cmd_netlist_gen(args) -> int:
    return run_step("netlist-gen.py", topology(args.topology)[0])


def cmd_build_hierarchy(args) -> int:
    return run_step("build-hierarchy.py", topology(args.topology)[0])


def level_one(design: str):
    """Level 1's units as build-hierarchy.py reads them, and the nodes on the rails."""
    out = RESULTS / design
    manifest = json.loads((out / "primitives.json").read_text(encoding="utf-8"))
    grounded = {r.lower() for r in manifest["rails"]} | GROUND
    units, _ = bh.first_level(out, manifest, grounded)
    return units, manifest, grounded


def cmd_units(args) -> int:
    design, _ = topology(args.topology)
    if not (RESULTS / design / "primitives.json").is_file():
        print("step 1's outputs are not there; run place first")
        return 1
    units, manifest, grounded = level_one(design)
    ports = {i["instance"]: i["ports"] for i in manifest["instances"]}
    print(f"{design}: level 1, the units step 3 groups (rails {', '.join(manifest['rails'])} "
          f"are AC ground)")
    for u in units:
        if u.element.kind == "X":
            pins = ", ".join(f"{p}={n}" for p, n in ports[u.name].items())
            print(f"  {u.name}  {u.element.rest[0]}  ({u.kind})  {pins}")
            if u.kind == bh.GM:
                print(f"      gm core: inputs (gates) {', '.join(u.inputs)}; outputs (drains) "
                      f"{', '.join(u.outputs)}; tail (sources) {', '.join(u.tail) or 'on a rail'}")
        else:
            print(f"  {u.name}  {u.kind}  {' '.join(u.element.nodes)}  "
                  f"{' '.join(u.element.rest)}")
    return 0


def cmd_group(args) -> int:
    design, _ = topology(args.topology)
    if not (RESULTS / design / "primitives.json").is_file():
        print("step 1's outputs are not there; run place first")
        return 1
    decision = {"amplifiers": [{"name": a[0], "core": a[1], "members": a[2:]}
                               for a in args.amplifier],
                "multistage": [list(m) for m in args.multistage]}
    bad = [a[0] for a in args.amplifier if len(a) < 2]
    if bad:
        print(f"REJECTED: give each amplifier as NAME CORE [MEMBER ...]: {', '.join(bad)}")
        return 1
    try:
        bh.build(design, decision)
    except SystemExit as e:
        print(f"REJECTED; nothing was written:\n{e}")
        return 1
    print()
    return cmd_show_hierarchy(args)


def cmd_rule_grouping(args) -> int:
    design, _ = topology(args.topology)
    if not (RESULTS / design / "primitives.json").is_file():
        print("step 1's outputs are not there; run place first")
        return 1
    print(f"build-hierarchy.py's rules would group {design} as follows (nothing is written):")
    try:
        bh.group(design)
    except SystemExit as e:
        print(f"the rules fail: {e}")
    return 0


def cmd_show_hierarchy(args) -> int:
    design, _ = topology(args.topology)
    path = RESULTS / design / "hierarchy.json"
    if not path.is_file():
        print(f"{shown(path)}: not found; run build-hierarchy first")
        return 1
    h = json.loads(path.read_text(encoding="utf-8"))
    print(f"{design}: root at level {h['root']['level']}: {h['root']['instance']} = "
          f"{h['root']['subckt']} ({h['root']['kind']}), on {' '.join(h['root']['ports'])}")
    for level in h["levels"]:
        print(f"level {level['level']}:")
        for u in level["top"]:
            line = f"  {u['instance']} {u.get('subckt', '')} ({u['kind']})"
            if u.get("nodes"):
                line += f" on {' '.join(u['nodes'])}"
            if u.get("members"):
                line += "; members " + ", ".join(f"{m} ({k})" for m, k in u["members"].items())
            if u.get("inputs"):
                line += f"; inputs {', '.join(u['inputs'])}; outputs {', '.join(u['outputs'])}"
            print(line)
    d = h["differential"]
    print(f"differential mode ({d['assumes']}): .subckt {d['subckt']} {' '.join(d['ports'])}, "
          f"built from level {d['top_level']}")
    for name, b in d["blocks"].items():
        line = (f"  {name}: level {b['level']}, path {'_'.join(b['path'])}, ports "
                + ", ".join(f"{p}={n}" for p, n in b["ports"].items()))
        if b.get("open"):
            line += "; open " + ", ".join(f"{p} stands for {n}" for p, n in b["open"].items())
        if b.get("differential_inputs"):
            line += f"; differential inputs {', '.join(b['differential_inputs'])}"
        print(line)
    return 0


# ----------------------------------------------------------------------
# the numeric checks: a small nodal analysis with dummy values
# ----------------------------------------------------------------------
def spice_number(text: str) -> float:
    found = re.fullmatch(r"([-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?)(meg|[tgkmunpfa])?[a-z]*",
                         text.lower())
    if not found:
        raise SystemExit(f"{text}: not a value these checks can read")
    return float(found.group(1)) * SCALE.get(found.group(2) or "", 1.0)


class Values:
    """The same dummy value for a symbol wherever it appears, a twin taking its first's."""

    def __init__(self, twins: dict[str, str]):
        self.twins = twins  # transistor -> the transistor whose values it takes

    def __call__(self, symbol: str) -> float:
        elem, _, owner = symbol.partition("_")
        owner = self.twins.get(owner, owner)
        if elem.upper() == "G2" and owner:
            return GMB * self(f"G1_{owner}")
        low, high = DUMMY[elem[0].upper()]
        rng = random.Random(f"{SEED}:{elem}_{owner}")
        return math.exp(rng.uniform(math.log(low), math.log(high)))


def twins_in(elements) -> dict[str, str]:
    """The transistor twins a netlist names: C1_XM4 valued {C1_XM3} makes XM4 a twin of XM3."""
    twins = {}
    for e in elements:
        found = TWIN.fullmatch(e.rest[0]) if e.rest else None
        if found:
            twins[e.name.partition("_")[2]] = found.group(1).partition("_")[2]
    return twins


def grounded(node: str, rails: set[str]) -> str:
    return GND if node.lower() in rails | GROUND else node.lower()


def expanded(circuit: Subckt, rails: set[str]) -> list[tuple[str, list[str], str | float]]:
    """Every transistor as mosfet-ssm.spice, nothing pruned or grounded but the rails:
    (name, nodes, symbol or value)."""
    template = read_subckt(TEMPLATE)
    elements = []
    for e in circuit.elements:
        if e.kind != "M":
            elements.append((e.name, [grounded(n, rails) for n in e.nodes],
                             spice_number(e.rest[0])))
            continue
        connect = dict(zip(MOSFET, e.nodes))
        for t in template.elements:
            nodes = [connect.get(n.lower(), f"{e.name}.{n}") for n in t.nodes]
            elements.append((f"{t.name}_{e.name}", [grounded(n, rails) for n in nodes],
                             f"{t.name}_{e.name}"))
    return elements


def flattened(defs: dict[str, Subckt], name: str, node: dict[str, str], prefix: str = ""):
    """The elements of .subckt `name`, its subcircuit calls expanded."""
    out = []
    for e in defs[name].elements:
        nodes = [GND if n.lower() in GROUND else node.get(n.lower(), f"{prefix}{n.lower()}")
                 for n in e.nodes]
        if e.call:
            sub = defs[e.rest[0]]
            out += flattened(defs, sub.name, dict(zip((p.lower() for p in sub.ports), nodes)),
                             f"{prefix}{e.name}.")
            continue
        twin = TWIN.fullmatch(e.rest[0]) if e.rest else None
        value = twin.group(1) if twin else (spice_number(e.rest[0]) if e.rest else e.name)
        out.append((e.name, nodes, value))
    return out


def solve(elements, values: Values, driven: dict[str, complex], f: float):
    """Node voltages and the current into each driven node, every other node floating."""
    s = 2j * math.pi * f
    nodes = sorted({n for _, ns, _ in elements for n in ns} - {GND})
    at = {n: k for k, n in enumerate(nodes)}
    Y = np.zeros((len(nodes), len(nodes)), complex)

    def add(r: str, c: str, y: complex) -> None:
        if r in at and c in at:
            Y[at[r], at[c]] += y

    for name, ns, v in elements:
        value = v if isinstance(v, float) else values(v)
        kind = name[0].upper()
        if kind == "G":
            p, n, cp, cn = ns
            add(p, cp, value), add(p, cn, -value), add(n, cp, -value), add(n, cn, value)
            continue
        y = {"R": 1 / value, "C": s * value, "L": 1 / (s * value)}[kind]
        a, b = ns[:2]
        add(a, a, y), add(b, b, y), add(a, b, -y), add(b, a, -y)
    known = [n for n in driven if n in at]
    free = [n for n in nodes if n not in driven]
    K, U = [at[n] for n in known], [at[n] for n in free]
    vk = np.array([driven[n] for n in known], complex)
    vu = np.linalg.solve(Y[np.ix_(U, U)], -Y[np.ix_(U, K)] @ vk) if U else np.zeros(0, complex)
    v = {**dict(zip(known, vk)), **dict(zip(free, vu)), GND: 0}
    i = Y[np.ix_(K, K)] @ vk + (Y[np.ix_(K, U)] @ vu if U else 0)
    return v, dict(zip(known, i))


def hz(f: float) -> str:
    for scale, unit in ((1e9, "GHz"), (1e6, "MHz"), (1e3, "kHz")):
        if f >= scale:
            return f"{f / scale:g} {unit}"
    return f"{f:g} Hz"


# ----------------------------------------------------------------------
# step 2, checked
# ----------------------------------------------------------------------
def check_model(design: str, folder: Path, rails: set[str]) -> bool:
    circuit = read_subckt(folder / xp.MODEL)
    path = primitive_model(design, folder.name)
    if not path.is_file():
        print(f"{folder.name}: {shown(path)} not found; run netlist-gen first")
        return False
    model = read_subckt(path)
    twins = twins_in(model.elements)
    values = Values(twins)
    full = expanded(circuit, rails)
    mine = flattened({model.name: model}, model.name,
                     {p.lower(): p.lower() for p in model.ports})
    signal = [p.lower() for p in model.ports if p.lower() not in GROUND]
    names = {p.lower(): p for p in circuit.ports}
    pairs = [(p, p[:-1] + "n") for p in signal if p.endswith("p") and p[:-1] + "n" in signal]
    symmetric = bool(pairs) and bool(twins)
    axis = [names[p] for p in names if p not in signal and p not in rails | GROUND]
    if symmetric:  # differential mode: each pair driven antisymmetrically, the rest at 0
        drives = {f"vd({names[p]}/{names[n]})": {p: 0.5, n: -0.5} for p, n in pairs}
        paired = {x for pair in pairs for x in pair}
        drives |= {f"v({names[q]})": {q: 1.0} for q in signal if q not in paired}
    else:          # every port driven on its own
        drives = {f"v({names[q]})": {q: 1.0} for q in signal}
    print(f"{folder.parent.name}/{folder.name}: {shown(path)} against "
          f"{xp.MODEL} with every transistor expanded, rails on GND, nothing pruned")
    if symmetric:
        print(f"  symmetric: twins " + ", ".join(f"{a} = {b}" for a, b in twins.items())
              + (f"; {', '.join(axis)} left floating in the full model (on the axis)"
                 if axis else ""))
    worst, where, responses = 0.0, "", 0
    for f in FREQS:
        currents = {}
        for label, drive in drives.items():
            on = {q: complex(drive.get(q, 0)) for q in signal}
            _, i_full = solve(full, values, on, f)
            _, i_mine = solve(mine, values, on, f)
            for q in signal:
                currents[(q, label)] = (i_full.get(q, 0j), i_mine.get(q, 0j))
        for q in signal:
            scale = max(abs(a) for (p, _), (a, _) in currents.items() if p == q) or 1.0
            for (p, label), (a, b) in currents.items():
                if p == q:
                    responses += 1
                    err = abs(a - b) / scale
                    if err > worst:
                        worst, where = err, f"i({names[q]}) per {label} at {hz(f)}"
    ok = worst < EXACT
    print(f"  drives: {', '.join(drives)}")
    print(f"  worst error {worst:.2e} of the port's largest current, over {responses} "
          f"responses from {hz(FREQS[0])} to {hz(FREQS[-1])}"
          + (f" ({where})" if where else ""))
    print("  -> matches the full transistor-level model exactly" if ok else
          "  -> DIFFERS from the full transistor-level model")
    return ok


def cmd_check_models(args) -> int:
    design, _ = topology(args.topology)
    manifest = RESULTS / design / "primitives.json"
    if not manifest.is_file():
        print(f"{shown(manifest)}: not found; run place first")
        return 1
    record = json.loads(manifest.read_text(encoding="utf-8"))
    rails = {r.lower() for r in record["rails"]}
    folders = dict.fromkeys(REPO / i["library"] for i in record["instances"])
    print(f"dummy values: seed {SEED}, log-uniform C 1-10 fF, gm 50-500 uS, ro 20-200 kOhm; "
          f"gmb = {GMB} gm; twins share values\n")
    ok = [check_model(design, f, rails) for f in folders]
    return 0 if all(ok) else 1


# ----------------------------------------------------------------------
# step 3, checked
# ----------------------------------------------------------------------
def cmd_check_level0(args) -> int:
    design, _ = topology(args.topology)
    out = RESULTS / design
    if not (out / "hierarchy.json").is_file():
        print(f"{shown(out / 'hierarchy.json')}: not found; run build-hierarchy first")
        return 1
    h = json.loads((out / "hierarchy.json").read_text(encoding="utf-8"))
    record = json.loads((out / "primitives.json").read_text(encoding="utf-8"))
    rails = {r.lower() for r in record["rails"]}
    d = h["differential"]
    defs = {s.name: s for s in read_subckts(out / d["primitives"])}
    top = defs[d["subckt"]]
    level0 = flattened(defs, top.name, {p.lower(): p.lower() for p in top.ports})
    twins = twins_in(e for s in defs.values() for e in s.elements)
    path = REPO / record["circuit"]
    circuit = read_subckt(path)
    full = expanded(circuit, rails)
    values = Values(twins)

    root = next((u for u in h["levels"][h["root"]["level"] - 1]["top"]
                 if u["instance"] == h["root"]["instance"]), {})
    inputs, outputs = root.get("inputs", []), root.get("outputs", [])
    if not inputs or not outputs:
        print(f"{design}: the root has no amplifier input and output to compare a gain on")
        return 1
    # A differential pair among the inputs is driven as vd; any other input, such as a
    # reference, is held at AC ground.
    pair = next(([b["ports"][p] for p in b["differential_inputs"]] for b in d["blocks"].values()
                 if len(b.get("differential_inputs", [])) == 2
                 and {b["ports"][p] for p in b["differential_inputs"]} <= set(inputs)), None)
    if pair is None and len(inputs) == 2:
        pair = inputs
    drive = {pair[0].lower(): 0.5, pair[1].lower(): -0.5} if pair else {inputs[0].lower(): 1.0}
    held = [i for i in inputs if i.lower() not in drive]
    drive |= {i.lower(): 0.0 for i in held}
    per = "vd" if pair else f"v({inputs[0]})"
    nodes0 = {n for _, ns, _ in level0 for n in ns}
    extra = sorted({n for _, ns, _ in full for n in ns if "." not in n}
                   - nodes0 - {GND})
    others = [p for p in circuit.ports if p.lower() not in rails | GROUND
              and p.lower() not in drive and p not in outputs]
    print(f"{design}: level 0 ({d['primitives']}) against the full transistor-level "
          f"small-signal model of {shown(path)}")
    print(f"  the same dummy values on both sides (seed {SEED}, gmb = {GMB} gm, twins share "
          f"values); rails on GND in both")
    if extra:
        print(f"  level 0 also puts {', '.join(extra)} on GND; the full model leaves "
              f"{'it' if len(extra) == 1 else 'them'} free")
    shown_drive = (f"{pair[0]} = +vd/2, {pair[1]} = -vd/2" if pair else f"{inputs[0]} driven") \
        + (f"; {', '.join(held)} held at AC ground" if held else "")
    print(f"  drive: {shown_drive}; outputs open" + (f"; {', '.join(others)} open" if others
                                                       else ""))
    print(f"\n  {'freq':<9}" + "".join(f"{'|v(' + o + ')/' + per + '|':>18}{'level 0':>12}"
                                     f"{'error':>10}{'phase':>9}" for o in outputs))
    worst = {}
    tail = {}
    for f in FREQS:
        v_full, _ = solve(full, values, {n: complex(x) for n, x in drive.items()}, f)
        v_zero, _ = solve(level0, values, {n: complex(x) for n, x in drive.items()}, f)
        row = f"  {hz(f):<9}"
        for o in outputs:
            a, b = v_full[o.lower()], v_zero[o.lower()]
            err = abs(b - a) / abs(a) if abs(a) else float("inf")
            worst.setdefault(o, []).append((err, abs(b) / abs(a) if abs(a) else float("nan")))
            phase = math.degrees(np.angle(b / a)) if abs(a) and abs(b) else float("nan")
            row += f"{abs(a):>18.4g}{abs(b):>12.4g}{100 * err:>9.3g}%{phase:>8.2f}°"
        print(row)
        for n in extra:
            tail.setdefault(n, []).append(abs(v_full[n]))
    for n, mags in tail.items():
        print(f"\n  in the full model |v({n})/{per}| is {mags[0]:.3g} at {hz(FREQS[0])} and "
              f"{max(mags):.3g} at most: the node level 0 grounds "
              + ("stays still to numerical precision" if max(mags) < 1e-9 else
                 "moves; grounding it is an approximation"))
    for o, rows in worst.items():
        (err, ratio), most = rows[0], max(e for e, _ in rows)
        print(f"  {o}: level 0 is {100 * err:.3g}% off at {hz(FREQS[0])} "
              f"({20 * math.log10(ratio):+.2f} dB against the full model), "
              f"{100 * most:.3g}% at worst")
    return 0


# ----------------------------------------------------------------------
def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog="\n".join(__doc__.splitlines()[2:]))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("library").set_defaults(run=cmd_library)
    for name, run in (("circuit", cmd_circuit), ("netlist-gen", cmd_netlist_gen),
                      ("check-models", cmd_check_models),
                      ("build-hierarchy", cmd_build_hierarchy),
                      ("show-hierarchy", cmd_show_hierarchy),
                      ("check-level0", cmd_check_level0), ("units", cmd_units),
                      ("rule-grouping", cmd_rule_grouping)):
        p = commands.add_parser(name)
        p.add_argument("topology")
        p.set_defaults(run=run)
    p = commands.add_parser("candidates")
    p.add_argument("topology")
    p.add_argument("--rails", nargs="+", default=[])
    p.set_defaults(run=cmd_candidates)
    p = commands.add_parser("place")
    p.add_argument("topology")
    p.add_argument("--rails", nargs="+", required=True)
    p.add_argument("--instance", nargs="+", action="append", required=True,
                   metavar="PRIMITIVE ROLE=DEVICE",
                   help="a primitive by its folder under primitives/, then ROLE=DEVICE "
                        "for each of its transistors; repeat for each instance")
    p.set_defaults(run=cmd_place)
    p = commands.add_parser("group")
    p.add_argument("topology")
    p.add_argument("--amplifier", nargs="+", action="append", required=True,
                   metavar="NAME CORE [MEMBER]",
                   help="an amplifier: a name of your choosing, its gm core, then the other "
                        "level-1 units in it; repeat for each amplifier")
    p.add_argument("--multistage", nargs="+", action="append", default=[],
                   metavar="AMP",
                   help="a multi-stage amplifier, which takes no name of its own: two or more "
                        "amplifiers by the names given them, then any level-1 unit outside "
                        "them that belongs to it, such as a compensation capacitor; repeat "
                        "for each")
    p.set_defaults(run=cmd_group)
    args = parser.parse_args(argv[1:])
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
