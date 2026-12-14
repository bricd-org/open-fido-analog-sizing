"""Mosplot's 5T-OTA designs (sample.json, optimize.json from mos5t.py) simulated in the
projects/5t-ota-zoom testbenches, and every predictor scored on the same SPICE results:

  mosplot      Mosplot's model (its design.py: hand-written DC residuals, small-signal
               network built from the topology, tables at their own width)
  first_order  textbook first-order equations on the same table parameters (mos5t.py)
  bare / T1 / T2   this work's model at the same sizes and bias: bare tables, with the width
               characterization, and the calibrated surrogate

The tail is current-biased in Mosplot's netlist (a diode replica fed by a reference current);
the 5T-OTA topology biases it with a voltage source V1, so V1 is set by Newton steps on the OP
testbench until the SPICE tail current equals Mosplot's, which is what its mirror enforces.
Run on the host in the gmid env from the repo root:  python reproduce/mosplot/compare_5t.py [sample|optimize]"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

from analog_sizing.forward.flow import surrogate_from_doc
from analog_sizing.forward.model import ForwardModel
from analog_sizing.inverse.flow import drawing_sizes
from analog_sizing.workflow import Design

HERE = Path(__file__).resolve().parent
PROJECT = Path("projects/5t-ota-zoom")
MAP = {"M1": "M1a", "M2": "M1a", "M3": "M2a", "M4": "M2a", "M5": "M3"}   # 5T-OTA cell -> Mosplot device


def sizes_of(rec, v1):
    s = {c: {"W": rec["W"][m], "L": rec["L"][m], "nf": 1, "m": 1} for c, m in MAP.items()}
    s["V1"] = {"value": v1}
    return s


def spice(rec):
    des = Design("5t-ota-zoom")
    i_target = 2 * rec["ID"]["M1a"] * 1e6          # uA, the tail current Mosplot sized for
    gmid5 = rec["knobs"]["M3_GMID"]
    v1 = rec["VBN"]
    for it in range(8):
        des.reset_sizes()
        des.set_sizes(drawing_sizes(des, sizes_of(rec, v1)))
        i = des.run("diso_amp_OP", check=False).measurements.get("isup_ua")
        if i is None or not np.isfinite(i) or i <= 0:
            return None, v1, it
        if abs(i / i_target - 1) < 2e-3:
            break
        v1 += float(np.clip((i_target / i - 1) / gmid5, -0.05, 0.05))
    m = des.measure(check=False)
    return m, v1, it


def ours(surrogate, model, rec, v1):
    sz = {c: {k: np.array([float(v)]) for k, v in p.items()} for c, p in sizes_of(rec, v1).items()}
    ev = surrogate.predict_sizes(sz)
    t2 = {k: float(v[0]) for k, v in ev.metrics.items()}
    t1 = {k: float(v[0]) for k, v in ev.raw_metrics.items()}
    saved = model.devices
    model.use_devices(None)
    try:
        bare = {k: float(v[0]) for k, v in model.evaluate_sizes(sz).metrics.items()}
    finally:
        model.use_devices(saved)
    return bare, t1, t2


def main(which):
    recs = json.loads((HERE / f"{which}.json").read_text())
    recs = recs if isinstance(recs, list) else [recs]
    model = ForwardModel.load(PROJECT / "results/forward/model")
    doc = json.loads((PROJECT / "results/forward/surrogate.json").read_text())
    surrogate = surrogate_from_doc(model, doc)
    rows = []
    for n, rec in enumerate(recs):
        m, v1, it = spice(rec)
        if m is None:
            print(f"{n}: no operating point"); continue
        bare, t1, t2 = ours(surrogate, model, rec, v1)
        mp = rec["specs"]
        row = {"n": n, "v1": v1, "newton": it, "i_target_ua": 2 * rec["ID"]["M1a"] * 1e6,
               **{f"spice.{k}": m.get(k) for k in ("gain_db", "gbw_mhz", "pm_deg", "isup_ua", "power_uw", "vnoise_nv_rthz", "vout_v")},
               "mosplot.gain_db": mp["AC Gain (dB)"], "mosplot.gbw_mhz": mp["GBW"] / 1e6, "mosplot.pm_deg": mp["PM"],
               **{f"first_order.{k}": v for k, v in rec["first_order"].items()},
               **{f"bare.{k}": bare.get(k) for k in ("gain_db", "gbw_mhz", "pm_deg", "isup_ua")},
               **{f"T1.{k}": t1.get(k) for k in ("gain_db", "gbw_mhz", "pm_deg", "isup_ua")},
               **{f"T2.{k}": t2.get(k) for k in ("gain_db", "gbw_mhz", "pm_deg", "isup_ua")},
               **{f"W.{c}": rec["W"][d] for c, d in MAP.items() if c in ("M1", "M3", "M5")},
               **{f"L.{c}": rec["L"][d] for c, d in MAP.items() if c in ("M1", "M3", "M5")}}
        rows.append(row)
        print(f"{n}: SPICE gain {m.get('gain_db'):.2f} GBW {m.get('gbw_mhz'):.3f} PM {m.get('pm_deg'):.2f} | "
              f"Mosplot {row['mosplot.gain_db']:.2f} {row['mosplot.gbw_mhz']:.3f} {row['mosplot.pm_deg']:.2f} | "
              f"T2 {row['T2.gain_db']:.2f} {row['T2.gbw_mhz']:.3f} {row['T2.pm_deg']:.2f}", flush=True)
    with open(HERE / f"compare_{which}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader(); w.writerows(rows)
    summary = {}
    for p in ("mosplot", "first_order", "bare", "T1", "T2"):
        e = {}
        for k, rel in (("gain_db", False), ("gbw_mhz", True), ("pm_deg", False)):
            s = np.array([r[f"spice.{k}"] for r in rows], float)
            y = np.array([r[f"{p}.{k}"] for r in rows], float)
            err = 100 * (y / s - 1) if rel else y - s
            ok = np.isfinite(err)
            e[k] = {"p90": float(np.percentile(np.abs(err[ok]), 90)), "mean": float(np.mean(err[ok])), "n": int(ok.sum())}
        summary[p] = e
    (HERE / f"compare_{which}_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "sample")
