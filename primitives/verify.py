"""Check a design's small-signal equations in ngspice, level against level.

    python primitives/verify.py 5t-ota             # a design under results/
    python primitives/verify.py 5t-ota --seed 2    # with other dummy values

mna-solve.py writes every block's element values as expressions in the symbols
of the level below it, into <design>_differential_equations.json. This puts
numbers on both sides of them and simulates each. Every transistor element at
level 0 gets a dummy value, log-uniform over a small device's range, and the
equations carry the values up the hierarchy, so every level stands for the same
transistors. Then, each in an AC sweep from 1 kHz to 100 GHz:

  1. every primitive block as level 0 builds it, in
     <design>_differential_primitives.spice, against its abstract model at
     level 1, in <design>_differential.spice;
  2. every block above that -- an amplifier at level 2 -- as the level below
     builds it, its primitives' abstract models wired as level 1 wires them,
     against its own model;
  3. if every primitive agreed, the whole circuit at level 0 against the
     circuit built from its top level.

A block is driven as mna-solve.py matched it: a voltage source on every port
and one drive at a time -- a differential input as one, vd, Vinp at +1/2 and
Vinn at -1/2 -- with the current into every port compared, per drive. A port
the model leaves open, like a single-output amplifier's Ioutn, is a node of its
own; its voltage is compared with the node it stands for one level down. An
amplifier's gain with its outputs open follows from the same currents, and is
compared too. The circuit is driven at its inputs and outputs; any other port,
a bias input, is left open.

A block whose equations are exact must agree to numerical precision over the
whole sweep; one matched to first order in s, within the tolerance at 1 kHz --
and the report says how far up in frequency it stays within it. An error is
measured against the largest response at the same port or node, over every
drive: a port's own admittance against itself, a coupling into it against what
the port carries. A coupling a million times smaller than that, missing from
the model, is a millionth off, not all of it.

One set of values runs through every step, so step 2 tests the equations on
level-1 values a circuit can have -- a diode-connected load's R1 near 1/gm, a
pair's two halves alike -- and a mismatch in step 3 traces to step 1 or step 2.
It also makes step 3's top level, for a circuit that is a single amplifier like
the 5T OTA, that amplifier on the nodes step 2 drove it on, with the values step
2 gave it: that simulation is step 2's, and step 3 runs only level 0's.

Written to results/<design>/: verification/, every deck that ran and its log
(the .raw beside it is not committed), and a plot of each comparison; and
<design>_differential_verification.json, the values used and every comparison's
errors. ngspice runs in the container, as for asz run.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import sympy

from analog_sizing import Ngspice
from analog_sizing.fsutil import write_text

from netlist import GROUND, NODE_COUNT, RESULTS, Element, Subckt, comment, read_subckts, shown

HIERARCHY = "hierarchy.json"
MODE = "differential"
FOLDER = "verification"              # in results/<design>/: the decks, their logs, the plots
START, STOP, POINTS = 1e3, 1e11, 20  # the AC sweep: 1 kHz to 100 GHz, points per decade
TOLERANCE = 0.01  # how close a first-order match must be at START; the report says how far up
EXACT = 1e-6      # how close an exact one must be over the whole sweep: numerical noise only
NOISE = 1e-12     # a response below this fraction of what its port carries is numerical noise
DUT = "under_test"
TWIN = re.compile(r"\{([A-Za-z_]\w*)\}")  # a value naming the symbol it stands for
NAME = re.compile(r"[A-Za-z_]\w*")
# Level 0's dummy values, log-uniform between these: a small transistor's
# capacitances, transconductances and output resistance.
DUMMY = {"C": (1e-15, 1e-14), "G": (5e-5, 5e-4), "R": (2e4, 2e5)}
SCALE = {"t": 1e12, "g": 1e9, "meg": 1e6, "k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9,
         "p": 1e-12, "f": 1e-15, "a": 1e-18}
COLORS = ["#1f77b4", "#ff7f0e", "#2ca02c", "#d62728", "#9467bd", "#8c564b", "#e377c2",
          "#7f7f7f", "#bcbd22", "#17becf"]


@dataclass
class Drive:
    name: str             # vd, or v(<node>)
    on: dict[str, float]  # the AC amplitude on each node it drives


@dataclass
class Bench:
    """A circuit to simulate: lines calling the subcircuits of one netlist, on named nodes."""
    name: str            # its deck is <name>.spice
    level: int
    netlist: str         # the file in results/<design>/ whose subcircuits it calls
    lines: list[Element]
    ports: list[str]     # the nodes a voltage source drives, GND aside
    drives: list[Drive]
    watch: dict[str, str] = field(default_factory=dict)  # node left open -> node it stands for

    def expected(self) -> list[str]:
        """Every response it gives: the current into each port, the voltage on each node
        left open -- named by the node it stands for -- per drive."""
        return [*(f"i({n}) per {d.name}" for d in self.drives for n in self.ports),
                *(f"v({n}) per {d.name}" for d in self.drives for n in self.watch.values())]


@dataclass
class Run:
    bench: Bench
    deck: Path
    freq: np.ndarray
    responses: dict[str, np.ndarray]  # "i(Vinp) per vd": the current into Vinp, at that drive


@dataclass
class Comparison:
    name: str                             # the block, or the circuit
    path: str                             # its instances from the top level down: X1_X2
    exact: bool                           # its equations are exact, not first order in s
    reference: Run                        # the level below
    model: Run                            # the level standing for it
    reused: bool                          # the model's run is an earlier step's
    errors: dict[str, np.ndarray]         # per response compared, its error over the sweep
    curves: dict[str, tuple[np.ndarray, np.ndarray]]  # its values, at either level
    rows: dict[str, dict]                 # and the error summed up
    zero: list[str]                       # responses that are noise at both levels
    only: dict[str, int]                  # responses one level alone gives -> that level
    agrees: bool

    @property
    def levels(self) -> tuple[int, int]:
        return self.reference.bench.level, self.model.bench.level


@dataclass
class Context:
    out: Path                                # results/<design>/verification
    hierarchy: dict
    netlists: dict[str, dict[str, Subckt]]   # file -> its subcircuits by name
    values: dict[str, float | None]          # every symbol's value: None idle, inf open
    tolerance: float
    ngspice: Ngspice
    runs: dict[str, Run] = field(default_factory=dict)  # by bench name

    @property
    def records(self) -> dict[str, dict]:
        return self.hierarchy[MODE]["blocks"]


def unique(items) -> list:
    return list(dict.fromkeys(items))


def grounded(node: str) -> bool:
    return node.lower() in GROUND


def call(name: str, nodes: list[str], subckt: str) -> Element:
    return Element(name, list(nodes), [subckt], call=True)


def spice_number(text: str) -> float:
    """A SPICE value -- 1p, 2.2meg, 10k, 1e-12 -- a unit after the scale ignored: 1pF."""
    found = re.fullmatch(r"([-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?)(meg|[tgkmunpfa])?[a-z]*",
                         text.lower())
    if not found:
        raise SystemExit(f"{text}: not a value verify.py can read")
    return float(found.group(1)) * SCALE.get(found.group(2) or "", 1.0)


def value_of(e: Element) -> str | None:
    """The value written on an element's line, if any: F and H name their controlling
    source before it."""
    at = 1 if e.kind in "FH" else 0
    return e.rest[at] if len(e.rest) > at else None


def dummies(defs: dict[str, Subckt], seed: int) -> dict[str, float]:
    """A dummy value for every symbol of level 0: each element written without a value,
    and any its twins name -- log-uniform in its kind's range, to three digits."""
    symbols = []
    for sub in defs.values():
        for e in sub.elements:
            if not e.call:
                value = value_of(e)
                symbols += TWIN.findall(value) if value else [e.name]
    rng, values = random.Random(seed), {}
    for symbol in unique(symbols):
        if symbol[0].upper() not in DUMMY:
            raise SystemExit(f"{symbol}: no dummy value for a {symbol[0].upper()} element "
                             f"(only {', '.join(DUMMY)})")
        low, high = DUMMY[symbol[0].upper()]
        values[symbol] = float(f"{math.exp(rng.uniform(math.log(low), math.log(high))):.3g}")
    return values


