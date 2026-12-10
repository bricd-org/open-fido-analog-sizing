"""Level 4 -- calibration against SPICE.

The analytical model is the *coarse* model and SPICE the *fine* one; the gap
is closed by space mapping (Bandler et al.; Koziel, Bandler & Madsen) in two
tiers, each where its error arises:

**Tier 1 -- the device** (:mod:`.characterize`, part of level 0). The tables
describe one width; sky130 is binned by width and length. A one-time SPICE
sweep per device type measures the VGS shift and gds factor at every width
and length the design space reaches, so every lookup -- DC, gm/ID, small
signal, noise -- describes the transistor actually drawn.

**Tier 2 -- the metrics (output space mapping), here.** What remains is fitted
per metric as a residual of the model, in the coordinates the physics is
smooth in (each group's gm/ID, log L and log W; each current's log):

    abs metrics (dB, deg, V):     y = y_model + r(x)
    rel metrics (MHz, uA, ...):   y = y_model * exp(r(x))
    mix metrics (tolerance "5% + 1"):  y + c = (y_model + c) * exp(r(x)),
        c = 1 / 5 % = 20 -- absolute below c, relative above it

with r chosen by k-fold cross-validation among none / offset / linear /
quadratic (ridge-regularised), so a metric the model already gets right is
left alone. It is refitted on every SPICE point after every pass.
"""

from __future__ import annotations

from contextlib import nullcontext

import numpy as np

from .model import Evaluation, ForwardModel

FOLDS = 5
RIDGE = (1e-6, 1e-4, 1e-2, 1e-1, 1.0)
#: a correction form may use one term per this many points (a zoomed pass's refit, ~24
#: points, then gets an offset; a linear form once its region has gathered more)
TERMS_PER_POINT = 4
#: a focused refit's margin around the last pass's points, a fraction of each feature's span
FOCUS_PAD = 0.1


def _ridge(X, y, lam):
    """Least squares with a ridge penalty on every column but the first."""
    P = lam * np.eye(X.shape[1])
    P[0, 0] = 0.0
    return np.linalg.solve(X.T @ X + P, X.T @ y)


def _cv_rmse(X, y, lam, folds=FOLDS, seed=0):
    n = y.size
    if n < folds * 2:
        return np.inf
    idx = np.random.default_rng(seed).permutation(n)
    err = np.empty(n)
    for f in range(folds):
        test = idx[f::folds]
        train = np.setdiff1d(idx, test)
        err[test] = X[test] @ _ridge(X[train], y[train], lam) - y[test]
    return float(np.sqrt(np.mean(err ** 2)))


