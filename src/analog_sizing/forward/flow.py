"""The forward flow: build the model, baseline it, calibrate it pass by pass.

    asz forward 5t-ota-zoom

1. **Build** the model from the project's testbench decks (``model/``), and
   characterize every device type at every finger width and length it may
   take (tier 1: one SPICE sweep per device type, ``model/devices.json``). The
   finger plan (``design: fingers:``, :mod:`.fingers`) is fixed here: every
   point from now on is solved, and simulated, with the fingers and rows its
   widths call for -- the layout's, not one wide transistor.
2. **Baseline** it: the circuit as drawn, model against SPICE -- metrics,
   curves (Bode, noise) and every transistor's operating point.
3. **Calibrate**, pass by pass. Each pass draws fresh design points (a Latin
   hypercube over ``design:``), lets the *current* surrogate size them,
   simulates them in SPICE, and scores three versions of the model on these
   points it has never seen -- the bare tables, + the width characterization,
   and the surrogate (+ the metric calibration). Then tier 2 is refitted on
   every SPICE run so far.
4. **Stop** once every metric's error on fresh points is inside its
   tolerance, or after ``max_passes``. Save the surrogate, every sample and
   the report.

With ``forward: zoom:`` (:mod:`.zoom`) the design space may be the generic one:
after each pass the specs are searched on the surrogate so far, and the next
pass draws only inside the region around the best designs found -- the region
the tolerance is then reached in, and the inverse flow searches.
"""

from __future__ import annotations

import csv
import re
import json
import shutil
import time
from collections import Counter
from datetime import datetime
from pathlib import Path

import numpy as np

from ..connector import TopologyConfig
from ..fsutil import write_text
from ..units import unit_for
from ..workflow import PROJECT_FILE, Design
from .calibrate import CornerSurrogate, Surrogate
from .fingers import FingerRules
from .model import DERIVED, WIDTH_LIMITS, Evaluation, DesignSpace, ForwardModel
from .spice import SpiceBatch
from .seek import seek
from .zoom import describe as describe_space, locate, narrowed, settings as zoom_settings

ABSOLUTE = ("_db", "_deg", "_v")      # key suffixes whose error is absolute; the rest relative
PERCENTILE = 90                       # the error statistic the tolerance is checked against
#: batches of 3n model-only candidates a draw may take to find n realisable points
#: (no SPICE is spent on the rejected ones; a wide design space rejects most)
MAX_DRAW_TRIES = 40
#: after this many draws, a space whose yield cannot reach n within MAX_DRAW_TRIES is
#: searched for buildable designs instead (:mod:`.seek`)
SEEK_AFTER = 5
VERSIONS = ("tables", "devices", "surrogate")


def parse_tolerance(text) -> tuple[str | None, float | None, float | None]:
    """``0.5`` (absolute), ``"3%"`` (relative) or ``"5% + 1"`` (mixed: the larger
    of 5 % of the value and 1 unit) -> (kind, value, floor)."""
    if text is None:
        return None, None, None
    s = str(text).replace(" ", "")
    m = re.fullmatch(r"([0-9.eE+-]+)%\+([0-9.eE+-]+)|([0-9.eE+-]+)\+([0-9.eE+-]+)%", s)
    if m:
        pct, floor = (m.group(1), m.group(2)) if m.group(1) else (m.group(4), m.group(3))
        return "mix", float(pct), float(floor)
    if s.endswith("%"):
        return "rel", float(s[:-1]), None
    return "abs", float(s), None


def crossover(value: float | None, floor: float | None) -> float | None:
    """Where a mixed tolerance turns from absolute to relative: floor / (value %)."""
    return floor / (value / 100) if (value and floor) else None


def metric_kind(key: str, tolerance: str | float | None) -> str:
    kind = parse_tolerance(tolerance)[0] if isinstance(tolerance, str) else None
    if kind:
        return kind
    if isinstance(tolerance, str) and tolerance.strip().endswith("%"):
        return "rel"
    if tolerance is not None and not isinstance(tolerance, str):
        return "abs"
    return "abs" if key.endswith(ABSOLUTE) else "rel"


def error(kind: str, pred, ref, c: float | None = None):
    """abs: pred - ref, in the metric's unit. rel: percent. mix: percent of
    max(|ref|, c) -- so a mixed tolerance checks as a relative one."""
    pred, ref = np.asarray(pred, float), np.asarray(ref, float)
    if kind == "abs":
        return pred - ref
    if kind == "mix":
        return 100.0 * (pred - ref) / np.maximum(np.abs(ref), c or 0.0)
    return 100.0 * (pred / ref - 1.0)


def stats(e) -> dict:
    e = np.asarray(e, float)
    e = e[np.isfinite(e)]
    if not e.size:
        return {"n": 0}
    return {"n": int(e.size), "mean": float(e.mean()), f"p{PERCENTILE}": float(np.percentile(np.abs(e), PERCENTILE)),
            "max": float(np.abs(e).max()), "rms": float(np.sqrt(np.mean(e ** 2)))}


