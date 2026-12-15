"""SPICE-only specs, learned from the SPICE checks.

A spec on a metric the forward model does not predict (a slew rate, a load-step
undershoot) is checked in SPICE on every candidate. When the candidates meet every
modelled spec and miss only such a spec, the flow learns that metric from the
designs SPICE has checked and searches the surrogate under it (:meth:`.flow.InverseFlow.check`).

The model of one metric: a linear trend over the design vector, in the search's
own coordinates (currents, ratios and capacitors in log, so a slew rate's
current-over-capacitance is linear there), ridge-fitted with its strength chosen by
leave-one-out; and a Gaussian process (Matérn 5/2) on what the trend leaves, which
corrects it near the checked designs. A positive metric is modelled in log. The
search keeps each learned spec with one standard deviation to spare, so a design
it proposes is predicted to meet it even where the model knows least.
"""

from __future__ import annotations

from dataclasses import replace

import numpy as np

from .search import PRIORS, Spec

S5 = np.sqrt(5.0)
RIDGE = (1e-3, 1e-2, 1e-1, 1.0, 10.0)
LENGTHS = (0.05, 0.1, 0.2, 0.35, 0.5, 0.8, 1.2, 2.0)
NUGGET = 1e-3            # the process's noise, relative to its variance


def _matern(A, B, ell):
    d2 = np.zeros((len(A), len(B)))
    for j in range(A.shape[1]):
        d2 += (A[:, j, None] - B[None, :, j]) ** 2
    r = np.sqrt(np.maximum(d2, 0.0)) / ell
    return (1 + S5 * r + 5 / 3 * r * r) * np.exp(-S5 * r)


def worst_value(spec: Spec, metrics: dict, n: int) -> np.ndarray:
    """A spec's metric at each point's worst process corner (the corner that
    violates it most); NaN where SPICE reported none."""
    keys = [k for k in metrics if k == spec.metric or k.startswith(spec.metric + "@")]
    if not keys:
        return np.full(n, np.nan)
    vals = np.vstack([np.asarray(metrics[k], float) for k in keys])
    viol = np.vstack([np.nan_to_num(spec.violation(v, with_margin=False), nan=-1.0, posinf=1e30) for v in vals])
    return vals[np.argmax(viol, axis=0), np.arange(vals.shape[1])]


def learnable(spec: Spec, values: dict, n: int) -> np.ndarray:
    """The designs ``spec``'s metric may be learned from: those inside every bound of its
    ``learn_where`` (all of them without one). A load step's deviation, say, means nothing
    on an unstable design, and one such value can outweigh every other in the fit. A design
    without a number for a bounding metric is left out."""
    ok = np.ones(n, bool)
    for metric, lo, hi in spec.learn_where:
        if metric not in values:
            raise ValueError(f"spec {spec.metric!r}: learn_where names {metric!r}, which no testbench reports")
        y = np.asarray(values[metric], float)
        ok &= np.isfinite(y)
        with np.errstate(invalid="ignore"):
            if lo is not None:
                ok &= y >= float(lo)
            if hi is not None:
                ok &= y <= float(hi)
    return ok


class LearnedMetric:
    """One SPICE-only metric over the design vector: trend plus Gaussian process."""

    def __init__(self, spec: Spec, lo, hi, prior=None):
        """``prior(X)``: a quantity the model computes that the metric is close to or in
        proportion to; the fit is then of the difference or of the ratio, in log
        (:meth:`.search.Problem.prior`, :data:`.search.PRIORS`). A ratio counts as one until
        there is something to fit."""
        self.spec, self.prior = spec, prior
        self.ratio = prior is not None and PRIORS[spec.learn_from][1] == "ratio"
        self.log = self.ratio
        self.lo, self.span = np.asarray(lo, float), np.where(np.asarray(hi) > lo, np.asarray(hi) - lo, 1.0)
        self.n = 0

    def _u(self, X):
        return (np.atleast_2d(np.asarray(X, float)) - self.lo) / self.span

    def fit(self, X, y) -> "LearnedMetric":
        X, y = np.atleast_2d(np.asarray(X, float)), np.asarray(y, float)
        if self.prior is not None:
            base = self.prior(X)
            with np.errstate(divide="ignore", invalid="ignore"):
                y = np.where((y > 0) & (base > 0), y / base, np.nan) if self.ratio else \
                    np.where(np.isfinite(y), y - base, np.nan)
        ok = np.isfinite(y)
        U, y = self._u(X[ok]), y[ok]
        self.n = len(y)
        self.log = self.ratio or (bool(np.all(y > 0)) and self.prior is None)
        t = np.log(y) if self.log else y
        # the trend: ridge on the slopes (never the intercept), strength by leave-one-out
        A = np.c_[np.ones(len(U)), U]
        best = None
        for lam in RIDGE:
            R = lam * np.eye(A.shape[1])
            R[0, 0] = 0.0
            M = np.linalg.pinv(A.T @ A + R)
            w = M @ A.T @ t
            H = np.einsum("ij,jk,ik->i", A, M, A)
            loo = np.mean(((t - A @ w) / np.maximum(1 - H, 1e-6)) ** 2)
            if best is None or loo < best[0]:
                best = (loo, w)
        self.w = best[1]
        r = t - A @ self.w
        # the process on the rest: its length by profile likelihood, its variance in closed form
        self.U, fit = U, None
        for ell in LENGTHS:
            K0 = _matern(U, U, ell) + NUGGET * np.eye(len(U))
            try:
                L = np.linalg.cholesky(K0)
            except np.linalg.LinAlgError:
                continue
            a = np.linalg.solve(L.T, np.linalg.solve(L, r))
            s2 = max(float(r @ a) / max(len(r), 1), 1e-12)
            nll = 0.5 * len(r) * np.log(s2) + np.sum(np.log(np.diag(L)))
            if fit is None or nll < fit[0]:
                fit = (nll, ell, L, a, s2)
        _, self.ell, self.L, self.a, self.s2 = fit
        return self

    def predict(self, X):
        """Mean and standard deviation, in the modelled scale (log for a positive metric)."""
        U = self._u(X)
        if not self.n:                         # nothing fitted: the prior as it is
            return np.zeros(len(U)), np.zeros(len(U))
        Ks = _matern(U, self.U, self.ell)
        mean = np.c_[np.ones(len(U)), U] @ self.w + Ks @ self.a
        v = np.linalg.solve(self.L, Ks.T)
        sd = np.sqrt(np.maximum(self.s2 * (1 + NUGGET - np.sum(v * v, axis=0)), 1e-12))
        return mean, sd

    def value(self, X, z: float = 0.0):
        """The metric at ``z`` standard deviations: below the mean for a lower bound's
        side (``z`` > 0 is cautious), above it for an upper bound's."""
        m, s = self.predict(X)
        base = (1.0 if self.log else 0.0) if self.prior is None else self.prior(X)
        back = (lambda v: base * np.exp(v)) if self.log else (lambda v: base + v)
        return back(m - z * s), back(m + z * s)

    def violation(self, X, z: float = 1.0) -> np.ndarray:
        """The spec's violation (as :meth:`Spec.violation`) at ``z`` standard deviations
        to the cautious side of each bound."""
        low, high = self.value(X, z)
        s = self.spec
        v = np.zeros(len(low))
        if s.lo is not None:
            v = v + replace(s, hi=None).violation(low, with_margin=False)
        if s.hi is not None:
            v = v + replace(s, lo=None).violation(high, with_margin=False)
        return v


