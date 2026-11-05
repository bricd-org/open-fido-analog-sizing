"""The forward model: design variables in, metrics and transistor sizes out.

It is built from three things and nothing circuit-specific:

* the project's testbench decks, as the framework builds them for SPICE
  (``results/forward/model/<testbench>.spice``);
* the lookup tables, and the PDK's flicker exponents;
* ``project.yaml``'s ``design:`` section -- which transistors are matched
  (one gm/ID and one L per group) and which currents set the bias.

Evaluating a point runs the levels in order -- the DC operating point in
design mode on the bias testbench (widths and bias sources solved), the same
circuit in analysis mode on every other testbench, the small-signal network,
and each testbench's own measurements.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .characterize import DeviceTables, characterize
from .circuit import Circuit, load_deck
from .dc import Binding, Network, OperatingPoint
from .lut import flicker_exponents, table
from .measure import KNOWN, measure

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
DERIVED = ("isup_ua", "power_uw")

SAT_MARGIN = 0.0           # V of VDS above VDSsat ~ 2/(gm/ID), required of every transistor
WIDTH_LIMITS = (0.42, 500.0)


# ----------------------------------------------------------------------
# the design space
# ----------------------------------------------------------------------
@dataclass
class Group:
    name: str
    devices: list[str]
    gm_id: tuple[float, float]
    L: tuple[float, float]


@dataclass
class Current:
    name: str
    lo: float
    hi: float
    device: str | None = None     # its |ID| is the current ...
    solve: str | None = None      # ... delivered by solving this source's value
    source: str | None = None     # or: this source's value is the current


@dataclass
class DesignSpace:
    """``project.yaml``'s ``design:`` section: the model's inputs."""

    groups: list[Group]
    currents: list[Current]

    @classmethod
    def from_yaml(cls, data: dict) -> "DesignSpace":
        from .circuit import spice_number

        groups = [Group(name, [str(d) for d in g["devices"]],
                        tuple(float(x) for x in g["gm_id"]), tuple(float(x) for x in g["L"]))
                  for name, g in (data.get("groups") or {}).items()]
        currents = []
        for name, c in (data.get("currents") or {}).items():
            lo, hi = (spice_number(str(x)) for x in c["range"])
            currents.append(Current(name, lo, hi, c.get("device"), c.get("solve"), c.get("source")))
            if not (c.get("source") or (c.get("device") and c.get("solve"))):
                raise ValueError(f"current {name}: give either 'source:' or both 'device:' and 'solve:'")
        if not groups:
            raise ValueError("design: needs at least one group of transistors")
        return cls(groups, currents)

    def to_yaml(self) -> dict:
        return {"groups": {g.name: {"devices": g.devices, "gm_id": list(g.gm_id), "L": list(g.L)}
                           for g in self.groups},
                "currents": {c.name: {k: v for k, v in (("range", [c.lo, c.hi]), ("device", c.device),
                                                         ("solve", c.solve), ("source", c.source)) if v}
                             for c in self.currents}}

    @property
    def names(self) -> list[str]:
        return ([f"{g.name}.gm_id" for g in self.groups] + [f"{g.name}.L" for g in self.groups]
                + [c.name for c in self.currents])

    def lengths(self, group: Group, model: str) -> np.ndarray:
        return table(model).lengths_in(*group.L)

    def sample(self, n: int, seed: int, models: dict[str, str]) -> dict[str, np.ndarray]:
        """A Latin hypercube over the space: gm/ID uniform, L log-uniform then
        snapped to the table's lengths, currents log-uniform."""
        from scipy.stats import qmc

        d = 2 * len(self.groups) + len(self.currents)
        u = qmc.LatinHypercube(d=d, seed=seed).random(n)
        out: dict[str, np.ndarray] = {}
        col = 0
        for g in self.groups:
            out[f"{g.name}.gm_id"] = g.gm_id[0] + u[:, col] * (g.gm_id[1] - g.gm_id[0]); col += 1
        for g in self.groups:
            grid = self.lengths(g, models[g.devices[0]])
            logl = np.log(g.L[0]) + u[:, col] * (np.log(g.L[1]) - np.log(g.L[0])); col += 1
            out[f"{g.name}.L"] = grid[np.abs(np.log(grid)[None, :] - logl[:, None]).argmin(axis=1)]
        for c in self.currents:
            out[c.name] = np.exp(np.log(c.lo) + u[:, col] * (np.log(c.hi) - np.log(c.lo))); col += 1
        return out

    def features(self, points: dict[str, np.ndarray]) -> np.ndarray:
        """The point in the coordinates calibration regresses on: gm/ID,
        log L, log I -- each the axis the physics is smooth along."""
        cols = [points[f"{g.name}.gm_id"] for g in self.groups]
        cols += [np.log(points[f"{g.name}.L"]) for g in self.groups]
        cols += [np.log(points[c.name]) for c in self.currents]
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


