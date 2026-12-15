"""A test campaign: many spec sets on one surrogate, every answer checked in SPICE.

    asz campaign 5t-ota-zoom

The forward flow builds the surrogate once; the inverse flow sizes for one
spec set. This asks the question in between -- *can the surrogate size this
circuit for whatever is asked of it?* -- by running the inverse flow (search,
SPICE check, re-anchoring; no framework confirmation) for every case of
``project.yaml``'s ``campaign:`` section:

* **hand-written cases** -- named spec sets a designer would ask for (low
  power, high speed, low noise, minimum area, ...), including some the circuit
  cannot meet, to see the flow say so;
* **generated cases** -- each anchored on a design the surrogate can realise,
  drawn across the objective's range: its predicted metrics, relaxed by
  ``slack`` margins, become the specs. Every generated case is achievable by
  construction, and the anchor's objective bounds what the search should find.

The screen -- a Latin hypercube on the surrogate -- does not depend on the
specs, so it is evaluated once and shared. Outputs, in ``results/campaign/``:
``campaign.json``, ``cases.csv`` (one row per case), ``checked.csv`` (every
design checked in SPICE, every metric surrogate against SPICE), ``report.md``
and its figures.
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
from .flow import InverseFlow
from .search import screen_cache


def _bound_text(b: dict) -> str:
    return " and ".join(([f"≥ {b['min']:.4g}"] if b.get("min") is not None else []) +
                        ([f"≤ {b['max']:.4g}"] if b.get("max") is not None else []))


def _round_safe(v: float, direction: str) -> float:
    """3 significant digits, rounded the way that keeps the case achievable."""
    if v == 0 or not np.isfinite(v):
        return float(v)
    q = 10 ** (np.floor(np.log10(abs(v))) - 2)
    return float((np.floor if direction == "min" else np.ceil)(v / q) * q)


class Campaign:
    def __init__(self, project: str, *, log=print):
        self.design = Design(project)
        self.log = log
        raw = TopologyConfig.raw(self.design.folder / PROJECT_FILE)
        self.cfg = dict(raw.get("campaign") or {})
        if not self.cfg:
            raise ValueError(f"{PROJECT_FILE} has no 'campaign:' section -- nothing to test")
        # a zoomed model is verified in its region; ``space: declared`` searches the whole
        # declared space with it -- how far one model carries beyond the specs it zoomed to
        space = str(self.cfg.get("space", "region"))
        if space not in ("region", "declared"):
            raise ValueError(f"campaign: space {space!r} is not region or declared")
        self.surrogate = load_surrogate(project, region=space == "region")
        self.forward = json.loads((self.design.results_dir / "forward" / "surrogate.json")
                                  .read_text(encoding="utf-8"))
        self.out = self.design.results_dir / "campaign"
        self.objective = str(self.cfg.get("objective", "power_uw"))
        self.margins = (raw.get("inverse") or {}).get("margin", "tolerance")

    # -- the cases -----------------------------------------------------
    def _margin(self, metric: str, value: float) -> float:
        """The search's margin for a spec on ``metric`` at ``value``, in its unit --
        as the inverse flow sets it: ``inverse.margin``'s own value, else the tolerance."""
        if isinstance(self.margins, dict) and metric in self.margins:
            text = str(self.margins[metric]).strip()
            return float(text.rstrip("% ")) / 100 * abs(value) if text.endswith("%") else float(text)
        tol = (self.forward.get("tolerance") or {}).get(metric)
        if not tol:
            return 0.02 * abs(value) if metric_kind(metric, None) == "rel" else 0.0
        if tol["kind"] == "mix":
            return max(tol["value"] / 100 * abs(value), tol.get("floor") or 0.0)
        return tol["value"] / 100 * abs(value) if tol["kind"] == "rel" else tol["value"]

    def generated(self, cache: dict) -> list[dict]:
        g = self.cfg.get("generated") or {}
        n = int(g.get("count", 0))
        if n == 0:
            return []
        specs: dict = g.get("specs") or {}
        slack = float(g.get("slack", 1.5))
        rng = np.random.default_rng(int(g.get("seed", self.cfg.get("seed", 1))))
        m = cache["metrics"]
        obj = cache["area"] if self.objective == "area" else m[self.objective]
        ok = cache["valid"] & np.isfinite(obj) & np.all([np.isfinite(m[k]) for k in specs], axis=0)
        idx = np.flatnonzero(ok)[np.argsort(obj[ok])]
        if idx.size < n:
            self.log(f"  only {idx.size} realisable screen designs to anchor {n} generated cases on")
            n = idx.size
        cases = []
        for j, part in enumerate(np.array_split(idx, n) if n else []):   # one anchor per objective quantile
            a = int(rng.choice(part))
            spec = {}
            for k, direction in specs.items():
                v = float(m[k][a])
                relax = slack * self._margin(k, v)
                target = v - relax if direction == "min" else v + relax
                spec[k] = {direction: _round_safe(target, direction)}
            cases.append({"name": f"gen-{j:02d}", "kind": "generated", "specs": spec,
                          "objective": self.objective, "anchor_objective": float(obj[a]),
                          "anchor": {k: float(v[a]) for k, v in m.items()}})
        return cases

    def handwritten(self) -> list[dict]:
        out = []
        for name, c in (self.cfg.get("cases") or {}).items():
            specs = {k: dict(v) for k, v in (c.get("specs") or {}).items()}
            out.append({"name": name, "kind": "infeasible" if c.get("expect") == "infeasible" else "hand",
                        "specs": specs, "objective": str(c.get("objective", self.objective)),
                        "note": c.get("note", "")})
        return out

    def report(self) -> Path:
        """Rewrite report.md and its figures from the saved campaign.json and checked.csv."""
        doc = json.loads((self.out / "campaign.json").read_text(encoding="utf-8"))
        checked = []
        if (self.out / "checked.csv").is_file():
            with open(self.out / "checked.csv", newline="") as f:
                checked = list(csv.DictReader(f))
        from .campaign_report import write_report
        write_report(self, doc, checked)
        return self.out / "report.md"

    # -- running -------------------------------------------------------
    def run(self, *, only: list[str] | None = None, jobs=None) -> Path:
        cfg = self.cfg
        n_screen = int(cfg.get("screen", 5000))
        seed = int(cfg.get("seed", 1))
        gens, k, rounds = int(cfg.get("generations", 25)), int(cfg.get("candidates", 4)), int(cfg.get("max_rounds", 3))
        if self.out.exists() and not only:
            shutil.rmtree(self.out)
        self.out.mkdir(parents=True, exist_ok=True)
        t0 = time.time()
        model = self.surrogate.model
        # every metric a case may ask for, before the shared screen is evaluated
        from ..forward.model import DERIVED
        hand = self.handwritten()
        wanted = {self.objective, *[c["objective"] for c in hand],
                  *[m for c in hand for m in c["specs"]], *((cfg.get("generated") or {}).get("specs") or {})}
        model.require([m for m in wanted if m in model.metrics or m in DERIVED])
        self.log(f"campaign: {self.design.name} -- one screen of {n_screen} designs on the surrogate")
        # buildable screen designs: the anchors of the generated cases and each search's start
        cache = screen_cache(self.surrogate, n_screen, seed, int(cfg.get("buildable", 120)), self.log)
        self.log(f"  {int(cache['valid'].sum())} realisable, in {time.time() - t0:.0f} s")
        cases = hand + self.generated(cache)
        if only:
            cases = [c for c in cases if c["name"] in only]
        results, checked = [], []
        for c in cases:
            r = self._case(c, cache, gens, k, rounds, seed, jobs)
            results.append(r)
            for row in r.pop("_checked"):
                checked.append({"case": c["name"], **row})
            verdict = {"met": "met", "missed": "MISSED", "infeasible": "out of reach"}[r["outcome"]]
            self.log(f"  {c['name']:18s} {verdict:12s} {r['objective']} "
                     f"{r['objective_spice'] if r['objective_spice'] is not None else float('nan'):.4g} "
                     f"({r['rounds_used']} round{'s' if r['rounds_used'] > 1 else ''}, "
                     f"{r['spice_designs']} SPICE designs, {r['seconds']:.0f} s)")
        doc = {"project": self.design.name, "settings": {"screen": n_screen, "generations": gens,
               "candidates": k, "max_rounds": rounds, "seed": seed},
               "tolerance": self.forward.get("tolerance"), "cases": results,
               "seconds": round(time.time() - t0, 1)}
        write_text(self.out / "campaign.json", json.dumps(doc, indent=2, default=float))
        self._csv(results, checked)
        from .campaign_report import write_report
        write_report(self, doc, checked)
        self.log(f"\nreport: {self.out / 'report.md'}")
        return self.out / "report.md"

    def _case(self, c, cache, gens, k, rounds, seed, jobs) -> dict:
        case_dir = self.out / "cases" / c["name"]
        if case_dir.exists():
            shutil.rmtree(case_dir)
        case_dir.mkdir(parents=True)
        lines: list[str] = []
        t = time.time()
        flow = InverseFlow(self.design.name, log=lines.append, specs=c["specs"], objective=c["objective"],
                           surrogate=self.surrogate, out=case_dir)
        if self.cfg.get("population"):
            flow.population = int(self.cfg["population"])
        problem = flow.search(len(cache["valid"]), gens, seed, cache=cache)
        res = flow.check(problem, k, rounds, gens, seed, jobs)
        write_text(case_dir / "log.txt", "\n".join(lines) + "\n")
        ev, i, sp = res["chosen"]
        feasible = bool(res["rounds"][0]["feasible_on_surrogate"]) if res["rounds"] else False
        met = {s.metric: bool(s.met(np.array([sp.get(s.metric, [np.nan] * len(ev))[i]]))[0]) for s in flow.specs}
        outcome = "met" if all(met.values()) else ("infeasible" if not feasible else "missed")
        obj_pred = float(flow.objective(ev, flow.surrogate.model)[i])
        obj_spice = (float(np.asarray(sp.get(flow.objective.what, [np.nan] * len(ev)))[i])
                     if flow.objective.what != "area" else obj_pred)
        specs = []
        for s in flow.specs:
            y_s = float(np.asarray(sp.get(s.metric, [np.nan] * len(ev)))[i])
            y_p = float(ev.metrics[s.metric][i]) if s.metric in ev.metrics else None
            specs.append({"metric": s.metric, "min": s.lo, "max": s.hi, "kind": s.kind,
                          "margin_final": s.margin, "designed_to": s.target(), "spice_only": s.spice_only,
                          "surrogate": y_p, "spice": y_s, "met": met[s.metric]})
        return {"name": c["name"], "kind": c["kind"], "note": c.get("note", ""), "specs_asked": c["specs"],
                "objective": flow.objective.what, "outcome": outcome, "feasible_on_surrogate": feasible,
                "rounds_used": len(res["rounds"]), "spice_designs": len(res["checked"]),
                "objective_surrogate": obj_pred, "objective_spice": obj_spice,
                "anchor_objective": c.get("anchor_objective"), "specs": specs,
                "design_point": {n: float(v[i]) for n, v in ev.points.items()},
                "seconds": round(time.time() - t, 1), "_checked": res["checked"]}

    def _csv(self, results, checked) -> None:
        metrics = list(dict.fromkeys(s["metric"] for r in results for s in r["specs"]))
        with open(self.out / "cases.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["case", "kind", "outcome", "objective", "objective_surrogate", "objective_spice",
                        "anchor_objective", "rounds", "spice_designs", "seconds",
                        *[f"{m}.{x}" for m in metrics for x in ("spec", "surrogate", "spice", "met")]])
            for r in results:
                by = {s["metric"]: s for s in r["specs"]}
                cells = []
                for m in metrics:
                    s = by.get(m)
                    cells += ([_bound_text(s), s["surrogate"], s["spice"], s["met"]] if s else ["", "", "", ""])
                w.writerow([r["name"], r["kind"], r["outcome"], r["objective"], r["objective_surrogate"],
                            r["objective_spice"], r["anchor_objective"], r["rounds_used"], r["spice_designs"],
                            r["seconds"], *cells])
        if checked:
            keys = list(dict.fromkeys(k for row in checked for k in row))
            with open(self.out / "checked.csv", "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=keys)
                w.writeheader()
                w.writerows(checked)