def evaluate(expr: str | None, values: dict, what: str) -> float | None:
    """An equation of the tree at the values of the level below: None for an element with
    nothing to do, inf for a resistor taken as absent."""
    if expr is None:
        return None
    names = [n for n in unique(NAME.findall(expr)) if n != "oo"]
    missing = [n for n in names if values.get(n) is None]
    if missing:
        raise SystemExit(f"{what} = {expr}: no value for {', '.join(missing)}")
    x = sympy.sympify(expr, locals={n: sympy.Symbol(n) for n in names})
    x = x.xreplace({sympy.Symbol(n): sympy.Float(values[n]) for n in names
                    if math.isfinite(values[n])})
    for n in names:
        if not math.isfinite(values[n]):  # taken as absent one level down: open
            x = sympy.limit(x, sympy.Symbol(n), sympy.oo)
    if not x.is_number or x.has(sympy.zoo, sympy.nan):
        raise SystemExit(f"{what} = {expr}: undefined at these values")
    return float(x)


def carry_up(node: dict, values: dict) -> None:
    """The values of `node` of the equations tree and of every block below it, from level
    0's in `values` up: what it is made of first."""
    for item in (node.get("made_of") or {}).values():
        if isinstance(item, dict) and "block" in item:
            carry_up(item, values)
        elif isinstance(item, dict) and "element" in item:  # a passive the block took in
            values[item["symbol"]] = spice_number(item["element"].split()[3])
    if node.get("values") is None:
        raise SystemExit(f"{node['block']}: the equations have no values for it; run "
                         f"mna-solve.py for it first")
    for symbol, expr in node["values"].items():
        values[symbol] = evaluate(expr, values, f"{symbol}, of {node['block']}")


