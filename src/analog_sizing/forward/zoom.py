"""Zoom: narrow a generic design space to the region the specs point to.

With ``forward: zoom:`` in ``project.yaml``, the design space can be the generic
one -- each device's whole lookup-table range, not ranges chosen around a known
design. The first pass samples all of it, as without zoom. After each pass the
project's specs are searched on the surrogate so far, over the whole declared
space (the inverse flow's screen and differential evolution, no SPICE), and the
next pass draws its fresh points only inside a box around what that search found:

``trust`` (the default) -- a trust region: the box is centred on the best design
(the one that meets every spec with its margin at the lowest objective, or the
least violating while none does), ``radius`` of each variable's full span to
either side, shrinking by ``shrink`` after every pass down to ``min_radius``. The
centre moves only when the search finds a design better than the current centre
(re-evaluated on the improved surrogate) by more than ``move``, or the centre no
longer meets the specs: an objective that is flat along some variables has many
near-equal optima, and following each search's pick would move the box every
pass. The calibration points close in on the optimum pass by pass.

``envelope`` -- every design within ``keep`` of the best objective, padded by
``pad`` of each span. Near-optimal designs can differ widely in variables the
objective does not see, so this box stays wide in those.

The tolerance is then reached, and stated, where the inverse search works, and
the inverse flow searches that region.

Each pass locates again on the improved surrogate, over the whole space, so the
region follows the optimum: a region the coarse surrogate placed wrongly is
corrected by the points drawn in it, and the next search moves away (a trust
region). The price is that the forward model becomes specific to the project's
specs; a test campaign over other spec sets would need its own region.

    forward:
      zoom: {screen: 2000, generations: 20, region: trust, radius: 0.25, shrink: 0.6}
"""

from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np

from .model import DesignSpace


@dataclass
class ZoomSettings:
    screen: int = 2000          # the locate search's screen
    generations: int = 20       # ... and its differential-evolution generations
    region: str = "trust"       # "trust": a shrinking box around the best design; "envelope"
    radius: float = 0.25        # trust: half-width after the first pass, a fraction of each span
    shrink: float = 0.6         # trust: the radius's factor per further pass
    min_radius: float = 0.05    # trust: ... and its floor
    move: float = 0.01          # trust: the centre moves for an objective better by more than this
    keep: float = 0.2           # envelope: near-optimal, objective within this fraction of the best
    pad: float = 0.1            # envelope: padding each side, a fraction of each variable's full span
    min_designs: int = 8        # envelope: the box spans at least this many designs
    ignore: tuple = ()          # SPICE-only metrics zoom does not learn (still checked in SPICE)
    buildable: int = 120        # the search's screen holds at least this many buildable designs: on a
                                # sparse generic space, the last zoom's best, then the buildability search's


def settings(cfg) -> ZoomSettings | None:
    """``forward.zoom`` as settings: None when absent or false; ``true`` or a
    mapping turns it on."""
    if not cfg:
        return None
    if cfg is True:
        return ZoomSettings()
    known = ZoomSettings.__dataclass_fields__
    unknown = set(cfg) - set(known)
    if unknown:
        raise ValueError(f"forward.zoom: unknown keys {sorted(unknown)} (known: {sorted(known)})")
    st = ZoomSettings(**{k: type(getattr(ZoomSettings, k))(v) for k, v in cfg.items()})
    if st.region not in ("trust", "envelope"):
        raise ValueError(f"forward.zoom: region {st.region!r} is not trust or envelope")
    return st


