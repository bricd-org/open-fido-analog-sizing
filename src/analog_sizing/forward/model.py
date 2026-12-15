"""The forward model: design variables in, metrics and transistor sizes out.

It is built from three things and nothing circuit-specific:

* the project's testbench decks, as the framework builds them for SPICE
  (``results/forward/model/<testbench>.spice``);
* the lookup tables, and the PDK's flicker exponents;
* ``project.yaml``'s ``design:`` section -- which transistors are matched
  (one gm/ID and one L per group) and which currents set the bias.

Evaluating a point runs the levels in order -- the DC operating point in
design mode on the bias testbench (widths and bias sources solved), the finger
plan (each transistor's fingers and rows, from its width: :mod:`.fingers`) and
the operating point again with it, the same circuit in analysis mode on every
other testbench, the small-signal network, and each testbench's own
measurements.
"""

from __future__ import annotations

from contextlib import contextmanager

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .characterize import DeviceTables, characterize
from .circuit import Circuit, load_deck
from .dc import Binding, Network, OperatingPoint
from .fingers import FingerPlanner, FingerRules, Fingers
from .lut import flicker_exponents, table, temperature_data
from .measure import measure, noise_keys

def compact(data: dict) -> dict:
    """The characterization at the precision it means: shifts to 1 uV, factors and
    the rest to 6 significant digits. Halves devices.json and changes no result."""
    def walk(x, key=""):
        if isinstance(x, dict):
            return {k: walk(v, k) for k, v in x.items()}
        if isinstance(x, list):
            return [walk(v, key) for v in x]
        if isinstance(x, float):
            return round(x, 6) if key == "dvth" else float(f"{x:.6g}")
        return x
    return walk(data)


#: Metrics the model can derive from the bias testbench's DC solution -- the
#: supply source's current -- when no testbench reports them.
DERIVED = ("isup_ua", "power_uw", "area_um2")
#: derived exactly, with no model error: a spec on one needs no margin
EXACT = ("area_um2",)

SAT_MARGIN = 0.0           # V of VDS above VDSsat ~ 2/(gm/ID), required of every transistor
RAIL_TOL_V = 1e-3          # V a bias source may sit past a supply rail (rounding only)
RETRY_VGS = (0.15, -0.1, 0.3)   # V added to every starting VGS, for points that did not converge
RETRY_MAXIT = 40                # Newton iterations a retry gets (damped: three times that)
WIDTH_LIMITS = (0.42, 500.0)
#: times the finger plan is redrawn from the widths its own fingers gave (each a
#: warm-started solve of the points it changed; one is nearly always enough)
FINGER_ROUNDS = 3


# ----------------------------------------------------------------------
# the design space
# ----------------------------------------------------------------------
@dataclass
class Group:
    name: str
    devices: list[str]
    #: the range of the group's inversion variable: gm/ID (S/A), or with
    #: ``density`` the first member's current density ID/W (A/um, searched in log)
    gm_id: tuple[float, float]
    L: tuple[float, float]
    #: member -> its width over the first member's, as an expression of the bias
    #: variables (a mirror whose ratio must track the currents); default: as drawn
    ratios: dict = field(default_factory=dict)
    #: placed by current density, not gm/ID -- for a device in weak inversion,
    #: where gm/ID is flat (sky130's 5 V nfet: 17-19 S/A over a decade of ID/W)
    density: bool = False

    @property
    def var(self) -> str:
        """The variable's name: ``<group>.gm_id`` or ``<group>.id_w``."""
        return f"{self.name}.{'id_w' if self.density else 'gm_id'}"


@dataclass
class Current:
    """A bias variable: a current (searched in log) or, with ``log=False``, a
    voltage (searched linearly) -- a bias source's value, or a node's voltage
    held by solving a bias source (a cascode's gate, so that the transistor
    under it sits at a chosen VDS)."""
    name: str
    lo: float
    hi: float
    device: str | None = None     # its |ID| is the current ...
    solve: str | None = None      # ... delivered (or the node held) by solving this source's value
    source: str | None = None     # or: this source's value is the variable
    log: bool = True              # False: a voltage
    node: str | None = None       # a voltage at this terminal, "<device>.<d|g|s|b>"
    #: or: a width ratio W(of[0]) / W(of[1]), set by the groups' ``ratios`` that
    #: name it -- a mirror's gain off a bias current the testbench supplies
    of: tuple[str, str] | None = None
    #: or: this resistor's value (ohm) -- a PDK poly resistor's length in SPICE
    resistor: str | None = None
    #: resistors that follow this one at a fixed ratio (device -> its value over this one's):
    #: a divider whose ratio the specifications set
    tied: dict[str, float] = field(default_factory=dict)
    #: or: this capacitor's value (F) -- a square sky130 MIM capacitor's side in SPICE
    capacitor: str | None = None


