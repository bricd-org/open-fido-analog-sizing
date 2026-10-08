"""Stage 1, step 6: check the equations in ngspice, level against level.

    python src/stage1_hierarchy/verify.py 5t-ota

Simulates every block against the level below it, with dummy transistor values
carried up through the equations, and prints how closely each model matches, and
how closely the gain, GBW and PM equations match the simulated responses. Only
linear models are simulated. Exits 1 if any comparison differs. What it compares,
and how: README.md.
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
from typing import Callable

import numpy as np
import sympy

from analog_sizing import Ngspice
from analog_sizing.fsutil import write_text

from netlist import GROUND, NODE_COUNT, RESULTS, Element, Subckt, comment, read_subckts, shown

try:
    import control
except ImportError:
    sys.exit("python-control is not installed: re-run src/wrappers/setup_env, which "
             "installs the package's dependencies.")

HIERARCHY = "hierarchy.json"
MODE = "differential"
FOLDER = "verification"              # in results/<design>/: the decks and their logs
START, STOP, POINTS = 1e3, 1e11, 20  # the AC sweep: 1 kHz to 100 GHz, points per decade
TOLERANCE = 0.01  # how close a first-order match must be at START; the report says how far up
EXACT = 1e-6      # how close an exact one must be over the whole sweep: numerical noise only
NOISE = 1e-12     # a response below this fraction of what its port carries is numerical noise
SEED = 1          # of the dummy values
LOAD = 1e-12      # every output's load to GND, for the gain, GBW and PM: 1 pF
# How close the gain, GBW and PM estimates must come to H(s) solved and to both levels'
# responses: in dB, as a fraction, in degrees.
CLOSE = {"gain_db": 0.1, "gbw_mhz": 0.1, "pm_deg": 5.0}
DUT = "under_test"
TWIN = re.compile(r"\{([A-Za-z_]\w*)\}")  # a value naming the symbol it stands for
NAME = re.compile(r"[A-Za-z_]\w*")
FUNCTIONS = {"oo", "pi", "atan", "log", "Abs", "sqrt"}  # names in an equation, not symbols
PER = re.compile(r"v\(([^()\s]+)\) per (vd|v\(([^()\s]+)\))")  # an output, per its drive
# Level 0's dummy values, log-uniform: a small transistor's C, gm and ro.
DUMMY = {"C": (1e-15, 1e-14), "G": (5e-5, 5e-4), "R": (2e4, 2e5)}
SCALE = {"t": 1e12, "g": 1e9, "meg": 1e6, "k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9,
         "p": 1e-12, "f": 1e-15, "a": 1e-18}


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
        """Every response: the current into each port, the voltage on each open node."""
        return [*(f"i({n}) per {d.name}" for d in self.drives for n in self.ports),
                *(f"v({n}) per {d.name}" for d in self.drives for n in self.watch.values())]


@dataclass
class Run:
    bench: Bench
    deck: Path
    freq: np.ndarray
    responses: dict[str, np.ndarray]  # "i(Vinp) per vd": the current into Vinp, at that drive


@dataclass
class Performance:
    output: str                          # v(Voutp) per vd: what H(s) is
    error: float                         # the equations' H(s) against the model's, at worst
    rows: dict[str, list[float | None]]  # gain_db, ...: estimated, H(s) solved, model, below
    off: dict[str, list[str]]            # an estimate too far from -> what it is too far from
    model: list[str]                     # where H(s) solved is itself too far from the level below

    @property
    def agrees(self) -> bool:
        return self.error <= EXACT and not self.off


@dataclass
class Comparison:
    name: str                 # the block, or the circuit
    path: str                 # its instances from the top level down: X1_X2
    exact: bool               # its equations are exact, not first order in s
    reference: Run            # the level below
    model: Run                # the level standing for it
    reused: bool              # the model's run is an earlier step's
    rows: dict[str, dict]     # per response compared: its error, summed up
    zero: list[str]           # responses that are noise at both levels
    only: dict[str, int]      # responses one level alone gives -> that level
    agrees: bool
    performance: Performance | None = None  # an amplifier's or the circuit's

    @property
    def levels(self) -> tuple[int, int]:
        return self.reference.bench.level, self.model.bench.level


@dataclass
class Context:
    out: Path                                # results/<design>/verification
    hierarchy: dict
    netlists: dict[str, dict[str, Subckt]]   # file -> its subcircuits by name
    values: dict[str, float | None]          # every symbol's value: None idle, inf open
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


def dummies(defs: dict[str, Subckt]) -> dict[str, float]:
    """A dummy value, to three digits, for every symbol of level 0."""
    symbols = []
    for sub in defs.values():
        for e in sub.elements:
            if not e.call:
                symbols += TWIN.findall(e.rest[0]) if e.rest else [e.name]
    rng, values = random.Random(SEED), {}
    for symbol in unique(symbols):
        if symbol[0].upper() not in DUMMY:
            raise SystemExit(f"{symbol}: no dummy value for a {symbol[0].upper()} element "
                             f"(only {', '.join(DUMMY)})")
        low, high = DUMMY[symbol[0].upper()]
        values[symbol] = float(f"{math.exp(rng.uniform(math.log(low), math.log(high))):.3g}")
    return values


def evaluate(expr: str | None, values: dict, what: str, estimate: bool = False) -> float | None:
    """An equation at the values of the level below: None if idle, inf if open. An
    `estimate` is None where it has no value, as a unity-gain frequency below unity gain."""
    if expr is None:
        return None
    names = [n for n in unique(NAME.findall(expr)) if n not in FUNCTIONS]
    if estimate and any(n in values and values[n] is None for n in names):
        return None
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
    value = complex(x)
    if value.imag:
        if estimate:
            return None
        raise SystemExit(f"{what} = {expr}: not real at these values")
    return value.real


def carry_up(node: dict, values: dict) -> None:
    """The values of `node` and of every block below it, from level 0's up."""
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
    """Element `e`'s line with its value -- commented out if idle, 0 or open."""
    if e.call:
        return e.line()
    if e.rest:  # its own value, or its twin's: {C1_XM3}
        for twin in TWIN.findall(e.rest[0]):
            if values.get(twin) is None:
                raise SystemExit(f"{e.name}: no value for {twin}")
            params[twin] = values[twin]
        return e.line()
    if symbol not in values:
        raise SystemExit(f"{e.name}: no value for {symbol} in the equations")
    v = values[symbol]
    if v is None:
        return f"* {e.line()}   (idle: shorted, or controlled by nothing)"
    # Left out, so a node only it touches cannot make the matrix singular.
    if (e.kind in "RL" and math.isinf(v)) or (e.kind in "CG" and v == 0):
        return f"* {e.line()}   ({symbol} = {'oo' if math.isinf(v) else 0}: adds nothing)"
    if math.isinf(v) or v == 0:
        raise SystemExit(f"{e.name}: {symbol} = {v} would short its nodes")
    params[symbol] = v
    return f"{e.line()} {{{symbol}}}"