def _concat(a: dict, b: dict, na: int | None = None, nb: int | None = None) -> dict:
    """Append b's arrays to a's, nested one level for sizes. Given both lengths, a
    key only one side holds is NaN over the other's rows, so every array keeps
    one row per point; without them, the side that has it is kept as it is."""
    out = {}
    for k in set(a) | set(b):
        va, vb = a.get(k), b.get(k)
        if isinstance(va, dict) or isinstance(vb, dict):
            out[k] = _concat(va or {}, vb or {}, na, nb)
        elif na is not None and nb is not None:
            out[k] = np.concatenate([np.full(na, np.nan) if va is None else va,
                                     np.full(nb, np.nan) if vb is None else vb])
        else:
            out[k] = vb if va is None else (va if vb is None else np.concatenate([va, vb]))
    return out


def _merge(a: Evaluation, b: Evaluation) -> Evaluation:
    na, nb = len(a), len(b)
    return Evaluation(_concat(a.points, b.points, na, nb), _concat(a.metrics, b.metrics, na, nb),
                      _concat(a.sizes, b.sizes, na, nb), _concat(a.devices, b.devices, na, nb),
                      np.concatenate([a.valid, b.valid]), a.reason + b.reason,
                      _concat(a.raw_metrics, b.raw_metrics, na, nb))


def draw(surrogate: Surrogate, n: int, seed: int):
    """n design points the surrogate can realise, and what it took to find them:
    how many candidates were drawn and why the others were rejected."""
    space, model = surrogate.model.space, surrogate.model
    kept, tries, drawn, reasons = None, 0, 0, Counter()
    while (kept is None or len(kept) < n) and tries < MAX_DRAW_TRIES:
        ev = surrogate.predict(space.sample(max(3 * n, 32), seed + 7919 * tries, model.models))
        drawn += len(ev)
        reasons.update(r for r in ev.reason if r)
        good = ev.select(ev.valid)
        kept = good if kept is None else _merge(kept, good)
        tries += 1
        if tries >= SEEK_AFTER and len(kept) * MAX_DRAW_TRIES < n * tries:
            break                                  # this yield would not fill the pass
    stats = {"candidates": drawn, "realisable": int(drawn - sum(reasons.values())),
             "rejected": dict(reasons.most_common())}
    if len(kept) < n:                              # search the model for the rest
        found, stats["seek"] = seek(surrogate, n - len(kept), seed + 104729)
        if found is not None:
            kept = found if not len(kept) else _merge(kept, found)
    if not len(kept):
        top = ", ".join(f"{r} {c}" for r, c in reasons.most_common(3))
        raise ValueError(f"no realisable design in {drawn} candidates drawn from the design space "
                         f"(most rejected for: {top}), and a search of the model for one found none")
    ev = kept.select(np.arange(min(n, len(kept))))
    return ev, stats


