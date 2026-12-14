"""WEIBO-style constrained Bayesian optimisation with SPICE in the loop (baseline A-i).

W. Lyu, P. Xue, F. Yang, C. Yan, Z. Hong, X. Zeng and D. Zhou, "An Efficient Bayesian
Optimization Approach for Automated Optimization of Analog Circuits," IEEE TCAS-I 65(6), 2018.

* one independent Gaussian process per metric the specs and the objective name (Matern 5/2,
  ARD, constant mean, Gaussian noise; hyperparameters by maximum marginal likelihood with
  L-BFGS-B), on the design vector of ``asz inverse`` scaled to the unit cube; GBW, power and
  noise are modelled in log;
* acquisition = weighted EI: EI of the objective (log power) on the best feasible value so far,
  times the product over constraints of the GP probability of meeting it; with no feasible
  point yet, the probability of feasibility alone;
* 20 Latin-hypercube points (the repo's LHS; an unrealisable point is replaced by the next
  LHS point and counted), then batches of 8 by the kriging believer (each pick's GP means
  added as pseudo-observations, hyperparameters held, before the next pick);
* a spec the forward model does not predict (``spice_only``: the FDDA's CMRR and PSRR, which
  only mismatch makes finite) is checked in SPICE like every spec, and gets a GP only once
  SPICE has seen it missed (or not reported) at some point; area (geometry) gets a GP in log;
* the acquisition is maximised over a candidate pool -- ``--pool`` LHS points (10 000; 2 000
  for the FDDA, whose sizing is ~8x slower) plus, every iteration, ``--local`` Gaussian
  perturbations (sigma 5 % of each range) of each of the 5 best designs (120; 40 for the
  FDDA) -- the best pool points then
  refined by multistart L-BFGS-B over the continuous variables (gm/IDs, current) with the
  L indices held. Realisability (the forward model can size the point) is a known, free
  constraint here: the pool keeps realisable points only, and a refined point the model
  cannot size falls back to its pool start. Unrealisable proposals therefore come only from
  the initial LHS.

With ``--space raw`` (raw_loop.py) the same optimiser searches the circuit's own parameters
instead -- each group's width and length and the bias sources' values -- on decks built from
the project's inputs alone, with no screening before SPICE: nothing from this work.

  python reproduce/baselines/spice_bo.py [--project 5t-ota-zoom] [--seed 1] [--budget 300] [--space raw]
  python reproduce/baselines/spice_bo.py --project fdda-ina-zoom --seed 1 --budget 300 --pool 2000 --local 40
Run on the host in the gmid env from the repo root; writes reproduce/baselines/results/.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import ndtr

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spice_loop import SpiceLoop  # noqa: E402,F401  (the model space; raw_loop for --space raw)

LOG_METRICS = ("gbw_mhz", "power_uw", "vnoise_nv_rthz", "isup_ua", "area_um2")
S5 = np.sqrt(5.0)


class GP:
    """Matern 5/2 ARD Gaussian process, constant (zero after standardising) mean."""

    def __init__(self, dim):
        self.theta = np.r_[np.full(dim, np.log(0.4)), 0.0, np.log(1e-3)]   # log l, log s2, log sn2
        self.dim = dim

    @staticmethod
    def _k(A, B, ls, s2, grad=False):
        if grad:
            D = (A[:, None, :] - B[None, :, :]) / ls
            r = np.sqrt(np.maximum(np.sum(D * D, axis=-1), 1e-300))
        else:                                   # no (n, m, dim) array: the pool is large
            D, r2 = None, np.zeros((len(A), len(B)))
            for d in range(A.shape[1]):
                r2 += ((A[:, d, None] - B[None, :, d]) / ls[d]) ** 2
            r = np.sqrt(np.maximum(r2, 1e-300))
        return s2 * (1 + S5 * r + 5 / 3 * r * r) * np.exp(-S5 * r), D, r

    def _nll(self, theta, X, y):
        dim = self.dim
        ls, s2, sn2 = np.exp(theta[:dim]), np.exp(theta[dim]), np.exp(theta[dim + 1])
        K, D, r = self._k(X, X, ls, s2, grad=True)
        n = len(y)
        Ky = K + (sn2 + 1e-8) * np.eye(n)
        try:
            L = np.linalg.cholesky(Ky)
        except np.linalg.LinAlgError:
            return 1e10, np.zeros_like(theta)
        a = np.linalg.solve(L.T, np.linalg.solve(L, y))
        nll = 0.5 * y @ a + np.sum(np.log(np.diag(L))) + 0.5 * n * np.log(2 * np.pi)
        Kinv = np.linalg.solve(L.T, np.linalg.solve(L, np.eye(n)))
        W = np.outer(a, a) - Kinv
        base = s2 * 5 / 3 * (1 + S5 * r) * np.exp(-S5 * r)
        g = np.empty_like(theta)
        for d in range(dim):
            g[d] = -0.5 * np.sum(W * base * D[..., d] ** 2)
        g[dim] = -0.5 * np.sum(W * K)
        g[dim + 1] = -0.5 * np.trace(W) * sn2
        return nll, g

    def fit(self, X, y, restarts=2, rng=None):
        self.ym, self.ys = float(np.mean(y)), float(np.std(y)) or 1.0
        yn = (y - self.ym) / self.ys
        dim = self.dim
        bounds = [(np.log(0.03), np.log(30.0))] * dim + [(np.log(0.05), np.log(20.0)),
                                                         (np.log(1e-6), np.log(0.2))]
        starts = [self.theta, np.r_[np.full(dim, np.log(0.4)), 0.0, np.log(1e-3)]]
        rng = rng or np.random.default_rng(0)
        for _ in range(max(0, restarts - 2)):
            starts.append(np.array([rng.uniform(*b) for b in bounds]))
        best = None
        for t0 in starts:
            try:
                res = minimize(self._nll, np.clip(t0, *np.array(bounds).T), args=(X, yn), jac=True,
                               method="L-BFGS-B", bounds=bounds, options={"maxiter": 100})
            except Exception:  # noqa: BLE001
                continue
            if best is None or res.fun < best.fun:
                best = res
        if best is not None:
            self.theta = best.x
        self.condition(X, y)
        return self

    def condition(self, X, y):
        """Posterior on (X, y) with the current hyperparameters."""
        dim = self.dim
        self.ls, self.s2, self.sn2 = (np.exp(self.theta[:dim]), np.exp(self.theta[dim]),
                                      np.exp(self.theta[dim + 1]))
        self.X = X
        yn = (y - self.ym) / self.ys
        K = self._k(X, X, self.ls, self.s2)[0] + (self.sn2 + 1e-8) * np.eye(len(X))
        self.L = np.linalg.cholesky(K)
        self.a = np.linalg.solve(self.L.T, np.linalg.solve(self.L, yn))

    def predict(self, Xs):
        Ks = self._k(Xs, self.X, self.ls, self.s2)[0]
        mu = Ks @ self.a
        v = np.linalg.solve(self.L, Ks.T)
        var = np.maximum(self.s2 - np.sum(v * v, axis=0), 1e-12)
        return mu * self.ys + self.ym, np.sqrt(var) * self.ys


class WEIBO:
    def __init__(self, loop: SpiceLoop, seed: int, batch: int = 8, init: int = 20,
                 pool: int = 10000, local: int = 120, log=print):
        self.loop, self.seed, self.q, self.n_init, self.log = loop, seed, batch, init, log
        self.local = local
        self.rng = np.random.default_rng(seed)
        p = loop.problem
        self.lo, self.hi = p.lo, p.hi
        self.span = np.where(self.hi > self.lo, self.hi - self.lo, 1.0)
        self.cont = ~p.integer
        self.obj = loop.objective
        # the constraints: (metric, lo, hi) -- the objective's own spec included
        self.cons = [(s.metric, s.lo, s.hi) for s in loop.specs]
        # a spec the forward model does not predict (CMRR/PSRR that only mismatch makes finite):
        # checked in SPICE, and given a GP only once SPICE has seen it missed (or not reported)
        self.spice_only = {s.metric for s in loop.specs if s.spice_only}
        self._cons = list(self.cons)
        self.metrics = list(dict.fromkeys([self.obj, *[c[0] for c in self.cons]]))
        self.gps = {m: GP(loop.dim) for m in self.metrics}
        self.X, self.Y, self.feas = np.zeros((0, loop.dim)), {m: np.zeros(0) for m in self.metrics}, np.zeros(0, bool)
        self.V = np.zeros(0)                         # SPICE's total spec violation per point
        self.tabu = np.zeros((0, loop.dim))         # every point sent to SPICE, failed ones too
        t = time.time()
        P = loop.lhs(pool, seed + 1000)
        self.pool = P[loop.realisable(P)]
        self.log(f"  pool: {len(self.pool)} of {pool} LHS points realisable ({time.time() - t:.0f} s)")
        need = max(4 * self.n_init, 100)
        if len(self.pool) < need and loop.surrogate is not None:   # model space only: the model searched
            from analog_sizing.forward.seek import seek   # for buildable designs, as this work's pass 0
            found, st = seek(loop.surrogate, need - len(self.pool), seed + 2000)
            if found is not None:
                self.pool = np.vstack([self.pool, loop.snap(loop.problem.encode(found.points))])
            self.log(f"  pool: a search of the model added {0 if found is None else len(found)} "
                     f"buildable designs ({st})")

    def u(self, X):
        return (X - self.lo) / self.span

    def tr(self, m, y):
        return np.log(np.maximum(y, 1e-30)) if m in LOG_METRICS else y

    def bound(self, m, b):
        return None if b is None else (np.log(b) if m in LOG_METRICS else b)

    def add(self, X, res):
        sim = res["simulated"]
        self.tabu = np.vstack([self.tabu, X[sim]])
        good = sim & (res["status"] == 0) & np.isfinite(
            res["metrics"].get(self.obj, np.full(len(X), np.nan)))
        self.X = np.vstack([self.X, X[good]])
        for m in self.metrics:             # NaN where SPICE did not report it; each GP keeps its finite rows
            self.Y[m] = np.r_[self.Y[m], self.tr(m, res["metrics"].get(m, np.full(len(X), np.nan))[good])]
        self.feas = np.r_[self.feas, res["feasible"][good]]
        self.V = np.r_[self.V, res["violation"][good]]

    def initial(self):
        X0, k = [], 0
        while len(X0) < self.n_init and k < 10:
            P = self.loop.lhs(self.n_init, self.seed + k)
            ok = self.loop.realisable(P)
            self.loop.unrealisable += [{"iteration": 0, "stage": "init-lhs",
                                        **{n: float(v) for n, v in zip(self.loop.problem.names, x)},
                                        "reason": "model cannot size"} for x in P[~ok]]
            X0 += list(P[ok])
            k += 1
        if len(X0) < self.n_init:          # too few from the LHS: the pool's buildable designs
            rng = np.random.default_rng(self.seed)
            take = rng.choice(len(self.pool), min(self.n_init - len(X0), len(self.pool)), replace=False)
            X0 += list(self.pool[take])
        X0 = np.array(X0[:self.n_init])
        return X0

    def acq(self, Xu, gps, best):
        """Weighted EI (or probability of feasibility) at unit-cube points."""
        pf = np.ones(len(Xu))
        for m, lo, hi in self._cons:
            mu, sd = gps[m].predict(Xu)
            lo_, hi_ = self.bound(m, lo), self.bound(m, hi)
            if lo_ is not None:
                pf *= ndtr((mu - lo_) / sd)
            if hi_ is not None:
                pf *= ndtr((hi_ - mu) / sd)
        if not np.isfinite(best):
            return pf
        mu, sd = gps[self.obj].predict(Xu)
        z = (best - mu) / sd
        ei = sd * (z * ndtr(z) + np.exp(-0.5 * z * z) / np.sqrt(2 * np.pi))
        return ei * pf

    def active(self):
        """The constraints given a GP: every modelled spec; a SPICE-only one once missed."""
        act = []
        for m, lo, hi in self.cons:
            if m in self.spice_only:
                y = self.Y[m]
                f = np.isfinite(y)
                lo_, hi_ = self.bound(m, lo), self.bound(m, hi)
                missed = (~f).any() or (lo_ is not None and np.any(y[f] < lo_)) or \
                    (hi_ is not None and np.any(y[f] > hi_))
                if not missed or f.sum() < 5:
                    continue
            act.append((m, lo, hi))
        return act

    def propose(self):
        self._cons = self.active()
        gpm = list(dict.fromkeys([self.obj, *[c[0] for c in self._cons]]))
        Xb, Yb = {}, {}
        for m in gpm:
            f = np.isfinite(self.Y[m])
            Xb[m], Yb[m] = self.X[f].copy(), self.Y[m][f].copy()
            self.gps[m].fit(self.u(Xb[m]), Yb[m], rng=self.rng)
        best = np.min(self.Y[self.obj][self.feas]) if self.feas.any() else np.inf
        # local candidates around the best designs (feasible first, then least infeasible)
        order = (np.argsort(np.where(self.feas, self.Y[self.obj], np.inf))[:5] if self.feas.any()
                 else np.argsort(np.where(np.isfinite(self.V), self.V, 1e30))[:5])
        loc = []
        for i in order:
            Z = self.X[i] + self.rng.normal(0, 0.05, (self.local, self.loop.dim)) * self.span
            loc.append(Z)
        loc = self.loop.snap(np.vstack(loc))
        loc = loc[self.loop.realisable(loc)]
        cand = np.vstack([self.pool, loc])
        picks = []
        cu = self.u(cand)
        dmin = np.full(len(cand), np.inf)          # distance to everything simulated or picked
        for t in self.u(self.tabu):
            dmin = np.minimum(dmin, np.linalg.norm(cu - t, axis=1))
        for j in range(self.q):
            a = self.acq(cu, self.gps, best)
            a = np.where(dmin < 1e-3, -1, a)       # never re-propose a point
            top = np.argsort(-a)[:4]
            x_best, a_best = cand[top[0]], a[top[0]]
            for t in top:                      # multistart L-BFGS-B on the continuous variables
                x0 = cand[t].copy()

                def f(z, x0=x0):
                    x = x0.copy()
                    x[self.cont] = z
                    v = self.acq(self.u(x[None, :]), self.gps, best)[0]
                    return -np.log(max(v, 1e-300))
                bnds = list(zip(self.lo[self.cont], self.hi[self.cont]))
                try:
                    r = minimize(f, x0[self.cont], method="L-BFGS-B", bounds=bnds,
                                 options={"maxiter": 60})
                except Exception:  # noqa: BLE001
                    continue
                x = x0.copy()
                x[self.cont] = r.x
                x = self.loop.snap(x)[0]
                v = self.acq(self.u(x[None, :]), self.gps, best)[0]
                if v > a_best and self.loop.realisable(x[None, :])[0]:
                    x_best, a_best = x, v
            picks.append(x_best[None, :])
            dmin = np.minimum(dmin, np.linalg.norm(cu - self.u(x_best[None, :]), axis=1))
            # kriging believer: the GP means at the pick, as if observed
            xu = self.u(x_best[None, :])
            for m in gpm:
                mu, _ = self.gps[m].predict(xu)
                Xb[m] = np.vstack([Xb[m], x_best[None, :]])
                Yb[m] = np.r_[Yb[m], mu]
                self.gps[m].condition(self.u(Xb[m]), Yb[m])
        return np.vstack(picks)

    def run(self, budget: int):
        loop = self.loop
        X0 = self.initial()
        res = loop.evaluate(X0, 0, "init", budget=budget)
        self.add(loop.snap(X0), res)
        self.log(f"  init: {loop.n_spice} SPICE designs, {int(self.feas.sum())} feasible, "
                 f"best {loop.best_feasible():.4g}  [{time.time() - loop.t0:.0f} s]")
        it = 0
        while loop.n_spice < budget:
            it += 1
            t = time.time()
            X = self.propose()
            tp = time.time() - t
            res = loop.evaluate(X, it, "bo", budget=budget - loop.n_spice)
            self.add(loop.snap(X), res)
            self.log(f"  it {it:3d}: {loop.n_spice:4d} SPICE, {int(res['feasible'].sum())}/{len(X)} feasible, "
                     f"best {loop.best_feasible():.4g}  (propose {tp:.0f} s, GP constraints "
                     f"{len(self._cons)}/{len(self.cons)}) [{time.time() - loop.t0:.0f} s]")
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
    ap.add_argument("--pool", type=int, default=10000, help="global LHS candidates (before the realisability filter)")
    ap.add_argument("--local", type=int, default=120, help="perturbations around each of the 5 best designs, per iteration")
    ap.add_argument("--space", choices=("model", "raw"), default="model",
                    help="model: this work's design vector and sizing step; raw: widths, lengths "
                         "and bias values, nothing from this work (raw_loop.py)")
    a = ap.parse_args()
    if a.space == "raw":
        from raw_loop import RawSpiceLoop
        tag = f"{a.project}_raw-bo_s{a.seed}"
        loop = RawSpiceLoop(a.project, tag)
    else:
        tag = f"{a.project}_bo_s{a.seed}"
        loop = SpiceLoop(a.project, tag)
    print(f"WEIBO on {a.project} ({a.space} space, {loop.dim} variables), seed {a.seed}, "
          f"budget {a.budget} SPICE designs", flush=True)
    bo = WEIBO(loop, a.seed, a.batch, a.init, a.pool, a.local)
    try:
        bo.run(a.budget)
    finally:
        out = Path(__file__).resolve().parent / "results" / tag
        loop.save(out, {"method": "WEIBO (wEI, Matern-5/2 ARD GPs, kriging-believer batch)"
                        + (", raw parameters" if a.space == "raw" else ""),
                        "seed": a.seed, "budget": a.budget, "batch": a.batch, "init": a.init,
                        "pool": a.pool, "local": a.local})
        print(loop.trace(), flush=True)


if __name__ == "__main__":
    main()