def deck(ctx: Context, bench: Bench, about: str) -> str:
    """`bench` as an ngspice deck: its subcircuits with values, and one copy per drive."""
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
def voltages(run: Run, drive: str, outputs: list[str], load: float = 0.0) -> np.ndarray:
    """The outputs' voltages per `drive`, a column each, every output loaded by `load` to
    GND and otherwise open: i = c + (C + jw load) v = 0, so v = -(C + jw load)^-1 c."""
    c = np.stack([run.responses[f"i({o}) per {drive}"] for o in outputs], axis=-1)[..., None]
    C = np.stack([np.stack([run.responses[f"i({o}) per v({p})"] for p in outputs], axis=-1)
                  for o in outputs], axis=-2)
    C = C + (2j * np.pi * run.freq * load)[:, None, None] * np.eye(len(outputs))
    return -np.linalg.solve(C, c)[..., 0]


def at(key: str) -> tuple[str, bool]:
    """The port or node a response is at -- i(Vinp), v(net0) -- and whether it is a gain."""
    return key.partition(" per ")[0], key.endswith("outputs open")


def compare(name: str, path: str, exact: bool, reference: Run, model: Run, keys: list[str],
            gain: tuple[str, list[str]] | None = None, reused: bool = False) -> Comparison:
    """Every response in `keys`, and the gain, at one level against the other."""
    ref, mod = dict(reference.responses), dict(model.responses)
    keys = list(keys)
    if gain:
        drive, outputs = gain
        for side, run in ((ref, reference), (mod, model)):
            v = voltages(run, drive, outputs)
            side |= {f"v({o}) per {drive}, outputs open": v[:, k] for k, o in enumerate(outputs)}
        keys += [k for k in ref if k.endswith("outputs open")]
    freq = reference.freq
    if not np.allclose(freq, model.freq):
        raise SystemExit(f"{name}: the two runs swept different frequencies")
    both = [k for k in keys if k in ref and k in mod]

    # An error is measured against the largest response at its port or node, per frequency.
    def largest(side: dict, place: tuple[str, bool]) -> np.ndarray:
        return np.max([np.abs(side[k]) for k in both if at(k) == place], axis=0)

    scale = {p: np.where(largest(ref, p) > 0, largest(ref, p), largest(mod, p))
             for p in unique(map(at, both))}
    rows, zero, only = {}, [], {}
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
        over = np.flatnonzero(err > TOLERANCE)
        rows[k] = {"at_start": float(err[0]), "worst": float(err.max()),
                   "worst_at_hz": float(freq[err.argmax()]),
                   # None if it starts outside the tolerance, STOP if it never leaves
                   "within_up_to_hz": STOP if not over.size else
                   (float(freq[over[0] - 1]) if over[0] else None)}
    agrees = all(r["worst"] <= EXACT for r in rows.values()) if exact else \
        all(r["at_start"] <= TOLERANCE for r in rows.values())
    return Comparison(name, path, exact, reference, model, reused, rows, zero, only, agrees)


