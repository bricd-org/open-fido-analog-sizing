"""Seek: buildable designs where random sampling finds (almost) none.

A generic design space spans every device's whole range. For a small circuit a
fair share of random designs can be built (every width in range, every
transistor saturated, a DC solution); for a large one the shares each group
keeps multiply, and a few thousand random draws can leave none. The calibration
then has nothing to start from.

So when the draws run dry, the model alone (no SPICE) is searched for buildable
designs: differential evolution over the design space's unit cube, minimising how
far each design is from buildable --

* each finger width outside the PDK's limits: decades past the limit,
* each saturated transistor short of its margin: volts short,
* a failed DC solution or a gm/ID above its peak: a fixed step above those,

which is zero exactly when the model can realise the design. Every buildable
design the search meets is kept, and the pass takes a spread of them (farthest
point first). The same score orders the inverse search's unbuildable candidates,
so its search also climbs towards buildable designs instead of wandering a flat
penalty.
"""

from __future__ import annotations

import numpy as np

#: the step a failed solve adds, above any graded violation of a solved design
FAILED = 3.0


def violation(model, ev) -> np.ndarray:
    """How far each design of an Evaluation is from buildable (0: buildable)."""
    n = len(ev)
    v = np.zeros(n)
    lo, hi = model.width_limits
    with np.errstate(all="ignore"):
        for s in ev.sizes.values():
            if "W" not in s:
                continue
            W = np.asarray(s["W"], float)
            wf = W / (np.asarray(s.get("nf", 1.0), float) * np.asarray(s.get("m", 1.0), float))
            v += np.nan_to_num(np.maximum(0.0, np.log10(lo / wf)), nan=0.0, posinf=FAILED)
            v += np.nan_to_num(np.maximum(0.0, np.log10(W / hi)), nan=0.0, posinf=FAILED)
        for cell, dv in ev.devices.items():
            if cell in model.triode or "vds_margin" not in dv:
                continue
            m = np.asarray(dv["vds_margin"], float)
            v += np.nan_to_num(np.maximum(0.0, model.sat_margin - m), nan=0.0, posinf=FAILED)
    for i, r in enumerate(ev.reason):
        if r.startswith("no DC solution") or "above its peak" in r:
            v[i] += FAILED
        elif r == "a metric is undefined":
            v[i] += 1.0
    valid = np.asarray(ev.valid, bool)
    v[valid] = 0.0
    v[~valid & (v <= 0)] = 0.5                    # rejected for a reason the grades miss
    return v


def spread(U: np.ndarray, n: int, seed: int) -> np.ndarray:
    """n rows of U far apart (farthest point first, from a random start)."""
    if len(U) <= n:
        return np.arange(len(U))
    rng = np.random.default_rng(seed)
    chosen = [int(rng.integers(len(U)))]
    dist = np.linalg.norm(U - U[chosen[0]], axis=1)
    while len(chosen) < n:
        i = int(np.argmax(dist))
        chosen.append(i)
        dist = np.minimum(dist, np.linalg.norm(U - U[i], axis=1))
    return np.array(chosen)


def seek(surrogate, n: int, seed: int, *, generations: int = 60, popsize: int = 5):
    """Up to n buildable designs of the surrogate's current space, found by
    searching the model; returns (Evaluation or None, stats)."""
    from scipy.optimize import differential_evolution

    from .flow import _merge

    model = surrogate.model
    space = model.space
    d = 2 * len(space.groups) + len(space.currents)
    target = 3 * n
    found_u, found_ev = [], []
    state = {"evaluated": 0, "found": 0}

    def f(x):
        u = np.clip(np.atleast_2d(x.T), 0.0, 1.0)
        ev = surrogate.predict(space.from_unit(u, model.models))
        state["evaluated"] += len(ev)
        ok = np.asarray(ev.valid, bool)
        if ok.any():
            found_u.append(u[ok])
            found_ev.append(ev.select(ok))
            state["found"] += int(ok.sum())
        return violation(model, ev)

    def enough(*_a, **_k):
        return state["found"] >= target

    res = differential_evolution(f, [(0.0, 1.0)] * d, popsize=popsize, maxiter=generations, seed=seed,
                                 vectorized=True, updating="deferred", polish=False, tol=0, atol=0,
                                 init="latinhypercube", callback=enough)
    stats = {"evaluated": state["evaluated"], "generations": int(res.nit)}
    if not found_u:
        return None, stats | {"found": 0}
    U = np.vstack(found_u)
    ev = found_ev[0]
    for e in found_ev[1:]:
        ev = _merge(ev, e)
    _, distinct = np.unique(np.round(U, 4), axis=0, return_index=True)
    distinct = np.sort(distinct)
    U, ev = U[distinct], ev.select(distinct)
    pick = spread(U, n, seed)
    return ev.select(pick), stats | {"found": int(len(U)), "kept": int(len(pick))}