def tree_blocks(node: dict) -> dict[str, dict]:
    """Every block of the equations tree under `node`, by name."""
    found = {}
    for item in node.values():
        if isinstance(item, dict) and "block" in item:
            found[item["block"]] = item
            found |= tree_blocks(item.get("made_of") or {})
    return found


# ----------------------------------------------------------------------
# decks
# ----------------------------------------------------------------------
def reachable(lines: list[Element], defs: dict[str, Subckt]) -> list[str]:
    """The subcircuits `lines` call, and those they call, in the netlist's order."""
    seen: set[str] = set()

    def visit(name: str) -> None:
        if name not in defs:
            raise SystemExit(f"no .subckt {name} to call")
        if name not in seen:
            seen.add(name)
            for e in defs[name].elements:
                if e.call:
                    visit(e.rest[0])

    for line in lines:
        if line.call:
            visit(line.rest[0])
    return [name for name in defs if name in seen]


def valued(e: Element, symbol: str, values: dict, params: dict[str, float]) -> str:
    """Element `e`'s line with its value: its own, or {symbol} -- commented out if it has
    nothing to do, or adds nothing: a capacitor or a source at 0, a resistor at oo."""
    if e.call:
        return e.line()
    value = value_of(e)
    if value is not None:  # its own value, or its twin's: {C1_XM3}
        for twin in TWIN.findall(value):
            if values.get(twin) is None:
                raise SystemExit(f"{e.name}: no value for {twin}")
            params[twin] = values[twin]
        return e.line()
    if symbol not in values:
        raise SystemExit(f"{e.name}: no value for {symbol} in the equations")
    v = values[symbol]
    if v is None:
        return f"* {e.line()}   (idle: shorted, or controlled by nothing)"
    # One that adds nothing is left out: written in, a node only it touches would leave
    # ngspice a singular matrix.
    if (e.kind in "RL" and math.isinf(v)) or (e.kind in "CGEFH" and v == 0):
        return f"* {e.line()}   ({symbol} = {'oo' if math.isinf(v) else 0}: adds nothing)"
    if math.isinf(v) or v == 0:
        raise SystemExit(f"{e.name}: {symbol} = {v} would short its nodes")
    params[symbol] = v
    return f"{e.line()} {{{symbol}}}"


def deck(ctx: Context, bench: Bench, about: str) -> str:
    """`bench` as an ngspice deck: the subcircuits it calls, every element with its value;
    the bench itself as .subckt under_test; and a copy of that per drive, a voltage source
    on every port."""
    defs, records = ctx.netlists[bench.netlist], ctx.records
    params: dict[str, float] = {}
    body = []
    for name in reachable(bench.lines, defs):
        sub = defs[name]
        # Above level 0 an element stands for <element>_<path>; at it, for its own name.
        tail = "" if bench.level == 0 or name not in records else \
            "_" + "_".join(records[name]["path"])
        body += ["", f".subckt {sub.name} {' '.join(sub.ports)}",
                 *(valued(e, e.name + tail, ctx.values, params) for e in sub.elements),
                 f".ends {sub.name}"]
    outer = [*bench.ports, *bench.watch]
    body += ["", *comment(f"The bench: driven on {', '.join(bench.ports)}"
                          + (f"; {', '.join(bench.watch)} left open" if bench.watch else "")),
             f".subckt {DUT} {' '.join(outer)}",
             *(" ".join([e.name, *("0" if grounded(n) else n for n in e.nodes), *e.rest])
               for e in bench.lines),
             f".ends {DUT}"]
    for k, d in enumerate(bench.drives, 1):
        on = ", ".join(f"{n} at {a:+g}" for n, a in d.on.items())
        body += ["", f"* drive {k}, {d.name}: {on}; every other port at 0",
                 f"X{k} {' '.join(f'd{k}_{n}' for n in outer)} {DUT}",
                 *(f"Vd{k}_{n} d{k}_{n} 0 dc 0 ac {d.on.get(n, 0):g}" for n in bench.ports)]
    head = [*comment(about), *comment("Written by verify.py; it is rewritten on every run."),
            "", ".option noopac", *(f".param {s} = {v!r}" for s, v in params.items())]
    return "\n".join([*head, *body, "", f".ac dec {POINTS} {START:g} {STOP:g}", ".end"]) + "\n"