def margins(h: control.LTI, gain: complex) -> dict[str, float | None]:
    """gain_db, gbw_mhz and pm_deg of a response whose low-frequency value is `gain`, as the
    AC testbenches measure them: the unity-gain frequency, and 180 plus the phase there
    relative to the low-frequency phase. python-control finds both."""
    found = {"gain_db": 20 * math.log10(abs(gain)), "gbw_mhz": None, "pm_deg": None}
    _, pm, _, wu = control.margin(h * float(np.sign(gain.real)))
    if abs(gain) > 1 and math.isfinite(wu):
        found |= {"gbw_mhz": wu / (2e6 * math.pi), "pm_deg": float(pm)}
    return found


def performance(c: Comparison, equations: dict, node: Callable[[str], str],
                values: dict) -> Performance:
    """The gain, GBW and PM equations against the two runs `c` compared, every output
    loaded by LOAD: H(s) against the model's response, and each estimate against H(s)
    solved and against both levels' responses."""
    values = values | {symbol: LOAD for symbol in equations["load"]}
    for name, expr in equations["terms"].items():  # each in those before it
        values[name] = evaluate(expr, values, name, estimate=True)
    outputs, h, drive = [], 0, ""
    for k, (key, tf) in enumerate(equations["transfer_function"].items()):
        found = PER.fullmatch(key)
        if not found:
            raise SystemExit(f"{key}: not a transfer function verify.py can read")
        outputs.append(node(found.group(1)))
        drive = f"v({node(found.group(3))})" if found.group(3) else "vd"
        num, den = ([evaluate(x, values, f"{key}, {part}") for x in tf[part]][::-1]
                    for part in ("numerator", "denominator"))
        h = h + (-1) ** k * control.tf(num, den)  # the output, or the difference of two
    w = 2 * np.pi * c.model.freq
    model, below = (voltages(run, drive, outputs, LOAD) @ np.array([1, -1][:len(outputs)])
                    for run in (c.model, c.reference))
    floor = NOISE * np.max(np.abs(model))
    error = float(np.max(np.abs(h(1j * w) - model) / np.maximum(np.abs(model), floor)))
    solved = [margins(h, control.dcgain(h)),
              *(margins(control.frd(r, w, smooth=True), r[0]) for r in (model, below))]
    rows = {k: [evaluate(equations[k], values, k, estimate=True), *(m[k] for m in solved)]
            for k in CLOSE}

    def close(k: str, estimate: float | None, other: float | None) -> bool:
        if estimate is None or other is None:  # no unity-gain frequency: both, or wrong
            return estimate is None and other is None
        off = estimate / other - 1 if k == "gbw_mhz" else estimate - other
        return abs(off) <= CLOSE[k]

    columns = ["H(s)", *(f"level {n}" for n in c.levels[::-1])]
    off = {k: [col for col, x in zip(columns, row[1:]) if not close(k, row[0], x)]
           for k, row in rows.items()}
    model = [k for k, row in rows.items() if not close(k, row[1], row[3])]
    output = " - ".join(f"v({o})" for o in outputs) + f" per {drive}"
    return Performance(output, error, rows, {k: v for k, v in off.items() if v}, model)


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
    """Step 1: a primitive block at level 0 against its abstract model, every port in turn."""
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
    return compare(name, path, node["exact"], *runs, zero.expected())


