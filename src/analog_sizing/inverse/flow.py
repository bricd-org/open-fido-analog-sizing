"""The inverse flow: specs in, transistor sizes out.

    asz inverse 5t-ota-zoom

1. **Specs and margins.** ``project.yaml``'s ``specs:``, each moved inside by a
   margin -- by default the forward flow's tolerance for that metric, the error
   the surrogate keeps on fresh points -- so a design that meets the moved spec
   on the surrogate meets the real one in SPICE.
2. **Search the surrogate** (:mod:`.search`): a screen over the whole design
   space, then differential evolution from its best points, minimising the
   objective (``inverse.objective``, power by default).
3. **Check in SPICE** the best few *distinct* designs, on the project's own
   testbenches -- every spec, including those on metrics the forward model does
   not predict (``spice_only``: searched blind, checked here).
4. **Re-anchor if none passes**: every spec SPICE missed gets its margin widened
   by the typical shortfall SPICE measured over the candidates (their median), and
   the search continues from where it was -- a local output space mapping, at
   most ``max_rounds`` times.
4b. **Learn the SPICE-only specs** if a candidate meets every modelled spec and
   misses only SPICE-only ones (no margin can move for those): check a ladder of
   designs at rising cost, fit each missed metric on every design SPICE has checked
   (:mod:`.learned`), search the surrogate under it, and check again -- keeping the
   cheapest design that meets every spec in SPICE.
5. **Confirm** the chosen design through the framework -- the sized schematic,
   every testbench, the plots -- into ``results/inverse/``.
"""

from __future__ import annotations

import csv
import json
import shutil
import time
from pathlib import Path

import numpy as np

from ..connector import TopologyConfig
from ..fsutil import write_text
from ..workflow import PROJECT_FILE, Design
from ..forward.flow import load_surrogate, metric_kind
from ..forward.model import DERIVED, EXACT
from ..forward.circuit import rppd_length
from ..forward.calibrate import at_corner_key
from ..forward.spice import SpiceBatch, split_width, supply_probe
from ..forward.circuit import mim_side, xhigh_po_length
from .search import (PRIORS, Objective, Problem, Spec, distinct_best, needed_margin, optimise, screen, worst_met,
                     worst_violation)

DEFAULT_MARGIN = {"abs": 0.0, "rel": 0.02}     # for a metric the forward flow has no tolerance for



def _at(metrics: dict, metric: str, corner: str, i: int) -> float:
    """One point's value of ``metric`` at a non-reference corner (NaN if absent)."""
    v = metrics.get(at_corner_key(metric, corner))
    return float(np.asarray(v)[i]) if v is not None else float("nan")


def drawing_sizes(d, sizes: dict) -> dict:
    """A design's sizes (the model's: total W, L, nf, m; a resistor's value) as the
    schematic of Design ``d`` takes them: each transistor in its PDK's attribute
    names and units, drawn as the finger plan has it; a PDK resistor as its length."""
    sizes = {cell: dict(p) for cell, p in sizes.items()}
    for cell, p in list(sizes.items()):    # W is the total: drawn as the finger plan has it
        if "W" in p:
            nf, m = p.get("nf"), p.get("m")
            if nf is None:                 # (a model from before the plan: split as the bins need)
                _, m = split_width(p["W"])
            sizes[cell] = d.pdk.schematic_sizes(p["W"], p["L"], nf, m)
    for cell, p in list(sizes.items()):    # a resistor's value is its length in the drawing
        inst = next((x for x in d.schematic.devices if x.name == cell), None)
        model = str(inst.get("model") or "") if inst is not None else ""
        if "value" in p and model.startswith("res_xhigh_po"):
            sizes[cell] = {"L": round(xhigh_po_length(model, p["value"]), 3)}
        elif "value" in p and model == "rppd":
            kv = {k: str(inst.get(k)) for k in ("w", "b", "m") if inst.get(k) is not None}
            sizes[cell] = {"l": f"{rppd_length(kv, p['value']):.6g}"}
        elif "value" in p and model.startswith("cap_mim_m3"):
            side = round(mim_side(p["value"]), 3)
            sizes[cell] = {"W": side, "L": side}
    return sizes

