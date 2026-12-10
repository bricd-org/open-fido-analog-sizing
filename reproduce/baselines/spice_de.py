"""Differential evolution directly on SPICE, no surrogate (baseline A-ii).

scipy.optimize.differential_evolution with the settings of ``asz inverse``'s own DE stage
(inverse/search.py ``optimise``): a population of 12 per design variable, mutation (0.5, 1.0),
recombination 0.7, the L indices integer, deferred updating, no polish -- started from the
repo's Latin hypercube over the design space (the inverse flow starts from its screen's best,
which needs the surrogate). Each generation is one SPICE batch.

The score is the inverse flow's (search.py ``Problem.fvalue``) with SPICE in place of the
surrogate and no margins:  f = power / reference + 100 * sum of spec violations (each in
units of the metric's tolerance, or 1 % of the bound), 1e6 for a point SPICE failed on, and
1e6 x (1 + how far from buildable) for a point the model cannot size (the inverse search's
grade, forward/seek.py); ``reference`` is the median power of the first generation's SPICE results.

Stops at 3000 SPICE designs, or once the best feasible power has not improved (by more than
0.01 %) for 10 generations.

  python reproduce/baselines/spice_de.py [--project 5t-ota] [--seed 1] [--budget 3000]
Run on the host in the gmid env from the repo root; writes reproduce/baselines/results/.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import differential_evolution

sys.path.insert(0, str(Path(__file__).resolve().parent))
from spice_loop import SpiceLoop  # noqa: E402

PENALTY, INVALID = 100.0, 1e6


class Stop(Exception):
    pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default="5t-ota")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--budget", type=int, default=3000)
    ap.add_argument("--patience", type=int, default=10)
    ap.add_argument("--maxgen", type=int, default=1000)
    a = ap.parse_args()
    tag = f"{a.project}_de_s{a.seed}"
    loop = SpiceLoop(a.project, tag)
    p = loop.problem
    size = 12 * p.dim
    print(f"DE on SPICE: {a.project}, seed {a.seed}, population {size}, budget {a.budget}", flush=True)
    state = {"gen": 0, "ref": None, "best": np.inf, "stale": 0}

    def func(Xt):                          # vectorised: (dim, population)
        X = Xt.T
        if loop.n_spice >= a.budget or state["stale"] >= a.patience:
            raise Stop
        res = loop.evaluate(X, state["gen"], "de", budget=a.budget - loop.n_spice)
        pw = res["metrics"].get(loop.objective, np.full(len(X), np.nan))
        ok = res["simulated"] & (res["status"] == 0) & np.isfinite(pw)
        if state["ref"] is None:
            state["ref"] = float(np.median(pw[ok])) if ok.any() else 1.0
        viol = np.where(np.isfinite(res["violation"]), res["violation"], 0.0)
        # unrealisable: graded by how far from buildable, as the inverse search grades them
        bad = np.where(res["realisable"], INVALID, INVALID * (1.0 + res["unbuilt"]))
        f = np.where(ok, pw / state["ref"] + PENALTY * viol, bad)
        best = loop.best_feasible()
        if np.isfinite(best) and best < state["best"] * (1 - 1e-4):
            state["best"], state["stale"] = best, 0
        elif state["gen"] > 0 and np.isfinite(state["best"]):   # patience starts at the first feasible design
            state["stale"] += 1
        print(f"  gen {state['gen']:3d}: {int(res['simulated'].sum()):3d} SPICE "
              f"({int((~res['realisable']).sum())} unrealisable), {int(res['feasible'].sum())} feasible, "
              f"total {loop.n_spice}, best feasible {best:.4g}, stale {state['stale']}  "
              f"[{time.time() - loop.t0:.0f} s]", flush=True)
        state["gen"] += 1
        return f

    init = np.clip(loop.lhs(size, a.seed), p.lo, p.hi)
    stopped = "converged (maxgen)"
    try:
        differential_evolution(func, list(zip(p.lo, p.hi)), init=init, integrality=p.integer,
                               vectorized=True, updating="deferred", maxiter=a.maxgen, tol=0,
                               atol=0, seed=a.seed, polish=False, mutation=(0.5, 1.0),
                               recombination=0.7)
    except Stop:
        stopped = ("budget" if loop.n_spice >= a.budget
                   else f"no improvement for {a.patience} generations")
    finally:
        out = Path(__file__).resolve().parent / "results" / tag
        loop.save(out, {"method": "differential evolution on SPICE (scipy; repo DE settings)",
                        "seed": a.seed, "budget": a.budget, "population": size,
                        "generations": state["gen"], "stopped": stopped,
                        "reference_power": state["ref"]})
        print(stopped, loop.trace(), flush=True)


if __name__ == "__main__":
    main()