class MetricCorrection:
    """The residual model of one metric."""

    def __init__(self, kind: str, form: str = "none", coef=None, mean=None, std=None,
                 ridge=0.0, cv_rmse=None, n=0, c=None, lo=None, hi=None):
        self.kind, self.form = kind, form
        #: the box of the points it was fitted on: applied outside it, the residual is held
        #: at its value on the box's edge rather than extrapolated
        self.lo = None if lo is None else np.asarray(lo, float)
        self.hi = None if hi is None else np.asarray(hi, float)
        self.c = c                       # a mixed metric's crossover
        self.coef = None if coef is None else np.asarray(coef, float)
        self.mean = None if mean is None else np.asarray(mean, float)
        self.std = None if std is None else np.asarray(std, float)
        self.ridge, self.cv_rmse, self.n = ridge, cv_rmse, n

    @staticmethod
    def design(form, Z):
        n = Z.shape[0]
        if form == "offset":
            return np.ones((n, 1))
        if form == "linear":
            return np.column_stack([np.ones(n), Z])
        if form == "quadratic":
            iu = np.triu_indices(Z.shape[1])
            return np.column_stack([np.ones(n), Z, (Z[:, :, None] * Z[:, None, :])[:, iu[0], iu[1]]])
        raise ValueError(form)

    def residual(self, y_model, y_spice):
        if self.kind == "abs":
            return y_spice - y_model
        if self.kind == "mix":
            return np.log((y_spice + self.c) / (y_model + self.c))
        return np.log(y_spice / y_model)

    def apply(self, X, y_model):
        if self.form == "none":
            return y_model
        if self.lo is not None:
            X = np.clip(X, self.lo, self.hi)
        r = self.design(self.form, (X - self.mean) / self.std) @ self.coef
        if self.kind == "abs":
            return y_model + r
        if self.kind == "mix":
            return (y_model + self.c) * np.exp(r) - self.c
        return y_model * np.exp(r)

    @classmethod
    def fit(cls, kind, X, y_model, y_spice, c=None) -> "MetricCorrection":
        r = cls(kind, c=c).residual(y_model, y_spice)
        ok = np.isfinite(r) & np.all(np.isfinite(X), axis=1)
        X, r = X[ok], r[ok]
        mean, std = X.mean(axis=0), X.std(axis=0)
        std[std == 0] = 1.0
        Z = (X - mean) / std
        best = (float(np.sqrt(np.mean(r ** 2))) if r.size else np.inf, "none", 0.0)   # no correction
        for form in ("offset", "linear", "quadratic"):
            D = cls.design(form, Z)
            if D.shape[1] * TERMS_PER_POINT > r.size:   # never more terms than a quarter of the data
                continue
            for lam in RIDGE:
                score = _cv_rmse(D, r, lam)
                if score < best[0] * 0.95:          # a more complex form must earn its keep
                    best = (score, form, lam)
        score, form, lam = best
        if form == "none":
            return cls(kind, "none", cv_rmse=score, n=int(r.size), c=c)
        coef = _ridge(cls.design(form, Z), r, lam)
        return cls(kind, form, coef, mean, std, lam, score, int(r.size), c, X.min(axis=0), X.max(axis=0))

    def to_json(self) -> dict:
        d = {"kind": self.kind, "form": self.form, "cv_rmse": self.cv_rmse, "n": self.n,
             **({"c": self.c} if self.c else {})}
        if self.form != "none":
            d.update(coef=self.coef.tolist(), mean=self.mean.tolist(), std=self.std.tolist(),
                     ridge=self.ridge)
            if self.lo is not None:
                d.update(lo=self.lo.tolist(), hi=self.hi.tolist())
        return d

    @classmethod
    def from_json(cls, d) -> "MetricCorrection":
        return cls(d["kind"], d["form"], d.get("coef"), d.get("mean"), d.get("std"),
                   d.get("ridge", 0.0), d.get("cv_rmse"), d.get("n", 0), d.get("c"), d.get("lo"), d.get("hi"))


class Surrogate:
    """The calibrated forward model -- what the inverse step will size with --
    at one process corner (``corner``; None: the model's reference)."""

    def __init__(self, model: ForwardModel, kinds: dict[str, str],
                 metric: dict[str, MetricCorrection] | None = None, crossover: dict | None = None,
                 corner: str | None = None):
        self.model = model
        self.kinds = kinds
        self.metric = metric or {}
        self.crossover = crossover or {}
        self.corner = corner

    def _at(self):
        return self.model.at_corner(self.corner) if self.corner else nullcontext()

    def _calibrate(self, ev: Evaluation) -> Evaluation:
        ev.raw_metrics = dict(ev.metrics)
        if self.metric:
            X = self.model.features(ev)
            ev.metrics = {k: (self.metric[k].apply(X, v) if k in self.metric else v)
                          for k, v in ev.metrics.items()}
        return ev

    def predict(self, points: dict[str, np.ndarray]) -> Evaluation:
        """Design point(s) -> sizes and calibrated metrics (``raw_metrics``: before tier 2)."""
        with self._at():
            return self._calibrate(self.model.evaluate(points))

    def predict_sizes(self, sizes) -> Evaluation:
        """Sized circuit(s) -> calibrated metrics."""
        with self._at():
            return self._calibrate(self.model.evaluate_sizes(sizes))

    def refit(self, sized: dict[str, dict[str, np.ndarray]], spice: dict[str, np.ndarray],
              focus: int | None = None) -> None:
        """Tier 2 from every SPICE run so far: the model's residuals at the simulated sizes.
        ``focus``: the last pass's point count -- fit only the runs inside the box its points
        span (padded by FOCUS_PAD of each side's range), where a zoomed pass drew; the runs of
        earlier, wider passes elsewhere would bend the fit where it is used."""
        with self._at():
            ev = self.model.evaluate_sizes(sized)
        X = self.model.features(ev)
        near = np.ones(len(X), bool)
        if focus:
            last = X[-focus:]
            last = last[np.all(np.isfinite(last), axis=1)]
            if len(last):
                lo, hi = last.min(axis=0), last.max(axis=0)
                pad = FOCUS_PAD * (hi - lo)
                near = np.all((X >= lo - pad) & (X <= hi + pad), axis=1)
        self.metric = {}
        for k in self.model.metrics:
            if k in spice and k in ev.metrics:
                ok = ev.valid & np.isfinite(spice[k]) & near
                self.metric[k] = MetricCorrection.fit(self.kinds[k], X[ok], ev.metrics[k][ok],
                                                      spice[k][ok], c=self.crossover.get(k))

    def to_json(self) -> dict:
        return {"metrics": {k: m.to_json() for k, m in self.metric.items()}, "kinds": self.kinds}

    @classmethod
    def from_json(cls, model: ForwardModel, d: dict, corner: str | None = None) -> "Surrogate":
        return cls(model, d["kinds"], {k: MetricCorrection.from_json(m) for k, m in d["metrics"].items()},
                   corner=corner)