class InverseFlow:
    """One spec set, sized. By default the project's own ``specs:`` and
    ``inverse.objective``; a test campaign (:mod:`.campaign`) passes its own,
    with a surrogate loaded once and an output folder per case."""

    def __init__(self, project: str, *, log=print, specs: dict | None = None,
                 objective: str | None = None, surrogate=None, out: Path | None = None,
                 forward: dict | None = None):
        self.design = Design(project)
        self.log = log
        raw = TopologyConfig.raw(self.design.folder / PROJECT_FILE)
        self.cfg = dict(raw.get("inverse") or {})
        specs = (raw.get("specs") or {}) if specs is None else specs
        if not specs:
            raise ValueError(f"{PROJECT_FILE} has no 'specs:' -- nothing to size for")
        #: the forward calibration's SPICE values of SPICE-only metrics, at its design
        #: points ({"points": columns, "values": {metric: values}}), and the SPICE-only
        #: specs its zoom learned (``zoom_learned``): those are searched under from the start
        self.calibration, self.zoom_learned = None, set()
        if forward is None:                    # a forward flow mid-run passes its own (zoom)
            path = self.design.results_dir / "forward" / "surrogate.json"
            if not path.is_file():
                raise ValueError(f"no forward model for {project} yet -- run `asz forward {project}` first")
            forward = json.loads(path.read_text(encoding="utf-8"))
            self.zoom_learned = set(forward.get("zoom_learned") or [])
            self.calibration = self._calibration_data(path.parent / "samples.csv")
        self.forward = forward
        self.surrogate = surrogate or load_surrogate(project)
        self.objective = Objective(objective or str((self.cfg.get("objective") or {}).get("minimize", "power_uw")))
        model = self.surrogate.model
        if self.objective.what != "area":
            model.require([self.objective.what])
        # a spec on a metric the forward flow modelled (or the model derives) is
        # searched; one only a testbench reports is checked in SPICE alone
        reported = set().union(*(set(c.reports) for c in model.decks.values()))
        modelled = set(model.metrics) | set(DERIVED)
        for m in specs:
            if m not in modelled and m not in reported:
                raise ValueError(f"spec {m!r}: no testbench reports it, and the model cannot derive it")
        model.require([m for m in specs if m in modelled])
        self.specs = [self._spec(m, b, spice_only=m not in modelled) for m, b in specs.items()]
        self.searched = [s for s in self.specs if not s.spice_only]
        self.out = Path(out) if out else self.design.results_dir / "inverse"
        #: differential evolution's population (None: 12 per design variable)
        self.population = int(self.cfg["population"]) if self.cfg.get("population") else None

    @staticmethod
    def _calibration_data(samples: Path) -> dict | None:
        """samples.csv's design points and its SPICE values of every ``spice.<metric>``
        column (None without the file)."""
        if not samples.is_file():
            return None
        with open(samples, newline="") as f:
            rows = list(csv.DictReader(f))
        if not rows:
            return None

        def num(v):
            try:
                return float(v)
            except (TypeError, ValueError):
                return float("nan")
        cols = {k: np.array([num(r[k]) for r in rows]) for k in rows[0] if "." not in k or not
                k.startswith(("spice.", "surrogate.", "devices.", "tables."))}
        values = {k[len("spice."):]: np.array([num(r[k]) for r in rows]) for k in rows[0]
                  if k.startswith("spice.") and "@" not in k}
        return {"points": cols, "values": values}

    def _learned_from_calibration(self, problem: Problem, which) -> list:
        """The SPICE-only specs in ``which``, fitted on the forward calibration's points."""
        from .learned import fit_spice_only
        if not self.calibration or not which:
            return []
        return fit_spice_only(problem, self.specs, self.calibration["points"], self.calibration["values"], which)

    def _spec(self, metric: str, bound: dict, spice_only: bool = False) -> Spec:
        tol = (self.forward.get("tolerance") or {}).get(metric)
        kind = tol["kind"] if tol else metric_kind(metric, None)
        setting = self.cfg.get("margin", "tolerance")
        where = tuple((m, b.get("min"), b.get("max")) for m, b in (bound.get("learn_where") or {}).items())
        source, at = bound.get("learn_from") or "", ()
        if isinstance(source, dict):           # {name: {setting: value, ...}}
            (source, given), = source.items()
            at = tuple(sorted((k, tuple(v) if isinstance(v, list) else v) for k, v in given.items()))
        if source and source not in PRIORS:
            raise ValueError(f"spec {metric!r}: learn_from {source!r} is not one of {', '.join(PRIORS)}")
        if isinstance(setting, dict) and metric in setting:
            text = str(setting[metric]).strip()
            margin = float(text.rstrip("% ")) / 100 if text.endswith("%") else float(text)
            kind = "rel" if text.endswith("%") else "abs"
        elif tol and kind == "mix":            # the larger of value % of the bound and the floor
            b = bound.get("min") if bound.get("min") is not None else bound.get("max")
            margin = max(tol["value"] / 100 * abs(b or 0.0), tol.get("floor") or 0.0)
            kind = "abs"
            return Spec(metric, bound.get("min"), bound.get("max"), kind, 0.0 if spice_only else margin,
                        margin or 1.0, spice_only, where, source, at)
        elif tol:
            margin = tol["value"] / 100 if kind == "rel" else tol["value"]
        elif metric in EXACT:                  # geometry: the model has no error to allow for
            margin = 0.0
        else:
            margin = DEFAULT_MARGIN[kind]
        scale = tol["value"] if (tol and kind == "abs") else 1.0
        return Spec(metric, bound.get("min"), bound.get("max"), kind, 0.0 if spice_only else margin,
                    scale, spice_only, where, source, at)

    # ------------------------------------------------------------------
    def settings(self, screen_n=None, generations=None, candidates=None, rounds=None) -> dict:
        cfg = self.cfg
        return {"screen_n": screen_n or int(cfg.get("screen", 2000)),
                "generations": generations or int(cfg.get("generations", 40)),
                "k": candidates or int(cfg.get("candidates", 4)),
                "rounds": rounds or int(cfg.get("max_rounds", 3)),
                "seed": int(cfg.get("seed", 1))}

    def run(self, *, screen_n=None, generations=None, candidates=None, rounds=None, jobs=None) -> Path:
        st = self.settings(screen_n, generations, candidates, rounds)
        if self.out.exists():
            shutil.rmtree(self.out)
        self.out.mkdir(parents=True)
        t0 = time.time()
        problem = self.search(st["screen_n"], st["generations"], st["seed"])
        res = self.check(problem, st["k"], st["rounds"], st["generations"], st["seed"], jobs)
        ev, i, sp = res["chosen"]
        final = self._confirm(ev, i)
        doc = self._save(problem, ev, i, sp, final, res["rounds"], res["checked"], time.time() - t0)
        from .report import write_report
        write_report(self, problem, doc)
        if self._others():
            self._corner_report(doc)
        self.log(f"\ndesign  : {self.out / 'design.json'}")
        self.log(f"schematic: {final['schematic']}")
        self.log(f"report  : {self.out / 'report.md'}")
        return self.out / "design.json"

    def search(self, screen_n: int, generations: int, seed: int, cache: dict | None = None,
               learned=None, buildable: int = 0, carried=None) -> Problem:
        """The specs, the screen (or a precomputed one) and differential evolution,
        all on the surrogate. ``learned(problem)`` gives SPICE-only specs to search under
        (:mod:`.learned`); by default those the forward zoom learned, from its calibration.
        ``buildable``, ``carried``: the screen's top-up on a sparse space (:func:`.search.screen`)."""
        self.log(f"inverse design: {self.design.name}  ({self.design.cell}) -- minimise "
                 f"{self.objective.what}")
        for sp in self.specs:
            lo, hi = sp.target()
            tgt = " and ".join(([f"≥ {lo:.4g}"] if lo is not None else []) + ([f"≤ {hi:.4g}"] if hi is not None else []))
            self.log(f"  {sp.metric:16s} spec {sp.describe():14s} "
                     + ("not modelled -- checked in SPICE only" if sp.spice_only else f"designed to {tgt}"))
        problem = Problem(self.surrogate, self.searched, self.objective)
        problem.track(self.specs)
        fitted = learned(problem) if learned else self._learned_from_calibration(problem, self.zoom_learned)
        if fitted:
            problem.extra = [lambda X, L=L: L.violation(X, 1.0) for L in fitted]
            self.log("  learned from the forward calibration (its zoom found them binding), searched with "
                     "one standard deviation to spare: "
                     + ", ".join(f"{L.spec.metric} ({L.n} points)" for L in fitted))
        X0, f0 = screen(problem, screen_n, seed, self.log, cache=cache, buildable=buildable, carried=carried)
        optimise(problem, X0, f0, generations, seed, self.log, size=self.population)
        return problem

    def check(self, problem: Problem, k: int, rounds: int, generations: int, seed: int, jobs=None) -> dict:
        """The SPICE check: the best distinct designs, round by round, re-anchoring
        on a miss. Returns the chosen ``(ev, index, spice)``, the rounds, and every
        candidate checked."""
        model = self.surrogate.model
        batch = SpiceBatch(self.design.results_dir / "forward" / "model", self.out / "spice",
                           f"{self.design.cell}_sized", model.decks, model.bias_tb, self.design.container,
                           corner=model.corners[0])
        others = list(getattr(self.surrogate, "corners", [model.corners[0]]))[1:]
        if model.derived:
            _, name, node = model.supply
            batch.inject = {model.bias_tb: supply_probe(name, node, model.derived)}

        log_rounds, checked, chosen = [], [], None
        seen_X, seen_sp = [], []               # every design SPICE checked: its vector, its results

        def run(X, r, feasible=True, stage=None):
            """One SPICE round on the designs ``X``: every corner, every spec, recorded."""
            ev = self.surrogate.predict(problem.decode(X))
            tag = f"round-{r}"
            sp = batch.run(ev, tag, jobs)
            # every other corner: the same sizes, SPICE at that corner, merged in as
            # <metric>@<corner>; a point SPICE failed at any corner counts as failed
            for c in others:
                spc = batch.run(self.surrogate.at(ev, c), f"{tag}@{c}", jobs, corner=c)
                for key, v in spc.items():
                    if key == "spice_status":
                        sp["spice_status"] = np.maximum(sp.get("spice_status", np.zeros(len(ev), int)), v)
                    else:
                        sp[at_corner_key(key, c)] = v
            ok_spice = sp.get("spice_status", np.zeros(len(ev), int)) == 0
            passes = np.ones(len(ev), bool) & ok_spice
            per_spec = {}
            for s in self.specs:
                per_spec[s.metric] = worst_met(s, sp, len(ev))       # at every corner
                passes &= per_spec[s.metric]
            obj_pred = self.objective(ev, model)
            obj_spice = (np.asarray(sp.get(self.objective.what, obj_pred), float)
                         if self.objective.what != "area" else obj_pred)
            for i in range(len(ev)):
                checked.append(self._record(r, i, ev, sp, obj_pred, obj_spice, per_spec, passes, problem))
            entry = {"round": r, "candidates": int(len(ev)), "feasible_on_surrogate": feasible,
                     "passed_in_spice": int(passes.sum()),
                     "margins": {s.metric: s.margin for s in self.specs}}
            if stage:
                entry["stage"] = stage
            log_rounds.append(entry)
            seen_X.append(np.atleast_2d(X)); seen_sp.append(sp)
            what = {"ladder": "designs at rising cost", "learned": "designs searched under the learned specs"}
            self.log(f"\nround {r}: {len(ev)} {what.get(stage, 'distinct designs')} checked in SPICE -- "
                     f"{int(passes.sum())} meet every spec")
            for i in range(len(ev)):
                misses = [s.metric for s in self.specs if not per_spec[s.metric][i]]
                self.log(f"  #{i}: {self.objective.what} {obj_spice[i]:.4g}  "
                         + ("meets all" if passes[i] else "misses " + ", ".join(misses)))
            return ev, sp, passes, per_spec, ok_spice, obj_spice

        for r in range(rounds):
            if r == 0:
                idx, feasible = distinct_best(problem, k)
            else:
                # the margins have moved since the history was scored: re-score every design
                # under them, and keep away from the designs SPICE has already checked
                X_all, obj, _, valid, _, seen = problem.history.arrays()
                viol = np.sum([worst_violation(s, seen, len(obj)) for s in self.searched], axis=0)
                for extra in problem.extra:
                    viol = viol + extra(X_all)
                idx, feasible = distinct_best(problem, k, viol=viol, avoid=np.vstack(seen_X))
                if not len(idx):
                    self.log("  the surrogate finds no design SPICE has not checked that meets every "
                             "spec with its widened margin -- taking the closest SPICE came")
                    chosen = (ev, self._closest(ev, sp), sp)
                    break
            ev, sp, passes, per_spec, ok_spice, obj_spice = run(problem.history.arrays()[0][idx], r, feasible)
            if passes.any():
                best = np.flatnonzero(passes)[np.argmin(obj_spice[passes])]
                chosen = (ev, int(best), sp)
                break
            if not feasible:
                self.log("  the surrogate finds no design that meets every spec with its margin -- "
                         "the specs may be out of this design space's reach")
                chosen = (ev, self._closest(ev, sp), sp)
                break
            modelled = np.all([per_spec[s.metric] for s in self.searched], axis=0) & ok_spice \
                if self.searched else ok_spice
            if modelled.any():
                # a candidate meets every spec the model predicts and misses only
                # SPICE-only ones: no margin can move for those, so the flow learns
                # them from its SPICE checks and searches under them
                rows = np.flatnonzero(modelled)
                closest = (ev, int(rows[self._closest(ev.select(rows), {k: v[rows] for k, v in sp.items()})]), sp)
                if not self.cfg.get("learn_spice_only", True):
                    self.log("  only SPICE-only specs were missed by the candidates that meet the "
                             "modelled ones -- the search cannot act on them; taking the closest of those")
                    chosen = closest
                    break
                chosen = self._learn(problem, run, seen_X, seen_sp, r + 1, k, generations, seed, closest)
                break
            # re-anchor: widen each missed spec's margin by what SPICE fell short --
            # the typical shortfall over the candidates (their median, a met spec
            # counting as none), so one far-off candidate does not move the margin
            # for the rest; a SPICE-only spec has no margin to widen. A candidate the
            # surrogate put beyond its margin fell short by less than the surrogate's
            # error, so the margin is widened at least to that error: the typical gap
            # between the surrogate and SPICE at each candidate's worst corner
            for s in self.specs:
                miss = worst_violation(s, sp, len(ev), with_margin=False)     # the worst corner's
                if s.spice_only:
                    if np.any(miss > 0):
                        self.log(f"  {s.metric}: missed in SPICE, and not modelled -- nothing to re-anchor")
                    continue
                short = np.maximum(np.nan_to_num(miss[ok_spice], nan=0.0, posinf=0.0), 0.0)
                typical = float(np.median(short)) if short.size else 0.0
                if typical > 0:
                    to_units = s.unit_scale if s.kind == "abs" else 0.01
                    step = typical * to_units + (0.25 * s.unit_scale if s.kind == "abs" else 0.005)
                    need = needed_margin(s, ev.metrics, sp)[ok_spice]
                    need = float(np.median(np.maximum(np.nan_to_num(need, nan=0.0, posinf=0.0), 0.0))) \
                        if need.size else 0.0
                    wide = max(s.margin + step, need + (0.25 * s.unit_scale if s.kind == "abs" else 0.005))
                    self.log(f"  re-anchor: {s.metric} margin += {wide - s.margin:.4g} "
                             f"({'units' if s.kind == 'abs' else 'fraction'}) -> {wide:.4g}"
                             + (f" (the surrogate's error at the candidates; SPICE's shortfall "
                                f"alone gives {step:.4g})" if wide > s.margin + step else ""))
                    s.margin = wide
            X_all, obj, _, valid, _, seen = problem.history.arrays()
            viol = np.sum([worst_violation(s, seen, len(obj)) for s in self.searched], axis=0)   # new margins
            for extra in problem.extra:        # the SPICE-only specs the forward zoom learned
                viol = viol + extra(X_all)
            optimise(problem, X_all, problem.fvalue(obj, viol, valid), max(10, generations // 2),
                     seed + r + 1, self.log, size=self.population)
        else:                                  # no round passed: the closest SPICE came
            chosen = (ev, self._closest(ev, sp), sp)
        return {"chosen": chosen, "rounds": log_rounds, "checked": checked}

    def _learn(self, problem: Problem, run, seen_X: list, seen_sp: list, r: int, k: int,
               generations: int, seed: int, closest: tuple) -> tuple:
        """The SPICE-only specs the candidates missed, learned from every design SPICE
        has checked (:mod:`.learned`). First a ladder of designs inside every modelled
        spec at rising cost, so the data spans what a design pays; then rounds that
        fit the missed specs, search the surrogate under them, and check the best in
        SPICE, until one meets every spec and ``learn_patience`` rounds find none
        cheaper (or ``learn_rounds`` are spent). Returns the cheapest design that met
        every spec in SPICE, or ``closest`` if none did."""
        from .learned import LADDER, LearnedMetric, ladder, learnable, worst_value
        blind = [s for s in self.specs if s.spice_only]
        n_rounds = int(self.cfg.get("learn_rounds", 6))
        patience = int(self.cfg.get("learn_patience", 2))
        self.log("  only SPICE-only specs were missed by the candidates that meet the modelled ones -- "
                 "learning them from the designs SPICE checks")
        best = None                            # (objective in SPICE, ev, index, spice)

        def consider(out) -> bool:
            nonlocal best
            ev, sp, passes, _, _, obj_spice = out
            if not passes.any():
                return False
            i = int(np.flatnonzero(passes)[np.argmin(obj_spice[passes])])
            if best is None or obj_spice[i] < best[0]:
                best = (float(obj_spice[i]), ev, i, sp)
                return True
            return False

        def modelled():
            X_all, obj, _, valid, _, seen = problem.history.arrays()
            v = (np.sum([worst_violation(s, seen, len(obj)) for s in self.searched], axis=0)
                 if self.searched else np.zeros(len(obj)))
            return X_all, obj, valid, v

        # the forward calibration's SPICE values of these metrics, where it simulated them
        cal_X, cal_y = None, {}
        if self.calibration:
            try:
                cal_X = problem.encode(self.calibration["points"])
            except KeyError:
                cal_X = None
        if cal_X is not None:
            vals = self.calibration["values"]
            cal_y = {s.metric: np.where(learnable(s, vals, len(cal_X)),
                                        np.asarray(vals.get(s.metric, np.full(len(cal_X), np.nan)), float), np.nan)
                     for s in blind}
        enough = cal_X is not None and all(np.sum(np.isfinite(cal_y[s.metric])) >= 20 for s in blind)
        if enough:
            self.log(f"  the forward calibration simulated them at {len(cal_X)} points: learning from those "
                     "and the checks")

        # 1 . a ladder: designs inside every modelled spec, at rising cost (unless the
        #     calibration already spans the region with these metrics)
        X_all, obj, valid, vm = modelled()
        feas = valid & (vm == 0)
        if feas.any() and not enough:
            t = time.time()
            Xl = ladder(problem, modelled, float(np.min(obj[feas])), avoid=np.vstack(seen_X), seed=seed + r,
                        generations=int(self.cfg.get("ladder_generations", 12)))
            self.log(f"  ladder: {len(Xl)} designs inside every modelled spec, at {LADDER[0]:g} to "
                     f"{LADDER[-1]:g} times the cheapest one's {self.objective.what} ({time.time() - t:.0f} s)")
            if len(Xl):
                consider(run(Xl, r, stage="ladder"))
                r += 1
        # 2 . learn, search under what was learned, check
        stale = 0
        for _ in range(n_rounds):
            Xs = np.vstack(seen_X)
            Xt = Xs if cal_X is None else np.vstack([Xs, cal_X])
            learned = []
            for s in blind:
                y = np.concatenate([worst_value(s, sp, len(x)) for x, sp in zip(seen_X, seen_sp)])
                if np.all(s.met(y[np.isfinite(y)])) and s.metric not in self.zoom_learned:
                    continue                   # never missed in a check: nothing to steer
                y = np.where(np.concatenate([learnable(s, sp, len(x)) for x, sp in zip(seen_X, seen_sp)]), y, np.nan)
                if cal_X is not None:
                    y = np.concatenate([y, cal_y[s.metric]])
                learned.append(LearnedMetric(s, problem.lo, problem.hi, problem.prior(s)).fit(Xt, y))
            if not learned:
                break
            self.log(f"  learned from {len(Xs)} designs checked in SPICE"
                     + (f" and {len(cal_X)} calibration points" if cal_X is not None else "") + ": "
                     + ", ".join(f"{L.spec.metric} ({'log, ' if L.log else ''}length {L.ell:g})" for L in learned))
            problem.extra = [lambda X, L=L: L.violation(X, 1.0) for L in learned]
            X_all, obj, valid, vm = modelled()
            vl = vm + np.sum([L.violation(X_all, 1.0) for L in learned], axis=0)
            optimise(problem, X_all, problem.fvalue(obj, vl, valid), max(10, generations // 2),
                     seed + r + 1, self.log, size=self.population)
            X_all, obj, valid, vm = modelled()
            picks = np.zeros(0, int)
            for z in (1.0, 0.0):               # a standard deviation to spare; the mean if that leaves none
                vl = vm + np.sum([L.violation(X_all, z) for L in learned], axis=0)
                picks, _ = distinct_best(problem, k, viol=vl, avoid=Xs, below=best[0] if best else None)
                if len(picks):
                    break
            if not len(picks):
                self.log("  the learned specs leave no new design"
                         + (" cheaper than the best so far" if best else " to check"))
                break
            pred = {L.spec.metric: L.value(X_all[picks])[0] for L in learned}
            out = run(X_all[picks], r, stage="learned")
            r += 1
            for L in learned:
                got = worst_value(L.spec, out[1], len(picks))
                self.log(f"  {L.spec.metric}: learned " + ", ".join(f"{v:.3g}" for v in pred[L.spec.metric])
                         + "  SPICE " + ", ".join(f"{v:.3g}" for v in got))
            if consider(out):
                stale = 0
            elif best is not None:
                stale += 1
            if best is not None and stale >= patience:
                break
        problem.extra = []
        if best is None:
            self.log("  no design SPICE checked meets every spec -- taking the closest")
            return closest
        self.log(f"  the cheapest design that met every spec in SPICE: {self.objective.what} {best[0]:.4g}")
        return best[1], best[2], best[3]

    # ------------------------------------------------------------------
    def _others(self) -> list[str]:
        """The process corners besides the reference (none for a one-corner model)."""
        return list(getattr(self.surrogate, "corners", [None]))[1:]

    def _corner_report(self, doc: dict) -> None:
        """report.md's section on the corners: every spec of the chosen design in
        SPICE at each corner -- the reference's through the project's testbenches
        (confirmed), the others' from the same decks the SPICE check ran."""
        cs = [self.surrogate.model.corners[0], *self._others()]
        lines = ["", "## Process corners", "",
                 f"Sized at **{cs[0]}** (design mode) for every spec at its **worst** corner: each "
                 "spec's margin applies at every corner, and a candidate passes only if SPICE meets "
                 f"every spec at {', '.join(cs)}.", "",
                 "| spec | bound | " + " | ".join(f"{c} SPICE" for c in cs) + " | every corner |",
                 "| --- | --- | " + " | ".join("---:" for _ in cs) + " | --- |"]
        for s in doc["specs"]:
            bound = " … ".join(x for x in (f"≥ {s['min']:g}" if s["min"] is not None else "",
                                           f"≤ {s['max']:g}" if s["max"] is not None else "") if x)
            vals = [s.get("spice")] + [s.get("corners", {}).get(c, {}).get("spice") for c in cs[1:]]
            cells = ["–" if v is None or v != v else f"{v:.4g}" for v in vals]
            lines.append(f"| {s['metric']} | {bound} | " + " | ".join(cells)
                         + f" | {'yes' if s.get('met') else '**no**'} |")
        report = self.out / "report.md"
        write_text(report, report.read_text(encoding="utf-8") + "\n".join(lines) + "\n")

    def _closest(self, ev, sp) -> int:
        """The candidate SPICE put nearest to meeting every spec: the least total
        shortfall, in units of each spec's tolerance (or 1 %)."""
        miss = np.sum([np.nan_to_num(worst_violation(s, sp, len(ev), with_margin=False),
                                     nan=1e9, posinf=1e9)
                       for s in self.specs], axis=0)
        return int(np.argmin(miss))

    def _record(self, r, i, ev, sp, obj_pred, obj_spice, per_spec, passes, problem) -> dict:
        row = {"round": r, "candidate": i, "passes": bool(passes[i]),
               "objective_surrogate": float(obj_pred[i]), "objective_spice": float(obj_spice[i])}
        row.update({n: float(v[i]) for n, v in ev.points.items()})
        # every metric the model predicts, and every spec's, surrogate against SPICE
        for m in dict.fromkeys([*self.surrogate.model.metrics, *(s.metric for s in self.specs)]):
            row[f"surrogate.{m}"] = float(ev.metrics[m][i]) if m in ev.metrics else float("nan")
            row[f"spice.{m}"] = float(sp.get(m, np.full(len(ev), np.nan))[i])
        for s in self.specs:
            row[f"surrogate.{s.metric}"] = float(ev.metrics[s.metric][i]) if s.metric in ev.metrics else float("nan")
            row[f"spice.{s.metric}"] = float(sp.get(s.metric, np.full(len(ev), np.nan))[i])
            for c in self._others():
                row[f"surrogate.{s.metric}@{c}"] = _at(ev.metrics, s.metric, c, i)
                row[f"spice.{s.metric}@{c}"] = _at(sp, s.metric, c, i)
            row[f"meets.{s.metric}"] = bool(per_spec[s.metric][i])
        for cell, p in ev.sizes.items():
            for param, v in p.items():
                row[f"{cell}.{param}"] = float(v[i])
        return row

    def _confirm(self, ev, i) -> dict:
        """The chosen design through the framework: sized schematic, every testbench, plots."""
        d = self.design
        d.reset_sizes()
        d.set_sizes(drawing_sizes(d, ev.sizes_of(i)))
        measured = d.measure(check=False)
        if any(s.metric == "area_um2" for s in self.specs):    # geometry: no testbench reports it
            measured["area_um2"] = float(sum(p["W"] * p["L"] for p in ev.sizes_of(i).values()
                                             if "W" in p and "L" in p))
        sized = d.save(self.out / f"{d.cell}_sized.sch")
        plots = []
        try:
            for p in d.plot():
                target = self.out / "plots" / p.name
                target.parent.mkdir(exist_ok=True)
                shutil.copyfile(p, target)
                plots.append(target.name)
        except Exception as exc:  # noqa: BLE001 - a plot is a convenience
            self.log(f"  (plots skipped: {exc})")
        self.log("\nconfirmed through the project's testbenches:")
        for k, v in measured.items():
            self.log(f"  {k:18s} {v:.6g}")
        return {"schematic": str(sized), "measurements": measured, "plots": plots,
                "specs_met": d.topology.check_specs(measured)}

    def _save(self, problem, ev, i, sp, final, rounds, checked, seconds) -> dict:
        X, obj, viol, valid, stage, metrics = problem.history.arrays()
        with open(self.out / "candidates.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(checked[0]))
            w.writeheader()
            w.writerows(checked)
        names = problem.names
        pts = problem.decode(X)
        with open(self.out / "search.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["stage", "realisable", "violation", "objective", *names, *metrics])
            for j in range(len(obj)):
                w.writerow([stage[j], bool(valid[j]), f"{viol[j]:.6g}", f"{obj[j]:.6g}",
                            *[f"{pts[n][j]:.6g}" for n in names], *[f"{metrics[m][j]:.6g}" for m in metrics]])
        doc = {
            "project": self.design.name, "topology": self.design.cell,
            "objective": {"minimize": self.objective.what,
                          "surrogate": float(self.objective(ev, self.surrogate.model)[i]),
                          "spice": float(sp.get(self.objective.what, [np.nan] * len(ev))[i])
                          if self.objective.what != "area" else None},
            "specs": [{"metric": s.metric, "min": s.lo, "max": s.hi, "kind": s.kind,
                       "margin": s.margin, "designed_to": s.target(), "spice_only": s.spice_only,
                       "surrogate": float(ev.metrics[s.metric][i]) if s.metric in ev.metrics else None,
                       "spice": float(sp.get(s.metric, [np.nan] * len(ev))[i]),
                       "confirmed": final["measurements"].get(s.metric),
                       "met": bool(worst_met(s, {k: np.asarray(v)[[i]] for k, v in sp.items()
                                                  if k != "spice_status"}, 1)[0]),
                       **({"corners": {c: {"surrogate": _at(ev.metrics, s.metric, c, i),
                                           "spice": _at(sp, s.metric, c, i)}
                                       for c in self._others()}} if self._others() else {})}
                      for s in self.specs],
            "design_point": {n: float(v[i]) for n, v in ev.points.items()},
            "sizes": ev.sizes_of(i),
            "devices": {c: {k: float(v[i]) for k, v in d.items()} for c, d in ev.devices.items()},
            "search": {"screen": int(np.sum(stage == "screen")), "optimise": int(np.sum(stage == "optimise")),
                       "realisable": int(valid.sum()), "feasible": int(np.sum(valid & (viol == 0))),
                       "seconds": round(seconds, 1)},
            "rounds": rounds,
            "confirmed": final,
            "all_specs_met": bool(all(worst_met(s, {k: np.asarray(v)[[i]] for k, v in sp.items()
                                                     if k != "spice_status"}, 1)[0]
                                      for s in self.specs)),
        }
        write_text(self.out / "design.json", json.dumps(doc, indent=2, default=float))
        return doc
