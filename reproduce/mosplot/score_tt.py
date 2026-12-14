"""Table IV's tt rows, per design: Mosplot's 40 random 5T-OTA designs, simulated in SPICE with
the tail current held at Mosplot's (compare_5t.py -> compare_sample.csv: SPICE, Mosplot and the
first-order script), and this work's model -- projects/5t-ota-corners-zoom at tt -- evaluated at
the same sizes and bias at both tiers: tier 1 (the tables with the width characterization) and
tier 2 (also the metric calibration). The testbenches are those of projects/5t-ota-corners-zoom, so
the saved SPICE results stand. Writes docs/figures/data/lut_errors_tt.csv, which
docs/figures/lut_error_figure.py draws.

    conda run -n gmid python reproduce/mosplot/score_tt.py
"""
import csv
import json
import warnings
from pathlib import Path

import numpy as np

from analog_sizing.forward.flow import surrogate_from_doc
from analog_sizing.forward.model import ForwardModel

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PROJECT = REPO / "projects/5t-ota-corners-zoom"
MAP = {"M1": "M1a", "M2": "M1a", "M3": "M2a", "M4": "M2a", "M5": "M3"}
KEYS = ("gain_db", "gbw_mhz", "pm_deg")

recs = json.loads((HERE / "sample.json").read_text())
rows = list(csv.DictReader(open(HERE / "compare_sample.csv")))
model = ForwardModel.load(PROJECT / "results/forward/model")
sur = surrogate_from_doc(model, json.loads((PROJECT / "results/forward/surrogate.json").read_text()))
tt = sur.by_corner["tt"] if getattr(sur, "by_corner", None) and "tt" in sur.by_corner else sur
out = []
for r in rows:
    rec = recs[int(r["n"])]
    sz = {c: {"W": np.array([rec["W"][m]]), "L": np.array([rec["L"][m]]), "nf": np.array([1.0]), "m": np.array([1.0])}
          for c, m in MAP.items()}
    sz["V1"] = {"value": np.array([float(r["v1"])])}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ev = tt.predict_sizes(sz)
    out.append({"n": r["n"], **{f"spice.{k}": r[f"spice.{k}"] for k in KEYS},
                **{f"script.{k}": r[f"first_order.{k}"] for k in KEYS},
                **{f"mosplot.{k}": r[f"mosplot.{k}"] for k in KEYS},
                **{f"tier1.{k}": f"{float(ev.raw_metrics[k][0]):.6g}" for k in KEYS},
                **{f"tier2.{k}": f"{float(ev.metrics[k][0]):.6g}" for k in KEYS}})
dst = REPO / "docs/figures/data/lut_errors_tt.csv"
with open(dst, "w", newline="") as f:
    f.write("# Table IV, tt: 40 Mosplot designs of the 5T-OTA -- SPICE and four predictors "
            "(reproduce/mosplot/score_tt.py; model: projects/5t-ota-corners-zoom at tt, tiers 1 and 2)\n")
    w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
    w.writeheader(); w.writerows(out)
for p in ("script", "mosplot", "tier1", "tier2"):
    e = []
    for k, rel in zip(KEYS, (False, True, False)):
        s = np.array([float(o[f"spice.{k}"]) for o in out]); y = np.array([float(o[f"{p}.{k}"]) for o in out])
        err = 100 * (y / s - 1) if rel else y - s
        e.append(f"{k} p90 {np.percentile(np.abs(err), 90):.3g} [{err.min():.3g}, {err.max():.3g}]")
    print(p, len(out), " | ".join(e))
print(dst.relative_to(REPO))
