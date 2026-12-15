"""SCBO-style constrained trust-region Bayesian optimisation with SPICE in the loop (baseline A-iii).

D. Eriksson and M. Poloczek, "Scalable Constrained Bayesian Optimization," AISTATS 2021 -- the
constrained form of TuRBO (D. Eriksson, M. Pearce, J. Gardner, R. Turner and M. Poloczek,
"Scalable Global Optimization via Local Bayesian Optimization," NeurIPS 2019). Written here on
the same Gaussian processes as spice_bo.py (Matern 5/2, ARD, hyperparameters by maximum
marginal likelihood), following the published algorithm and BoTorch's SCBO tutorial:

* one GP for the objective (in log for power, current, GBW, noise and area; rank-transformed
  to normal scores, SCBO's Gaussian copula) and one per constraint; a spec ``lo <= y <= hi``
  gives ``c = (lo - y)`` and ``c = (y - hi)``, each in units of 1 % of its bound and passed
  through SCBO's bilog, sign(c) log(1 + |c|), so ``c <= 0`` is met; a metric SPICE did not
  report counts as the worst value seen for that constraint;
* a trust region, a box in the unit cube centred on the best design so far -- the feasible one
  with the lowest objective, or with none feasible the one with the least total violation --
  its sides the objective GP's lengthscales, normalised to a geometric mean of 1, times L;
  L starts at 0.8, doubles after 3 batches in a row that improve on the best design (by more
  than 0.1 %) and halves after max(4, dim) / batch of them that do not (rounded up), between
  0.5^7 and 1.6 (TuRBO's settings);
  below 0.5^7 it restarts at 0.8 around the best design, with every point kept;
* the batch by constrained Thompson sampling: min(5000, max(2000, 200 dim)) Sobol candidates
  in the trust region (each perturbing a random subset of the centre's coordinates, with
  probability min(20 / dim, 1) per coordinate), one joint posterior sample of every GP per
  batch slot; a slot takes the candidate with the best objective sample among those whose
  constraint samples are all met, or with none met the one with the least total sampled
  violation; no candidate is taken twice or re-proposes a simulated point;
* the same 20 Latin-hypercube points to start as spice_bo.py, then batches of 8;
* a spec the forward model does not predict (``spice_only``) is constrained, as in
  spice_bo.py, only once SPICE has seen it missed (or not reported) on at least 5 points.

The success tolerance is the TuRBO paper's 3 batches (BoTorch's tutorial uses 10, which within
300 SPICE designs, about 35 batches of 8, would almost never let the region grow).

Raw parameters only (``--space raw``, raw_loop.py): each group's width and length and the bias
sources' values, resistors and capacitors, on decks built from the project's inputs alone.

  python reproduce/baselines/spice_scbo.py --project ldo-zoom --seed 1 --budget 300 --space raw
Run on the host in the gmid env from the repo root; writes reproduce/baselines/results/.
"""
from __future__ import annotations

import argparse
import math
import sys
import time
import warnings
from pathlib import Path

import numpy as np
from scipy.special import ndtri
from scipy.stats import qmc, rankdata

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spice_bo import GP, LOG_METRICS  # noqa: E402

L_INIT, L_MIN, L_MAX = 0.8, 0.5 ** 7, 1.6
SUCCESS_TOL = 3


def bilog(c):
    return np.sign(c) * np.log1p(np.abs(c))


def copula(y):
    """Normal scores of y's ranks (SCBO's Gaussian copula for the objective)."""
    r = rankdata(y, method="average")
    return ndtri((r - 0.5) / len(y))