class ForwardFlow:
    def __init__(self, project: str, *, log=print):
        self.design = Design(project)
        self.raw = TopologyConfig.raw(self.design.folder / PROJECT_FILE)
        if "design" not in self.raw:
            raise ValueError(f"{PROJECT_FILE} has no 'design:' section -- the forward model needs one")
        self.cfg = dict(self.raw.get("forward") or {})
        self.space = DesignSpace.from_yaml(self.raw["design"])
        #: how each transistor is to be drawn (fingers, rows) -- default: the auto rule
        self.fingers = FingerRules.from_yaml(self.raw["design"].get("fingers"), sd=self.design.pdk.sd)
        self.out = self.design.results_dir / "forward"
        self.log = log
        tol = self.cfg.get("tolerance") or {}
        self.metrics = list(self.cfg.get("metrics") or [])
        self.kinds = {m: metric_kind(m, tol.get(m)) for m in self.metrics}
        parsed = {m: parse_tolerance(tol.get(m)) for m in self.metrics}
        self.tolerance = {m: parsed[m][1] for m in self.metrics}
        self.floor = {m: parsed[m][2] for m in self.metrics}
        #: a mixed tolerance's crossover, where it turns from absolute to relative
        self.crossover = {m: crossover(parsed[m][1], parsed[m][2]) for m in self.metrics}
        #: the process corners (``corners:``); the first, the reference, is the
        #: project's ``conditions.corner`` -- where design mode runs
        self.reference = str(self.design.topology.conditions.get("corner", "tt"))
        listed = [str(c) for c in (self.raw.get("corners") or [])]
        self.corners = [self.reference] + [c for c in dict.fromkeys(listed) if c != self.reference]
        #: narrow the declared space to the specs' region pass by pass (``forward.zoom``)
        self.zoom = zoom_settings(self.cfg.get("zoom"))

    # ------------------------------------------------------------------
    def run(self, *, passes=None, initial=None, per_pass=None, jobs=None) -> Path:
        samples = self.cfg.get("samples") or {}
        passes = passes or int(self.cfg.get("max_passes", 4))
        initial = initial or int(samples.get("initial", 40))
        per_pass = per_pass or int(samples.get("per_pass", 20))
        seed = int(self.cfg.get("seed", 1))
        # the previous build's width characterization survives the clean-out: the
        # build reuses each device's where it was made for the same inputs
        kept = {p.name: p.read_text(encoding="utf-8") for p in (self.out / "model").glob("devices*.json")}
        if self.out.exists():
            shutil.rmtree(self.out)
        (self.out / "model").mkdir(parents=True)
        for name, text in kept.items():
            (self.out / "model" / name).write_text(text, encoding="utf-8", newline="\n")

        self.log(f"forward model: {self.design.name}  ({self.design.cell}, "
                 f"testbenches {', '.join(self.design.testbenches)})")
        self.log("  building: decks, flicker exponents, width characterization (one SPICE sweep per device type)")
        vds = self.cfg.get("characterize_vds")
        model = ForwardModel.build(self.design, self.out / "model", self.space, self.metrics,
                                   sat_margin=float(self.cfg.get("saturation_margin", 0.0)),
                                   width_limits=tuple(float(w) for w in self.cfg.get("width_limits",
                                                                                     self.design.pdk.width_range)),
                                   vds=tuple(float(v) for v in vds) if vds else None,
                                   triode=[str(d) for d in self.cfg.get("triode") or []],
                                   vsb=tuple(float(v) for v in self.cfg["characterize_vsb"])
                                   if self.cfg.get("characterize_vsb") else None,
                                   fingers=self.fingers, corners=self.corners,
                                   gm_id_levels=self.cfg.get("characterize_gm_id"))
        if not self.metrics:
            self.metrics = model.metrics
            self.kinds = {m: metric_kind(m, None) for m in self.metrics}
            self.tolerance = {m: None for m in self.metrics}
            self.floor = {m: None for m in self.metrics}
            self.crossover = {m: None for m in self.metrics}
        self.log(f"  design variables: {', '.join(self.space.names)}")
        self.log(f"  finger plan: {self.fingers.describe()}")
        self.log(f"  flicker exponents from the PDK: {model.flicker}")
        if len(self.corners) > 1:
            self.log(f"  process corners: {', '.join(self.corners)} (design mode at {self.reference}; "
                     "the others evaluate the same sizes, each with its own tables, width "
                     "characterization and tier 2)")

        # specs on metrics a testbench reports but the model does not predict (SPICE-only):
        # with zoom, calibration simulates their testbenches too, so zoom can learn them
        self.spice_only = self._spice_only(model) if self.zoom else []
        self._zoom_learned: set = set()
        batch = SpiceBatch(self.out / "model", self.out / "spice", f"{self.design.cell}_sized",
                           model.decks, model.bias_tb, self.design.container,
                           testbenches=set(model.testbench_of.values()),   # what the model measures
                           corner=self.reference)
        # their testbenches run as a batch of their own, so a transient that fails cannot
        # take a point's modelled metrics with it: calibration is what it was without them
        extra = {tb for tb, deck in model.decks.items() if set(deck.reports) & set(self.spice_only)} \
            - set(model.testbench_of.values())
        blind_batch = SpiceBatch(self.out / "model", self.out / "spice-only", f"{self.design.cell}_sized",
                                 model.decks, model.bias_tb, self.design.container, testbenches=extra,
                                 corner=self.reference) if extra else None
        if self.spice_only:
            self.log(f"  SPICE-only specs: {', '.join(self.spice_only)} -- calibration also simulates "
                     f"{', '.join(sorted(extra)) or 'them'}, for zoom to learn them")
        baseline = self._baseline(model, batch)
        surrogate = Surrogate(model, self.kinds, crossover=self.crossover)
        others = self.corners[1:]
        by_corner = {c: Surrogate(model, self.kinds, crossover=self.crossover, corner=c) for c in others}
        if others:
            baseline["corners"] = self._corner_baselines(model, batch)
            drawer = CornerSurrogate(model, self.kinds, {self.reference: surrogate, **by_corner}, self.crossover)
        else:
            drawer = surrogate
        corner_spice: dict[str, dict] = {c: {} for c in others}
        generic = model.space                  # the declared space; zoom draws inside a region of it
        if self.zoom:
            z = self.zoom
            how = (f"a trust region around the best design, {z.radius:.0%} of each span to either side, "
                   f"shrinking by {z.shrink:g} per pass to {z.min_radius:.0%}" if z.region == "trust" else
                   f"keep {z.keep:.0%} of the best objective, pad {z.pad:.0%} of each span")
            self.log(f"  zoom: after each pass, locate the specs' region on the surrogate and draw "
                     f"the next pass inside it ({how})")

        data_sizes, data_spice, data_points, data_blind = {}, {}, {}, {}
        history, rows = [], []
        converged_at = None
        for k in range(passes):
            n = initial if k == 0 else per_pass
            self.log(f"\npass {k}: {n} fresh points, sized by the "
                     f"{'uncalibrated model' if k == 0 else 'surrogate of pass ' + str(k - 1)}")
            ev, drawn = draw(drawer, n, seed + 1000 * k)
            self.log(f"  drew {drawn['candidates']} candidates, {drawn['realisable']} realisable; rejected: "
                     + (", ".join(f"{r} {c}" for r, c in drawn["rejected"].items()) or "none"))
            sp = batch.run(ev, f"pass-{k}", jobs)
            status = sp.get("spice_status", np.zeros(len(ev), int))
            reported = [np.isfinite(sp.get(m, np.full(len(ev), np.nan))) for m in self.metrics]
            failed = int(np.sum(~np.all(reported, axis=0)))      # points SPICE gave no usable number for
            if failed:
                self.log(f"  SPICE: {int(np.sum(status == 1))} did not converge, "
                         f"{int(np.sum(status == 2))} settled on a bias far from the circuit's "
                         f"-- excluded from scoring and fitting")
            # the same sizes on the bare tables, for comparison
            devices = model.devices
            model.use_devices(None)
            bare = model.evaluate_sizes(ev.sizes)
            model.use_devices(devices)

            entry = {"pass": k, "points": len(ev), "draw": drawn, "spice_failed": failed,
                     "spice_no_convergence": int(np.sum(status == 1)),
                     "spice_wrong_bias": int(np.sum(status == 2)), "metrics": {}}
            if model.space is not generic:     # drawn inside the zoomed region
                entry["region"] = model.space.to_yaml()
            for m in self.metrics:
                ref = sp.get(m, np.full(len(ev), np.nan))
                entry["metrics"][m] = {
                    "tables": stats(error(self.kinds[m], bare.metrics[m], ref, self.crossover[m])),
                    "devices": stats(error(self.kinds[m], ev.raw_metrics[m], ref, self.crossover[m])),
                    "surrogate": stats(error(self.kinds[m], ev.metrics[m], ref, self.crossover[m]))}
            entry["within_tolerance"] = self._within(entry)
            self._log_pass(entry)
            new_rows = [self._row(k, i, ev, bare, sp) for i in range(len(ev))]
            if self.spice_only:                        # what SPICE alone measures, for zoom to learn
                spb = blind_batch.run(ev, f"pass-{k}", jobs) if blind_batch is not None else {}
                blind = {m: np.asarray(sp[m] if m in sp else spb.get(m, np.full(len(ev), np.nan)), float)
                         for m in self.spice_only}
                data_blind = _concat(data_blind, blind)
                for i, row in enumerate(new_rows):
                    for m in self.spice_only:
                        row[f"spice.{m}"] = float(blind[m][i])
                self.log("  SPICE-only: " + ", ".join(
                    f"{m} met by {int(np.sum(self._meets(m, blind[m])))} of {int(np.sum(np.isfinite(blind[m])))}"
                    for m in self.spice_only))
            # the same points at every other corner: SPICE there, each scored before fitting
            if others:
                entry["corners"] = {}
            for c in others:
                evc = drawer.at(ev, c)
                spc = batch.run(evc, f"pass-{k}@{c}", jobs, corner=c)
                with model.at_corner(c):
                    model.use_devices(None)
                    barec = model.evaluate_sizes(ev.sizes)
                sub = {"metrics": {}, "spice_failed": int(np.sum(spc.get("spice_status", 0) != 0))}
                for m in self.metrics:
                    ref = spc.get(m, np.full(len(ev), np.nan))
                    sub["metrics"][m] = {
                        "tables": stats(error(self.kinds[m], barec.metrics[m], ref, self.crossover[m])),
                        "devices": stats(error(self.kinds[m], evc.raw_metrics[m], ref, self.crossover[m])),
                        "surrogate": stats(error(self.kinds[m], evc.metrics[m], ref, self.crossover[m]))}
                sub["within_tolerance"] = self._within(sub)
                entry["corners"][c] = sub
                self.log(f"  at {c}:" + (f" (SPICE gave no usable number for {sub['spice_failed']})"
                                         if sub["spice_failed"] else ""))
                self._log_pass(sub)
                corner_spice[c] = _concat(corner_spice[c], dict(spc))
                for i, row in enumerate(new_rows):
                    for m in self.metrics:
                        row[f"spice.{m}@{c}"] = float(spc.get(m, np.full(len(ev), np.nan))[i])
                        row[f"surrogate.{m}@{c}"] = float(evc.metrics[m][i])
                        row[f"devices.{m}@{c}"] = float(evc.raw_metrics[m][i])
                        row[f"tables.{m}@{c}"] = float(barec.metrics[m][i])
            rows.extend(new_rows)

            data_sizes = _concat(data_sizes, ev.sizes)
            data_spice = _concat(data_spice, dict(sp))
            data_points = _concat(data_points, {n: np.asarray(v, float) for n, v in ev.points.items()})
            inside = all(entry["within_tolerance"].values()) and all(
                all(entry["corners"][c]["within_tolerance"].values()) for c in others)
            if inside:
                converged_at = k
                self.log("  every metric is inside its tolerance on fresh points"
                         + (" at every corner" if others else "") + " -> converged")
            focus = len(ev) if self.zoom else None      # zoomed: fit where the last pass drew
            surrogate.refit(data_sizes, data_spice, focus)
            entry["refit"] = {m: {"form": c.form, "cv_rmse": c.cv_rmse, "points": c.n}
                              for m, c in surrogate.metric.items()}
            self._log_fit(surrogate)
            for c in others:
                by_corner[c].refit(data_sizes, corner_spice[c], focus)
                entry["corners"][c]["refit"] = {m: {"form": x.form, "cv_rmse": x.cv_rmse, "points": x.n}
                                                for m, x in by_corner[c].metric.items()}
                self.log(f"  at {c}:")
                self._log_fit(by_corner[c])
            history.append(entry)
            if converged_at is not None:
                break
            if self.zoom and k < passes - 1:
                # (the modelled metrics too: a spec's ``learn_where`` may bound them)
                learn = ({"points": data_points, "active": set(self._zoom_learned),
                          "values": {**{m: data_spice[m] for m in self.metrics if m in data_spice}, **data_blind}}
                         if self.spice_only else None)
                entry["zoom"] = self._zoom(model, drawer, generic, seed + 1000 * k + 17, k, learn)

        region = model.space if model.space is not generic else None
        model.space = generic                  # the report shows the declared space, and the region
        final = self._final(surrogate, data_sizes, data_spice)
        final_corners = {c: self._final(by_corner[c], data_sizes, corner_spice[c]) for c in others}
        path = self._save(surrogate, baseline, history, rows, final, converged_at, by_corner, final_corners,
                          region)
        from .report import write_report
        write_report(self, model, surrogate, baseline, history, rows, final, converged_at)
        if others:
            self._corner_report(baseline, history, final, final_corners)
        self.log(f"\nsurrogate: {path}")
        self.log(f"report   : {self.out / 'report.md'}")
        return path

    def _zoom(self, model: ForwardModel, drawer, generic: DesignSpace, seed: int, step: int = 0,
              learn: dict | None = None) -> dict:
        """Locate the specs' region on the surrogate so far, over the whole declared
        space, and make it the space the next pass draws from. ``learn``: the SPICE-only
        metrics calibration has simulated, for zoom to learn (:func:`.zoom.locate`)."""
        t0 = time.time()
        model.space = generic
        found = locate(self.design.name, drawer, self._tolerance_doc(), self.zoom, seed, step,
                       None if step == 0 else getattr(self, "_centre", None), learn,
                       carried=getattr(self, "_carry", None))
        self._centre = found["centre"]
        self._carry = found["carry"]           # its best buildable designs, for the next zoom's screen
        top = found.get("topup")
        if top:
            self.log(f"  zoom: {top['random']} of {self.zoom.screen} random designs buildable; the screen "
                     f"took {top['carried']} from the last zoom and {top['sought']} from a search of the "
                     f"model ({top['seconds']:.0f} s)")
        self._zoom_learned = set(found.get("learned") or ())
        if found.get("added"):
            n = len(next(iter(learn["points"].values())))
            self.log(f"  zoom: the best design on the modelled specs was predicted to miss "
                     f"{', '.join(found['added'])} -- learned from {n} calibration points and searched again")
        model.space = narrowed(generic, found)
        best = (f"best {found['objective']} {found['best']:.4g}" if np.isfinite(found["best"])
                else "no design meets every spec yet: the least violating")
        kept = "" if found.get("moved", True) else "; the centre kept (no design better by more than the move)"
        self.log(f"  zoom: {found['designs']} designs searched, {found['feasible']} meet every spec "
                 f"with its margin; {best}{kept}; the region spans {found['kept']} of them "
                 f"({found['fraction']:.0%} of each range on average), {time.time() - t0:.0f} s")
        self.log(f"    {describe_space(model.space)}")
        return {k: found[k] for k in ("objective", "best", "designs", "feasible", "kept", "fraction",
                                      "moved", "learned", "added", "topup")} | {
            "seconds": round(time.time() - t0, 1), "region": model.space.to_yaml()}

    def _meets(self, metric: str, y) -> np.ndarray:
        """Whether each value meets ``specs:`` on ``metric`` (no margin); NaN does not."""
        b = (self.raw.get("specs") or {}).get(metric) or {}
        y = np.asarray(y, float)
        ok = np.isfinite(y)
        if b.get("min") is not None:
            ok &= y >= float(b["min"])
        if b.get("max") is not None:
            ok &= y <= float(b["max"])
        return ok

    def _spice_only(self, model: ForwardModel) -> list[str]:
        """The specs on metrics a testbench reports but the model neither predicts nor derives."""
        specs = self.raw.get("specs") or {}
        modelled = set(model.metrics) | set(DERIVED)
        reported = set().union(*(set(deck.reports) for deck in model.decks.values()))
        return [m for m in specs if m not in modelled and m in reported]

    def _tolerance_doc(self) -> dict:
        return {m: {"value": t, "kind": self.kinds[m], **({"floor": self.floor[m]} if self.floor.get(m) else {})}
                for m, t in self.tolerance.items()}

    # ------------------------------------------------------------------
    def _baseline(self, model: ForwardModel, batch: SpiceBatch) -> dict:
        """The drawn circuit: metrics, curves and operating points, model vs SPICE."""
        from ..rawfile import read_raw

        self.design.reset_sizes()
        spice = self.design.measure(check=False)
        resp = model.responses()
        ev = model.evaluate_sizes({c: {k: np.array([float(v)]) for k, v in p.items()}
                                   for c, p in self._drawn_sizes(model).items()})
        probes = batch.run(ev, "baseline")
        out = {"metrics": {}, "devices": {}, "curves": {}, "valid": bool(ev.valid[0]),
               "reason": ev.reason[0]}
        self.log("\nbaseline -- the circuit as drawn:"
                 + ("" if ev.valid[0] else f"  (outside the model's valid region: {ev.reason[0]})"))
        for m in self.metrics:
            if m in resp["metrics"] and m in spice:
                mod = resp["metrics"][m]
                e = float(error(self.kinds[m], mod, spice[m], self.crossover.get(m)))
                out["metrics"][m] = {"model": mod, "spice": spice[m], "error": e}
                self.log(f"  {m:18s} model {mod:11.4g}  spice {spice[m]:11.4g}  error {e:+8.3f} {self._unit(m)}")
        for cell, d in resp["devices"].items():
            sid = probes.get(f"dev_{cell}_id".lower(), [np.nan])[0]
            sgm = probes.get(f"dev_{cell}_gm".lower(), [np.nan])[0]
            out["devices"][cell] = {"model_id": d["id"], "spice_id": abs(sid),
                                    "model_gm_id": d["gm_id"], "spice_gm_id": sgm / abs(sid) if sid else np.nan,
                                    "model_vds": d["vds"],
                                    "spice_vds": abs(probes.get(f"dev_{cell}_vds".lower(), [np.nan])[0]),
                                    "model_vgs": d["vgs"],
                                    "spice_vgs": abs(probes.get(f"dev_{cell}_vgs".lower(), [np.nan])[0])}
        sim = self.design.workdir
        for tb in model.decks:
            raw = sim / f"{tb}.raw"
            if not raw.is_file():
                continue
            for plot in read_raw(raw):
                if "ac" in resp and plot.plotname.lower().startswith("ac"):
                    a, b = model.decks[tb].probe()
                    node, ref = f"v({a.lower()})", (f"v({b.lower()})" if b else None)
                    if node in plot and (ref is None or ref in plot):
                        h = np.asarray(plot[node]) - (np.asarray(plot[ref]) if ref else 0.0)
                        out["curves"]["ac"] = {"f": resp["ac"][0].tolist(),
                                               "model": [resp["ac"][1].real.tolist(), resp["ac"][1].imag.tolist()],
                                               "spice_f": np.real(plot["frequency"]).tolist(),
                                               "spice": [np.real(h).tolist(), np.imag(h).tolist()]}
                if "noise" in resp and "inoise_spectrum" in plot:
                    out["curves"]["noise"] = {"f": resp["noise"][0].tolist(), "model": resp["noise"][1].tolist(),
                                              "spice_f": np.real(plot["frequency"]).tolist(),
                                              "spice": np.real(plot["inoise_spectrum"]).tolist()}
        return out

    def _corner_baselines(self, model: ForwardModel, batch: SpiceBatch) -> dict:
        """The drawn circuit at every other corner: the model (that corner's tables
        and characterization, no tier 2) against SPICE on the same decks there."""
        drawn = {c: {k: np.array([float(v)]) for k, v in p.items()} for c, p in self._drawn_sizes(model).items()}
        out = {}
        for c in self.corners[1:]:
            with model.at_corner(c):
                ev = model.evaluate_sizes(drawn)
            sp = batch.run(ev, f"baseline@{c}", corner=c)
            self.log(f"\nbaseline at {c} -- the circuit as drawn:"
                     + ("" if ev.valid[0] else f"  (outside the model's valid region: {ev.reason[0]})"))
            out[c] = {}
            for m in self.metrics:
                if m in ev.metrics and m in sp and np.isfinite(sp[m][0]):
                    mod, spi = float(ev.metrics[m][0]), float(sp[m][0])
                    e = float(error(self.kinds[m], mod, spi, self.crossover.get(m)))
                    out[c][m] = {"model": mod, "spice": spi, "error": e}
                    self.log(f"  {m:18s} model {mod:11.4g}  spice {spi:11.4g}  error {e:+8.3f} {self._unit(m)}")
        return out

    def _corner_report(self, baseline, history, final, final_corners) -> None:
        """A section of report.md for the corners: the drawn circuit at each, and
        the last pass's p90 on fresh points per corner."""
        cs = self.corners
        base = baseline.get("metrics", {})
        lines = ["", "## Process corners", "",
                 f"Design mode runs at the reference corner, **{cs[0]}**; every other corner evaluates "
                 "the same sizes on its own lookup tables and width characterization, with its own "
                 "tier-2 calibration, and SPICE runs the same decks with the `.lib` section of that "
                 "corner. The model has converged when every corner is inside tolerance.", "",
                 "**The circuit as drawn** (model before tier 2, against SPICE):", "",
                 "| metric | " + " | ".join(f"{c} model | {c} SPICE" for c in cs) + " |",
                 "| --- | " + " | ".join("---: | ---:" for _ in cs) + " |"]
        for m in self.metrics:
            cells = []
            for c in cs:
                b = base.get(m) if c == cs[0] else baseline.get("corners", {}).get(c, {}).get(m)
                cells += ([f"{b['model']:.4g}", f"{b['spice']:.4g}"] if b else ["–", "–"])
            lines.append(f"| {m} | " + " | ".join(cells) + " |")
        last = history[-1]
        lines += ["", f"**p{PERCENTILE} |error| on the last pass's fresh points** (surrogate):", "",
                  "| metric | tolerance | " + " | ".join(cs) + " |",
                  "| --- | ---: | " + " | ".join("---:" for _ in cs) + " |"]
        for m in self.metrics:
            vals = [last["metrics"][m]["surrogate"].get(f"p{PERCENTILE}")]
            vals += [last.get("corners", {}).get(c, {}).get("metrics", {}).get(m, {}).get("surrogate", {})
                     .get(f"p{PERCENTILE}") for c in cs[1:]]
            tol = self.tolerance.get(m)
            lines.append(f"| {m} ({self._unit(m)}) | {'' if tol is None else f'{tol:g}'} | "
                         + " | ".join("–" if v is None else f"{v:.3g}" for v in vals) + " |")
        report = self.out / "report.md"
        write_text(report, report.read_text(encoding="utf-8") + "\n".join(lines) + "\n")

    @staticmethod
    def _drawn_sizes(model: ForwardModel) -> dict:
        net = model.nets[model.bias_tb]
        sizes = model.drawn_sizes()
        sizes.update({s.cell: {"value": s.dc} for s in net.c.sources if s.cell})
        return sizes

    def _unit(self, m):
        if self.kinds[m] in ("rel", "mix"):
            return "%"
        u = unit_for(m)
        return u.symbol if u else ""

    def _within(self, entry) -> dict:
        out = {}
        for m, s in entry["metrics"].items():
            tol = self.tolerance.get(m)
            p = s["surrogate"].get(f"p{PERCENTILE}")
            out[m] = bool(tol is None or (p is not None and p <= tol))
        return out

    def _log_pass(self, entry):
        self.log(f"  p{PERCENTILE} |error|    {'tables':>11s} {'+ widths':>11s} {'surrogate':>11s} {'tolerance':>10s}")
        for m, s in entry["metrics"].items():
            cols = " ".join(f"{s[v].get(f'p{PERCENTILE}', np.nan):8.3f} {self._unit(m):2s}" for v in VERSIONS)
            tol = self.tolerance.get(m)
            flag = "ok" if entry["within_tolerance"][m] else "--"
            self.log(f"  {m:16s} {cols} {'' if tol is None else f'{tol:g}':>8s} {flag}")

    def _log_fit(self, s: Surrogate):
        self.log(f"  tier 2 refitted on {next(iter(s.metric.values())).n if s.metric else 0} points: "
                 + ", ".join(f"{k} {m.form}" for k, m in s.metric.items()))

    def _row(self, k, i, ev, bare, sp) -> dict:
        status = sp.get("spice_status", np.zeros(len(ev), int))
        row = {"pass": k, "point": i,
               "spice_status": ("ok", "no DC convergence", "wrong bias")[int(status[i])]}
        row.update({name: float(v[i]) for name, v in ev.points.items()})
        for cell, p in ev.sizes.items():
            for param, v in p.items():
                row[f"{cell}.{param}"] = float(v[i])
        for m in self.metrics:
            row[f"spice.{m}"] = float(sp.get(m, np.full(len(ev), np.nan))[i])
            row[f"surrogate.{m}"] = float(ev.metrics[m][i])
            row[f"devices.{m}"] = float(ev.raw_metrics[m][i])
            row[f"tables.{m}"] = float(bare.metrics[m][i])
        return row

    def _final(self, s: Surrogate, sizes, spice) -> dict:
        ev = s.predict_sizes(sizes)
        return {m: stats(error(self.kinds[m], ev.metrics[m], spice[m], self.crossover.get(m))) for m in self.metrics}

    def _save(self, surrogate, baseline, history, rows, final, converged_at,
              by_corner=None, final_corners=None, region: DesignSpace | None = None) -> Path:
        with open(self.out / "samples.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        doc = {
            "project": self.design.name,
            "topology": self.design.cell,
            "created": datetime.now().isoformat(timespec="seconds"),
            "model": "model/model.json",
            "design": self.space.to_yaml(),
            "fingers": self.fingers.to_yaml(),
            "metrics": self.metrics,
            "tolerance": self._tolerance_doc(),
            # the zoomed region the last pass drew in, and the inverse flow searches
            **({"region": region.to_yaml()} if region is not None else {}),
            # SPICE-only specs calibration simulated, and those zoom learned (the inverse
            # flow searches under these from the start, fitted on samples.csv)
            **({"spice_only": list(self.spice_only), "zoom_learned": sorted(self._zoom_learned)}
               if getattr(self, "spice_only", None) else {}),
            "error_statistic": f"p{PERCENTILE} of |error| on fresh points",
            "converged_at_pass": converged_at,
            "baseline": {k: v for k, v in baseline.items() if k != "curves"},
            "passes": history,
            "final_in_sample": final,
            "calibration": surrogate.to_json(),
            "corners": self.corners,
            **({"calibration_corners": {c: s.to_json() for c, s in by_corner.items()},
                "final_in_sample_corners": final_corners} if by_corner else {}),
        }
        write_text(self.out / "baseline_curves.json", json.dumps(baseline.get("curves", {})))
        path = self.out / "surrogate.json"
        write_text(path, json.dumps(doc, indent=2, default=float))
        return path


    def report(self) -> Path:
        """Rebuild report.md and its figures from a finished run's saved results --
        no SPICE, no model rebuild. For changing the report, not the model."""
        from .report import write_report

        doc = json.loads((self.out / "surrogate.json").read_text(encoding="utf-8"))
        model = ForwardModel.load(self.out / "model")
        surrogate = Surrogate.from_json(model, doc["calibration"])     # the report is the reference's
        baseline = dict(doc["baseline"])
        curves = self.out / "baseline_curves.json"
        baseline["curves"] = json.loads(curves.read_text(encoding="utf-8")) if curves.is_file() else {}
        with open(self.out / "samples.csv", newline="") as f:
            rows = [{k: (v if k == "spice_status" else float(v)) for k, v in r.items()}
                    for r in csv.DictReader(f)]
        for r in rows:
            r["pass"], r["point"] = int(r["pass"]), int(r["point"])
        write_report(self, model, surrogate, baseline, doc["passes"], rows,
                     doc["final_in_sample"], doc["converged_at_pass"])
        if doc.get("calibration_corners"):          # a run over several corners: their section too
            self._corner_report(baseline, doc["passes"], doc["final_in_sample"],
                                doc.get("final_in_sample_corners", {}))
        return self.out / "report.md"