@dataclass
class DesignSpace:
    """``project.yaml``'s ``design:`` section: the model's inputs."""

    groups: list[Group]
    currents: list[Current]

    @classmethod
    def from_yaml(cls, data: dict) -> "DesignSpace":
        from .circuit import spice_number

        groups = []
        for name, g in (data.get("groups") or {}).items():
            if ("gm_id" in g) == ("id_w" in g):
                raise ValueError(f"group {name}: give either 'gm_id: [lo, hi]' (S/A) or 'id_w: [lo, hi]' (A/um)")
            rng = (tuple(float(x) for x in g["gm_id"]) if "gm_id" in g
                   else tuple(spice_number(str(x)) for x in g["id_w"]))
            groups.append(Group(name, [str(d) for d in g["devices"]], rng, tuple(float(x) for x in g["L"]),
                                {str(k): str(v) for k, v in (g.get("ratios") or {}).items()},
                                density="id_w" in g))
        currents = []
        for name, c in (data.get("currents") or {}).items():
            lo, hi = (spice_number(str(x)) for x in c["range"])
            currents.append(Current(name, lo, hi, c.get("device"), c.get("solve"), c.get("source")))
            if not (c.get("source") or (c.get("device") and c.get("solve"))):
                raise ValueError(f"current {name}: give either 'source:' or both 'device:' and 'solve:'")
        for name, v in (data.get("voltages") or {}).items():   # bias or node voltages
            lo, hi = (spice_number(str(x)) for x in v["range"])
            if v.get("node"):
                if not v.get("solve") or not re.fullmatch(r"\w+\.[dgsb]", str(v["node"])):
                    raise ValueError(f"voltage {name}: a node is '<device>.<d|g|s|b>', held by 'solve: <source>'")
                currents.append(Current(name, lo, hi, solve=v["solve"], log=False, node=str(v["node"])))
            elif v.get("source"):
                currents.append(Current(name, lo, hi, source=v["source"], log=False))
            else:
                raise ValueError(f"voltage {name}: give the 'source:' it sets, or a 'node:' and the 'solve:' holding it")
        for name, r in (data.get("ratios") or {}).items():     # mirror ratios: widths over widths
            lo, hi = (float(x) for x in r["range"])
            of = [str(d) for d in r.get("of") or []]
            if len(of) != 2:
                raise ValueError(f"ratio {name}: 'of: [<device>, <device>]' -- the widths it is the ratio of")
            if not any(name in expr for g in groups for expr in g.ratios.values()):
                raise ValueError(f"ratio {name}: no group's 'ratios:' uses it")
            currents.append(Current(name, lo, hi, of=(of[0], of[1])))
        for name, r in (data.get("resistors") or {}).items():  # resistor values, ohm
            lo, hi = (spice_number(str(x)) for x in r["range"])
            if not r.get("device"):
                raise ValueError(f"resistor {name}: 'device: <resistor>' -- the instance it sets")
            tied = {str(d): float(k) for d, k in (r.get("tied") or {}).items()}
            if any(k <= 0 for k in tied.values()):
                raise ValueError(f"resistor {name}: 'tied: {{<resistor>: <ratio>}}' -- a positive ratio to it")
            currents.append(Current(name, lo, hi, resistor=str(r["device"]), tied=tied))
        cells = [d for c in currents if c.resistor for d in (c.resistor, *c.tied)]
        if len(cells) != len(set(cells)):
            raise ValueError(f"resistors: one is set twice ({', '.join(cells)})")
        for name, r in (data.get("capacitors") or {}).items():  # capacitor values, F
            lo, hi = (spice_number(str(x)) for x in r["range"])
            if not r.get("device"):
                raise ValueError(f"capacitor {name}: 'device: <capacitor>' -- the instance it sets")
            currents.append(Current(name, lo, hi, capacitor=str(r["device"])))
        if not groups:
            raise ValueError("design: needs at least one group of transistors")
        return cls(groups, currents)

    def to_yaml(self) -> dict:
        out = {"groups": {g.name: {"devices": g.devices, ("id_w" if g.density else "gm_id"): list(g.gm_id),
                                   "L": list(g.L), **({"ratios": g.ratios} if g.ratios else {})}
                          for g in self.groups},
               "currents": {c.name: {k: v for k, v in (("range", [c.lo, c.hi]), ("device", c.device),
                                                        ("solve", c.solve), ("source", c.source)) if v}
                            for c in self.currents if c.log and not c.of and not c.resistor
                            and not c.capacitor}}
        ratios = {c.name: {"range": [c.lo, c.hi], "of": list(c.of)} for c in self.currents if c.of}
        if ratios:
            out["ratios"] = ratios
        res = {c.name: {"range": [c.lo, c.hi], "device": c.resistor, **({"tied": dict(c.tied)} if c.tied else {})}
               for c in self.currents if c.resistor}
        if res:
            out["resistors"] = res
        caps = {c.name: {"range": [c.lo, c.hi], "device": c.capacitor} for c in self.currents if c.capacitor}
        if caps:
            out["capacitors"] = caps
        volts = {c.name: {"range": [c.lo, c.hi],
                          **({"node": c.node, "solve": c.solve} if c.node else {"source": c.source})}
                 for c in self.currents if not c.log}
        if volts:
            out["voltages"] = volts
        return out

    @property
    def names(self) -> list[str]:
        return ([g.var for g in self.groups] + [f"{g.name}.L" for g in self.groups]
                + [c.name for c in self.currents])

    def scale(self, name: str) -> tuple[float, str, bool]:
        """How a design variable reads: (factor to its display unit, the unit,
        searched in log)."""
        if name.endswith(".gm_id"):
            return 1.0, "S/A", False
        if name.endswith(".id_w"):
            return 1e6, "µA/µm", True
        if name.endswith(".L"):
            return 1.0, "µm", True
        c = next(c for c in self.currents if c.name == name)
        if c.of:
            return 1.0, "", True
        if c.resistor:
            return 1e-3, "kΩ", True
        if c.capacitor:
            return 1e12, "pF", True
        return (1e6, "µA", True) if c.log else (1.0, "V", False)

    def lengths(self, group: Group, model: str) -> np.ndarray:
        return table(model).lengths_in(*group.L)

    def sample(self, n: int, seed: int, models: dict[str, str]) -> dict[str, np.ndarray]:
        """A Latin hypercube over the space: gm/ID uniform, L log-uniform then
        snapped to the table's lengths, currents log-uniform."""
        from scipy.stats import qmc

        d = 2 * len(self.groups) + len(self.currents)
        return self.from_unit(qmc.LatinHypercube(d=d, seed=seed).random(n), models)

    def from_unit(self, u: np.ndarray, models: dict[str, str]) -> dict[str, np.ndarray]:
        """Design points from the unit cube (one row each, columns as ``sample``
        draws them): gm/ID uniform, L log-uniform snapped to the table, currents
        log-uniform."""
        u = np.atleast_2d(u)
        out: dict[str, np.ndarray] = {}
        col = 0
        for g in self.groups:
            lo, hi = g.gm_id
            out[g.var] = (np.exp(np.log(lo) + u[:, col] * (np.log(hi) - np.log(lo))) if g.density
                          else lo + u[:, col] * (hi - lo)); col += 1
        for g in self.groups:
            grid = self.lengths(g, models[g.devices[0]])
            logl = np.log(g.L[0]) + u[:, col] * (np.log(g.L[1]) - np.log(g.L[0])); col += 1
            out[f"{g.name}.L"] = grid[np.abs(np.log(grid)[None, :] - logl[:, None]).argmin(axis=1)]
        for c in self.currents:
            if c.log:
                out[c.name] = np.exp(np.log(c.lo) + u[:, col] * (np.log(c.hi) - np.log(c.lo)))
            else:
                out[c.name] = c.lo + u[:, col] * (c.hi - c.lo)
            col += 1
        return out

    def features(self, points: dict[str, np.ndarray]) -> np.ndarray:
        """The point in the coordinates calibration regresses on: gm/ID,
        log L, log I -- each the axis the physics is smooth along."""
        cols = [np.log(points[g.var]) if g.density else points[g.var] for g in self.groups]
        cols += [np.log(points[f"{g.name}.L"]) for g in self.groups]
        cols += [np.log(points[c.name]) if c.log else points[c.name] for c in self.currents]
        return np.column_stack(cols)


# ----------------------------------------------------------------------
# results
# ----------------------------------------------------------------------
@dataclass
class Evaluation:
    points: dict[str, np.ndarray]
    metrics: dict[str, np.ndarray]
    sizes: dict[str, dict[str, np.ndarray]]      # cell -> {"W","L"} or {"value"}
    devices: dict[str, dict[str, np.ndarray]]    # cell -> gm_id, id, vgs, vds, vsb, margin
    valid: np.ndarray
    reason: list[str]
    raw_metrics: dict[str, np.ndarray] = field(default_factory=dict)   # before tier-2 calibration
    ops: dict = field(default_factory=dict, repr=False)                 # testbench -> OperatingPoint

    def __len__(self) -> int:
        return self.valid.size

    def select(self, mask) -> "Evaluation":
        mask = np.asarray(mask)
        idx = np.flatnonzero(mask) if mask.dtype == bool else mask
        sub = lambda d: {k: v[idx] for k, v in d.items()}          # noqa: E731
        return Evaluation(sub(self.points), sub(self.metrics),
                          {c: sub(p) for c, p in self.sizes.items()},
                          {c: sub(p) for c, p in self.devices.items()},
                          self.valid[idx], [self.reason[i] for i in idx], sub(self.raw_metrics))

    def sizes_of(self, i: int) -> dict[str, dict[str, float]]:
        """Point i as ``Design.set_sizes`` takes it."""
        return {cell: {k: float(v[i]) for k, v in p.items()} for cell, p in self.sizes.items()}


