"""Shared plumbing for the SPICE-in-the-loop baselines (spice_bo.py, spice_de.py).

The baselines search the SAME design vector as ``asz inverse`` (``inverse.search.Problem``:
each group's gm/ID, the index of its L in the lookup table's lengths, each bias current
in log) and turn a point into sizes with the SAME step (``surrogate.predict(problem.decode(X))``:
the forward model solves every width and the bias source). The model is used for nothing
else: every metric is SPICE's, from the decks ``SpiceBatch`` runs for the inverse flow's own
SPICE check, and a point passes exactly as there -- ``spice_status == 0`` and every spec met
at its bound (``worst_met``, no margin).

A point the model cannot size (``ev.valid`` false: no DC solution, a transistor out of
saturation, a width out of range) is infeasible and costs no SPICE run; it is logged as an
unrealisable proposal.

Decks are written under scratch/baselines/<tag>/ and run in a container-local temporary
directory (``TmpRunContainer``): the same decks and the same ngspice, about three times
faster than running them on the macOS bind mount.
"""
from __future__ import annotations

import csv
import json
import time
from pathlib import Path

import numpy as np

from analog_sizing.forward.spice import SpiceBatch, supply_probe
from analog_sizing.forward.flow import load_surrogate
from analog_sizing.inverse.flow import InverseFlow
from analog_sizing.forward.seek import violation
from analog_sizing.inverse.search import Problem, worst_met, worst_violation

REPO = Path(__file__).resolve().parents[2]
CHECKPOINTS = (50, 100, 200, 300, 1000, 3000)


class TmpRunContainer:
    """A Container whose batch runs (a ``run_script`` with ``xargs`` in a ``workdir``)
    execute in a copy of that directory under the container's /tmp, the ``.out``
    logs copied back. Everything else passes through."""

    def __init__(self, container):
        self._c = container

    def __getattr__(self, name):
        return getattr(self._c, name)

    def run_script(self, script, *, workdir=None, **kw):
        if workdir is None or "xargs" not in script:
            return self._c.run_script(script, workdir=workdir, **kw)
        src = self._c.to_container(workdir)
        wrapped = (f'T=$(mktemp -d /tmp/asz_XXXXXX)\ncp -r "{src}/." "$T/"\ncd "$T"\n{script}\n'
                   f'for f in p*/*.out; do cp "$f" "{src}/$f"; done\ncd /\nrm -rf "$T"\n')
        return self._c.run_script(wrapped, workdir=workdir, **kw)