def simulate(ctx: Context, bench: Bench, about: str) -> Run:
    """`bench` in ngspice, and its responses."""
    if bench.name in ctx.runs:
        return ctx.runs[bench.name]
    path = write_text(ctx.out / f"{bench.name}.spice", deck(ctx, bench, about))
    log = path.with_suffix(".log")
    try:
        result = ctx.ngspice.run(path, rawfile=path.with_suffix(".raw"), check=False)
    except ValueError as cut:  # the raw file stops short: the analysis was aborted
        tail = log.read_text(encoding="utf-8", errors="replace").strip().splitlines()[-12:] \
            if log.is_file() else []
        raise SystemExit(f"{shown(path)}: ngspice aborted ({cut})\n" + "\n".join(tail))
    if not result.ok or not result.plot.npoints:
        raise SystemExit(f"{shown(path)}: ngspice failed (exit {result.returncode})\n"
                         f"{result.log_tail()}")
    plot = result.by_name("AC")
    responses = {}
    for k, d in enumerate(bench.drives, 1):
        for n in bench.ports:  # ngspice's current runs into the source: out of the port
            responses[f"i({n}) per {d.name}"] = -plot[f"i(vd{k}_{n})"]
        for n, stands in bench.watch.items():
            if f"v(d{k}_{n})" in plot:  # not if nothing inside connects to it
                responses[f"v({stands}) per {d.name}"] = plot[f"v(d{k}_{n})"]
    ctx.runs[bench.name] = Run(bench, path, plot["frequency"].real, responses)
    return ctx.runs[bench.name]


# ----------------------------------------------------------------------
# comparing
# ----------------------------------------------------------------------
def gains(run: Run, drive: str, outputs: list[str]) -> dict[str, np.ndarray]:
    """The voltage on every output per `drive`, the outputs open. Each output has a drive
    of its own too, so the currents into them, c per `drive` and C per their own, give
    i = c + C v = 0 with the outputs open: v = -C^-1 c."""
    c = np.stack([run.responses[f"i({o}) per {drive}"] for o in outputs], axis=-1)[..., None]
    C = np.stack([np.stack([run.responses[f"i({o}) per v({p})"] for p in outputs], axis=-1)
                  for o in outputs], axis=-2)
    v = -np.linalg.solve(C, c)[..., 0]
    return {f"v({o}) per {drive}, outputs open": v[:, k] for k, o in enumerate(outputs)}


def at(key: str) -> tuple[str, bool]:
    """The port or node a response is at -- i(Vinp), v(net0) -- and whether it is a gain."""
    return key.partition(" per ")[0], key.endswith("outputs open")


def compare(ctx: Context, name: str, path: str, exact: bool, reference: Run,
            model: Run, keys: list[str], gain: tuple[str, list[str]] | None = None,
            reused: bool = False) -> Comparison:
    """Every response in `keys` at one level against the other, and the gain from `gain`'s
    drive to its outputs."""
    ref, mod = dict(reference.responses), dict(model.responses)
    keys = list(keys)
    if gain:
        ref |= gains(reference, *gain)
        mod |= gains(model, *gain)
        keys += [k for k in ref if k.endswith("outputs open")]
    freq = reference.freq
    if not np.allclose(freq, model.freq):
        raise SystemExit(f"{name}: the two runs swept different frequencies")
    both = [k for k in keys if k in ref and k in mod]

    # What an error is measured against, per frequency: the largest response at the same
    # port or node over every drive, at the level below -- or the model's, where the level
    # below has nothing there. So a port's own admittance is held to itself, and a coupling
    # into it to what flows there: one a million times smaller cannot fail the port.
    def largest(side: dict, place: tuple[str, bool]) -> np.ndarray:
        return np.max([np.abs(side[k]) for k in both if at(k) == place], axis=0)

    scale = {p: np.where(largest(ref, p) > 0, largest(ref, p), largest(mod, p))
             for p in unique(map(at, both))}
    errors, curves, rows, zero, only = {}, {}, {}, [], {}
    for k in keys:
        if k not in both:
            there = ref if k in ref else mod
            if k in there and np.max(np.abs(there[k])) > 0:
                only[k] = (reference if k in ref else model).bench.level
            else:
                zero.append(k)
            continue
        a, b, measure = ref[k], mod[k], scale[at(k)]
        if np.all(np.maximum(np.abs(a), np.abs(b)) <= NOISE * measure):
            zero.append(k)  # noise at both levels: nothing couples there
            continue
        diff = np.abs(b - a)
        err = np.divide(diff, measure, out=np.where(diff > 0, np.inf, 0.0), where=measure > 0)
        over = np.flatnonzero(err > ctx.tolerance)
        errors[k], curves[k] = err, (a, b)
        rows[k] = {"at_lowest_frequency": float(f"{err[0]:.3g}"),
                   "worst": float(f"{err.max():.3g}"),
                   "worst_at_hz": float(f"{freq[err.argmax()]:.4g}"),
                   # up to the last frequency before it first leaves the tolerance; None if
                   # it starts outside, STOP if it never leaves
                   "within_tolerance_up_to_hz": STOP if not over.size else
                   (float(f"{freq[over[0] - 1]:.4g}") if over[0] else None)}
    agrees = all(r["worst"] <= EXACT for r in rows.values()) if exact else \
        all(r["at_lowest_frequency"] <= ctx.tolerance for r in rows.values())
    return Comparison(name, path, exact, reference, model, reused, errors, curves, rows,
                      zero, only, agrees)