def _merge(op: OperatingPoint, retry: OperatingPoint, rows: np.ndarray) -> None:
    """Take a retry's solution for the rows it converged on."""
    ok = retry.converged
    for name, value in vars(op).items():
        new = getattr(retry, name)
        if isinstance(value, np.ndarray):
            value[rows[ok]] = new[ok]
        elif isinstance(value, list) and value:
            for j in np.flatnonzero(ok):
                value[rows[j]] = new[j]


# ----------------------------------------------------------------------
# the model
# ----------------------------------------------------------------------

def spice_nodeset(design, out_dir: Path, tb: str, net) -> dict[str, float] | None:
    """SPICE's operating point of testbench ``tb`` at the drawn sizes, as the model's
    nodes -> V (case-insensitive match): one ngspice run of the kept deck with its
    control block replaced by ``op``. None where SPICE gives none."""
    from ..ngspice import Ngspice

    deck = (out_dir / f"{tb}.spice").read_text(encoding="utf-8")
    deck = re.sub(r"\.control.*?\.endc", ".control\n  op\n  write\n  quit 0\n.endc", deck,
                  flags=re.S | re.I)
    work = out_dir / "nodeset"
    work.mkdir(parents=True, exist_ok=True)
    path = work / f"{tb}_op.spice"
    path.write_text(deck, encoding="utf-8", newline="\n")
    try:
        res = Ngspice(design.container, design.cfg).run(path, rawfile=work / f"{tb}_op.raw", workdir=work,
                                                         check=False)
        plot = res.plots[0]
    except Exception:
        return None
    volts = {}
    for name in plot.variables:
        m = re.fullmatch(r"v\((.+)\)", name, re.I)
        node = (m.group(1) if m else name).lower()
        if "#" in node or node.startswith(("i(", "@")):
            continue
        volts[node] = float(np.real(np.asarray(plot[name]))[0])
    out = {n: volts[n.lower()] for n in net.ix if n.lower() in volts}
    return out or None