class SpiceLoop:
    """One project's design vector, decoded by the forward model, measured in SPICE."""

    def __init__(self, project: str, tag: str, log=print):
        self.log = log
        # the whole declared space, also for a zoomed model: the baselines search what the
        # project declares, from scratch, not the region this work's calibration zoomed to
        self.flow = InverseFlow(project, surrogate=load_surrogate(project, region=False),
                                log=lambda *a, **k: None)
        self.surrogate = self.flow.surrogate
        self.model = self.surrogate.model
        self.problem = Problem(self.surrogate, self.flow.searched, self.flow.objective)
        self.specs = self.flow.specs                 # every spec, SPICE-only ones included
        self.objective = self.flow.objective.what
        d = self.flow.design
        self.work = REPO / "scratch" / "baselines" / tag
        self.work.mkdir(parents=True, exist_ok=True)
        self.batch = SpiceBatch(d.results_dir / "forward" / "model", self.work / "spice",
                                f"{d.cell}_sized", self.model.decks, self.model.bias_tb,
                                TmpRunContainer(d.container), corner=self.model.corners[0])
        if self.model.derived:                       # as InverseFlow.check
            _, name, node = self.model.supply
            self.batch.inject = {self.model.bias_tb: supply_probe(name, node, self.model.derived)}
        self.rows: list[dict] = []                  # one per SPICE evaluation, in order
        self.unrealisable: list[dict] = []          # proposals the model could not size
        self.t0 = time.time()

    # ------------------------------------------------------------------
    @property
    def n_spice(self) -> int:
        return len(self.rows)

    @property
    def dim(self) -> int:
        return self.problem.dim

    def snap(self, X) -> np.ndarray:
        """Integer dimensions (L indices) rounded, everything clipped to the bounds."""
        X = np.clip(np.atleast_2d(np.asarray(X, float)), self.problem.lo, self.problem.hi)
        X[:, self.problem.integer] = np.rint(X[:, self.problem.integer])
        return X

    def size(self, X):
        """The forward model's sizing of each point: (Evaluation, realisable mask)."""
        X = self.snap(X)
        ev = self.surrogate.predict(self.problem.decode(X))
        return ev, np.asarray(ev.valid, bool)

    def realisable(self, X, chunk: int = 500) -> np.ndarray:
        X = self.snap(X)
        return np.concatenate([self.size(X[i:i + chunk])[1] for i in range(0, len(X), chunk)])

    def lhs(self, n: int, seed: int) -> np.ndarray:
        """The repo's Latin hypercube over the design space, encoded."""
        return self.problem.encode(self.problem.space.sample(n, seed, self.model.models))

    def evaluate(self, X, iteration: int, stage: str, budget: int | None = None) -> dict:
        """Size every point, SPICE the realisable ones (at most ``budget`` of them, in
        order), check every spec. Returns per point: realisable, simulated, status,
        feasible, metrics (NaN where not simulated)."""
        X = self.snap(X)
        n = len(X)
        ev, ok = self.size(X)
        idx = np.flatnonzero(ok)
        if budget is not None:
            idx = idx[:max(0, budget)]
        names = self.problem.names
        pts = self.problem.decode(X)
        for i in np.flatnonzero(~ok):
            self.unrealisable.append({"iteration": iteration, "stage": stage,
                                      **{k: float(pts[k][i]) for k in names},
                                      "reason": ev.reason[i]})
        out = {"realisable": ok, "simulated": np.zeros(n, bool), "status": np.full(n, -1),
               "feasible": np.zeros(n, bool), "metrics": {}, "violation": np.full(n, np.inf),
               # how far each unrealisable point is from buildable: the inverse search's grade
               "unbuilt": violation(self.model, ev)}
        if not len(idx):
            return out
        sub = ev.select(idx)
        sp = self.batch.run(sub, "work")
        status = np.asarray(sp.get("spice_status", np.zeros(len(idx), int)))
        good = status == 0
        per = {s.metric: worst_met(s, sp, len(idx)) for s in self.specs}
        feas = good & np.all(list(per.values()), axis=0)
        viol = np.sum([np.nan_to_num(worst_violation(s, sp, len(idx), with_margin=False),
                                     nan=np.inf, posinf=np.inf) for s in self.specs], axis=0)
        viol = np.where(good, viol, np.inf)
        keys = [k for k in sp if not k.startswith("dev_") and k != "spice_status"]
        out["simulated"][idx] = True
        out["status"][idx] = status
        out["feasible"][idx] = feas
        out["violation"][idx] = viol
        for k in keys:
            out["metrics"][k] = np.full(n, np.nan)
            out["metrics"][k][idx] = sp[k]
        t = time.time() - self.t0
        for j, i in enumerate(idx):
            row = {"n": self.n_spice + 1, "iteration": iteration, "stage": stage,
                   "wall_s": round(t, 1), **{f"x{c}": float(X[i, c]) for c in range(self.dim)},
                   **{k: float(pts[k][i]) for k in names},
                   "spice_status": int(status[j]), "feasible": bool(feas[j]),
                   "violation": float(viol[j]),
                   self.objective: float(sp.get(self.objective, np.full(len(idx), np.nan))[j]),
                   **{k: float(sp[k][j]) for k in keys if k != self.objective},
                   **{f"meets.{m}": bool(v[j]) for m, v in per.items()}}
            self.rows.append(row)
        return out

    # ------------------------------------------------------------------
    def best_feasible(self) -> float:
        f = [r[self.objective] for r in self.rows if r["feasible"]]
        return float(min(f)) if f else float("nan")

    def trace(self) -> dict:
        """First feasible SPICE design (1-based count) and best feasible objective after
        each checkpoint budget (NaN if none feasible yet; null if the run stopped before)."""
        first = next((r["n"] for r in self.rows if r["feasible"]), None)
        best, at = np.inf, {}
        running = []
        for r in self.rows:
            if r["feasible"]:
                best = min(best, r[self.objective])
            running.append(best)
        for c in CHECKPOINTS:
            if len(running) >= c:
                v = running[c - 1]
                at[str(c)] = None if not np.isfinite(v) else round(float(v), 4)
            else:
                at[str(c)] = "stopped" if running else None
        final = running[-1] if running else np.inf
        return {"first_feasible_at": first, "best_at": at,
                "best_final": None if not np.isfinite(final) else round(float(final), 4),
                "spice_designs": self.n_spice, "unrealisable_proposals": len(self.unrealisable),
                "spice_failed": int(sum(r["spice_status"] != 0 for r in self.rows)),
                "feasible_designs": int(sum(r["feasible"] for r in self.rows)),
                "wall_s": round(time.time() - self.t0, 1)}

    def save(self, out: Path, extra: dict) -> None:
        out.parent.mkdir(parents=True, exist_ok=True)
        if self.rows:
            keys = list(dict.fromkeys(k for r in self.rows for k in r))
            with open(out.with_suffix(".csv"), "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=keys)
                w.writeheader()
                w.writerows(self.rows)
        best = None
        feas = [r for r in self.rows if r["feasible"]]
        if feas:
            best = min(feas, key=lambda r: r[self.objective])
        doc = {**extra, "project": self.flow.design.name, "objective": self.objective,
               "specs": [{"metric": s.metric, "min": s.lo, "max": s.hi} for s in self.specs],
               "design_vector": self.problem.names,
               "bounds": {"lo": self.problem.lo.tolist(), "hi": self.problem.hi.tolist(),
                          "integer": self.problem.integer.tolist()},
               **self.trace(), "best_design": best,
               "unrealisable": self.unrealisable}
        out.with_suffix(".json").write_text(json.dumps(doc, indent=1, default=float))