# ----------------------------------------------------------------------
# the steps
# ----------------------------------------------------------------------
def unit_of(hierarchy: dict, subckt: str) -> dict:
    """A block's entry among the levels of hierarchy.json: its inputs and outputs."""
    for level in hierarchy["levels"]:
        for unit in level["top"]:
            if unit.get("subckt") == subckt:
                return unit
    return {}


def primitive(ctx: Context, name: str, record: dict, node: dict) -> Comparison:
    """Step 1: a primitive block at level 0 against its abstract model at level 1, every
    port driven in turn, each on the node of its level-0 port of that name."""
    low = record["made_of"][0]
    model = ctx.netlists[record["netlist"]][name]
    ports = [n for n in low["nodes"] if not grounded(n)]
    drives = [Drive(f"v({n})", {n: 1.0}) for n in ports]
    inst = record["path"][-1]
    zero = Bench(f"{name}_level-0", 0, record["made_of_netlist"],
                 [call(low["instance"], low["nodes"], low["subckt"])], ports, drives)
    one = Bench(f"{name}_level-1", 1, record["netlist"],
                [call(inst, [record["ports"][p] for p in model.ports], name)], ports, drives)
    path = "_".join(record["path"])
    runs = [simulate(ctx, zero, f"verify.py, step 1: {name} ({path}) as level 0 builds it, "
                                f"{low['subckt']} of {record['made_of_netlist']}, with dummy "
                                f"values"),
            simulate(ctx, one, f"verify.py, step 1: {name} ({path}) at level 1, its abstract "
                               f"model in {record['netlist']}, with the values its equations "
                               f"give from level 0's")]
    return compare(ctx, name, path, node["exact"], *runs, zero.expected())


def above(ctx: Context, name: str, record: dict, node: dict) -> Comparison:
    """Step 2: a block above level 1 as the level below builds it against its own model,
    driven as mna-solve.py matched it: a differential input as one drive, every other
    port on its own; a port the model leaves open, watched."""
    level, inst = record["level"], record["path"][-1]
    model = ctx.netlists[record["netlist"]][name]
    parent = ctx.netlists[record["netlist"]].get(record["parent"])
    line = next((e for e in (parent.elements if parent else [])
                 if e.call and e.name == inst and e.rest[0] == name), None)
    if line is None:
        raise SystemExit(f"{name}: {record['parent']} in {record['netlist']} does not call "
                         f"it as {inst}")
    signal = [n for n in record["ports"].values() if not grounded(n)]
    pair = [record["ports"][p] for p in record.get("differential_inputs", [])
            if p in record["ports"]]
    drives = [Drive("vd", {pair[0]: 0.5, pair[1]: -0.5})] if len(pair) == 2 else []
    drives += [Drive(f"v({n})", {n: 1.0}) for n in signal if n not in pair]
    # Its open ports, on the nodes its parent's call gives them, stand for nodes below.
    on = dict(zip(model.ports, line.nodes))
    opened = {on[p]: there for p, there in record.get("open", {}).items() if there}
    lines = []
    for m in record["made_of"]:
        if "element" in m:  # a passive it took in
            e = m["element"]
            count = NODE_COUNT[e[0][0].upper()]
            lines.append(Element(e[0], e[1:1 + count], e[1 + count:]))
        else:
            lines.append(call(m["instance"], m["nodes"], m["subckt"]))
    path = "_".join(record["path"])
    below = Bench(f"{name}_level-{level - 1}", level - 1, record["made_of_netlist"], lines,
                  signal, drives, {there: there for there in opened.values()})
    own = Bench(f"{name}_level-{level}", level, record["netlist"], [line], signal, drives,
                opened)
    runs = [simulate(ctx, below, f"verify.py, step 2: {name} ({path}) as level {level - 1} "
                                 f"builds it, in {record['made_of_netlist']}, with the values "
                                 f"the equations give from level 0's dummy ones"),
            simulate(ctx, own, f"verify.py, step 2: {name} ({path}) at level {level}, its "
                               f"model in {record['netlist']}, with the values its equations "
                               f"give from level {level - 1}'s")]
    unit = unit_of(ctx.hierarchy, name)
    inputs, outputs = unit.get("inputs", []), [o for o in unit.get("outputs", []) if o in signal]
    drive = "vd" if len(pair) == 2 else (f"v({inputs[0]})" if len(inputs) == 1 else None)
    gain = (drive, outputs) if drive and outputs else None
    return compare(ctx, name, path, node["exact"], *runs, below.expected(), gain)