def locate(project: str, surrogate, tolerance: dict, st: ZoomSettings, seed: int, step: int = 0,
           previous=None, learn: dict | None = None, carried=None) -> dict:
    """Search the project's specs on ``surrogate`` over its model's current space
    (the whole declared one) and return the box -- in the search's coordinates --
    the next pass draws in (``step``: the zooms before this one; ``previous``: the
    trust region's current centre), with what the search found.

    ``learn``: the calibration's SPICE values of the SPICE-only metrics so far
    ({"points", "values", "active"}). Each is fitted (:mod:`..inverse.learned`); one the
    best design on the modelled specs is predicted to miss joins ``active``, and the
    search runs again under every active one, so the region holds designs that meet
    them too. ``found["learned"]`` lists the active ones (they stay active).

    A random screen of a generic space can hold almost nothing buildable, and the
    search would then find no design that meets the specs. Short of ``st.buildable``
    realisable designs, the screen takes ``carried`` (the last zoom's ``found["carry"]``:
    its best buildable designs), then what the buildability search finds on the model
    (:func:`..inverse.search.screen`); ``found["topup"]`` says how many of each."""
    from ..inverse.flow import InverseFlow
    from ..inverse.learned import fit_spice_only
    from ..inverse.search import distinct_best

    model = surrogate.model
    saved = (list(model.metrics), dict(model.testbench_of), list(model.derived))
    active = set((learn or {}).get("active") or ())
    added = []
    try:
        inv = InverseFlow(project, surrogate=surrogate, forward={"tolerance": tolerance},
                          log=lambda *a, **k: None)

        def fitted(problem, which):
            return fit_spice_only(problem, inv.specs, learn["points"], learn["values"], which) if learn else []

        def search(which):
            problem = inv.search(st.screen, st.generations, seed,
                                 learned=lambda p: fitted(p, which) if which else [],
                                 buildable=st.buildable, carried=carried)
            return problem, len(problem.history.arrays()[1])

        problem, searched = search(active)
        if learn:
            # the best design on what is searched so far: would it meet each SPICE-only spec?
            X_s, obj_s, viol_s, valid_s, _, _ = problem.history.arrays()
            ok = valid_s & (viol_s == 0)
            if ok.any():
                best_x = X_s[np.flatnonzero(ok)[np.argmin(obj_s[ok])]][None, :]
                for L in fitted(problem, None):
                    if L.spec.metric not in active and L.spec.metric not in st.ignore and L.violation(best_x, 0.0)[0] > 0:
                        added.append(L.spec.metric)
            if added:
                active |= set(added)
                problem, searched = search(active)
        if st.region == "trust" and previous is not None:
            # the current centre, scored on this surrogate (while the search's metrics are set)
            problem.score(np.asarray(previous, float)[None, :], "centre")
    finally:                                   # the search's extra metrics are not the forward's
        model.metrics[:], model.derived[:] = saved[0], saved[2]
        model.testbench_of.clear()
        model.testbench_of.update(saved[1])
    X_all, obj_all, viol_all, valid_all, _, _ = problem.history.arrays()
    X, obj, viol, valid = X_all[:searched], obj_all[:searched], viol_all[:searched], valid_all[:searched]
    feasible = valid & (viol == 0)
    # the best distinct buildable designs, for the next zoom's screen
    ok = np.flatnonzero(valid)
    order = ok[np.argsort(problem.fvalue(obj, viol, valid)[ok], kind="stable")]
    _, first = np.unique(X[order], axis=0, return_index=True)
    carry = X[order[np.sort(first)][:st.buildable]]
    span = problem.hi - problem.lo
    if feasible.any():
        best = float(obj[feasible].min())
        centre = X[np.flatnonzero(feasible)[np.argmin(obj[feasible])]]
        near = feasible & (obj <= best + st.keep * abs(best))
        if near.sum() < st.min_designs:        # too few: the best feasible ones
            near = np.zeros(len(obj), bool)
            near[np.flatnonzero(feasible)[np.argsort(obj[feasible])][:st.min_designs]] = True
    else:                                      # none meets the specs: the least violating
        best = float("nan")
        idx, _ = distinct_best(problem, st.min_designs)
        # (the current centre, scored after the search, can be the least violating one)
        centre = X_all[idx[0]]
        near = np.zeros(len(obj), bool)
        near[idx[idx < searched]] = True
    moved = True
    if st.region == "trust" and previous is not None and len(obj_all) > searched:
        # the current centre is kept unless the search beat it by more than ``move`` (or it
        # no longer meets the specs on this surrogate)
        oc, vc, okc = obj_all[-1], viol_all[-1], valid_all[-1]
        if okc and vc == 0:
            gain = (oc - best) / max(abs(oc), 1e-30) if np.isfinite(best) else -np.inf
            if gain <= st.move:
                centre, best, moved = X_all[-1], float(oc), False
    if st.region == "trust":                   # a box around the best design, shrinking pass by pass
        radius = max(st.radius * st.shrink ** step, st.min_radius)
        half = radius * span
        half[problem.integer] = np.maximum(np.ceil(half[problem.integer]), 1)   # at least one table length
        lo = np.maximum(problem.lo, centre - half)
        hi = np.minimum(problem.hi, centre + half)
        near = np.zeros(len(obj), bool)
        near[:] = np.all((X >= lo) & (X <= hi), axis=1) & feasible
    else:                                      # the envelope of the near-optimal designs, padded
        radius = float("nan")
        pts = X[near] if near.any() else np.asarray(centre, float)[None, :]
        lo, hi = pts.min(axis=0), pts.max(axis=0)
        pad = st.pad * span
        pad[problem.integer] = np.maximum(np.ceil(pad[problem.integer]), 1)   # at least one table length
        lo = np.maximum(problem.lo, lo - pad)
        hi = np.minimum(problem.hi, hi + pad)
    lo[problem.integer], hi[problem.integer] = np.floor(lo[problem.integer]), np.ceil(hi[problem.integer])
    return {"problem": problem, "lo": lo, "hi": hi, "objective": problem.objective.what,
            "best": best, "designs": int(len(obj)), "feasible": int(feasible.sum()),
            "kept": int(near.sum()), "radius": radius, "centre": np.asarray(centre, float), "moved": moved,
            "learned": sorted(active), "added": added, "carry": carry, "topup": problem.topup,
            "fraction": float(np.mean(np.where(span > 0, (hi - lo) / np.where(span > 0, span, 1), 1.0)))}


def narrowed(space: DesignSpace, found: dict) -> DesignSpace:
    """The design space ``found``'s box spans: the same groups and variables,
    each range cut to the box."""
    problem = found["problem"]
    ends = problem.decode(np.vstack([found["lo"], found["hi"]]))
    rng = {n: (float(min(v)), float(max(v))) for n, v in ends.items()}
    groups = [replace(g, gm_id=rng[g.var], L=rng[f"{g.name}.L"]) for g in space.groups]
    currents = [replace(c, lo=rng[c.name][0], hi=rng[c.name][1]) for c in space.currents]
    return DesignSpace(groups, currents)


def describe(space: DesignSpace) -> str:
    """One line per variable: its range in display units."""
    parts = []
    for name in space.names:
        f, unit, _ = space.scale(name)
        if name.endswith(".L"):
            g = next(g for g in space.groups if f"{g.name}.L" == name)
            lo, hi = g.L
        elif name.endswith((".gm_id", ".id_w")):
            g = next(g for g in space.groups if g.var == name)
            lo, hi = g.gm_id
        else:
            c = next(c for c in space.currents if c.name == name)
            lo, hi = c.lo, c.hi
        parts.append(f"{name} {lo * f:.3g}–{hi * f:.3g}{(' ' + unit) if unit else ''}")
    return ", ".join(parts)
