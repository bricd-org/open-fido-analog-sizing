"""The SPICE-in-the-loop baselines on the circuit's own parameters, with nothing from this work.

``spice_loop.SpiceLoop`` gives the baselines this work's design vector (gm/ID, L, bias
currents) and its forward model to turn a point into sizes. ``RawSpiceLoop`` gives them
what a designer would hand a SPICE optimizer instead:

* the design vector: each matched group's total width per transistor (0.42 um to 1 mm, in
  log) and length (the project's own length range, in log), a separate width for the
  ratioed transistors of a group, and every bias source the circuit declares (``solve:``
  in project.yaml), as its plain value from 0 to VDD; a bias current set by a source
  (``source:``), the resistors and the capacitors, each as its value over the project's
  range (in log), a resistor ``tied:`` to another at the ratio project.yaml gives;
* the decks: built from the project's own schematics and testbenches, in a copy of its
  inputs under scratch/ (no results/ of this work are read);
* the check: every spec of project.yaml met at its bound, measured in SPICE, and
  ``spice_status == 0`` (SPICE converged). No point is screened before SPICE, so every
  proposal is a SPICE run.

What both sides share is the problem itself: the schematics, testbenches, specs and PDK, the
deck writer and ngspice in the container, and the layout rule that draws a width as fingers
(``FingerRules``, square blocks of 1-20 um fingers), so a width means the same transistor
for every method.

The interface is ``SpiceLoop``'s, so spice_bo.py and spice_de.py run on either.
"""
from __future__ import annotations

import csv
import json
import re
import shutil
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from scipy.stats import qmc

from analog_sizing.connector import TopologyConfig
from analog_sizing.forward.circuit import load_deck, spice_number
from analog_sizing.forward.fingers import FingerRules
from analog_sizing.forward.spice import SpiceBatch, supply_probe
from analog_sizing.workflow import Design

REPO = Path(__file__).resolve().parents[2]
CHECKPOINTS = (50, 100, 200, 300, 1000, 3000)
W_RANGE = (0.42, 1000.0)          # um: sky130's minimum width to its widest model bin
DERIVABLE = ("isup_ua", "power_uw")
NAN_UNITS = 1e4                   # a spec SPICE did not report, in violation units


class TmpRunContainer:
    """A Container whose batch runs execute in a copy of their directory under the
    container's /tmp, the ``.out`` logs copied back (as in spice_loop.py)."""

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


@dataclass
class RawSpec:
    metric: str
    lo: float | None
    hi: float | None
    spice_only: bool = False      # no model here: every spec is SPICE's alike


class RawProblem:
    """Bounds and names of the raw design vector (no integer variables)."""

    def __init__(self, names, lo, hi):
        self.names = list(names)
        self.lo, self.hi = np.asarray(lo, float), np.asarray(hi, float)
        self.integer = np.zeros(len(self.names), bool)

    @property
    def dim(self) -> int:
        return len(self.names)


class RawSizes:
    """What SpiceBatch.run needs of an evaluation: sizes per cell, no model devices."""

    def __init__(self, sizes: dict[str, dict[str, np.ndarray]]):
        self.sizes = sizes
        self.devices: dict = {}

    def __len__(self) -> int:
        return len(next(iter(next(iter(self.sizes.values())).values())))

    def sizes_of(self, i: int) -> dict[str, dict[str, float]]:
        return {c: {k: float(v[i]) for k, v in p.items()} for c, p in self.sizes.items()}

    def select(self, idx) -> "RawSizes":
        return RawSizes({c: {k: v[idx] for k, v in p.items()} for c, p in self.sizes.items()})