def at_corner_key(metric: str, corner: str) -> str:
    """The name a metric at a non-reference corner takes in an evaluation."""
    return f"{metric}@{corner}"


class CornerSurrogate:
    """The surrogate over every process corner of its model: one tier-2
    calibration per corner. A design point is solved at the reference corner
    (design mode: its gm/ID and L are defined there); the sizes that gives are
    then evaluated at every other corner (analysis mode) -- the same circuit,
    other devices. Each other corner's metrics join the evaluation as
    ``<metric>@<corner>``; the reference's keep their names, so whatever reads
    one corner reads the reference. A design counts as realisable only where it
    is at every corner."""

    def __init__(self, model: ForwardModel, kinds: dict[str, str], by_corner: dict[str, "Surrogate"],
                 crossover: dict | None = None):
        self.model = model
        self.kinds = kinds
        self.by_corner = by_corner
        self.crossover = crossover or {}

    @property
    def corners(self) -> list[str]:
        return list(self.model.corners)

    @property
    def reference(self) -> "Surrogate":
        return self.by_corner[self.model.corners[0]]

    @property
    def metric(self) -> dict:
        return self.reference.metric

    def at(self, ev: Evaluation, corner: str) -> Evaluation:
        """``ev``'s sizes, every point, evaluated at ``corner``."""
        return self.by_corner[corner].predict_sizes(ev.sizes)

    def _spread(self, ev: Evaluation) -> Evaluation:
        rows = np.flatnonzero(ev.valid)            # the others have no sizes worth solving
        n = len(ev)
        # the reference's metrics, before any corner adds its own (``m@ss``): a batch
        # with nothing valid gets every corner's as NaN, and no ``m@ss@ff``
        ref = {"metrics": list(ev.metrics), "raw": list(ev.raw_metrics)}
        for c in self.corners[1:]:
            if rows.size == 0:
                for keys, dst in ((ref["metrics"], ev.metrics), (ref["raw"], ev.raw_metrics)):
                    for k in keys:
                        dst[at_corner_key(k, c)] = np.full(n, np.nan)
                continue
            evc = self.by_corner[c].predict_sizes(
                {cell: {k: np.asarray(v)[rows] for k, v in p.items()} for cell, p in ev.sizes.items()})
            for src, dst in ((evc.metrics, ev.metrics), (evc.raw_metrics, ev.raw_metrics)):
                for k, v in src.items():
                    full = np.full(n, np.nan)
                    full[rows] = v
                    dst[at_corner_key(k, c)] = full
            ok = np.zeros(n, bool)
            ok[rows] = evc.valid
            bad = ev.valid & ~ok
            reason = list(ev.reason)
            for j, r in zip(rows, range(rows.size)):
                if bad[j]:
                    reason[j] = f"at {c}: {evc.reason[r]}"
            ev.reason = reason
            ev.valid = ev.valid & ok
        return ev

    def predict(self, points: dict[str, np.ndarray]) -> Evaluation:
        return self._spread(self.reference.predict(points))

    def predict_sizes(self, sizes) -> Evaluation:
        return self._spread(self.reference.predict_sizes(sizes))

    def to_json(self) -> dict:
        return {"corners": {c: s.to_json() for c, s in self.by_corner.items()}}

    @classmethod
    def from_json(cls, model: ForwardModel, d: dict, crossover: dict | None = None) -> "CornerSurrogate":
        by = {c: Surrogate.from_json(model, s, corner=None if c == model.corners[0] else c)
              for c, s in d["corners"].items()}
        return cls(model, next(iter(by.values())).kinds, by, crossover)