def surrogate_from_doc(model: ForwardModel, doc: dict, crossover: dict | None = None):
    """The calibrated surrogate a ``surrogate.json`` holds: the reference corner's
    :class:`Surrogate`, or -- for a model over several corners -- a
    :class:`CornerSurrogate` with every corner's tier 2."""
    reference = Surrogate.from_json(model, doc["calibration"])
    reference.crossover = crossover or {}
    corners = doc.get("calibration_corners")
    if not corners or len(model.corners) < 2:
        return reference
    by = {model.corners[0]: reference}
    for c, d in corners.items():
        s = Surrogate.from_json(model, d, corner=c)
        s.crossover = crossover or {}
        by[c] = s
    return CornerSurrogate(model, reference.kinds, by, crossover)


def load_surrogate(project: str, region: bool = True):
    """The calibrated forward model a previous ``asz forward`` saved (over every
    corner it was built for). A zoomed model's space is the region it was verified
    in; ``region=False`` keeps the declared space instead."""
    design = Design(project)
    out = design.results_dir / "forward"
    doc = json.loads((out / "surrogate.json").read_text(encoding="utf-8"))
    model = ForwardModel.load(out / "model")
    if region and doc.get("region"):           # a zoomed model: verified, and searched, there
        model.space = DesignSpace.from_yaml(doc["region"])
    return surrogate_from_doc(model, doc)