class ForwardModel:
    def __init__(self, decks: dict[str, Circuit], space: DesignSpace, metrics: list[str],
                 flicker: dict[str, float], width_limits=WIDTH_LIMITS, sat_margin: float = SAT_MARGIN,
                 triode=(), fingers: FingerRules | None = None, corners=("tt",)):
        self.decks = decks
        self.space = space
        self.flicker = flicker
        self.width_limits = tuple(width_limits)
        #: V of VDS a transistor needs above 2/(gm/ID) to count as saturated
        self.sat_margin = float(sat_margin)
        #: transistors meant to be out of saturation -- a startup device, a switch --
        #: which the saturation check skips
        self.triode = tuple(triode)
        #: the process corners the model covers; the first is the reference, where
        #: design mode runs (a design point's gm/ID and L are defined there) and
        #: whose networks and characterization are installed outside :meth:`at_corner`
        self.corners = list(corners) or ["tt"]
        self._corner = self.corners[0]
        self.nets = {tb: Network(c, self._corner) for tb, c in decks.items()}
        #: per corner, its networks (built on first use) and width characterization
        self._corner_nets = {self._corner: self.nets}
        self._corner_devices: dict[str, DeviceTables | None] = {}
        for net in self.nets.values():
            net.flicker_exponent = np.array([flicker.get(m.model, 1.0) for m in net.mos])
        reports = {tb: set(c.reports) for tb, c in decks.items()}
        # design mode runs on the testbench that reports the operating point
        self.bias_tb = next((tb for tb, r in reports.items() if "isup_ua" in r or "vout_v" in r),
                            next(iter(decks)))
        self.metrics, self.testbench_of, self.derived = [], {}, []
        self.require(metrics)
        self.cells = [m.cell for m in decks[self.bias_tb].mosfets if m.cell]
        if len(self.cells) != len(set(self.cells)):
            raise ValueError(f"{self.bias_tb} holds the circuit more than once: design mode needs "
                             "one copy on the bias testbench (the one reporting vout_v or isup_ua)")
        self.devices = None
        #: SPICE's operating point of the bias testbench at the drawn sizes (node -> V),
        #: where a build recorded one: the drawn circuit's start when the model's own
        #: DC walk and gmin stepping miss it (:meth:`_drawn_op`)
        self.nodeset: dict[str, float] | None = None
        self.models = {m.cell: m.model for m in decks[self.bias_tb].mosfets if m.cell}
        #: how each transistor is drawn: fingers and rows, from its width (``single``:
        #: one finger, as models built before the finger plan had)
        self.finger_rules = fingers or FingerRules(mode="single")
        net = self.nets[self.bias_tb]
        self.planner = FingerPlanner(self.finger_rules, [m.cell for m in net.mos],
                                     [g.devices for g in space.groups], net.drawn_fingers())

    # -- construction --------------------------------------------------
    @classmethod
    def build(cls, design, out_dir: Path, space: DesignSpace, metrics: list[str],
              width_limits=WIDTH_LIMITS, sat_margin: float = SAT_MARGIN, vds=None,
              triode=(), vsb=None, fingers: FingerRules | None = None, corners=None,
              gm_id_levels: dict | None = None) -> "ForwardModel":
        """Build the decks through the framework (at the drawn sizes) and keep
        them, so the model can be reloaded without the container."""
        out_dir.mkdir(parents=True, exist_ok=True)
        design.reset_sizes()
        decks = {}
        for tb in design.testbenches:
            deck = design.build_deck(tb)
            keep = out_dir / f"{tb}.spice"
            keep.write_text(deck.read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
            decks[tb] = load_deck(keep, dut_subckt=f"{design.cell}_sized")
        models = {m.model for c in decks.values() for m in c.mosfets}
        flicker = flicker_exponents(models, design.container)
        conditions = dict(design.topology.conditions)
        reference = str(conditions.get("corner", "tt"))
        corners = [reference] + [c for c in (corners or []) if c != reference]
        model = cls(decks, space, metrics, flicker, width_limits, sat_margin, triode,
                    fingers or FingerRules(), corners=corners)
        model.nodeset = spice_nodeset(design, out_dir, model.bias_tb, model.nets[model.bias_tb])
        (out_dir / "model.json").write_text(json.dumps(model.describe(design.cell), indent=2),
                                            encoding="utf-8", newline="\n")
        # level 0 at every width: one SPICE sweep per device type, at every length
        # the design space (or the drawing) uses
        lengths: dict[str, set] = {}
        for g in space.groups:
            for d in g.devices:
                lengths.setdefault(model.models[d], set()).update(space.lengths(g, model.models[d]))
        for cell, name in model.models.items():
            drawn = next(m.L for m in decks[model.bias_tb].mosfets if m.cell == cell)
            lengths.setdefault(name, set()).add(float(table(name).lengths[table(name).length_index(drawn)]))
        # a project that sweeps temperature (or runs a bench away from 27 C) gets the
        # shift over temperature too, where the tables were swept over it
        hot = any(re.search(r"\bdc\s+temp\b", c.control or "", re.I) or abs(c.temp_c - 27.0) > 1e-9
                  for c in decks.values())

        def temps(name, corner):
            td = temperature_data(name, corner) if hot else None
            return None if td is None else [float(x) for x in td["TEMP"]]

        # every corner's own characterization, each against that corner's tables (the
        # reference's in devices.json, as before; another's in devices_<corner>.json),
        # reusing a previous build's where it was made for the same inputs
        for corner in model.corners:
            ref = corner == model.corners[0]
            path = out_dir / ("devices.json" if ref else f"devices_{corner}.json")
            previous = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {}
            work = out_dir / "characterize" / ("" if ref else corner)
            # gm_id_levels: {"nfet": [...], "pfet": [...]}, the characterization's levels
            # per device type (forward.characterize_gm_id); absent: its defaults
            kind = lambda name: "pfet" if design.pdk.is_pmos(name) else "nfet"
            data = {name: characterize(name, sorted(ls), design.container, work, corner,
                                       float(conditions.get("temp", 27)), vds, vsb,
                                       temps(name, corner), reuse=previous.get(name),
                                       levels=(gm_id_levels or {}).get(kind(name)))
                    for name, ls in lengths.items()}
            path.write_text(json.dumps(compact(data)), encoding="utf-8", newline="\n")
            model._corner_devices[corner] = DeviceTables(data)
        model.use_devices(model._corner_devices[model.corners[0]])
        return model

    def describe(self, cell: str) -> dict:
        return {"dut_subckt": f"{cell}_sized", "testbenches": list(self.decks),
                "bias_testbench": self.bias_tb, "metrics": self.metrics,
                "testbench_of": self.testbench_of, "design": self.space.to_yaml(),
                "flicker_exponent": self.flicker, "width_limits_um": list(self.width_limits),
                "saturation_margin_v": self.sat_margin, "triode": list(self.triode),
                "fingers": self.finger_rules.to_yaml(), "corners": self.corners,
                **({"nodeset": self.nodeset} if self.nodeset else {})}

    @classmethod
    def load(cls, model_dir: Path) -> "ForwardModel":
        info = json.loads((model_dir / "model.json").read_text(encoding="utf-8"))
        decks = {tb: load_deck(model_dir / f"{tb}.spice", dut_subckt=info["dut_subckt"])
                 for tb in info["testbenches"]}
        model = cls(decks, DesignSpace.from_yaml(info["design"]), info["metrics"],
                    info["flicker_exponent"], info["width_limits_um"],
                    info.get("saturation_margin_v", SAT_MARGIN), info.get("triode", ()),
                    FingerRules.from_yaml(info.get("fingers"), default_mode="single"),
                    corners=info.get("corners") or ["tt"])
        model.nodeset = info.get("nodeset")
        for corner in model.corners:
            ref = corner == model.corners[0]
            path = model_dir / ("devices.json" if ref else f"devices_{corner}.json")
            if path.is_file():
                model._corner_devices[corner] = DeviceTables.load(path)
        if model._corner_devices.get(model.corners[0]) is not None:
            model.use_devices(model._corner_devices[model.corners[0]])
        return model

    @contextmanager
    def at_corner(self, corner: str):
        """Inside the block, the model is at process corner ``corner``: every
        network read from that corner's tables, with its own width
        characterization -- the same sizes, other devices, as fabrication has
        it. Analysis mode (:meth:`evaluate_sizes`) is what a corner is for;
        design mode stays at the reference corner. ``use_devices`` inside the
        block (the bare tables, say) lasts until the block ends."""
        if corner == self._corner:
            yield self
            return
        if corner not in self.corners:
            raise ValueError(f"the model covers {self.corners}, not {corner!r}")
        saved = (self._corner, self.nets, self.devices)
        if corner not in self._corner_nets:
            reference = self._corner_nets[self.corners[0]]
            self._corner_nets[corner] = {tb: n.at_corner(corner) for tb, n in reference.items()}
        self._corner, self.nets = corner, self._corner_nets[corner]
        self.use_devices(self._corner_devices.get(corner))
        try:
            yield self
        finally:
            self._corner, self.nets = saved[0], saved[1]
            self.use_devices(saved[2])

    @property
    def corner(self) -> str:
        """The corner the model is at now (the reference outside :meth:`at_corner`)."""
        return self._corner

    def require(self, metrics) -> None:
        """Add metrics to what the model measures: each from the testbench that
        reports it, or derived when none does -- supply current and power from the
        bias testbench's own supply source, gate area from the sizes."""
        reports = {tb: set(c.reports) for tb, c in self.decks.items()}
        for m in metrics:
            if m in self.metrics:
                continue
            tb = next((tb for tb, r in reports.items() if m in r), None)
            if tb is not None and (not self.decks[tb].sweep("noise") or m in noise_keys(self.decks[tb])):
                self.testbench_of[m] = tb
            elif m in DERIVED:
                self.derived.append(m)
            else:
                raise ValueError(f"no testbench reports {m!r}, and the model cannot derive it "
                                 f"(testbenches report {sorted(set().union(*reports.values()))})")
            self.metrics.append(m)

    @property
    def supply(self) -> tuple[int, str, str]:
        """The bias testbench's supply: (branch index, source name, positive node) --
        the source its control block measures, else the highest-voltage one."""
        net, c = self.nets[self.bias_tb], self.decks[self.bias_tb]
        names = [c.sources[si].name.lower() for si in net.vsrc]
        m = re.search(r"i\((\w+)\)", c.control, re.I)
        b = names.index(m.group(1).lower()) if m and m.group(1).lower() in names else int(
            np.argmax([abs(c.sources[si].dc) for si in net.vsrc]))
        s = c.sources[net.vsrc[b]]
        return b, s.name, s.pos

    # -- level 0 refinement --------------------------------------------
    def use_devices(self, tables) -> None:
        """Install a width characterization everywhere (None: the bare tables)."""
        self.devices = tables
        for net in self.nets.values():
            net.devices = tables

    def features(self, ev: "Evaluation") -> np.ndarray:
        """Where a point sits, in the coordinates the metric calibration regresses
        on: each group's gm/ID, log L and log W (the axis sky130's model bins
        sit on), and each current's log -- read from the solved operating point,
        so a design point and a simulated size set map to the same coordinates."""
        cols = []
        for g in self.space.groups:
            d = g.devices[0]
            cols.append(np.log(np.maximum(ev.devices[d]["id"] / ev.sizes[d]["W"], 1e-18)) if g.density
                        else ev.devices[d]["gm_id"])
        for g in self.space.groups:
            cols.append(np.log(ev.sizes[g.devices[0]]["L"]))
        for g in self.space.groups:
            cols.append(np.log(ev.sizes[g.devices[0]]["W"]))
        for c in self.space.currents:
            if c.device:
                value = ev.devices[c.device]["id"]
            elif c.node:
                dev, term = c.node.split(".")
                value = ev.devices[dev][f"v_{term}"]
            elif c.of:
                value = ev.sizes[c.of[0]]["W"] / ev.sizes[c.of[1]]["W"]
            elif c.resistor:
                value = ev.sizes[c.resistor]["value"]
            elif c.capacitor:
                value = ev.sizes[c.capacitor]["value"]
            else:
                value = np.abs(ev.sizes[c.source]["value"])
            cols.append(np.log(np.maximum(value, 1e-15)) if c.log else value)
        return np.column_stack(cols)

    # -- evaluation ----------------------------------------------------
    def _index(self, tb):
        net = self.nets[tb]
        mos = {m.cell: k for k, m in enumerate(net.mos) if m.cell}
        src = {s.cell: i for i, s in enumerate(net.c.sources) if s.cell}
        return net, mos, src

    def plan_fingers(self, W, Li) -> Fingers:
        """The finger plan of N points of the bias testbench's transistors, from
        their total widths and length indices, each (N, M)."""
        net = self.nets[self.bias_tb]
        L = np.column_stack([net.tables[k].lengths[Li[:, k]] for k in range(len(net.mos))])
        return self.planner.plan(W, L)

    def drawn_sizes(self) -> dict:
        """Every transistor of the circuit as drawn: total W, L, nf, m."""
        net = self.nets[self.bias_tb]
        return {m.cell: {"W": m.W * m.m, "L": m.L, "nf": m.nf, "m": m.m} for m in net.mos if m.cell}

    def _bench_fingers(self, n2, fingers: Fingers, mos: dict) -> Fingers:
        """Another testbench's fingers: the circuit's from the bias bench's plan,
        the bench's own transistors as drawn."""
        N = fingers.nf.shape[0]
        d = n2.drawn_fingers()
        out = Fingers(np.tile(d.nf, (N, 1)), np.tile(d.m, (N, 1)))
        for k2, m in enumerate(n2.mos):
            if m.cell in mos:
                out.nf[:, k2] = fingers.nf[:, mos[m.cell]]
                out.m[:, k2] = fingers.m[:, mos[m.cell]]
        return out

    def _base(self, net, N):
        W = np.tile([m.W * m.m for m in net.mos], (N, 1)).astype(float)
        Li = np.tile([t.length_index(m.L) for t, m in zip(net.tables, net.mos)], (N, 1))
        src = np.tile([s.dc for s in net.c.sources], (N, 1)).astype(float)
        return W, Li, src

    def evaluate(self, points: dict[str, np.ndarray]) -> "Evaluation":
        """Design mode: a gm/ID, an L per group and the currents -> sizes and metrics."""
        points = {k: np.atleast_1d(np.asarray(v, dtype=float)) for k, v in points.items()}
        N = next(iter(points.values())).size
        net, mos, src = self._index(self.bias_tb)
        W, Li, srcv = self._base(net, N)
        vgs_guess = np.full(W.shape, 0.7)
        groups, gm_id = [], np.zeros((N, len(self.space.groups)))
        unreachable = np.full(N, "", dtype=object)     # a gm/ID no VGS gives at that L
        env = {c.name: points[c.name] for c in self.space.currents}
        for gi, g in enumerate(self.space.groups):
            ks = [mos[d] for d in g.devices]
            ratios = np.column_stack([
                np.broadcast_to(np.asarray(eval(g.ratios[d], {"__builtins__": {}}, env), float), (N,))  # noqa: S307
                # the drawn ratio of total widths: W x m, as _base sizes them (a 2 x 30 um
                # mirror leg is twice a 1 x 30 um one -- CS6's bias sources)
                if d in g.ratios else np.full(N, (net.mos[k].W * net.mos[k].m)
                                              / (net.mos[ks[0]].W * net.mos[ks[0]].m))
                for d, k in zip(g.devices, ks)])
            groups.append((ks, ratios))
            gm_id[:, gi] = points[g.var]
            li = net.tables[ks[0]].length_index(points[f"{g.name}.L"])
            t = net.tables[ks[0]]
            if g.density:
                guess = t.vgs_for_density(li, gm_id[:, gi], net.vmax / 3, 0.0)
            else:
                guess = t.vgs_for_gm_id(li, gm_id[:, gi], net.vmax / 3, 0.0)
                peak = t.gm_id_peak(li, net.vmax / 3, 0.0)
                unreachable[(gm_id[:, gi] > peak) & (unreachable == "")] = g.name
            for k in ks:
                Li[:, k] = li
                vgs_guess[:, k] = guess
        solved, targets, pinned, pins = [], [], [], []
        rcells = {c.resistor: points[c.name] for c in self.space.currents if c.resistor}
        rcells.update({d: k * points[c.name] for c in self.space.currents for d, k in c.tied.items()})
        rval = net.resistor_values(rcells, N)
        for c in self.space.currents:
            if c.of or c.resistor or c.capacitor:   # a width ratio (the groups' ratios apply it), a passive
                continue
            if c.source:
                srcv[:, src[c.source]] = points[c.name]
            elif c.node:
                dev, term = c.node.split(".")
                col = net.term[mos[dev], "dgsb".index(term)]
                if col >= net.n:
                    raise ValueError(f"voltage {c.name}: {c.node} is ground")
                pinned.append((int(col), src[c.solve]))
                pins.append(points[c.name])
            else:
                solved.append((mos[c.device], src[c.solve]))
                targets.append(points[c.name])
        logs = [np.log(points[c.name]) for c in self.space.currents
                if c.log and not c.of and not c.resistor and not c.capacitor]
        iscale = np.exp(np.mean(logs, axis=0)) if logs else np.full(N, 1e-5)
        targets = np.column_stack(targets) if targets else np.zeros((N, 0))
        pins = np.column_stack(pins) if pins else np.zeros((N, 0))

        firsts = [ks[0] for ks, _ in groups]

        def solve(rows, offset, start=None, damped=False, maxit=100, warm=None, fingers=None):
            sub = lambda a: a[rows] if a.ndim else a              # noqa: E731
            b = Binding([(ks, sub(r)) for ks, r in groups], solved, pinned=pinned,
                        density=[g.density for g in self.space.groups])
            kw = {}
            src = srcv[rows]
            if start is not None:                 # from a known operating point
                src = src.copy()
                for si in [si for _, si in solved] + [si for _, si in pinned]:
                    src[:, si] = start.src[0, si]
                kw = dict(V0=np.repeat(start.V, rows.size, axis=0), guess_sources=False,
                          lw0=np.log(np.maximum(start.W[0, firsts], 1e-6)))
            elif warm is not None:                # from these points' own solution
                src = src.copy()
                for si in [si for _, si in solved] + [si for _, si in pinned]:
                    src[:, si] = warm.src[rows, si]
                kw = dict(V0=warm.V[rows], guess_sources=False,
                          lw0=np.log(np.maximum(warm.W[rows][:, firsts], 1e-6)))
            return net.solve(Li=Li[rows], W=W[rows], src=src, binding=b, gm_id=gm_id[rows],
                             targets=targets[rows], pins=pins[rows], iscale=iscale[rows],
                             vgs_guess=vgs_guess[rows] + offset, damped=damped, maxit=maxit,
                             rval=None if rval is None else rval[rows], fingers=fingers, **kw)

        op = solve(np.arange(N), 0.0)

        def unsolved():                 # retried: not converged, and not out of reach by construction
            return np.flatnonzero(~op.converged & (unreachable == ""))

        # Points that did not converge start again: from the drawn circuit's own
        # operating point (a regulator's pass device carries the load, not a bias
        # current -- the generic guess sizes it a thousand times too small); then
        # from other VGS, as gm/ID is not monotonic in VGS everywhere (sky130's
        # pfet flattens near 17 S/A under body bias) and Newton can stall on the
        # wrong side of a plateau
        again = unsolved()
        drawn = self._drawn_op() if again.size else None
        if drawn is not None:
            _merge(op, solve(again, 0.0, drawn, maxit=RETRY_MAXIT), again)
        for offset in RETRY_VGS:
            again = unsolved()
            if again.size == 0:
                break
            _merge(op, solve(again, offset, maxit=RETRY_MAXIT), again)
        again = unsolved()
        if again.size:                              # last: damped steps
            _merge(op, solve(again, 0.0, drawn, damped=True, maxit=RETRY_MAXIT), again)

        # The finger plan, from the widths just solved (one finger each); the
        # finger widths it gives shift each transistor's threshold and junctions,
        # so its widths again -- solve once more from where it stands, and plan
        # again until the plan holds. A point keeps the fingers it was last solved
        # with, so the model and its SPICE deck always agree.
        for _ in range(FINGER_ROUNDS):
            plan = self.plan_fingers(op.W, op.Li)
            redo = np.flatnonzero(op.converged & ((plan.nf != op.nf) | (plan.m != op.m)).any(axis=1))
            if redo.size == 0:
                break
            _merge(op, solve(redo, 0.0, warm=op, fingers=plan[redo]), redo)
            cold = redo[(plan.nf[redo] != op.nf[redo]).any(axis=1) | (plan.m[redo] != op.m[redo]).any(axis=1)]
            if cold.size:                           # the warm start failed: from scratch
                _merge(op, solve(cold, 0.0, fingers=plan[cold], maxit=RETRY_MAXIT), cold)
        ccells = {c.capacitor: points[c.name] for c in self.space.currents if c.capacitor}
        op.cval = net.capacitor_values(ccells, N)
        return self._complete(op, iscale, points, unreachable)

    def _seed(self, n2: Network, op: OperatingPoint, s2: np.ndarray) -> np.ndarray:
        """A start for another bench, from the bias bench's solution: every node
        a transistor of the circuit touches takes the voltage the same terminal
        has there -- in every copy the bench holds -- then the bench's own
        sources are imposed (a copy may run from another supply)."""
        net = self.nets[self.bias_tb]
        V0 = n2.initial_voltages(s2, np.full((s2.shape[0], len(n2.mos)), 0.7))
        Vx = np.concatenate([op.V, np.zeros((op.V.shape[0], 1))], axis=1)
        first = {m.cell: k for k, m in enumerate(net.mos) if m.cell}
        for k2, m in enumerate(n2.mos):
            k = first.get(m.cell)
            if k is None:
                continue
            for t in range(4):
                c2, c1 = n2.term[k2, t], net.term[k, t]
                if c2 < n2.n:
                    V0[:, c2] = Vx[:, c1]
        for si in n2.vsrc:                       # a supply or reference the bench sets
            s = n2.c.sources[si]
            if s.neg == "0" and s.pos in n2.ix:
                V0[:, n2.ix[s.pos]] = s2[:, si]
            elif s.pos == "0" and s.neg in n2.ix:
                V0[:, n2.ix[s.neg]] = -s2[:, si]
        return V0

    def _drawn_op(self):
        """The drawn circuit's operating point on the bias testbench (analysis
        mode), or None if it has none -- a starting point for design mode.
        Kept for the width characterization it was solved with."""
        cache = self.__dict__.setdefault("_drawn_cache", {})   # (corner, id) -> (characterization, op)
        key = (self._corner, id(self.devices))
        if key in cache:
            return cache[key][1]
        net = self.nets[self.bias_tb]
        W, Li, src = self._base(net, 1)
        kw = dict(Li=Li, W=W, src=src, iscale=np.full(1, 1e-5), fingers=net.drawn_fingers())
        op = net.solve(**kw)
        if not op.converged[0]:             # a self-biased circuit's walk can stall in subthreshold
            op = net.solve_gmin_stepped(**kw)
        if not op.converged[0] and self.nodeset:
            # a reference with a startup circuit has more than one DC state, and the walk
            # can end in the wrong one (CS6's beta multiplier): start from SPICE's
            V0 = net.initial_voltages(src, np.full((1, len(net.mos)), 0.7))
            for node, v in self.nodeset.items():
                if node in net.ix:
                    V0[0, net.ix[node]] = v
            op = net.solve(**kw, V0=V0)
            if not op.converged[0]:
                op = net.solve(**kw, V0=V0, damped=True)
        cache[key] = (self.devices, op if op.converged[0] else None)
        return cache[key][1]

    def overdrive(self, ev: "Evaluation") -> np.ndarray:
        """The smallest |VGS| - |VTH| of the circuit's transistors at each design, mV: each
        transistor's VGS as solved, less its width's shift, against its table's threshold.
        SPICE's thresholds are binned and shift with width by more than the characterized VGS
        does, so this is where a learned overdrive rule starts from (a spec's ``learn_from``),
        not a modelled metric."""
        net, mos, _ = self._index(self.bias_tb)
        out = []
        for cell, k in mos.items():
            t, d, s = net.tables[k], ev.devices[cell], ev.sizes[cell]
            vgs, vds, vsb = (np.abs(np.asarray(d[q], float)) for q in ("vgs", "vds", "vsb"))
            L = np.asarray(s["L"], float)
            if self.devices is not None:
                w = np.asarray(s["W"], float) / (np.asarray(s["nf"], float) * np.asarray(s["m"], float))
                vgs = vgs - np.reshape(self.devices.dvth(net.mos[k].model, w, L, vgs, vds, vsb), vgs.shape)
            out.append(1e3 * (vgs - t.threshold(t.length_index(L), vgs, vds, vsb)))
        return np.min(out, axis=0)

    def load_step(self, ev: "Evaluation", testbench: str, sources, step: float, edge: float) -> np.ndarray:
        """How far the output dips past its final value when the load rises by ``step`` A over
        ``edge`` s, mV, the worst over ``sources``: the load of each copy of the circuit on
        ``testbench``, a closed-loop one the model solves. The linear network's response, so no
        slewing; at most the highest voltage on the testbench (an unstable design's grows without
        bound). Where a learned load-step deviation starts from (a spec's ``learn_from``), not a
        modelled metric."""
        from .smallsignal import SmallSignal

        if testbench not in ev.ops:
            raise ValueError(f"learn_from load_step: the model does not solve testbench {testbench!r}")
        op = ev.ops[testbench]
        dev = SmallSignal(self.nets[testbench], op).step_deviation(sources, float(step), float(edge)).max(axis=1)
        return 1e3 * np.where(ev.valid, np.minimum(dev, np.abs(op.V).max(axis=1)), np.nan)

    def evaluate_sizes(self, sizes: dict[str, dict[str, np.ndarray]]) -> "Evaluation":
        """Analysis mode: the circuit at given sizes (``{cell: {"W","L"[,"nf","m"]}
        or {"value"}}``, each an array over points; W the total width) -> metrics.
        What SPICE is compared against. A transistor without ``nf`` takes the
        finger plan's."""
        N = next(np.atleast_1d(v).size for p in sizes.values() for v in p.values())
        net, mos, src = self._index(self.bias_tb)
        W, Li, srcv = self._base(net, N)
        for cell, k in mos.items():
            if cell in sizes:
                W[:, k] = sizes[cell].get("W", W[:, k])
                if "L" in sizes[cell]:
                    Li[:, k] = net.tables[k].length_index(np.asarray(sizes[cell]["L"], dtype=float))
        for cell, i in src.items():
            if cell in sizes and "value" in sizes[cell]:
                srcv[:, i] = sizes[cell]["value"]
        rcells = {p.cell: np.asarray(sizes[p.cell]["value"], float) for p in net.resistors
                  if p.cell and p.cell in sizes and "value" in sizes[p.cell]}
        iscale = np.full(N, 1e-5)
        rval = net.resistor_values(rcells, N)
        fingers = self.plan_fingers(W, Li)
        for cell, k in mos.items():
            if cell in sizes and "nf" in sizes[cell]:
                fingers.nf[:, k] = sizes[cell]["nf"]
                fingers.m[:, k] = sizes[cell].get("m", 1)
        op = net.solve(Li=Li, W=W, src=srcv, iscale=iscale, rval=rval, fingers=fingers)
        # points the DC walk leaves unsolved start again from the drawn circuit's
        # operating point (a bandgap's walk can stall short of its working state),
        # then with damped steps -- as design mode does
        again = np.flatnonzero(~op.converged)
        drawn = self._drawn_op() if again.size else None
        for kw in ((dict(V0=np.repeat(drawn.V, again.size, axis=0)),) if drawn is not None else ()) + \
                  ((dict(damped=True),)):
            again = np.flatnonzero(~op.converged)
            if again.size == 0:
                break
            if "V0" in kw and kw["V0"].shape[0] != again.size:
                kw = dict(V0=np.repeat(drawn.V, again.size, axis=0))
            _merge(op, net.solve(Li=Li[again], W=W[again], src=srcv[again], iscale=iscale[again],
                                 rval=None if rval is None else rval[again], fingers=fingers[again],
                                 **kw), again)
        # and what is still unsolved by gmin stepping, as SPICE would
        again = np.flatnonzero(~op.converged)
        if again.size:
            _merge(op, net.solve_gmin_stepped(Li=Li[again], W=W[again], src=srcv[again], iscale=iscale[again],
                                              rval=None if rval is None else rval[again],
                                              fingers=fingers[again]), again)
        ccells = {p.cell: np.asarray(sizes[p.cell]["value"], float) for p in net.capacitors
                  if p.cell and p.cell in sizes and "value" in sizes[p.cell]}
        op.cval = net.capacitor_values(ccells, N)
        return self._complete(op, iscale, {})

    def _complete(self, op: OperatingPoint, iscale, points, unreachable=None) -> "Evaluation":
        """Every other testbench, the measurements, and the validity checks."""
        net, mos, src = self._index(self.bias_tb)
        N = op.W.shape[0]
        ops = {self.bias_tb: op}
        converged = op.converged.copy()
        sizes: dict[str, dict[str, np.ndarray]] = {}
        fingers = op.fingers
        for cell, k in mos.items():
            sizes[cell] = {"W": op.W[:, k], "L": net.tables[k].lengths[op.Li[:, k]],
                           "nf": fingers.nf[:, k], "m": fingers.m[:, k]}
        for cell, i in src.items():
            sizes[cell] = {"value": op.src[:, i]}
        rcells = {}
        varied = {d for c in self.space.currents if c.resistor for d in (c.resistor, *c.tied)}
        for r, p in enumerate(net.resistors):          # the resistors this design varies
            if p.cell in varied:
                # as solved, or -- for sizes that leave them out -- as drawn
                value = op.rval[:, r] if op.rval is not None else np.full(op.V.shape[0], p.value)
                rcells[p.cell] = value
                sizes[p.cell] = {"value": value}
        ccells = {}
        cvaried = {c.capacitor for c in self.space.currents if c.capacitor}
        for j, p in enumerate(net.capacitors):         # the capacitors this design varies
            if p.cell in cvaried:
                value = op.cval[:, j] if op.cval is not None else np.full(N, p.value)
                ccells[p.cell] = value
                sizes[p.cell] = {"value": value}

        for tb in self.decks:                       # the same circuit on every bench a metric needs
            if tb == self.bias_tb or tb not in self.testbench_of.values():
                continue
            n2 = self.nets[tb]
            W2, L2, s2 = self._base(n2, N)
            # every copy of the circuit on this bench (a regulation test may hold
            # several, each at its own load or supply) gets the same sizes
            for k2, m in enumerate(n2.mos):
                if m.cell in mos:
                    W2[:, k2] = op.W[:, mos[m.cell]]
                    L2[:, k2] = op.Li[:, mos[m.cell]]
            for i2, s in enumerate(n2.c.sources):
                if s.cell in src:
                    s2[:, i2] = op.src[:, src[s.cell]]
            V0 = self._seed(n2, op, s2)
            r2 = n2.resistor_values(rcells, N)
            f2 = self._bench_fingers(n2, fingers, mos)
            # only points whose bias converged: the rest are invalid whatever this
            # bench says, and Newton (and both retries) would run to its limit on
            # each -- they keep their seed, unsolved (maxit=0)
            ops[tb] = n2.solve(Li=L2, W=W2, src=s2, iscale=iscale, V0=V0, rval=r2, fingers=f2, maxit=0)
            live = np.flatnonzero(op.converged)
            if live.size:
                _merge(ops[tb], n2.solve(Li=L2[live], W=W2[live], src=s2[live], iscale=iscale[live],
                                         V0=V0[live], rval=None if r2 is None else r2[live],
                                         fingers=f2[live]), live)
            # a copy far from the bias point (no load, low supply) may need another
            # start: the bench's own DC walk, then damped steps
            for kw in (dict(), dict(V0=V0, damped=True)):
                again = np.flatnonzero(~ops[tb].converged & op.converged)
                if again.size == 0:
                    break
                kw = {k: (v[again] if isinstance(v, np.ndarray) else v) for k, v in kw.items()}
                _merge(ops[tb], n2.solve(Li=L2[again], W=W2[again], src=s2[again],
                                         iscale=iscale[again], rval=None if r2 is None else r2[again],
                                         fingers=f2[again], **kw), again)
            ops[tb].cval = n2.capacitor_values(ccells, N)
            converged &= ops[tb].converged

        metrics: dict[str, np.ndarray] = {}
        for tb, c in self.decks.items():
            wanted = [m for m in self.metrics if self.testbench_of.get(m) == tb]
            if wanted:
                metrics.update(measure(self.nets[tb], ops[tb], c, wanted))
        if "area_um2" in self.derived:            # the gate area, sum of W*L over the circuit
            metrics["area_um2"] = np.sum([sizes[c]["W"] * sizes[c]["L"] for c in mos], axis=0)
        if {"isup_ua", "power_uw"} & set(self.derived):   # from the supply source's DC current
            b, _, pos = self.supply
            isup = np.abs(op.J[:, b])
            if "isup_ua" in self.derived:
                metrics["isup_ua"] = isup * 1e6
            if "power_uw" in self.derived:
                metrics["power_uw"] = isup * net._v(op.V, pos) * 1e6

        devices: dict[str, dict[str, np.ndarray]] = {}
        margin_ok = np.ones(N, dtype=bool)
        for cell, k in mos.items():
            t = net.tables[k]
            vgs = op.vgs[:, k] - net.shift(k, op.W[:, k], op.Li[:, k], op.vgs[:, k], op.vds[:, k], op.vsb[:, k],
                                           fingers[:, k])
            g = t.gm_id(op.Li[:, k], vgs, np.maximum(op.vds[:, k], 1e-9), op.vsb[:, k])
            margin = op.vds[:, k] - 2.0 / np.maximum(g, 1e-3)
            if cell not in self.triode:
                margin_ok &= margin >= self.sat_margin
            devices[cell] = {"gm_id": g, "id": op.ids[:, k], "vgs": op.vgs[:, k],
                             "vds": op.vds[:, k], "vsb": op.vsb[:, k], "vds_margin": margin,
                             **{f"v_{t}": net._v(op.V, x) for t, x in
                                zip("dgsb", (net.mos[k].d, net.mos[k].g, net.mos[k].s, net.mos[k].b))}}

        W_all = np.column_stack([sizes[c]["W"] for c in mos])
        # the lower limit is the PDK's narrowest model bin, which holds per finger:
        # a transistor drawn as nf fingers in m rows is W/(nf m) wide to SPICE
        W_finger = np.column_stack([sizes[c]["W"] / (sizes[c]["nf"] * sizes[c]["m"]) for c in mos])
        widths_ok = (W_finger >= self.width_limits[0]).all(axis=1) & (W_all <= self.width_limits[1]).all(axis=1)
        # every source inside the circuit (its bias) between the supply rails: the lowest and
        # highest node the testbench's own voltage sources (and ground) set -- an ideal gate
        # bias below ground or above VDD is one no on-chip bias network can make
        top = [s for s in net.c.sources if not s.cell and s.kind == "V"]
        ends = [net._v(op.V, x) for s in top for x in (s.pos, s.neg)]
        lo_rail = np.minimum(0.0, np.min(ends, axis=0)) if ends else np.zeros(N)
        hi_rail = np.maximum(0.0, np.max(ends, axis=0)) if ends else np.zeros(N)
        rails_ok = np.ones(N, dtype=bool)
        for cell, i in src.items():
            s = net.c.sources[i]
            for x in (s.pos, s.neg):
                v = net._v(op.V, x)
                rails_ok &= (v >= lo_rail - RAIL_TOL_V) & (v <= hi_rail + RAIL_TOL_V)
        finite = (np.all([np.isfinite(v) for v in metrics.values()], axis=0)
                  if metrics else np.ones(N, bool))
        valid = converged & margin_ok & widths_ok & rails_ok & finite
        reason = []
        for i in range(N):
            if not converged[i] and unreachable is not None and unreachable[i]:
                reason.append(f"{unreachable[i]} gm/ID above its peak at this L")
            elif not op.converged[i]:
                reason.append(f"no DC solution: {self._unmet(op.worst[i])}")
            elif not converged[i]:
                reason.append("no DC solution on a testbench")
            elif not widths_ok[i]:
                reason.append("width out of range")
            elif not rails_ok[i]:
                reason.append("a bias source outside the supply rails")
            elif not margin_ok[i]:
                worst = min((c for c in devices if c not in self.triode),
                            key=lambda c: devices[c]["vds_margin"][i])
                reason.append(f"{worst} not saturated")
            elif not finite[i]:
                reason.append("a metric is undefined")
            else:
                reason.append("")
        if not points:
            points = {}
        return Evaluation(points, metrics, sizes, devices, valid, reason, ops=ops)

    def _unmet(self, worst: str) -> str:
        """A design-mode equation's name, in the project's terms."""
        kind, _, what = worst.partition(" ")
        net = self.nets[self.bias_tb]
        if kind == "gm/ID":
            return f"{self.space.groups[int(what)].name} gm/ID"
        if kind == "current":
            cell = net.mos[int(what)].cell
            return next((f"{c.name}" for c in self.space.currents if c.device == cell), f"{cell} current")
        if kind == "pin":
            return next((c.name for c in self.space.currents if c.node), worst)
        return worst

    def analyze(self, sizes: dict[str, dict[str, float]] | None = None) -> dict[str, float]:
        """One circuit (default: as drawn), analysis mode -- the baseline check."""
        sizes = {c: {k: np.array([float(v)]) for k, v in p.items()} for c, p in (sizes or {}).items()}
        if not sizes:
            sizes = {c: {k: np.array([float(v)]) for k, v in p.items()} for c, p in self.drawn_sizes().items()}
        ev = self.evaluate_sizes(sizes)
        return {k: float(v[0]) for k, v in ev.metrics.items()}

    def responses(self, sizes: dict[str, dict[str, float]] | None = None) -> dict:
        """One circuit's curves, for plotting against SPICE: the AC response at the
        probe node, the input-referred noise density, and every transistor's
        operating point. Default: the circuit as drawn."""
        from .measure import decade_grid, node_named
        from .smallsignal import SmallSignal

        net, mos, _ = self._index(self.bias_tb)
        if sizes is None:
            sizes = self.drawn_sizes()
        ev = self.evaluate_sizes({c: {k: np.array([float(v)]) for k, v in p.items()}
                                  for c, p in sizes.items()})
        out = {"metrics": {k: float(v[0]) for k, v in ev.metrics.items()},
               "devices": {c: {k: float(v[0]) for k, v in d.items()} for c, d in ev.devices.items()}}
        gain_tb = self.testbench_of.get("gain_db")
        for tb, c in self.decks.items():
            if tb not in ev.ops:
                continue
            n = self.nets[tb]
            if c.sweep("ac") and (gain_tb is None or tb == gain_tb):
                f = decade_grid(*c.sweep("ac"))
                node, ref = c.probe()
                try:
                    probe = (node_named(n, node), node_named(n, ref) if ref else None)
                except KeyError:            # no single output to plot (a loop-gain bench, say)
                    continue
                out["ac"] = (f, SmallSignal(n, ev.ops[tb]).ac(f, probe)[0])
            if c.sweep("noise"):
                f = decade_grid(*c.sweep("noise"))
                (node, ref), src = c.noise_setup()
                probe = (node_named(n, node), node_named(n, ref) if ref else None)
                S, g = SmallSignal(n, ev.ops[tb]).noise(f, probe, src, c.temp_c)
                out["noise"] = (f, np.sqrt(S[0] / np.abs(g[0]) ** 2))
        return out