def whole(ctx: Context, exact: bool) -> Comparison:
    """Step 3: the circuit at level 0 against the circuit built from its top level, driven
    at its inputs and outputs; reusing step 2's run of a top level that is one block alone,
    on the same nodes and drives."""
    d = ctx.hierarchy[MODE]
    circuit, top = d["subckt"], d["top_level"]
    root = ctx.hierarchy["root"]
    unit = next((u for u in ctx.hierarchy["levels"][root["level"] - 1]["top"]
                 if u["instance"] == root["instance"]), {})
    inputs, outputs = unit.get("inputs", []), unit.get("outputs", [])
    ports = [p for p in d["ports"] if not grounded(p)]
    if not inputs and not outputs:  # no amplifier: every port is driven, on its own
        outputs = ports
    # A differential input as a level-2 block takes it: Vinp at +1/2.
    pair = next(([r["ports"][p] for p in r["differential_inputs"]] for r in ctx.records.values()
                 if len(r.get("differential_inputs", [])) == 2
                 and {r["ports"][p] for p in r["differential_inputs"]} == set(inputs)), inputs)
    drives = [Drive("vd", {pair[0]: 0.5, pair[1]: -0.5})] if len(pair) == 2 else \
        [Drive(f"v({n})", {n: 1.0}) for n in inputs]
    drives += [Drive(f"v({n})", {n: 1.0}) for n in outputs]
    driven = unique(n for dr in drives for n in dr.on)
    watch = {p: p for p in ports if p not in driven}
    line = [call("X1", d["ports"], circuit)]
    zero = Bench(f"{circuit}_level-0", 0, d["primitives"], line, driven, drives, watch)
    own = Bench(f"{circuit}_level-{top}", top, d["netlist"], line, driven, drives, watch)
    reference = simulate(ctx, zero, f"verify.py, step 3: .subckt {circuit} of {d['primitives']},"
                                    f" the whole circuit at level 0, with dummy values")
    # The top level alone: one block, called on the circuit's nodes. If step 2 ran it on
    # them with these drives, it is the same circuit, with the same values.
    body = ctx.netlists[d["netlist"]][circuit].elements
    same = None
    if len(body) == 1 and body[0].call and body[0].rest[0] in ctx.records:
        name = body[0].rest[0]
        same = ctx.runs.get(f"{name}_level-{ctx.records[name]['level']}")
        if same and not ([e.line() for e in same.bench.lines] == [body[0].line()]
                         and {x.name: x.on for x in same.bench.drives}
                         == {x.name: x.on for x in drives}):
            same = None
    model = same or simulate(ctx, own, f"verify.py, step 3: .subckt {circuit} of "
                                       f"{d['netlist']}, built from level {top}, with the "
                                       f"values the equations give from level 0's")
    drive = drives[0].name if inputs and outputs else None
    gain = (drive, outputs) if drive else None
    return compare(ctx, circuit, "", exact, reference, model, zero.expected(), gain,
                   reused=same is not None)


# ----------------------------------------------------------------------
# reporting
# ----------------------------------------------------------------------
def hz(f: float | None) -> str:
    if f is None:
        return "-"
    for scale, unit in ((1e9, "GHz"), (1e6, "MHz"), (1e3, "kHz")):
        if f >= scale * 0.9995:
            return f"{f / scale:.3g} {unit}"
    return f"{f:.3g} Hz"


def pct(e: float) -> str:
    return "inf" if math.isinf(e) else f"{100 * e:.3g} %" if e >= 0.01 else f"{100 * e:.2g} %"


def report(c: Comparison, tolerance: float) -> None:
    lo, hi = c.levels
    what = f"{c.name}" + (f" ({c.path})" if c.path else "")
    how = "exact" if c.exact else "matched to first order in s"
    verdict = ("agrees" if c.agrees else "DIFFERS") + (
        " to numerical precision over the whole sweep" if c.exact else
        f" within {pct(tolerance)} at {hz(START)}")
    print(f"  {what}: level {lo} against level {hi}, {how} -- {verdict}")
    runs = [shown(c.reference.deck), shown(c.model.deck)
            + ("  (step 2's run: the same circuit)" if c.reused else "")]
    print("    ran " + "\n        ".join(runs))
    if c.exact and c.agrees:
        worst = max(c.rows.values(), key=lambda r: r["worst"], default=None)
        if worst:
            print(f"    worst error {pct(worst['worst'])}, over {len(c.rows)} responses")
    else:
        width = max(map(len, c.rows), default=8) + 2
        print(f"    {'':<{width}}{'at ' + hz(START):<13}{'worst':<25}within {pct(tolerance)} up to")
        for k, r in c.rows.items():
            within = r["within_tolerance_up_to_hz"]
            band = "the whole sweep" if within == STOP else (hz(within) if within else "nowhere")
            worst = f"{pct(r['worst'])} at {hz(r['worst_at_hz'])}"
            print(f"    {k:<{width}}{pct(r['at_lowest_frequency']):<13}{worst:<25}{band}")
    if c.zero:
        print(f"    zero at both levels, nothing coupling there: "
              + (", ".join(c.zero) if len(c.zero) <= 4 else f"{len(c.zero)} more responses"))
    for k, level in c.only.items():
        print(f"    {k}: only level {level} has it")


