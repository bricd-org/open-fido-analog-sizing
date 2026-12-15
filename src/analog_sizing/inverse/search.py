"""The search: specs and an objective in, the best designs the surrogate knows out.

A design is a vector -- each group's gm/ID (continuous), the index of its L
among the lookup table's lengths (an integer), and each current (searched in
log). Every candidate is scored by the calibrated surrogate:

    f = objective / reference  +  PENALTY * sum of spec violations

where a violation is measured against the spec *moved inside by its margin*,
in units a designer reads -- the metric's tolerance for an absolute metric
(dB, deg, V), one percent for a relative one. A design the surrogate cannot
realise (no DC solution, a transistor out of saturation, a width out of range)
scores INVALID. Feasibility therefore dominates, and among feasible designs the
objective decides.

Two stages, both on the surrogate only:

1. **screen** -- a Latin hypercube over the whole design space: the map of
   what is feasible, and what it costs (Murmann's "forward evaluation");
2. **optimise** -- differential evolution (scipy), started from the screen's
   best points, L handled as an integer.

Every point either stage evaluates is kept, so the report can draw the
tradeoffs and the flow can pick several *distinct* good designs to check in
SPICE.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

from ..forward.seek import violation

PENALTY = 100.0
INVALID = 1e6


#: what a SPICE-only metric can be learned from: name -> (the model's value at each design, and
#: what is then learned: the metric's "difference" from that value, or its "ratio" to it)
PRIORS = {"overdrive": (lambda model, ev: model.overdrive(ev), "difference"),
          "load_step": (lambda model, ev, **at: model.load_step(ev, **at), "ratio")}


@dataclass
class Spec:
    """One line of ``specs:``, with the margin the design keeps inside it."""

    metric: str
    lo: float | None
    hi: float | None
    kind: str             # "abs": margin in the metric's unit; "rel": a fraction
    margin: float         # abs: units; rel: fraction (0.03 = 3 %)
    unit_scale: float     # what one unit of violation is: the tolerance, or 1 %
    #: True for a metric the forward model does not predict (a CMRR that only
    #: mismatch makes finite, a transient): not searched, checked in SPICE only
    spice_only: bool = False
    #: a SPICE-only metric is learned only from designs inside these bounds, as
    #: (metric, min, max) each (``learn_where:`` in the spec); empty: from every design
    learn_where: tuple = ()
    #: a SPICE-only metric learned as its difference from, or ratio to, a quantity the model
    #: computes (``learn_from:`` in the spec, a key of :data:`PRIORS`), and that quantity's
    #: settings as (name, value) pairs; empty: learned outright
    learn_from: str = ""
    learn_at: tuple = ()

    def target(self) -> tuple[float | None, float | None]:
        """The bounds the search must meet: the spec, moved inside by the margin."""
        if self.spice_only:
            return self.lo, self.hi
        if self.kind == "abs":
            return (None if self.lo is None else self.lo + self.margin,
                    None if self.hi is None else self.hi - self.margin)
        return (None if self.lo is None else self.lo * (1 + self.margin),
                None if self.hi is None else self.hi * (1 - self.margin))

    def violation(self, y, *, with_margin=True) -> np.ndarray:
        """How far outside, in units of ``unit_scale``; 0 inside."""
        lo, hi = self.target() if with_margin else (self.lo, self.hi)
        y = np.asarray(y, float)
        v = np.zeros_like(y)
        if lo is not None:
            v = v + np.maximum(0.0, lo - y) / (self.unit_scale if self.kind == "abs" else 0.01 * abs(lo))
        if hi is not None:
            v = v + np.maximum(0.0, y - hi) / (self.unit_scale if self.kind == "abs" else 0.01 * abs(hi))
        return np.where(np.isfinite(y), v, np.inf)

    def met(self, y, *, with_margin=False) -> np.ndarray:
        return self.violation(y, with_margin=with_margin) == 0

    def describe(self) -> str:
        parts = ([f"≥ {self.lo:g}"] if self.lo is not None else []) + \
                ([f"≤ {self.hi:g}"] if self.hi is not None else [])
        return " and ".join(parts)


def worst_violation(spec: "Spec", metrics: dict, n: int | None = None, *, with_margin=True) -> np.ndarray:
    """A spec's violation at its worst process corner: the largest over its metric
    at the reference corner and at every other corner ``metrics`` holds
    (``<metric>@<corner>``) -- exact for a one- and a two-sided spec alike. A
    metric nowhere in ``metrics`` is an infinite violation (``n`` points)."""
    keys = [k for k in metrics if k == spec.metric or k.startswith(spec.metric + "@")]
    if not keys:
        return np.full(n or 0, np.inf)
    return np.max([spec.violation(np.asarray(metrics[k], float), with_margin=with_margin) for k in keys], axis=0)


def inside(spec: "Spec", y) -> np.ndarray:
    """How far inside the spec (no margin) ``y`` sits, in units of violation; negative outside."""
    y = np.asarray(y, float)
    d = np.full(y.shape, np.inf)
    if spec.lo is not None:
        d = np.minimum(d, (y - spec.lo) / (spec.unit_scale if spec.kind == "abs" else 0.01 * abs(spec.lo)))
    if spec.hi is not None:
        d = np.minimum(d, (spec.hi - y) / (spec.unit_scale if spec.kind == "abs" else 0.01 * abs(spec.hi)))
    return d


def needed_margin(spec: "Spec", predicted: dict, spice: dict) -> np.ndarray:
    """The margin each design needed for the surrogate's prediction to have held in
    SPICE, at the corner where SPICE found it worst (NaN where SPICE has no value): in
    the metric's unit for an "abs" spec (the surrogate's error), and as a fraction for a
    "rel" one (the ratio of the surrogate to SPICE, as a relative error scales with
    the metric). Not above zero where the surrogate was not optimistic."""
    keys = [k for k in spice if (k == spec.metric or k.startswith(spec.metric + "@")) and k in predicted]
    if not keys:
        n = len(next(iter(spice.values()))) if spice else 0
        return np.full(n, np.nan)
    Y = np.array([np.asarray(spice[k], float) for k in keys])
    P = np.array([np.asarray(predicted[k], float) for k in keys])
    D = np.array([inside(spec, y) for y in Y])
    D = np.where(np.isnan(D), np.inf, D)
    w = np.argmin(D, axis=0)
    i = np.arange(D.shape[1])
    y, p, d = Y[w, i], P[w, i], D[w, i]
    if spec.kind == "abs":
        need = (inside(spec, p) - d) * spec.unit_scale
    else:
        # the side SPICE is nearest to (or beyond): a lower bound needs p / y - 1,
        # an upper bound 1 - p / y
        lo_side = np.ones_like(y, bool) if spec.hi is None else (
            np.zeros_like(y, bool) if spec.lo is None else
            (y - spec.lo) / abs(spec.lo) <= (spec.hi - y) / abs(spec.hi))
        with np.errstate(divide="ignore", invalid="ignore"):
            need = np.where(lo_side, p / y - 1.0, 1.0 - p / y)
    return np.where(np.isfinite(d) & np.isfinite(need), need, np.nan)


def worst_met(spec: "Spec", metrics: dict, n: int | None = None) -> np.ndarray:
    """Whether a spec holds at every corner (no margin)."""
    return worst_violation(spec, metrics, n, with_margin=False) == 0


@dataclass
class Objective:
    """``minimize: <metric>`` or ``minimize: area`` (the sum of W·L)."""

    what: str = "power_uw"

    def __call__(self, ev, model) -> np.ndarray:
        if self.what == "area":
            return np.sum([ev.sizes[c]["W"] * ev.sizes[c]["L"] for c in model.cells], axis=0)
        return np.asarray(ev.metrics[self.what], float)

    @property
    def unit(self) -> str:
        return "µm²" if self.what == "area" else self.what


@dataclass
class History:
    """Every design the search evaluated, in evaluation order."""

    X: list = field(default_factory=list)
    obj: list = field(default_factory=list)
    viol: list = field(default_factory=list)
    valid: list = field(default_factory=list)
    stage: list = field(default_factory=list)
    metrics: dict = field(default_factory=dict)

    def add(self, X, obj, viol, valid, stage, metrics):
        self.X.append(X); self.obj.append(obj); self.viol.append(viol)
        self.valid.append(valid); self.stage.extend([stage] * len(obj))
        for k, v in metrics.items():
            self.metrics.setdefault(k, []).append(v)

    def arrays(self):
        cat = lambda xs: np.concatenate(xs) if xs else np.zeros(0)     # noqa: E731
        return (np.vstack(self.X), cat(self.obj), cat(self.viol), cat(self.valid).astype(bool),
                np.array(self.stage), {k: cat(v) for k, v in self.metrics.items()})


class Problem:
    """The design vector, its bounds, and its score on the surrogate."""

    def __init__(self, surrogate, specs: list[Spec], objective: Objective):
        self.s = surrogate
        self.model = surrogate.model
        self.space = self.model.space
        self.specs = specs
        self.objective = objective
        self.names, self.lo, self.hi, self.integer, self.grids = [], [], [], [], {}
        self.linear = set()                      # gm/IDs and bias voltages: searched linearly
        for g in self.space.groups:
            lo, hi = (np.log(g.gm_id[0]), np.log(g.gm_id[1])) if g.density else g.gm_id
            if not g.density:
                self.linear.add(g.var)
            self.names.append(g.var); self.lo.append(lo); self.hi.append(hi)
            self.integer.append(False)
        for g in self.space.groups:
            grid = self.space.lengths(g, self.model.models[g.devices[0]])
            self.grids[f"{g.name}.L"] = grid
            self.names.append(f"{g.name}.L"); self.lo.append(0); self.hi.append(len(grid) - 1)
            self.integer.append(True)
        for c in self.space.currents:
            lo, hi = (np.log(c.lo), np.log(c.hi)) if c.log else (c.lo, c.hi)
            if not c.log:
                self.linear.add(c.name)
            self.names.append(c.name); self.lo.append(lo); self.hi.append(hi)
            self.integer.append(False)
        self.lo, self.hi = np.array(self.lo, float), np.array(self.hi, float)
        self.integer = np.array(self.integer)
        self.reference = 1.0
        self.history = History()
        #: further violations, as functions of the design vector: the SPICE-only
        #: specs the flow has learned from its SPICE checks (:mod:`.learned`)
        self.extra = []
        #: a floor on the objective (the flow's ladder of designs at rising cost):
        #: a design below it violates by its shortfall, in percent of the floor
        self.floor = None
        #: the priors (:data:`PRIORS`) kept for every design scored: (name, settings) -> {design: value}
        self.priors = {}

    def track(self, specs) -> None:
        """Keep the priors that ``specs`` learn from (``learn_from``) for every design scored."""
        for s in specs:
            if s.learn_from:
                self.priors.setdefault((s.learn_from, s.learn_at), {})

    def _keep_priors(self, X, ev) -> None:
        for (name, at), kept in self.priors.items():
            kept.update(zip((x.tobytes() for x in X),
                            np.asarray(PRIORS[name][0](self.model, ev, **dict(at)), float)))

    def prior(self, spec):
        """The quantity ``spec`` is learned from, as a function of the design vector (None
        without one). A design not scored yet is evaluated."""
        if not spec.learn_from:
            return None
        self.track([spec])
        kept = self.priors[spec.learn_from, spec.learn_at]

        def value(X):
            X = np.atleast_2d(np.asarray(X, float))
            keys = [x.tobytes() for x in X]
            new = np.flatnonzero([k not in kept for k in keys])
            for i in range(0, len(new), 500):
                x = X[new[i:i + 500]]
                self._keep_priors(x, self.s.predict(self.decode(x)))
            return np.array([kept[k] for k in keys])
        return value

    @property
    def dim(self) -> int:
        return len(self.names)

    def decode(self, X) -> dict[str, np.ndarray]:
        X = np.atleast_2d(X)
        out = {}
        for j, name in enumerate(self.names):
            if name in self.grids:
                grid = self.grids[name]
                out[name] = grid[np.clip(np.rint(X[:, j]).astype(int), 0, len(grid) - 1)]
            elif name in self.linear:
                out[name] = X[:, j]
            else:
                out[name] = np.exp(X[:, j])
        return out

    def encode(self, points) -> np.ndarray:
        cols = []
        for name in self.names:
            v = np.asarray(points[name], float)
            if name in self.grids:
                cols.append(np.abs(self.grids[name][None, :] - v[:, None]).argmin(axis=1).astype(float))
            elif name in self.linear:
                cols.append(v)
            else:
                cols.append(np.log(v))
        return np.column_stack(cols)

    def below_floor(self, obj) -> np.ndarray:
        """How far each objective lies under :attr:`floor`, in percent of it (0 above)."""
        if not self.floor:
            return np.zeros(np.shape(obj))
        return np.maximum(0.0, self.floor - np.asarray(obj, float)) / (0.01 * abs(self.floor))

    def fvalue(self, obj, viol, valid, unbuilt=None):
        """The score: objective over its reference, plus the penalty; an unbuildable
        design INVALID, raised by how far it is from buildable (``unbuilt``), so the
        search climbs towards buildable designs."""
        bad = INVALID if unbuilt is None else INVALID * (1.0 + unbuilt)
        return np.where(valid, obj / self.reference + PENALTY * np.where(np.isfinite(viol), viol, 0), bad)

    def score(self, X, stage: str):
        """Evaluate designs on the surrogate; returns (f, Evaluation)."""
        X = np.atleast_2d(np.asarray(X, float))
        ev = self.s.predict(self.decode(X))
        self._keep_priors(X, ev)
        obj = self.objective(ev, self.model)
        viol = np.sum([worst_violation(sp, ev.metrics, len(ev)) for sp in self.specs], axis=0)
        for extra in self.extra:
            viol = viol + extra(X)
        if self.floor:
            viol = viol + self.below_floor(obj)
        ok = ev.valid & np.isfinite(obj) & np.isfinite(viol)
        self.history.add(X, obj, viol, ok, stage, ev.metrics)
        return self.fvalue(obj, viol, ok, violation(self.model, ev)), ev


def screen_cache(surrogate, n: int, seed: int, buildable: int = 0, log=None) -> dict:
    """The screen's surrogate evaluations, which do not depend on the specs:
    computed once, they serve any number of spec sets (``screen(cache=...)``).

    A generic space can leave a random screen with almost nothing buildable; then
    the model is searched for buildable designs (:func:`..forward.seek.seek`, as the
    forward flow's draws are) until the screen holds ``buildable`` of them."""
    model = surrogate.model
    points = model.space.sample(n, seed, model.models)
    parts = []

    def add(ev):
        area = np.sum([ev.sizes[c]["W"] * ev.sizes[c]["L"] for c in model.cells], axis=0)
        parts.append((ev.metrics, np.asarray(ev.valid, bool), area))

    for i in range(0, n, 500):
        add(surrogate.predict({k: v[i:i + 500] for k, v in points.items()}))
    have = int(sum(p[1].sum() for p in parts))
    if have < buildable:
        from ..forward.seek import seek
        t = time.time()
        found, stats = seek(surrogate, buildable - have, seed + 104729)
        if log:
            log(f"  {have} of {n} random designs buildable; a search of the model for more "
                f"evaluated {stats['evaluated']} and kept {stats.get('kept', 0)} "
                f"({time.time() - t:.0f} s)")
        if found is not None:
            add(found)
            points = {k: np.concatenate([v, np.asarray(found.points[k], float)]) for k, v in points.items()}
    keys = [k for k in parts[0][0] if all(k in p[0] for p in parts)]
    metrics = {k: np.concatenate([p[0][k] for p in parts]) for k in keys}
    return {"points": points, "metrics": metrics, "valid": np.concatenate([p[1] for p in parts]),
            "area": np.concatenate([p[2] for p in parts])}


def screen(problem: Problem, n: int, seed: int, log=print, cache: dict | None = None,
           buildable: int = 0, carried=None):
    """Stage 1: a Latin hypercube over the design space (or a precomputed one).

    ``buildable``: a generic space can leave the hypercube with almost nothing buildable,
    and the search then has nothing to start from. Short of that many realisable
    designs, the screen takes ``carried`` (encoded designs known to be buildable, such
    as an earlier search's best), then designs the buildability search finds on the
    model (:func:`..forward.seek.seek`). What was added is in ``problem.topup``."""
    t = time.time()
    problem.topup = None
    if cache is not None:
        X = problem.encode(cache["points"])
        m = cache["metrics"]
        obj = cache["area"] if problem.objective.what == "area" else m[problem.objective.what]
        viol = (np.sum([worst_violation(sp, m, len(X)) for sp in problem.specs], axis=0)
                if problem.specs else np.zeros(len(X)))
        ok = cache["valid"] & np.isfinite(obj) & np.isfinite(viol)
        problem.history.add(X, obj, viol, ok, "screen", m)
        n = len(X)
    else:
        X = problem.encode(problem.space.sample(n, seed, problem.model.models))
        for i in range(0, len(X), 500):
            problem.score(X[i:i + 500], "screen")
        have = int(problem.history.arrays()[3].sum())
        if have < buildable:
            top = {"random": have, "carried": 0, "sought": 0, "seconds": 0.0}
            if carried is not None and len(carried):
                C = np.clip(np.asarray(carried, float), problem.lo, problem.hi)
                problem.score(C, "screen")
                top["carried"] = int(problem.history.arrays()[3].sum()) - have
            short = buildable - have - top["carried"]
            if short > 0:
                from ..forward.seek import seek
                t1 = time.time()
                found, stats = seek(problem.s, short, seed + 104729)
                if found is not None:
                    before = int(problem.history.arrays()[3].sum())
                    problem.score(problem.encode(found.points), "screen")
                    top["sought"] = int(problem.history.arrays()[3].sum()) - before
                top["evaluated"] = int(stats.get("evaluated", 0))
                top["seconds"] = round(time.time() - t1, 1)
            problem.topup = top
            log(f"  screen: {have} of {n} random designs buildable; added {top['carried']} carried over "
                f"and {top['sought']} from a search of the model ({top['seconds']:.0f} s)")
        X = problem.history.arrays()[0]
        n = len(X)
    _, obj, viol, valid, _, _ = problem.history.arrays()
    if valid.any():                          # the objective's scale: its median over the space
        problem.reference = float(np.median(obj[valid])) or 1.0
    f = problem.fvalue(obj, viol, valid)
    feasible = valid & (viol == 0)
    log(f"  screen: {n} designs in {time.time() - t:.0f} s -- {int(valid.sum())} realisable, "
        f"{int(feasible.sum())} meet every spec with its margin")
    return X, f


def optimise(problem: Problem, X0, f0, generations: int, seed: int, log=print, size: int | None = None):
    """Stage 2: differential evolution, started from the best designs so far
    (a population of ``size``, default 12 per design variable)."""
    from scipy.optimize import differential_evolution

    t = time.time()
    size = max(5, min(len(X0), size or 12 * problem.dim))
    init = X0[np.argsort(f0)[:size]].copy()
    init = np.clip(init, problem.lo, problem.hi)

    def func(Xt):                      # vectorised: Xt is (dim, population)
        return problem.score(Xt.T, "optimise")[0]

    res = differential_evolution(func, list(zip(problem.lo, problem.hi)), init=init,
                                 integrality=problem.integer, vectorized=True, updating="deferred",
                                 maxiter=generations, tol=0, atol=0, seed=seed, polish=False,
                                 mutation=(0.5, 1.0), recombination=0.7)
    designs = int(np.sum(problem.history.arrays()[4] == "optimise"))
    log(f"  optimise: {res.nit} generations of {len(init)}, {designs} designs so far in "
        f"{time.time() - t:.0f} s -- best score {res.fun:.4g}")
    return res


def distinct_best(problem: Problem, k: int, min_distance: float = 0.08, *, viol=None,
                  avoid=None, below: float | None = None):
    """Up to k feasible designs, best objective first, no two closer than
    ``min_distance`` in the unit cube -- so SPICE checks alternatives, not
    one design k times. Falls back to the least-violating if none is feasible.

    ``viol`` re-scores the history (the flow's learned specs), ``avoid`` keeps the
    picks that far from designs SPICE has already checked, and ``below`` keeps only
    designs cheaper than that objective (no fallback then: none may be returned)."""
    X, obj, v, valid, stage, metrics = problem.history.arrays()
    if viol is not None:
        v = viol
    span = np.where(problem.hi > problem.lo, problem.hi - problem.lo, 1)
    unit = (X - problem.lo) / span
    near = None if avoid is None or len(avoid) == 0 else (np.atleast_2d(avoid) - problem.lo) / span
    feasible = valid & (v == 0)
    if below is not None:
        feasible &= obj < below
    if feasible.any():
        order = np.flatnonzero(feasible)[np.argsort(obj[feasible])]
    elif below is not None or avoid is not None:
        order = np.zeros(0, int)
    else:
        order = np.flatnonzero(valid)[np.argsort(v[valid])]
    chosen = []
    for i in order:
        if near is not None and np.min(np.linalg.norm(near - unit[i], axis=1)) <= min_distance:
            continue
        if all(np.linalg.norm(unit[i] - unit[j]) > min_distance for j in chosen):
            chosen.append(i)
        if len(chosen) == k:
            break
    return np.array(chosen, int), bool(feasible.any())