def above(ctx: Context, name: str, record: dict, node: dict) -> Comparison:
    """Step 2: a block above level 1 as the level below builds it, against its own model."""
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
    # Its open ports stand for nodes one level down.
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
    c = compare(name, path, node["exact"], *runs, below.expected(), gain)
    if node.get("performance"):
        c.performance = performance(c, node["performance"], record["ports"].__getitem__,
                                    ctx.values)
    return c


def whole(ctx: Context, exact: bool, equations: dict | None) -> Comparison:
    """Step 3: the circuit at level 0 against its top level, and its gain, GBW and PM
    `equations`; reuses step 2's run of a top level that is one block alone."""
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
    # A top level that is one block, run by step 2 on these nodes and drives, is that run.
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
    c = compare(circuit, "", exact, reference, model, zero.expected(), gain,
                reused=same is not None)
    if equations:
        c.performance = performance(c, equations, str, ctx.values)
    return c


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


def report(c: Comparison) -> None:
    lo, hi = c.levels
    what = f"{c.name}" + (f" ({c.path})" if c.path else "")
    how = "exact" if c.exact else "matched to first order in s"
    verdict = ("agrees" if c.agrees else "DIFFERS") + (
        " to numerical precision over the whole sweep" if c.exact else
        f" within {pct(TOLERANCE)} at {hz(START)}")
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
        print(f"    {'':<{width}}{'at ' + hz(START):<13}{'worst':<25}within {pct(TOLERANCE)} up to")
        for k, r in c.rows.items():
            within = r["within_up_to_hz"]
            band = "the whole sweep" if within == STOP else (hz(within) if within else "nowhere")
            worst = f"{pct(r['worst'])} at {hz(r['worst_at_hz'])}"
            print(f"    {k:<{width}}{pct(r['at_start']):<13}{worst:<25}{band}")
    if c.zero:
        print(f"    zero at both levels, nothing coupling there: "
              + (", ".join(c.zero) if len(c.zero) <= 4 else f"{len(c.zero)} more responses"))
    for k, level in c.only.items():
        print(f"    {k}: only level {level} has it")
    p = c.performance
    if p:
        within = (f"within {CLOSE['gain_db']:g} dB, {pct(CLOSE['gbw_mhz'])} and "
                  f"{CLOSE['pm_deg']:g} deg")
        columns = ["H(s)", f"level {hi}", f"level {lo}"]
        apart = {col: [k for k, v in p.off.items() if col in v] for col in columns}

        def listed(keys: list[str]) -> str:
            return " and ".join([", ".join(keys[:-1]), keys[-1]] if len(keys) > 1 else keys)

        verdict = (f"the estimates agree with H(s) solved, level {hi} and level {lo}, "
                   f"{within}") if p.agrees else "DIFFER: " + "; ".join(
            [*([f"H(s) from level {hi}'s response"] if p.error > EXACT else []),
             *(f"the {listed(keys)} estimate{'s' if len(keys) > 1 else ''} from {col}"
               + (", as H(s) solved is too: the model's error, not theirs"
                  if col == f"level {lo}" and set(keys) <= set(p.model) else "")
               for col, keys in apart.items() if keys)]) + f" (not {within})"
        print(f"    gain, GBW and PM, every output loaded by {LOAD * 1e12:g} pF -- {verdict}")
        print(f"      H(s) = {p.output}: "
              + (f"within {pct(p.error)} of" if p.error <= EXACT else
                 f"off by up to {pct(p.error)} from")
              + f" level {hi}'s response over the whole sweep")
        print(f"      {'':<10}" + "".join(f"{x:<12}" for x in ["estimate", *columns]).rstrip())
        for k, row in p.rows.items():
            print(f"      {k:<10}"
                  + "".join(f"{'-' if v is None else f'{v:.4g}':<12}" for v in row).rstrip())


