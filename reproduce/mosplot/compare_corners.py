"""Mosplot's 5T-OTA designs at the ss and ff corners, simulated in the 5T-OTA corner testbenches
at that corner, and both predictors scored on the same SPICE results:

  mosplot   its recorner: geometry frozen at tt, the reference current into the tail mirror's
            diode held, the operating point re-solved on that corner's tables (mos5t.py recorner
            -> sample_<corner>.json)
  T1 / T2   this work's corner model (projects/5t-ota-corners-zoom: per-corner tables, width
            characterization and tier-2 calibration) at the same sizes and bias, before and
            after tier 2

As at tt (compare_5t.py), the 5t-ota topology biases the tail with V1, so at each corner V1 is set
by Newton steps on the OP testbench until the SPICE tail current equals Mosplot's tail current at
that corner -- what its mirror enforces.

  python reproduce/mosplot/compare_corners.py sample [ss ff] -> compare_corners_<corners>.csv, _summary.json
  python reproduce/mosplot/compare_corners.py optimize   -> compare_optimize_corners.csv
  python reproduce/mosplot/compare_corners.py rescore    -> T1/T2 of those CSVs re-predicted on the
                                                            current model, no SPICE (the testbenches of
                                                            projects/5t-ota-corners and -zoom are the same)
Run on the host in the gmid env from the repo root."""
import csv
import json
import os
import sys
from pathlib import Path

import numpy as np

from analog_sizing.forward.flow import surrogate_from_doc
from analog_sizing.forward.model import ForwardModel
from analog_sizing.inverse.flow import drawing_sizes
from analog_sizing.workflow import Design

HERE = Path(__file__).resolve().parent
PROJECT = Path("projects/5t-ota-corners-zoom")
MAP = {"M1": "M1a", "M2": "M1a", "M3": "M2a", "M4": "M2a", "M5": "M3"}
KEYS = ("gain_db", "gbw_mhz", "pm_deg", "isup_ua")


def sizes_of(rec, v1):
    s = {c: {"W": rec["W"][m], "L": rec["L"][m], "nf": 1, "m": 1} for c, m in MAP.items()}
    s["V1"] = {"value": v1}
    return s


def spice(rec, corner):
    """The design at ``corner`` in SPICE, its tail current matched to Mosplot's there."""
    des = Design(os.environ.get("SIM_PROJECT", PROJECT.name))   # a copy, to run corners side by side
    des.topology.conditions["corner"] = corner
    i_target = 2 * rec["ID"]["M1a"] * 1e6
    gmid5 = rec["GMID"]["M3"] if "GMID" in rec else rec["knobs"]["M3_GMID"]
    v1 = rec["VBN"]
    for it in range(10):
        des.reset_sizes()
        des.set_sizes(drawing_sizes(des, sizes_of(rec, v1)))
        i = des.run("diso_amp_OP", check=False).measurements.get("isup_ua")
        if i is None or not np.isfinite(i) or i <= 0:
            return None, v1, it
        if abs(i / i_target - 1) < 2e-3:
            break
        v1 += float(np.clip((i_target / i - 1) / gmid5, -0.05, 0.05))
    return des.measure(check=False), v1, it


def ours(surrogate, rec, v1, corner):
    sz = {c: {k: np.array([float(v)]) for k, v in p.items()} for c, p in sizes_of(rec, v1).items()}
    ev = surrogate.by_corner[corner].predict_sizes(sz)
    return ({k: float(v[0]) for k, v in ev.raw_metrics.items()},
            {k: float(v[0]) for k, v in ev.metrics.items()})


def row_for(n, corner, rec, m, v1, it, surrogate):
    t1, t2 = ours(surrogate, rec, v1, corner)
    mp = rec["specs"]
    return {"n": n, "corner": corner, "v1": v1, "newton": it, "i_target_ua": 2 * rec["ID"]["M1a"] * 1e6,
            **{f"spice.{k}": m.get(k) for k in KEYS + ("power_uw", "vnoise_nv_rthz", "vout_v")},
            "mosplot.gain_db": mp["AC Gain (dB)"], "mosplot.gbw_mhz": mp["GBW"] / 1e6, "mosplot.pm_deg": mp["PM"],
            "mosplot.isup_ua": mp["Itotal"] * 1e6,
            **{f"T1.{k}": t1.get(k) for k in KEYS}, **{f"T2.{k}": t2.get(k) for k in KEYS}}


