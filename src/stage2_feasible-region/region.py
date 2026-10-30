"""Shared by the stage-2 scripts: where things are, what stage 1 left, and the run's inputs.

Stage 1 left a tree of equations: every block's element values in the symbols of the
level below, and the circuit's gain, GBW and PM in the symbols of its amplifiers.
`Ladder` reads that tree into levels that evaluate on arrays, transistor elements in,
every level above them and the performance out.
"""

from __future__ import annotations

import json
import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import sympy
import yaml

from analog_sizing.config import get_config
from analog_sizing.connector import Interface, TopologyConfig
from analog_sizing.fsutil import write_text

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "src" / "stage1_hierarchy"))  # stage 1's netlist reader
from netlist import PRIMITIVES, RESULTS, TOPOLOGIES, read_subckt, shown  # noqa: E402,F401

FOLDER = "feasible-region"     # in results/<design>/
SPACE = "design-space.json"    # the run's inputs and the DC model, written by step 0
MODE = "differential"
UNIT = {"C": "F", "G": "S", "R": "Ohm"}  # an element's unit, by its letter
ABSENT = {"R": sympy.oo}  # an element stage 1 left free is absent: open for R, else 0
SCALE = {"t": 1e12, "g": 1e9, "meg": 1e6, "k": 1e3, "m": 1e-3, "u": 1e-6, "n": 1e-9,
         "p": 1e-12, "f": 1e-15, "a": 1e-18}
PREFIX = [(1e9, "G"), (1e6, "M"), (1e3, "k"), (1, ""), (1e-3, "m"), (1e-6, "u"),
          (1e-9, "n"), (1e-12, "p"), (1e-15, "f"), (1e-18, "a")]


def number(value: object) -> float:
    """A SPICE value -- 1p, 2.2meg, 10u, 1e-12 -- or a plain number, in SI."""
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return float(value)
    found = re.fullmatch(r"([-+]?(?:\d+\.?\d*|\.\d+)(?:e[-+]?\d+)?)(meg|[tgkmunpfa])?[a-z]*",
                         str(value).strip().lower())
    if not found:
        raise SystemExit(f"{value!r}: not a number")
    return float(found.group(1)) * SCALE.get(found.group(2) or "", 1.0)


def si(x: float, unit: str = "", digits: int = 3) -> str:
    """`x` with an SI prefix: 1.23 uS."""
    if not math.isfinite(x) or x == 0:
        return f"{x:g} {unit}".strip()
    scale, prefix = next(((s, p) for s, p in PREFIX if abs(x) >= s), PREFIX[-1])
    return f"{x / scale:.{digits}g} {prefix}{unit}".strip()


def rounded(x: float, digits: int = 4) -> float:
    """`x` to `digits` significant digits, for JSON."""
    return float(f"{x:.{digits}g}") if math.isfinite(x) else x


def span(values: np.ndarray) -> list[float]:
    """[min, max] of `values` to 6 digits, enough to test a value against; [] if none."""
    return [rounded(float(values.min()), 6), rounded(float(values.max()), 6)] if values.size else []


def unit_of(symbol: str) -> str:
    return UNIT.get(symbol[0].upper(), "")


def out_dir(design: str) -> Path:
    """results/<design>/feasible-region/, where every stage-2 file goes."""
    return RESULTS / design / FOLDER