# ----------------------------------------------------------------------
def verify(design: str) -> int:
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
    nodes = tree_blocks(tree[circuit])
    if any(r["level"] == 2 and "performance" not in nodes.get(b, {})
           for b, r in d["blocks"].items()) or (d["top_level"] > 1 and "performance" not in tree):
        raise SystemExit(f"{shown(path)}: no gain, GBW and PM equations; run tf-solve.py "
                         f"first")

    # One set of values, from the transistors up.
    values: dict[str, float | None] = dummies(
        {n: s for n, s in netlists[d["primitives"]].items() if n != circuit})
    level0 = len(values)
    for node in tree[circuit].values():
        if isinstance(node, dict) and "block" in node:
            carry_up(node, values)

    folder = out / FOLDER
    folder.mkdir(parents=True, exist_ok=True)
    for old in [*folder.glob("*.spice"), *folder.glob("*.log"), *folder.glob("*.raw")]:
        old.unlink()  # this script's own output, from an earlier run
    ctx = Context(folder, hierarchy, netlists, values, Ngspice())

    print(f"{design}: {shown(path)} in ngspice, AC from {hz(START)} to {hz(STOP)}, "
          f"{POINTS} points per decade")
    print(f"  dummy values for the {level0} symbols of level 0 (seed {SEED}), log-uniform "
          + ", ".join(f"{k} {lo:g} to {hi:g}" for k, (lo, hi) in DUMMY.items())
          + "; every level above from the equations")
    records = ctx.records

    print("\nstep 1: every primitive block at level 0 against its abstract model at level 1")
    one = [primitive(ctx, b, r, nodes[b]) for b, r in records.items() if r["level"] == 1]
    for c in one:
        report(c)

    print("\nstep 2: every block above level 1 as the level below builds it, against its own "
          "model; an amplifier's gain, GBW and PM equations against both")
    two = [above(ctx, b, r, nodes[b]) for b, r in sorted(records.items(),
                                                         key=lambda x: x[1]["level"])
           if r["level"] > 1]
    for c in two:
        report(c)
    if not two:
        print("  none: the top level is level 1")

    print(f"\nstep 3: the whole circuit at level 0 against the circuit built from level "
          f"{d['top_level']}, and its gain, GBW and PM equations against both")
    three = []
    if all(c.agrees for c in one):
        three = [whole(ctx, all(n.get("exact") for n in nodes.values()),
                       tree.get("performance"))]
        report(three[0])
    else:
        print("  skipped: a primitive differs in step 1")

    comparisons = [*one, *two, *three]
    differ = [c.name for c in comparisons if not c.agrees]
    checked = [c for c in comparisons if c.performance]
    off = [c.name for c in checked if not c.performance.agrees]
    print(f"\n  {len(comparisons) - len(differ)} of {len(comparisons)} comparisons agree"
          + (f" ({', '.join(differ)} differ)" if differ else "")
          + (f", and {len(checked) - len(off)} of {len(checked)} sets of gain, GBW and PM "
             f"equations" + (f" ({', '.join(off)} differ)" if off else "") if checked else "")
          + ("; step 3 skipped" if not three else "")
          + f". The decks and logs are in {shown(folder)}")
    return 0 if three and not differ and not off else 1


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("design", help="the design under results/ (5t-ota)")
    return verify(parser.parse_args(argv[1:]).design)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