def summarize(rows):
    out = {}
    for corner in sorted({r["corner"] for r in rows}):
        rs = [r for r in rows if r["corner"] == corner]
        out[corner] = {}
        for p in ("mosplot", "T1", "T2"):
            e = {}
            for k, rel in (("gain_db", False), ("gbw_mhz", True), ("pm_deg", False)):
                s = np.array([r[f"spice.{k}"] for r in rs], float)
                y = np.array([r[f"{p}.{k}"] for r in rs], float)
                err = 100 * (y / s - 1) if rel else y - s
                ok = np.isfinite(err)
                e[k] = {"p90": float(np.percentile(np.abs(err[ok]), 90)), "mean": float(np.mean(err[ok])),
                        "n": int(ok.sum())}
            out[corner][p] = e
    return out


def rescore(surrogate):
    """T1/T2 of the saved comparisons re-predicted on ``surrogate``, at each row's sizes and V1;
    SPICE and Mosplot are kept as they are."""
    samples = {c: json.loads((HERE / f"sample_{c}.json").read_text()) for c in ("ss", "ff")}
    optimized = json.loads((HERE / "optimize_corners.json").read_text())["corners"]
    for path in sorted(HERE.glob("compare_corners_*.csv")) + [HERE / "compare_optimize_corners.csv"]:
        rows = list(csv.DictReader(open(path)))
        for r in rows:
            rec = optimized[r["corner"]] if path.name.startswith("compare_optimize") else samples[r["corner"]][int(r["n"])]
            t1, t2 = ours(surrogate, rec, float(r["v1"]), r["corner"])
            r.update({f"T1.{k}": t1.get(k) for k in KEYS}); r.update({f"T2.{k}": t2.get(k) for k in KEYS})
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader(); w.writerows(rows)
        if not path.name.startswith("compare_optimize"):
            summary = summarize(rows)
            path.with_name(path.stem + "_summary.json").write_text(json.dumps(summary, indent=1))
            print(path.name, json.dumps({c: {p: {k: round(v["p90"], 3) for k, v in e.items()} for p, e in s.items()}
                                         for c, s in summary.items()}))
        else:
            print(path.name, "re-predicted")


def main(which):
    model = ForwardModel.load(PROJECT / "results/forward/model")
    surrogate = surrogate_from_doc(model, json.loads((PROJECT / "results/forward/surrogate.json").read_text()))
    if which == "rescore":
        return rescore(surrogate)
    if which == "sample":
        corners = sys.argv[2:] or ["ss", "ff"]
        jobs = [(n, c, r) for c in corners
                for n, r in enumerate(json.loads((HERE / f"sample_{c}.json").read_text())) if r is not None]
        name = "compare_corners_" + "_".join(corners)
    else:
        doc = json.loads((HERE / "optimize_corners.json").read_text())
        jobs = [(0, c, doc["corners"][c]) for c in ("tt", "ss", "ff") if c in doc["corners"]]
        name = "compare_optimize_corners"
    rows = []
    for n, c, rec in jobs:
        m, v1, it = spice(rec, c)
        if m is None:
            print(f"{c} {n}: no operating point", flush=True)
            continue
        row = row_for(n, c, rec, m, v1, it, surrogate)
        rows.append(row)
        print(f"{c} {n}: SPICE {row['spice.gain_db']:.2f} dB {row['spice.gbw_mhz']:.3f} MHz {row['spice.pm_deg']:.2f} | "
              f"Mosplot {row['mosplot.gain_db']:.2f} {row['mosplot.gbw_mhz']:.3f} {row['mosplot.pm_deg']:.2f} | "
              f"T2 {row['T2.gain_db']:.2f} {row['T2.gbw_mhz']:.3f} {row['T2.pm_deg']:.2f}", flush=True)
    with open(HERE / f"{name}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    if which == "sample":
        summary = summarize(rows)
        (HERE / f"{name}_summary.json").write_text(json.dumps(summary, indent=1))
        print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "sample")