class SCBO:
    def __init__(self, loop, seed: int, batch: int = 8, init: int = 20, log=print):
        self.loop, self.seed, self.q, self.n_init, self.log = loop, seed, batch, init, log
        self.rng = np.random.default_rng(seed)
        p = loop.problem
        self.lo, self.hi = p.lo, p.hi
        self.span = np.where(self.hi > self.lo, self.hi - self.lo, 1.0)
        self.dim = loop.dim
        self.obj = loop.objective
        self.spice_only = {s.metric for s in loop.specs if s.spice_only}
        # one constraint per bound: (metric, kind "lo" | "hi", bound)
        self.cons = [(s.metric, k, b) for s in loop.specs for k, b in (("lo", s.lo), ("hi", s.hi))
                     if b is not None]
        self.metrics = list(dict.fromkeys([self.obj, *[c[0] for c in self.cons]]))
        self.X = np.zeros((0, self.dim))
        self.Y = {m: np.zeros(0) for m in self.metrics}
        self.feas, self.V = np.zeros(0, bool), np.zeros(0)
        self.tabu = np.zeros((0, self.dim))
        self.L = L_INIT
        self.succ = self.fail = 0
        self.fail_tol = math.ceil(max(4.0, self.dim) / self.q)
        self.n_cand = min(5000, max(2000, 200 * self.dim))
        self.restarts = 0
        self.gp_obj = GP(self.dim)
        self.gp_con = {c: GP(self.dim) for c in self.cons}

    # -- data --------------------------------------------------------------------------
    def u(self, X):
        return (X - self.lo) / self.span

    def add(self, X, res):
        sim = res["simulated"]
        self.tabu = np.vstack([self.tabu, X[sim]])
        good = sim & (res["status"] == 0) & np.isfinite(
            res["metrics"].get(self.obj, np.full(len(X), np.nan)))
        self.X = np.vstack([self.X, X[good]])
        for m in self.metrics:
            self.Y[m] = np.r_[self.Y[m], res["metrics"].get(m, np.full(len(X), np.nan))[good]]
        self.feas = np.r_[self.feas, res["feasible"][good]]
        self.V = np.r_[self.V, res["violation"][good]]

    def best_index(self) -> int:
        if self.feas.any():
            return int(np.argmin(np.where(self.feas, self.Y[self.obj], np.inf)))
        return int(np.argmin(np.where(np.isfinite(self.V), self.V, np.inf)))

    def score(self, i: int) -> tuple:
        """Feasible beats infeasible; then the lower objective, or the lower violation."""
        return (0, self.Y[self.obj][i]) if self.feas[i] else (1, self.V[i])

    @staticmethod
    def better(a: tuple, b: tuple) -> bool:
        """a improves on b: feasible against infeasible, or lower by more than 0.1 %."""
        if a[0] != b[0]:
            return a[0] < b[0]
        return a[1] < b[1] - 1e-3 * abs(b[1])

    def cvalue(self, c) -> np.ndarray:
        """The constraint at every point, bilog of its violation in 1 % of the bound; a metric
        SPICE did not report takes the worst value seen (or a large one)."""
        m, kind, b = c
        y = self.Y[m]
        scale = 0.01 * max(abs(b), 1e-12)
        v = (b - y) / scale if kind == "lo" else (y - b) / scale
        v = bilog(v)
        f = np.isfinite(v)
        return np.where(f, v, np.max(v[f]) if f.any() else bilog(1e4))

    def active(self):
        act = []
        for c in self.cons:
            m = c[0]
            if m in self.spice_only:
                y = self.Y[m]
                f = np.isfinite(y)
                missed = (~f).any() or np.any(self.cvalue(c)[f] > 0)
                if not missed or f.sum() < 5:
                    continue
            act.append(c)
        return act

    def tobj(self) -> np.ndarray:
        y = self.Y[self.obj]
        y = np.log(np.maximum(y, 1e-30)) if self.obj in LOG_METRICS else y
        return copula(y)

    # -- one batch ---------------------------------------------------------------------
    def candidates(self, centre_u, weights):
        half = weights * self.L / 2
        tlo, thi = np.clip(centre_u - half, 0, 1), np.clip(centre_u + half, 0, 1)
        with warnings.catch_warnings():         # n need not be a power of 2 here
            warnings.simplefilter("ignore", UserWarning)
            sob = qmc.Sobol(d=self.dim, scramble=True, seed=self.rng.integers(1 << 31)).random(self.n_cand)
        pert = tlo + (thi - tlo) * sob
        prob = min(20.0 / self.dim, 1.0)
        mask = self.rng.random((self.n_cand, self.dim)) <= prob
        none = ~mask.any(axis=1)
        mask[none, self.rng.integers(0, self.dim, none.sum())] = True
        C = np.where(mask, pert, centre_u)
        return C, (tlo, thi)

    @staticmethod
    def joint_samples(gp: GP, Cu, q, rng):
        """q joint posterior samples of gp at the points Cu (rows), in the GP's own units."""
        Ks = gp._k(Cu, gp.X, gp.ls, gp.s2)[0]
        mu = Ks @ gp.a
        V = np.linalg.solve(gp.L, Ks.T)
        S = gp._k(Cu, Cu, gp.ls, gp.s2)[0] - V.T @ V
        n = len(Cu)
        jitter, added = 1e-6 * gp.s2, 0.0
        di = np.diag_indices(n)
        for _ in range(6):
            S[di] += jitter - added
            added = jitter
            try:
                Lc = np.linalg.cholesky(S)
                break
            except np.linalg.LinAlgError:
                jitter *= 10
        else:                                   # independent samples as a last resort
            Lc = np.diag(np.sqrt(np.maximum(np.diag(S), 1e-12)))
        Z = rng.standard_normal((n, q))
        return (mu[:, None] + Lc @ Z) * gp.ys + gp.ym

    def propose(self):
        cons = self.active()
        X = self.u(self.X)
        self.gp_obj.fit(X, self.tobj(), rng=self.rng)
        for c in cons:
            self.gp_con[c].fit(X, self.cvalue(c), rng=self.rng)
        ls = self.gp_obj.ls
        w = ls / np.mean(ls)
        w = w / np.prod(w) ** (1.0 / self.dim)
        centre = X[self.best_index()]
        C, _ = self.candidates(centre, w)
        # never a simulated point again
        T = self.u(self.tabu)
        dmin = np.full(len(C), np.inf)
        for t in T:
            dmin = np.minimum(dmin, np.linalg.norm(C - t, axis=1))
        ok = dmin > 1e-6
        f = -self.joint_samples(self.gp_obj, C, self.q, self.rng)        # minimise the objective
        viol = np.zeros((len(C), self.q))
        for c in cons:
            s = self.joint_samples(self.gp_con[c], C, self.q, self.rng)
            viol += np.maximum(s, 0.0)
        picks = []
        for j in range(self.q):
            met = ok & (viol[:, j] <= 0)
            if met.any():
                k = int(np.argmax(np.where(met, f[:, j], -np.inf)))
            else:
                k = int(np.argmin(np.where(ok, viol[:, j], np.inf)))
            picks.append(C[k])
            ok[k] = False
        self._ncons = len(cons)
        return self.lo + np.array(picks) * self.span

    def update_region(self, before: tuple, n_before: int):
        new = range(n_before, len(self.X))
        improved = any(self.better(self.score(i), before) for i in new)
        if improved:
            self.succ, self.fail = self.succ + 1, 0
        else:
            self.succ, self.fail = 0, self.fail + 1
        if self.succ == SUCCESS_TOL:
            self.L, self.succ = min(2.0 * self.L, L_MAX), 0
        elif self.fail == self.fail_tol:
            self.L, self.fail = self.L / 2.0, 0
        if self.L < L_MIN:
            self.L, self.succ, self.fail = L_INIT, 0, 0
            self.restarts += 1

    # -- the run -----------------------------------------------------------------------
    def initial(self):
        return self.loop.lhs(self.n_init, self.seed)     # spice_bo.py's first LHS, point for point

    def run(self, budget: int):
        loop = self.loop
        X0 = self.initial()
        res = loop.evaluate(X0, 0, "init", budget=budget)
        self.add(loop.snap(X0), res)
        self.log(f"  init: {loop.n_spice} SPICE designs, {int(self.feas.sum())} feasible, "
                 f"best {loop.best_feasible():.4g}  [{time.time() - loop.t0:.0f} s]")
        it = 0
        while loop.n_spice < budget:
            if len(self.X) < 2:
                self.log("  fewer than two designs SPICE could measure -- stopping")
                break
            it += 1
            t = time.time()
            before, n_before = self.score(self.best_index()), len(self.X)
            X = self.propose()
            tp = time.time() - t
            res = loop.evaluate(X, it, "scbo", budget=budget - loop.n_spice)
            self.add(loop.snap(X), res)
            L_used = self.L
            self.update_region(before, n_before)
            self.log(f"  it {it:3d}: {loop.n_spice:4d} SPICE, {int(res['feasible'].sum())}/{len(X)} feasible, "
                     f"best {loop.best_feasible():.4g}  (propose {tp:.0f} s, region {L_used:.3g}, "
                     f"constraints {self._ncons}/{len(self.cons)}, restarts {self.restarts}) "
                     f"[{time.time() - loop.t0:.0f} s]")
            if not res["simulated"].any():
                self.log("  nothing simulated this iteration -- stopping")
                break


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default="5t-ota-zoom")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--budget", type=int, default=300)
    ap.add_argument("--batch", type=int, default=8)
    ap.add_argument("--init", type=int, default=20)
    ap.add_argument("--space", choices=("raw",), default="raw",
                    help="raw: widths, lengths and bias values, nothing from this work (raw_loop.py)")
    a = ap.parse_args()
    from raw_loop import RawSpiceLoop
    tag = f"{a.project}_raw-scbo_s{a.seed}"
    loop = RawSpiceLoop(a.project, tag)
    print(f"SCBO on {a.project} (raw space, {loop.dim} variables), seed {a.seed}, "
          f"budget {a.budget} SPICE designs", flush=True)
    opt = SCBO(loop, a.seed, a.batch, a.init)
    try:
        opt.run(a.budget)
    finally:
        out = Path(__file__).resolve().parent / "results" / tag
        loop.save(out, {"method": "SCBO (trust region, constrained Thompson sampling, Matern-5/2 ARD GPs), "
                                  "raw parameters",
                        "seed": a.seed, "budget": a.budget, "batch": a.batch, "init": a.init,
                        "candidates": opt.n_cand, "success_tolerance": SUCCESS_TOL,
                        "failure_tolerance": opt.fail_tol, "restarts": opt.restarts})
        print(loop.trace(), flush=True)


if __name__ == "__main__":
    main()