# ----------------------------------------------------------------------
# the model
# ----------------------------------------------------------------------
class ForwardModel:
    def __init__(self, decks: dict[str, Circuit], space: DesignSpace, metrics: list[str],
                 flicker: dict[str, float], width_limits=WIDTH_LIMITS):
        self.decks = decks
        self.space = space
        self.flicker = flicker
        self.width_limits = tuple(width_limits)
        self.nets = {tb: Network(c) for tb, c in decks.items()}
        for net in self.nets.values():
            net.flicker_exponent = np.array([flicker.get(m.model, 1.0) for m in net.mos])
        reports = {tb: set(c.reports) for tb, c in decks.items()}
        # design mode runs on the testbench that reports the operating point
        self.bias_tb = next((tb for tb, r in reports.items() if "isup_ua" in r or "vout_v" in r),
                            next(iter(decks)))
        self.metrics, self.testbench_of, self.derived = [], {}, []
        self.require(metrics)
        self.cells = [m.cell for m in decks[self.bias_tb].mosfets if m.cell]
        self.devices = None
        self.models = {m.cell: m.model for m in decks[self.bias_tb].mosfets if m.cell}

    # -- construction --------------------------------------------------
    @classmethod
    def build(cls, design, out_dir: Path, space: DesignSpace, metrics: list[str],
              width_limits=WIDTH_LIMITS) -> "ForwardModel":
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
        model = cls(decks, space, metrics, flicker, width_limits)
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
        conditions = dict(design.topology.conditions)
        data = {name: characterize(name, sorted(ls), design.container, out_dir / "characterize",
                                   str(conditions.get("corner", "tt")), float(conditions.get("temp", 27)))
                for name, ls in lengths.items()}
        (out_dir / "devices.json").write_text(json.dumps(compact(data)), encoding="utf-8", newline="\n")
        model.use_devices(DeviceTables(data))
        return model

    def describe(self, cell: str) -> dict:
        return {"dut_subckt": f"{cell}_sized", "testbenches": list(self.decks),
                "bias_testbench": self.bias_tb, "metrics": self.metrics,
                "testbench_of": self.testbench_of, "design": self.space.to_yaml(),
                "flicker_exponent": self.flicker, "width_limits_um": list(self.width_limits),
                "saturation_margin_v": SAT_MARGIN}

    @classmethod
    def load(cls, model_dir: Path) -> "ForwardModel":
        info = json.loads((model_dir / "model.json").read_text(encoding="utf-8"))
        decks = {tb: load_deck(model_dir / f"{tb}.spice", dut_subckt=info["dut_subckt"])
                 for tb in info["testbenches"]}
        model = cls(decks, DesignSpace.from_yaml(info["design"]), info["metrics"],
                    info["flicker_exponent"], info["width_limits_um"])
        if (model_dir / "devices.json").is_file():
            model.use_devices(DeviceTables.load(model_dir / "devices.json"))
        return model

    def require(self, metrics) -> None:
        """Add metrics to what the model measures: each from the testbench that
        reports it, or -- supply current and power -- derived from the bias
        testbench's own supply source when none does."""
        reports = {tb: set(c.reports) for tb, c in self.decks.items()}
        for m in metrics:
            if m in self.metrics:
                continue
            tb = next((tb for tb, r in reports.items() if m in r), None)
            if tb is not None and m in KNOWN:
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
            cols.append(ev.devices[g.devices[0]]["gm_id"])
        for g in self.space.groups:
            cols.append(np.log(ev.sizes[g.devices[0]]["L"]))
        for g in self.space.groups:
            cols.append(np.log(ev.sizes[g.devices[0]]["W"]))
        for c in self.space.currents:
            value = ev.devices[c.device]["id"] if c.device else np.abs(ev.sizes[c.source]["value"])
            cols.append(np.log(np.maximum(value, 1e-15)))
        return np.column_stack(cols)

    # -- evaluation ----------------------------------------------------
    def _index(self, tb):
        net = self.nets[tb]
        mos = {m.cell: k for k, m in enumerate(net.mos) if m.cell}
        src = {s.cell: i for i, s in enumerate(net.c.sources) if s.cell}
        return net, mos, src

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
        for gi, g in enumerate(self.space.groups):
            ks = [mos[d] for d in g.devices]
            ratios = np.array([net.mos[k].W / net.mos[ks[0]].W for k in ks])
            groups.append((ks, ratios))
            gm_id[:, gi] = points[f"{g.name}.gm_id"]
            li = net.tables[ks[0]].length_index(points[f"{g.name}.L"])
            guess = net.tables[ks[0]].vgs_for_gm_id(li, gm_id[:, gi], net.vmax / 3, 0.0)
            for k in ks:
                Li[:, k] = li
                vgs_guess[:, k] = guess
        solved, targets = [], []
        for c in self.space.currents:
            if c.source:
                srcv[:, src[c.source]] = points[c.name]
            else:
                solved.append((mos[c.device], src[c.solve]))
                targets.append(points[c.name])
        iscale = (np.exp(np.mean([np.log(points[c.name]) for c in self.space.currents], axis=0))
                  if self.space.currents else np.full(N, 1e-5))
        op = net.solve(Li=Li, W=W, src=srcv, binding=Binding(groups, solved), gm_id=gm_id,
                       targets=np.column_stack(targets) if targets else np.zeros((N, 0)),
                       iscale=iscale, vgs_guess=vgs_guess)
        return self._complete(op, iscale, points)

    def evaluate_sizes(self, sizes: dict[str, dict[str, np.ndarray]]) -> "Evaluation":
        """Analysis mode: the circuit at given sizes (``{cell: {"W","L"} or {"value"}}``,
        each an array over points) -> metrics. What SPICE is compared against."""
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
        iscale = np.full(N, 1e-5)
        op = net.solve(Li=Li, W=W, src=srcv, iscale=iscale)
        return self._complete(op, iscale, {})

    def _complete(self, op: OperatingPoint, iscale, points) -> "Evaluation":
        """Every other testbench, the measurements, and the validity checks."""
        net, mos, src = self._index(self.bias_tb)
        N = op.W.shape[0]
        ops = {self.bias_tb: op}
        converged = op.converged.copy()
        sizes: dict[str, dict[str, np.ndarray]] = {}
        for cell, k in mos.items():
            sizes[cell] = {"W": op.W[:, k], "L": net.tables[k].lengths[op.Li[:, k]]}
        for cell, i in src.items():
            sizes[cell] = {"value": op.src[:, i]}

        for tb in self.decks:                       # the same circuit on every other bench
            if tb == self.bias_tb:
                continue
            n2, mos2, src2 = self._index(tb)
            W2, L2, s2 = self._base(n2, N)
            for cell, k in mos2.items():
                W2[:, k] = op.W[:, mos[cell]]
                L2[:, k] = op.Li[:, mos[cell]]
            for cell, i in src2.items():
                s2[:, i] = op.src[:, src[cell]]
            V0 = n2.initial_voltages(s2, np.full(W2.shape, 0.7))
            for j, node in enumerate(n2.nodes):
                if node in net.ix:
                    V0[:, j] = op.V[:, net.ix[node]]
            ops[tb] = n2.solve(Li=L2, W=W2, src=s2, iscale=iscale, V0=V0)
            converged &= ops[tb].converged

        metrics: dict[str, np.ndarray] = {}
        for tb, c in self.decks.items():
            wanted = [m for m in self.metrics if self.testbench_of.get(m) == tb]
            if wanted:
                metrics.update(measure(self.nets[tb], ops[tb], c, wanted))
        if self.derived:                          # from the supply source's DC current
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
            vgs = op.vgs[:, k] - net.shift(k, op.W[:, k], op.Li[:, k], op.vgs[:, k], op.vds[:, k], op.vsb[:, k])
            g = t.gm_id(op.Li[:, k], vgs, np.maximum(op.vds[:, k], 1e-9), op.vsb[:, k])
            margin = op.vds[:, k] - 2.0 / np.maximum(g, 1e-3)
            margin_ok &= margin >= SAT_MARGIN
            devices[cell] = {"gm_id": g, "id": op.ids[:, k], "vgs": op.vgs[:, k],
                             "vds": op.vds[:, k], "vsb": op.vsb[:, k], "vds_margin": margin}

        W_all = np.column_stack([sizes[c]["W"] for c in mos])
        widths_ok = (W_all >= self.width_limits[0]).all(axis=1) & (W_all <= self.width_limits[1]).all(axis=1)
        finite = (np.all([np.isfinite(v) for v in metrics.values()], axis=0)
                  if metrics else np.ones(N, bool))
        valid = converged & margin_ok & widths_ok & finite
        reason = []
        for i in range(N):
            if not converged[i]:
                reason.append("no DC solution")
            elif not widths_ok[i]:
                reason.append("width out of range")
            elif not margin_ok[i]:
                worst = min(devices, key=lambda c: devices[c]["vds_margin"][i])
                reason.append(f"{worst} not saturated")
            elif not finite[i]:
                reason.append("a metric is undefined")
            else:
                reason.append("")
        if not points:
            points = {}
        return Evaluation(points, metrics, sizes, devices, valid, reason, ops=ops)

    def analyze(self, sizes: dict[str, dict[str, float]] | None = None) -> dict[str, float]:
        """One circuit (default: as drawn), analysis mode -- the baseline check."""
        sizes = {c: {k: np.array([float(v)]) for k, v in p.items()} for c, p in (sizes or {}).items()}
        if not sizes:
            net, mos, _ = self._index(self.bias_tb)
            sizes = {m.cell: {"W": np.array([m.W * m.m]), "L": np.array([m.L])} for m in net.mos if m.cell}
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
            sizes = {m.cell: {"W": m.W * m.m, "L": m.L} for m in net.mos if m.cell}
        ev = self.evaluate_sizes({c: {k: np.array([float(v)]) for k, v in p.items()}
                                  for c, p in sizes.items()})
        out = {"metrics": {k: float(v[0]) for k, v in ev.metrics.items()},
               "devices": {c: {k: float(v[0]) for k, v in d.items()} for c, d in ev.devices.items()}}
        for tb, c in self.decks.items():
            n = self.nets[tb]
            if c.sweep("ac"):
                f = decade_grid(*c.sweep("ac"))
                out["ac"] = (f, SmallSignal(n, ev.ops[tb]).ac(f, node_named(n, c.probe_node()))[0])
            if c.sweep("noise"):
                f = decade_grid(*c.sweep("noise"))
                node, src = c.noise_setup()
                S, g = SmallSignal(n, ev.ops[tb]).noise(f, node_named(n, node), src, c.temp_c)
                out["noise"] = (f, np.sqrt(S[0] / np.abs(g[0]) ** 2))
        return out