class RawSpiceLoop:
    """One project's raw parameters, measured in SPICE."""

    def __init__(self, project: str, tag: str, log=print):
        self.log = log
        src = REPO / "projects" / project
        self.work = REPO / "scratch" / "baselines" / tag
        self.work.mkdir(parents=True, exist_ok=True)
        # the project's inputs only -- project.yaml, schematics, testbenches -- copied, so the
        # decks are built here and nothing under the project's results/ is read or written
        inputs = self.work / "project" / project
        if inputs.exists():
            shutil.rmtree(inputs)
        inputs.mkdir(parents=True)
        for part in ("project.yaml", "topology", "testbenches"):
            p = src / part
            (shutil.copytree if p.is_dir() else shutil.copy2)(p, inputs / part)
        self.design = d = Design(inputs)
        raw = TopologyConfig.raw(inputs / "project.yaml")
        cond = raw.get("conditions") or {}
        self.vdd = float(cond.get("VDD_V", 1.8))
        self.corner = str(cond.get("corner", "tt"))
        # decks at the drawn sizes, through the framework's netlister
        d.reset_sizes()
        deck_dir = self.work / "decks"
        deck_dir.mkdir(exist_ok=True)
        dut = f"{d.cell}_sized"
        decks = {}
        for tb in d.testbenches:
            path = deck_dir / f"{tb}.spice"
            path.write_text(d.build_deck(tb).read_text(encoding="utf-8"), encoding="utf-8", newline="\n")
            decks[tb] = load_deck(path, dut_subckt=dut)
        reports = {tb: set(c.reports) for tb, c in decks.items()}
        self.bias_tb = next((tb for tb, r in reports.items() if "isup_ua" in r or "vout_v" in r),
                            next(iter(decks)))
        # specs and objective: project.yaml's, as written
        self.specs = [RawSpec(m, None if b.get("min") is None else float(b["min"]),
                              None if b.get("max") is None else float(b["max"]))
                      for m, b in (raw.get("specs") or {}).items()]
        obj = ((raw.get("inverse") or {}).get("objective") or {}).get("minimize", "power_uw")
        self.objective = "area_um2" if obj == "area" else obj
        self.batch = SpiceBatch(deck_dir, self.work / "spice", dut, decks, self.bias_tb,
                                TmpRunContainer(d.container), corner=self.corner)
        wanted = {s.metric for s in self.specs} | {self.objective}
        derived = [m for m in DERIVABLE if m in wanted and not any(m in r for r in reports.values())]
        if derived:
            c = decks[self.bias_tb]
            m = re.search(r"i\((\w+)\)", c.control, re.I)
            top = [s for s in c.sources if s.kind == "V" and "." not in s.name]
            sup = next((s for s in top if m and s.name.lower() == m.group(1).lower()), None) \
                or max(top, key=lambda s: abs(s.dc))
            self.batch.inject = {self.bias_tb: supply_probe(sup.name, sup.pos, derived)}
        # the raw design vector
        design = raw["design"]
        self.cells: list[tuple[str, list[str], int, int]] = []   # (label, devices, W index, L index)
        names, lo, hi = [], [], []

        def var(name, a, b):
            names.append(name)
            lo.append(a)
            hi.append(b)
            return len(names) - 1

        for g, spec in design["groups"].items():
            Lr = spec.get("L") or [0.15, 20]
            li = var(f"{g}.L", np.log10(float(Lr[0])), np.log10(float(Lr[1])))
            ratios = spec.get("ratios") or {}
            plain = [x for x in spec["devices"] if x not in ratios]
            wi = var(f"{g}.W", *np.log10(W_RANGE))
            self.cells.append((g, plain, wi, li))
            by_expr: dict[str, list[str]] = {}
            for dev, expr in ratios.items():
                by_expr.setdefault(str(expr), []).append(dev)
            for k, devs in enumerate(by_expr.values()):
                label = f"{g}.{'_'.join(devs)}"
                self.cells.append((label, devs, var(f"{label}.W", *np.log10(W_RANGE)), li))
        self.sources = []
        for kind in ("currents", "voltages"):
            for _, b in (design.get(kind) or {}).items():
                if b.get("solve"):
                    self.sources.append((b["solve"], var(b["solve"], 0.0, self.vdd)))
        # values set directly: a bias current's source, resistors (with those tied to them)
        # and capacitors, each one variable over its project range, in log
        self.values: list[tuple[int, dict[str, float]]] = []     # (index, {cell: factor})

        def value(cell, rng, tied=None):
            a, b = (np.log10(spice_number(str(x))) for x in rng)
            self.values.append((var(cell, a, b), {cell: 1.0, **{str(d): float(k) for d, k in (tied or {}).items()}}))

        for _, b in (design.get("currents") or {}).items():
            if b.get("source"):
                value(b["source"], b["range"])
        for _, b in (design.get("resistors") or {}).items():
            value(b["device"], b["range"], b.get("tied"))
        for _, b in (design.get("capacitors") or {}).items():
            value(b["device"], b["range"])
        self.problem = RawProblem(names, lo, hi)
        self.fingers = FingerRules()
        self.rows: list[dict] = []
        self.unrealisable: list[dict] = []          # none: every proposal is simulated
        self.surrogate = None
        self.t0 = time.time()

    # ------------------------------------------------------------------
    @property
    def n_spice(self) -> int:
        return len(self.rows)

    @property
    def dim(self) -> int:
        return self.problem.dim

    def snap(self, X) -> np.ndarray:
        return np.clip(np.atleast_2d(np.asarray(X, float)), self.problem.lo, self.problem.hi)

    def realisable(self, X, chunk: int = 500) -> np.ndarray:
        return np.ones(len(np.atleast_2d(X)), bool)

    def lhs(self, n: int, seed: int) -> np.ndarray:
        u = qmc.LatinHypercube(d=self.dim, seed=seed).random(n)
        return self.problem.lo + u * (self.problem.hi - self.problem.lo)

    def decode(self, X) -> RawSizes:
        X = self.snap(X)
        sizes: dict[str, dict[str, np.ndarray]] = {}
        for _, devs, wi, li in self.cells:
            W = 10 ** X[:, wi]
            L = np.round(10 ** X[:, li] / 0.005) * 0.005          # sky130's 5 nm grid
            nf, m = self.fingers.plan_one(W, L)
            for dev in devs:
                sizes[dev] = {"W": W, "L": L, "nf": np.asarray(nf, float), "m": np.asarray(m, float)}
        for name, i in self.sources:
            sizes[name] = {"value": X[:, i].copy()}
        for i, cells in self.values:
            v = 10 ** X[:, i]
            for cell, k in cells.items():
                sizes[cell] = {"value": v * k}
        return RawSizes(sizes)

    def violation(self, metrics: dict, n: int) -> np.ndarray:
        """Total spec violation, each in units of 1 % of its bound; NAN_UNITS for a spec
        SPICE did not report."""
        v = np.zeros(n)
        for s in self.specs:
            y = np.asarray(metrics.get(s.metric, np.full(n, np.nan)), float)
            miss = np.zeros(n)
            if s.lo is not None:
                miss = np.maximum(miss, (s.lo - y) / (0.01 * max(abs(s.lo), 1e-12)))
            if s.hi is not None:
                miss = np.maximum(miss, (y - s.hi) / (0.01 * max(abs(s.hi), 1e-12)))
            v += np.where(np.isfinite(y), np.maximum(miss, 0.0), NAN_UNITS)
        return v

    def met(self, s: RawSpec, metrics: dict, n: int) -> np.ndarray:
        y = np.asarray(metrics.get(s.metric, np.full(n, np.nan)), float)
        ok = np.isfinite(y)
        if s.lo is not None:
            ok &= y >= s.lo
        if s.hi is not None:
            ok &= y <= s.hi
        return ok

    def evaluate(self, X, iteration: int, stage: str, budget: int | None = None) -> dict:
        """SPICE every point (at most ``budget`` of them, in order) and check every spec."""
        X = self.snap(X)
        n = len(X)
        idx = np.arange(n)
        if budget is not None:
            idx = idx[:max(0, budget)]
        out = {"realisable": np.ones(n, bool), "simulated": np.zeros(n, bool),
               "status": np.full(n, -1), "feasible": np.zeros(n, bool), "metrics": {},
               "violation": np.full(n, np.inf), "unbuilt": np.zeros(n)}
        if not len(idx):
            return out
        sub = self.decode(X[idx])
        sp = self.batch.run(sub, "work")
        k = len(idx)
        status = np.asarray(sp.get("spice_status", np.zeros(k, int)))
        good = status == 0
        per = {s.metric: self.met(s, sp, k) for s in self.specs}
        feas = good & np.all(list(per.values()), axis=0)
        viol = np.where(good, self.violation(sp, k), np.inf)
        keys = [m for m in sp if not m.startswith("dev_") and m != "spice_status"]
        out["simulated"][idx] = True
        out["status"][idx] = status
        out["feasible"][idx] = feas
        out["violation"][idx] = viol
        for m in keys:
            out["metrics"][m] = np.full(n, np.nan)
            out["metrics"][m][idx] = sp[m]
        t = time.time() - self.t0
        sz = sub.sizes
        for j, i in enumerate(idx):
            row = {"n": self.n_spice + 1, "iteration": iteration, "stage": stage, "wall_s": round(t, 1),
                   **{f"x{c}": float(X[i, c]) for c in range(self.dim)},
                   **{f"{dev}.{p}": float(sz[dev][p][j]) for _, devs, _, _ in self.cells
                      for dev in devs[:1] for p in ("W", "L", "nf", "m")},
                   **{name: float(sz[name]["value"][j]) for name, _ in self.sources},
                   **{cell: float(sz[cell]["value"][j]) for _, cells in self.values for cell in cells},
                   "spice_status": int(status[j]), "feasible": bool(feas[j]),
                   "violation": float(viol[j]),
                   self.objective: float(sp.get(self.objective, np.full(k, np.nan))[j]),
                   **{m: float(sp[m][j]) for m in keys if m != self.objective},
                   **{f"meets.{m}": bool(v[j]) for m, v in per.items()}}
            self.rows.append(row)
        return out

    # ------------------------------------------------------------------
    def best_feasible(self) -> float:
        f = [r[self.objective] for r in self.rows if r["feasible"]]
        return float(min(f)) if f else float("nan")

    def trace(self) -> dict:
        first = next((r["n"] for r in self.rows if r["feasible"]), None)
        best, at, running = np.inf, {}, []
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
                "spice_designs": self.n_spice, "unrealisable_proposals": 0,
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
        feas = [r for r in self.rows if r["feasible"]]
        logv = {i for i, _ in self.values}
        best = min(feas, key=lambda r: r[self.objective]) if feas else None
        doc = {**extra, "space": "raw", "project": self.design.name, "objective": self.objective,
               "specs": [{"metric": s.metric, "min": s.lo, "max": s.hi} for s in self.specs],
               "design_vector": self.problem.names,
               "bounds": {"lo": self.problem.lo.tolist(), "hi": self.problem.hi.tolist(),
                          "integer": self.problem.integer.tolist(),
                          "scale": ["log10" if n.endswith((".W", ".L")) or i in logv else "linear"
                                    for i, n in enumerate(self.problem.names)]},
               **self.trace(), "best_design": best, "unrealisable": []}
        out.with_suffix(".json").write_text(json.dumps(doc, indent=1, default=float))
