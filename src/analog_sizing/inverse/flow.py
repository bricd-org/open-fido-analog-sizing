"""The inverse flow: specs in, transistor sizes out.

    asz inverse 5t-ota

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
   most ``max_rounds`` times. A candidate that meets every modelled spec and misses
   only SPICE-only ones ends the search: no margin can move for those.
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
from ..forward.circuit import xhigh_po_length
from .search import Objective, Problem, Spec, distinct_best, optimise, screen, worst_met, worst_violation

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
    return sizes

class InverseFlow:
    """One spec set, sized. By default the project's own ``specs:`` and
    ``inverse.objective``; a test campaign (:mod:`.campaign`) passes its own,
    with a surrogate loaded once and an output folder per case."""

    def __init__(self, project: str, *, log=print, specs: dict | None = None,
                 objective: str | None = None, surrogate=None, out: Path | None = None):
        self.design = Design(project)
        self.log = log
        raw = TopologyConfig.raw(self.design.folder / PROJECT_FILE)
        self.cfg = dict(raw.get("inverse") or {})
        specs = (raw.get("specs") or {}) if specs is None else specs
        if not specs:
            raise ValueError(f"{PROJECT_FILE} has no 'specs:' -- nothing to size for")
        forward = self.design.results_dir / "forward" / "surrogate.json"
        if not forward.is_file():
            raise ValueError(f"no forward model for {project} yet -- run `asz forward {project}` first")
        self.forward = json.loads(forward.read_text(encoding="utf-8"))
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

    def _spec(self, metric: str, bound: dict, spice_only: bool = False) -> Spec:
        tol = (self.forward.get("tolerance") or {}).get(metric)
        kind = tol["kind"] if tol else metric_kind(metric, None)
        setting = self.cfg.get("margin", "tolerance")
        if isinstance(setting, dict) and metric in setting:
            text = str(setting[metric]).strip()
            margin = float(text.rstrip("% ")) / 100 if text.endswith("%") else float(text)
            kind = "rel" if text.endswith("%") else "abs"
        elif tol and kind == "mix":            # the larger of value % of the bound and the floor
            b = bound.get("min") if bound.get("min") is not None else bound.get("max")
            margin = max(tol["value"] / 100 * abs(b or 0.0), tol.get("floor") or 0.0)
            kind = "abs"
            return Spec(metric, bound.get("min"), bound.get("max"), kind, 0.0 if spice_only else margin,
                        margin or 1.0, spice_only)
        elif tol:
            margin = tol["value"] / 100 if kind == "rel" else tol["value"]
        elif metric in EXACT:                  # geometry: the model has no error to allow for
            margin = 0.0
        else:
            margin = DEFAULT_MARGIN[kind]
        scale = tol["value"] if (tol and kind == "abs") else 1.0
        return Spec(metric, bound.get("min"), bound.get("max"), kind, 0.0 if spice_only else margin,
                    scale, spice_only)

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

    def search(self, screen_n: int, generations: int, seed: int, cache: dict | None = None) -> Problem:
        """The specs, the screen (or a precomputed one) and differential evolution,
        all on the surrogate."""
        self.log(f"inverse design: {self.design.name}  ({self.design.cell}) -- minimise "
                 f"{self.objective.what}")
        for sp in self.specs:
            lo, hi = sp.target()
            tgt = " and ".join(([f"≥ {lo:.4g}"] if lo is not None else []) + ([f"≤ {hi:.4g}"] if hi is not None else []))
            self.log(f"  {sp.metric:16s} spec {sp.describe():14s} "
                     + ("not modelled -- checked in SPICE only" if sp.spice_only else f"designed to {tgt}"))
        problem = Problem(self.surrogate, self.searched, self.objective)
        X0, f0 = screen(problem, screen_n, seed, self.log, cache=cache)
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
        for r in range(rounds):
            idx, feasible = distinct_best(problem, k)
            X = problem.history.arrays()[0][idx]
            ev = self.surrogate.predict(problem.decode(X))
            sp = batch.run(ev, f"round-{r}", jobs)
            # every other corner: the same sizes, SPICE at that corner, merged in as
            # <metric>@<corner>; a point SPICE failed at any corner counts as failed
            for c in others:
                spc = batch.run(self.surrogate.at(ev, c), f"round-{r}@{c}", jobs, corner=c)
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
            log_rounds.append(entry)
            self.log(f"\nround {r}: {len(ev)} distinct designs checked in SPICE -- {int(passes.sum())} meet every spec")
            for i in range(len(ev)):
                misses = [s.metric for s in self.specs if not per_spec[s.metric][i]]
                self.log(f"  #{i}: {self.objective.what} {obj_spice[i]:.4g}  "
                         + ("meets all" if passes[i] else "misses " + ", ".join(misses)))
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
                # SPICE-only ones: another round has no margin to move for those,
                # and would only push the objective further
                self.log("  only SPICE-only specs were missed by the candidates that meet the "
                         "modelled ones -- the search cannot act on them; taking the closest of those")
                rows = np.flatnonzero(modelled)
                chosen = (ev, int(rows[self._closest(ev.select(rows), {k: v[rows] for k, v in sp.items()})]), sp)
                break
            # re-anchor: widen each missed spec's margin by what SPICE fell short --
            # the typical shortfall over the candidates (their median, a met spec
            # counting as none), so one far-off candidate does not move the margin
            # for the rest; a SPICE-only spec has no margin to widen
            for s in self.specs:
                miss = worst_violation(s, sp, len(ev), with_margin=False)     # the worst corner's
                if s.spice_only:
                    if np.any(miss > 0):
                        self.log(f"  {s.metric}: missed in SPICE, and not modelled -- nothing to re-anchor")
                    continue
                short = np.maximum(np.nan_to_num(miss[ok_spice], nan=0.0, posinf=0.0), 0.0)
                typical = float(np.median(short)) if short.size else 0.0
                if typical > 0:
                    step = typical * (s.unit_scale if s.kind == "abs" else 0.01) + (
                        0.25 * s.unit_scale if s.kind == "abs" else 0.005)
                    s.margin += step
                    self.log(f"  re-anchor: {s.metric} margin += {step:.4g} "
                             f"({'units' if s.kind == 'abs' else 'fraction'}) -> {s.margin:.4g}")
            X_all, obj, _, valid, _, seen = problem.history.arrays()
            viol = np.sum([worst_violation(s, seen, len(obj)) for s in self.searched], axis=0)   # new margins
            optimise(problem, X_all, problem.fvalue(obj, viol, valid), max(10, generations // 2),
                     seed + r + 1, self.log, size=self.population)
        else:                                  # no round passed: the closest SPICE came
            chosen = (ev, self._closest(ev, sp), sp)
        return {"chosen": chosen, "rounds": log_rounds, "checked": checked}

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