def figure(c: Comparison, tolerance: float, path: Path) -> Path:
    """The comparison as a picture: an amplifier's gain at either level, and every
    response's error over the sweep."""
    import matplotlib
    matplotlib.use("Agg")  # headless, like the rest of the flow
    import matplotlib.pyplot as plt

    from analog_sizing.plotting import use_style

    use_style()
    lo, hi = c.levels
    gains = [k for k in c.rows if k.endswith("outputs open")]
    panels = 3 if gains else 1
    fig, axes = plt.subplots(panels, 1, sharex=True, squeeze=False,
                             figsize=(7.2, 1.2 + 2.4 * panels),
                             gridspec_kw=dict(hspace=0.12))
    axes = axes[:, 0]
    f = c.reference.freq
    for k, key in enumerate(gains):
        a, b = c.curves[key]
        for ax, curve in ((axes[0], lambda x: 20 * np.log10(np.abs(x))),
                          (axes[1], lambda x: np.degrees(np.unwrap(np.angle(x))))):
            ax.semilogx(f, curve(a), color=COLORS[k], linewidth=1.6,
                        label=f"{key.partition(',')[0]}, level {lo}")
            ax.semilogx(f, curve(b), color=COLORS[k], linewidth=1.2, linestyle="--",
                        label=f"{key.partition(',')[0]}, level {hi}")
    if gains:
        axes[0].set_ylabel("gain, outputs open (dB)")
        axes[1].set_ylabel("phase (deg)")
        axes[0].legend(fontsize=7, loc="lower left")
    err = axes[-1]
    bottom = 1e-17  # below numerical noise
    for k, (key, e) in enumerate(c.errors.items()):
        err.loglog(f, np.clip(e, bottom, None), color=COLORS[k % len(COLORS)], linewidth=1.1,
                   label=key)
    err.axhline(tolerance, color="0.35", linestyle="--", linewidth=0.8)
    err.text(f[0] * 1.3, tolerance * 2, f"tolerance {pct(tolerance)}", fontsize=7, color="0.35")
    err.set_ylabel(f"error, level {hi} against {lo}")
    err.set_xlabel("frequency (Hz)")
    err.set_ylim(bottom, max(10.0, max((e[np.isfinite(e)].max(initial=0) for e in
                                        c.errors.values()), default=1) * 3))
    err.legend(fontsize=6, loc="center left", bbox_to_anchor=(1.01, 0.5))
    err.set_xlim(f[0], f[-1])
    axes[0].set_title(f"{c.name}" + (f" ({c.path})" if c.path else "")
                      + f": level {lo} against level {hi}", fontsize=9)
    fig.savefig(path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    return path


def summary(c: Comparison, design: Path, figure_path: Path) -> dict:
    lo, hi = c.levels
    return {"block" if c.path else "circuit": c.name, **({"path": c.path} if c.path else {}),
            "levels": [lo, hi], "exact": c.exact, "agrees": c.agrees,
            "decks": [c.reference.deck.relative_to(design).as_posix(),
                      c.model.deck.relative_to(design).as_posix()],
            **({"reused": "the second deck is step 2's run of the same circuit"}
               if c.reused else {}),
            "drives": {d.name: d.on for d in c.reference.bench.drives},
            "plot": figure_path.relative_to(design).as_posix(),
            "responses": c.rows, "zero": c.zero,
            **({"only": {k: f"level {v}" for k, v in c.only.items()}} if c.only else {})}


# ----------------------------------------------------------------------
def verify(design: str, seed: int, tolerance: float) -> int:
    out = RESULTS / design
    path = out / HIERARCHY
    if not path.is_file():
        raise SystemExit(f"{shown(path)}: not found; run the primitives flow on {design} first")
    hierarchy = json.loads(path.read_text(encoding="utf-8"))
    d = hierarchy[MODE]
    path = out / f"{design}_{MODE}_equations.json"
    if not path.is_file():
        raise SystemExit(f"{shown(path)}: not found; run mna-solve.py for every block first")
    tree = json.loads(path.read_text(encoding="utf-8"))
    netlists = {f: {s.name: s for s in read_subckts(out / f)}
                for f in (d["primitives"], d["netlist"])}
    circuit = d["subckt"]

    # One set of values, from the transistors up.
    values: dict[str, float | None] = dummies(
        {n: s for n, s in netlists[d["primitives"]].items() if n != circuit}, seed)
    level0 = dict(values)
    for node in tree[circuit].values():
        if isinstance(node, dict) and "block" in node:
            carry_up(node, values)
    nodes = tree_blocks(tree[circuit])

    folder = out / FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    for old in [*folder.glob("*.spice"), *folder.glob("*.log"), *folder.glob("*.raw"),
                *folder.glob("*.png")]:
        old.unlink()  # this script's own output, from an earlier run
    ctx = Context(folder, hierarchy, netlists, values, tolerance, Ngspice())

    print(f"{design}: {shown(path)} in ngspice, AC from {hz(START)} to {hz(STOP)}, "
          f"{POINTS} points per decade")
    print(f"  dummy values for the {len(level0)} symbols of level 0 (seed {seed}), log-uniform "
          + ", ".join(f"{k} {lo:g} to {hi:g}" for k, (lo, hi) in DUMMY.items())
          + "; every level above from the equations")
    records = ctx.records
    steps: dict[str, dict] = {}
    comparisons: list[Comparison] = []

    print("\nstep 1: every primitive block at level 0 against its abstract model at level 1")
    one = [primitive(ctx, b, r, nodes[b]) for b, r in records.items() if r["level"] == 1]
    for c in one:
        report(c, tolerance)
    steps["1"] = {"what": "every primitive block at level 0 against its abstract model at "
                          "level 1, every port driven in turn", "comparisons": one}

    print("\nstep 2: every block above level 1 as the level below builds it, against its own "
          "model")
    two = [above(ctx, b, r, nodes[b]) for b, r in sorted(records.items(),
                                                         key=lambda x: x[1]["level"])
           if r["level"] > 1]
    for c in two:
        report(c, tolerance)
    if not two:
        print("  none: the top level is level 1")
    steps["2"] = {"what": "every block above level 1 as the level below builds it, against "
                          "its own model, driven as mna-solve.py matched it", "comparisons": two}

    print(f"\nstep 3: the whole circuit at level 0 against the circuit built from level "
          f"{d['top_level']}")
    if all(c.agrees for c in one):
        three = [whole(ctx, all(n.get("exact") for n in nodes.values()))]
        report(three[0], tolerance)
    else:
        three = []
        print("  skipped: a primitive differs in step 1")
    steps["3"] = {"what": "the whole circuit at level 0 against the circuit built from its "
                          "top level, driven at its inputs and outputs",
                  "comparisons": three,
                  **({} if three else {"skipped": "a primitive differs in step 1"})}
    comparisons = [*one, *two, *three]

    plots = [figure(c, tolerance, folder / f"{c.name}.png") for c in comparisons]
    by_level: dict[str, dict] = {"0": level0}
    for name, node in nodes.items():
        by_level.setdefault(str(node["level"]), {}).update(
            {k: values[k] for k in node["values"]})
    passives = {k: v for k, v in values.items()
                if k not in level0 and not any(k in group for group in by_level.values())}
    figures = dict(zip(map(id, comparisons), plots))
    record = {
        "design": design, "mode": MODE, "assumes": d["assumes"],
        "equations": path.name,
        "sweep": {"from_hz": START, "to_hz": STOP, "points_per_decade": POINTS},
        "seed": seed, "tolerance": tolerance, "exact_tolerance": EXACT,
        "measure": "a response's error is |model - reference|, the reference being the level "
                   "below, over the largest |reference| at the same port or node, over every "
                   "drive, at that frequency",
        "values": {f"level {k}": {s: "oo" if v is not None and math.isinf(v) else v
                                  for s, v in vs.items()}
                   for k, vs in sorted(by_level.items())} | (
                       {"passives": passives} if passives else {}),
        "steps": {k: {**s, "comparisons": [summary(c, out, figures[id(c)])
                                           for c in s["comparisons"]]}
                  for k, s in steps.items()},
        "agrees": all(c.agrees for c in comparisons) and bool(three),
    }
    written = write_text(out / f"{design}_{MODE}_verification.json",
                         json.dumps(record, indent=2) + "\n")
    print(f"\n  wrote {shown(written)}, and the decks, logs and plots in {shown(folder)}")
    return 0 if record["agrees"] else 1


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("design", help="the design under results/ (5t-ota)")
    parser.add_argument("--seed", type=int, default=1,
                        help="the seed of level 0's dummy values (default 1)")
    parser.add_argument("--tolerance", type=float, default=TOLERANCE,
                        help=f"the relative error a first-order match must stay within at "
                             f"{START:g} Hz (default {TOLERANCE:g})")
    args = parser.parse_args(argv[1:])
    return verify(args.design, args.seed, args.tolerance)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