def save(path: Path, text: str) -> Path:
    """Write a result file, refused inside a read-only directory."""
    path = get_config().check_writable(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return write_text(path, text)


def save_json(path: Path, data: dict) -> Path:
    return save(path, json.dumps(data, indent=2) + "\n")


def load_json(path: Path, made_by: str) -> dict:
    if not path.is_file():
        raise SystemExit(f"{shown(path)}: not found; run {made_by} first")
    return json.loads(path.read_text(encoding="utf-8"))


# ----------------------------------------------------------------------
# the run's inputs: specs, conditions and the design space
# ----------------------------------------------------------------------
@dataclass
class Setup:
    """What one design asks of stage 2: <design>.yaml beside these scripts."""
    design: str
    path: Path
    topology: TopologyConfig     # interface, analyses, conditions, specs, as config.yaml has them
    bias: dict[str, str]         # a port a bias current drives -> the rail it draws from
    margins: dict[str, float]    # per spec, how far inside it the equations must land
    gmid: dict[str, list[float]]  # device type -> its gm/ID window, S/A
    length_um: list[float]       # the span of lengths, the tables' own lengths within it
    current_a: list[float]       # every transistor's drain current
    width_um: list[float]
    ft_over_gbw: float           # how much faster than the loop a transistor carrying it must be
    samples: int
    seed: int
    points: int                  # step 5: how many designs to simulate
    verify_seed: int

    @property
    def specs(self) -> dict[str, dict[str, float]]:
        return {k: {b: float(v) for b, v in bound.items()} for k, bound in self.topology.specs.items()}

    @property
    def guarded(self) -> dict[str, dict[str, float]]:
        """The specs the equations are held to: each moved inward by its margin, for the
        equations' own error. Simulation is held to the specs themselves."""
        return {k: {b: v + (self.margins.get(k, 0.0) if b == "min" else -self.margins.get(k, 0.0))
                    for b, v in bound.items()} for k, bound in self.specs.items()}

    @property
    def conditions(self) -> dict[str, object]:
        return dict(self.topology.conditions)

    def condition(self, name: str) -> float:
        if name not in self.topology.conditions:
            raise SystemExit(f"{shown(self.path)}: conditions has no {name}")
        return number(self.topology.conditions[name])

    def as_json(self) -> dict:
        return {"specs": self.specs, "margins": self.margins, "conditions": self.conditions,
                "bias": self.bias,
                "interface": {"input": self.topology.interface.input,
                              "output": self.topology.interface.output,
                              "kind": self.topology.interface.kind,
                              "dut_symbol": self.topology.interface.dut_symbol,
                              "ports": dict(self.topology.interface.ports)},
                "analyses": list(self.topology.analyses),
                "space": {"gmid": self.gmid, "length_um": self.length_um,
                          "current_a": self.current_a, "width_um": self.width_um,
                          "ft_over_gbw": self.ft_over_gbw,
                          "samples": self.samples, "seed": self.seed},
                "verify": {"points": self.points, "seed": self.verify_seed}}


def setup(design: str, overrides: dict | None = None) -> Setup:
    """Read src/stage2_feasible-region/<design>.yaml, a spec or the sample count overridden."""
    path = HERE / f"{design}.yaml"
    if not path.is_file():
        raise SystemExit(f"{shown(path)}: no stage-2 inputs for {design}")
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    for key, value in (overrides or {}).items():
        section, _, name = key.partition(".")
        data.setdefault(section, {})[name] = value
    return _setup(design, path, data)


def inputs(design: str) -> Setup:
    """The run's inputs, as design-space.py recorded them: every later step reads these."""
    data = load_json(out_dir(design) / SPACE, "design-space.py")
    return _setup(design, HERE / f"{design}.yaml", data["inputs"])


def _setup(design: str, path: Path, data: dict) -> Setup:
    space, check = data.get("space") or {}, data.get("verify") or {}
    iface = dict(data.get("interface") or {})
    ports = dict(iface.pop("ports", {}) or {})

    def pair(key: str, value) -> list[float]:
        if not (isinstance(value, list) and len(value) == 2):
            raise SystemExit(f"{shown(path)}: space.{key} must be [low, high]")
        low, high = (number(v) for v in value)
        if not 0 < low <= high:
            raise SystemExit(f"{shown(path)}: space.{key} must be 0 < low <= high")
        return [low, high]

    try:
        topology = TopologyConfig(name=design, interface=Interface(ports=ports, **iface),
                                  analyses=tuple(data.get("analyses") or ()),
                                  conditions=dict(data.get("conditions") or {}),
                                  specs=dict(data.get("specs") or {}), path=path)
        return Setup(design, path, topology, dict(data.get("bias") or {}),
                     {k: float(v) for k, v in (data.get("margins") or {}).items()},
                     {k: pair(f"gmid.{k}", v) for k, v in (space.get("gmid") or {}).items()},
                     pair("length_um", space.get("length_um")),
                     pair("current_a", space.get("current_a")),
                     pair("width_um", space.get("width_um")),
                     float(space.get("ft_over_gbw", 10)),
                     int(space.get("samples", 1000000)), int(space.get("seed", 1)),
                     int(check.get("points", 5)), int(check.get("seed", 1)))
    except (TypeError, ValueError) as error:
        raise SystemExit(f"{shown(path)}: {error}")


def meets(specs: dict[str, dict[str, float]], values: dict[str, np.ndarray]) -> np.ndarray:
    """Where every spec holds, as config.yaml's min and max mean it; NaN fails."""
    ok = None
    for key, bound in specs.items():
        if key not in values:
            raise SystemExit(f"spec {key}: stage 2 does not evaluate it "
                             f"(it gives {', '.join(values)})")
        x = values[key]
        with np.errstate(invalid="ignore"):
            this = np.isfinite(x)
            if "min" in bound:
                this &= x >= bound["min"]
            if "max" in bound:
                this &= x <= bound["max"]
        ok = this if ok is None else ok & this
    return ok


def within(values: dict[str, np.ndarray], blocks: dict) -> np.ndarray:
    """Where every element a ranges file bounds lies inside its feasible range."""
    inside = None
    for block in blocks.values():
        for symbol, r in block["elements"].items():
            lo, hi = r["feasible"]
            x = values[symbol]
            # a range is kept to 6 digits: let through a value that rounds onto its edge
            this = (x >= lo - abs(lo) * 1e-5) & (x <= hi + abs(hi) * 1e-5)
            inside = this if inside is None else inside & this
    return inside


# ----------------------------------------------------------------------
# stage 1's equations, as levels
# ----------------------------------------------------------------------
@dataclass
class Block:
    """One block of the hierarchy: its elements' values one level down."""
    name: str                    # its path from the top: X1, X1_X2; a transistor's own name
    kind: str                    # diso_amplifier, nmos_differential_pair, ...; a transistor's 'transistor'
    level: int
    values: dict[str, sympy.Expr]


def owner(symbol: str) -> str:
    """The block a symbol belongs to: C1_X1_X2 -> X1_X2, G1_XM3 -> XM3."""
    return symbol.split("_", 1)[1]


class Ladder:
    """Stage 1's equations, one level per rung, evaluated from the transistors up."""

    def __init__(self, design: str):
        path = RESULTS / design / f"{design}_{MODE}_equations.json"
        tree = load_json(path, "stage 1 (src/stage1_hierarchy/stage1-run.py)")
        self.design = design
        self.blocks: dict[str, Block] = {}
        self.twins: dict[str, str] = {}   # a transistor -> the one whose values it copies
        absent: dict[sympy.Symbol, object] = {}
        self._read(tree[f"{design}_{MODE}"], [], absent)

        perf = tree.get("performance")
        if not perf:
            raise SystemExit(f"{shown(path)}: no performance; run tf-solve.py first")
        self.load = next(iter(perf["load"]))  # CL
        self.terms = {k: self._absent(sympy.sympify(v), absent) for k, v in perf["terms"].items()}
        self.performance = {k: self._absent(sympy.sympify(perf[k]), absent)
                            for k in ("gain_db", "gbw_mhz", "pm_deg")}
        for b in self.blocks.values():
            b.values = {k: self._absent(v, absent) for k, v in b.values.items()}

        # Level 0 is what level 1 is written in: the transistors' own symbols.
        self.symbols = sorted({str(s) for b in self.at(1) for v in b.values.values()
                               for s in v.free_symbols}, key=_natural)
        for t in sorted({owner(s) for s in self.symbols}, key=_natural):
            self.blocks[t] = Block(t, "transistor", 0, {s: sympy.Symbol(s) for s in self.symbols
                                                         if owner(s) == t})
        self.top = max(b.level for b in self.blocks.values())
        self._compiled: dict[str, tuple[list[str], object]] = {}

    def _read(self, nodes: dict, path: list[str], absent: dict) -> None:
        for instance, node in nodes.items():
            if "block" not in node:  # a transistor: its elements, each one's symbol
                for symbol, value in node.items():
                    if value and str(value) != symbol:
                        self.twins[instance] = owner(str(value))
                continue
            name = "_".join([*path, instance])
            values = {k: sympy.sympify(v) for k, v in node["values"].items() if v is not None}
            for k in node.get("free", []):
                absent[sympy.Symbol(k)] = ABSENT.get(k[0].upper(), sympy.S.Zero)
                values.pop(k, None)
            self.blocks[name] = Block(name, node["block"], node["level"], values)
            self._read(node.get("made_of", {}), [*path, instance], absent)

    @staticmethod
    def _absent(x: sympy.Expr, absent: dict) -> sympy.Expr:
        for symbol, value in absent.items():
            if symbol in x.free_symbols:
                x = sympy.limit(x, symbol, value) if value is sympy.oo else x.subs(symbol, value)
        return x

    def at(self, level: int) -> list[Block]:
        return [b for b in self.blocks.values() if b.level == level]

    def _fn(self, key: str, expr: sympy.Expr):
        if key not in self._compiled:
            names = sorted((str(s) for s in expr.free_symbols), key=_natural)
            self._compiled[key] = (names, sympy.lambdify(names, expr, "numpy"))
        return self._compiled[key]

    def _eval(self, key: str, expr: sympy.Expr, known: dict[str, np.ndarray], n: int):
        names, fn = self._fn(key, expr)
        with np.errstate(all="ignore"):
            return np.broadcast_to(np.asarray(fn(*(known[x] for x in names)), dtype=float), (n,))

    def evaluate(self, level0: dict[str, np.ndarray], load: float) -> dict[str, np.ndarray]:
        """Every symbol of every level, and gain_db, gbw_mhz, pm_deg, from level 0's."""
        n = len(next(iter(level0.values())))
        known = {k: np.asarray(level0[k], dtype=float) for k in self.symbols}
        known[self.load] = np.full(n, load)
        for level in range(1, self.top + 1):
            for b in self.at(level):
                for k, v in b.values.items():
                    known[k] = self._eval(k, v, known, n)
        for k, v in self.terms.items():
            known[k] = self._eval(k, v, known, n)
        for k, v in self.performance.items():
            known[k] = self._eval(k, v, known, n)
        return known

    def pushed_down(self, level: int) -> dict[str, str]:
        """The performance terms in the symbols of `level`: the derived equations put in."""
        terms: dict[sympy.Symbol, sympy.Expr] = {}
        for k, v in self.terms.items():
            terms[sympy.Symbol(k)] = v.subs(terms)  # each term in those before it
        for above in range(self.top, level, -1):
            down = {sympy.Symbol(k): v for b in self.at(above) for k, v in b.values.items()}
            terms = {k: v.subs(down) for k, v in terms.items()}
        keep = ("A0", "wgbw", "kft")  # wu and the rest follow from these, as stage 1 writes them
        return {str(k): str(v) for k, v in terms.items() if str(k) in keep}


def _natural(text: str) -> list:
    """Sort key putting XM2 before XM10."""
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", text)]