def fit_spice_only(problem, specs, points: dict, values: dict, which=None, min_points: int = 8) -> list:
    """A :class:`LearnedMetric` for each SPICE-only spec (``which``: only those metrics)
    with at least ``min_points`` finite values, fitted on designs given by their design
    variables (``points``, as the forward flow's samples hold them) in ``problem``'s
    coordinates. With fewer, one learned as a ratio to what the model computes is that value
    itself. A design variable missing from ``points`` leaves nothing to fit."""
    try:
        X = problem.encode(points)
    except KeyError:
        return []
    out = []
    for s in specs:
        if not s.spice_only or (which is not None and s.metric not in which):
            continue
        y = np.asarray(values.get(s.metric, []), float)
        if len(y) != len(X):
            continue
        y = np.where(learnable(s, values, len(y)), y, np.nan)
        learned = LearnedMetric(s, problem.lo, problem.hi, problem.prior(s))
        if np.sum(np.isfinite(y)) >= min_points:
            out.append(learned.fit(X, y))
        elif learned.ratio:
            out.append(learned)
    return out


#: the ladder's rungs, as multiples of the cheapest design inside every modelled spec
LADDER = (1.25, 1.5, 2.0, 2.5, 3.0, 4.0)


def ladder(problem, modelled, f0: float, avoid=None, factors=LADDER, generations: int = 12,
           seed: int = 1, min_distance: float = 0.08) -> np.ndarray:
    """One design per rung of rising cost, for the SPICE-only metric's trend across
    what a design pays. The search's own history holds few such designs (differential
    evolution gathers at the cheapest), so each rung runs a short differential
    evolution (a population of four per design variable) that minimises the objective
    with a floor at ``f0`` times the factor, inside every modelled spec; the rung's
    design is the cheapest at or above the floor, no closer than ``min_distance`` (in
    the unit cube) to another rung's or to one in ``avoid``. ``modelled()`` returns the
    history's vectors, objective, realisability and modelled-spec violation."""
    from .search import optimise
    span = np.where(problem.hi > problem.lo, problem.hi - problem.lo, 1)
    unit = lambda Z: (np.atleast_2d(Z) - problem.lo) / span      # noqa: E731
    near = [] if avoid is None or len(avoid) == 0 else list(unit(avoid))
    chosen = []
    try:
        for j, f in enumerate(factors):
            problem.floor = f0 * f
            X, obj, valid, vm = modelled()
            optimise(problem, X, problem.fvalue(obj, vm + problem.below_floor(obj), valid), generations,
                     seed + 100 + j, log=lambda *a: None, size=4 * problem.dim)
            X, obj, valid, vm = modelled()
            ok = valid & (vm == 0) & (obj >= problem.floor)
            U = unit(X)
            for i in np.flatnonzero(ok)[np.argsort(obj[ok])]:
                pts = near + [unit(x)[0] for x in chosen]
                if not pts or np.min(np.linalg.norm(np.array(pts) - U[i], axis=1)) > min_distance:
                    chosen.append(X[i])
                    break
    finally:
        problem.floor = None
    return np.array(chosen) if chosen else np.zeros((0, problem.dim))
