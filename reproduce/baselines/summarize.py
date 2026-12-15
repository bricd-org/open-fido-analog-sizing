"""reproduce/baselines/summary.md from the runs in reproduce/baselines/results/.

  python reproduce/baselines/summarize.py
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CHECK = ("50", "100", "200", "300", "1000", "3000")


def ours(project: str) -> dict:
    """The repo's own flow: calibration points + SPICE checks, from its committed results."""
    sur = json.loads((REPO / "projects" / project / "results" / "forward" / "surrogate.json").read_text())
    inv = json.loads((REPO / "projects" / project / "results" / "inverse" / "design.json").read_text())
    cal = len(list(csv.DictReader(open(REPO / "projects" / project / "results" / "forward" / "samples.csv"))))
    checks = sum(r["candidates"] for r in inv["rounds"])
    passed = [r for r in inv["rounds"] if r["passed_in_spice"]]
    first = cal + 1 if passed and passed[0]["round"] == 0 else None
    total = cal + checks
    best = inv["objective"]["spice"]
    times = {}
    tf = REPO / "reproduce" / "times.tsv"
    if tf.is_file():
        for r in csv.DictReader(open(tf), delimiter="\t"):
            times[r["step"]] = int(r["seconds"])
    wall = times.get(f"{project}_forward", 0) + times.get(f"{project}_inverse", 0)
    return {"cal": cal, "checks": checks, "total": total, "first": first, "best": best,
            "wall": wall, "all_met": inv["all_specs_met"], "passes": len(sur.get("passes", []))}


def calib_feasible(project: str, specs: list[dict], obj: str = "power_uw"):
    """How many calibration points already met every spec SPICE measured on them (power =
    isup x VDD if only isup was kept; area = sum of W*L). Returns (count, best objective, its
    index, specs not measured on the calibration points)."""
    rows = list(csv.DictReader(open(REPO / "projects" / project / "results" / "forward" / "samples.csv")))
    vdd = 1.8
    n, best, at = 0, None, None
    unmeasured = set()
    for i, r in enumerate(rows):
        m = {}
        for k, v in r.items():
            if k.startswith("spice.") and v not in ("", None):
                try:
                    m[k[6:]] = float(v)
                except ValueError:
                    pass
        if "power_uw" not in m and "isup_ua" in m:
            m["power_uw"] = m["isup_ua"] * vdd
        cells = [k[:-2] for k in r if k.endswith(".W") and f"{k[:-2]}.L" in r]
        if cells:
            m["area_um2"] = sum(float(r[f"{c}.W"]) * float(r[f"{c}.L"]) for c in cells)
        ok = True
        for s in specs:
            if s["metric"] not in m:
                unmeasured.add(s["metric"])
                continue
            v = m[s["metric"]]
            ok &= bool(np.isfinite(v) and (s["min"] is None or v >= s["min"])
                       and (s["max"] is None or v <= s["max"]))
        if ok:
            n += 1
            if obj in m and (best is None or m[obj] < best):
                best, at = m[obj], i + 1
    return n, best, at, sorted(unmeasured)


def fmt(v):
    if v is None:
        return "–"
    if v == "stopped":
        return "(stopped)"
    return f"{v:.2f}"


def label(d: dict, short: bool = False) -> str:
    """The method's name, marked when it searched the circuit's raw parameters."""
    if "WEIBO" in d["method"]:
        base = "WEIBO" if short else "WEIBO (BO)"
    elif d["method"].startswith("SCBO"):
        base = "SCBO"
    else:
        base = "DE" if short else "DE on SPICE"
    return base + (" raw" if short else ", raw W/L/V") * (d.get("space") == "raw")


def section(project: str) -> list[str]:
    runs = sorted((HERE / "results").glob(f"{project}_*.json"))
    docs = [json.loads(p.read_text()) for p in runs]
    if not docs:
        return []
    specs = docs[0]["specs"]
    obj = docs[0].get("objective", "power_uw")
    unit = "µA" if obj.endswith("_ua") else "µW"
    raw = next((d for d in docs if d.get("space") == "raw"), None)
    model = next((d for d in docs if d.get("space") != "raw"), None)
    o = ours(project)
    cn, cbest, cat, unmeasured = calib_feasible(project, specs, obj)
    head = ("| method | seed | SPICE designs run | first design meeting every spec (SPICE designs) | "
            + " | ".join(f"best {unit} @ {c}" for c in CHECK)
            + f" | final best {unit} | unrealisable proposals (no SPICE) | SPICE failures | wall time |")
    sp = ", ".join(f"{s['metric']} {'≥ ' + format(s['min'], 'g') if s['min'] is not None else '≤ ' + format(s['max'], 'g')}"
                   for s in specs)
    lines = [f"## {project}", "",
             (f"Design vector: {len(model['design_vector'])} variables ({', '.join(model['design_vector'])}). "
              if model else "")
             + (f"Raw design vector (runs marked raw W/L/V): {len(raw['design_vector'])} variables "
                f"({', '.join(raw['design_vector'])}). " if raw else "")
             + f"Specs: {sp}; objective: minimise {obj}.", "",
             head, "| " + " | ".join(["---"] * (len(CHECK) + 8)) + " |"]
    for d in docs:
        lines.append(f"| {label(d)} | {d['seed']} | {d['spice_designs']} | {d['first_feasible_at'] or '–'} | "
                     + " | ".join((fmt(d["best_final"]) + "†" if d["best_at"].get(c) == "stopped"
                                   and d["best_final"] is not None else fmt(d["best_at"].get(c)))
                                  for c in CHECK)
                     + f" | {fmt(d['best_final'])} | {d['unrealisable_proposals']} | {d['spice_failed']} | "
                     f"{d['wall_s'] / 60:.1f} min |")
    best_at = {c: (fmt(o["best"]) + "†" if int(c) >= o["total"] else "–") for c in CHECK}
    lines.append(f"| this work (`asz forward` + `asz inverse`) | 1 | {o['total']} ({o['cal']} calibration + "
                 f"{o['checks']} checks) | {o['first'] or '–'} | " + " | ".join(best_at[c] for c in CHECK)
                 + f" | {fmt(o['best'])} | – | – | {o['wall'] / 60:.1f} min |")
    lines += ["", f"- This work: {o['cal']} calibration points (each one design point through the same "
                  f"testbenches) plus {o['checks']} SPICE checks of the inverse step's candidates, all of which "
                  f"passed (the first check is its first feasible design); the one-time width characterization "
                  f"(device-level decks, not circuit designs) is not counted."]
    if cn:
        lines.append(f"- Of the {o['cal']} calibration points themselves (a design-agnostic Latin hypercube), "
                     f"{cn} already meet every spec SPICE measured on them; the best is "
                     f"{cbest:.2f} {unit} (point {cat})" + (f" -- {', '.join(unmeasured)} not measured on them" if unmeasured else "") + ".")
    else:
        lines.append(f"- None of the {o['cal']} calibration points meets every spec SPICE measured on them"
                     + (f" ({', '.join(unmeasured)} not measured on them)" if unmeasured else "") + ".")
    for d, path in zip(docs, runs):
        rows = list(csv.DictReader(open(path.with_suffix(".csv")))) if path.with_suffix(".csv").is_file() else []
        hit = next((int(r["n"]) for r in rows if r["feasible"] == "True"
                    and float(r[obj]) <= o["best"] * (1 + 1e-9)), None)
        lines.append(f"- {label(d, True)} seed {d['seed']}: first design meeting every "
                     f"spec at or below this work's {o['best']:.2f} {unit} after "
                     + (f"{hit} SPICE designs." if hit else f"-- (not within its {d['spice_designs']})."))
    for d in docs:
        b = d.get("best_design")
        if b:
            lines.append(f"- {label(d, True)} seed {d['seed']} best design (SPICE design "
                         f"#{b['n']}): " + ", ".join(f"{s['metric']} {b.get(s['metric'], float('nan')):.4g}"
                                                     for s in specs if s["metric"] in b) + ".")
        if "stopped" in d:
            lines.append(f"- {label(d, True)} seed {d['seed']}: {d['generations']} generations of {d['population']}, stopped on "
                         f"{d['stopped']}.")
    return lines + [""]


def main():
    projects = sorted({p.name.split("_")[0] for p in (HERE / "results").glob("*.json")},
                      key=lambda x: (x != "5t-ota-zoom", x))
    lines = ["# SPICE-in-the-loop baselines", "",
             "Generated by `python reproduce/baselines/summarize.py` from `reproduce/baselines/results/`.", "",
             "Problem: the design vector and decode of `asz inverse <project>` (each group's gm/ID, its L "
             "as an index into the lookup table's lengths, bias currents in log, node voltages linear); the "
             "forward model only turns a point into widths and bias-source values, and every metric is "
             "SPICE's, from the decks the inverse flow's SPICE check runs. A point passes exactly as in that "
             "check: SPICE converged on a sane bias (`spice_status == 0`) and every spec met at its bound, "
             "SPICE-only ones included, no margin. A point the model cannot size counts as infeasible and "
             "costs no SPICE run (\"unrealisable proposals\"). Runs marked raw W/L/V use nothing of this work "
             "(reproduce/baselines/raw_loop.py): each transistor group's width (0.42 um to 1 mm) and length "
             "(the project's length range), both in log, and every bias source from 0 to VDD; no point is "
             "screened, so every proposal is a SPICE run.", ""]
    for p in projects:
        lines += section(p)
    lines += ["Notes:", "",
              "- WEIBO: realisability is a free, known constraint inside its acquisition (the candidate pool "
              "holds realisable points only), so its unrealisable proposals are the initial Latin hypercube's. "
              "DE proposes freely; its unrealisable trial vectors score as infeasible without a SPICE run.",
              "- Wall times are not like for like: the baselines run their decks in a container-local temporary "
              "directory (5T-OTA: about 1.3 s of wall time per 3-testbench design, 8 decks in parallel), the "
              "paper's flow on the bind mount (about 4.6 s per 5T-OTA design); compare SPICE-design counts. "
              "WEIBO's wall time is mostly its own GP fits and acquisition search, which grow with the data "
              "(5T-OTA: about 1 min per batch of 8 near 300 points; FDDA, 20 variables and a model ~8x slower "
              "to size: about 4 min).",
              "- WEIBO settings: 20 initial LHS designs, batches of 8 by kriging believer, Matern-5/2 ARD GPs; "
              "acquisition pool 10 000 LHS points + 5 x 120 local perturbations per batch (5T-OTA), 2 000 + "
              "5 x 40 (FDDA). For the FDDA, CMRR and PSRR (SPICE-only specs, ~200 dB with no mismatch) were "
              "checked in SPICE on every design and modelled by a GP only after SPICE saw one missed (it did, "
              "late in the run). DE: scipy, population 12 per variable, mutation (0.5, 1), recombination 0.7, "
              "the inverse flow's penalty score with no margin; stops at the budget, or 10 generations after the best feasible design last improved (patience starts at the first feasible design).",
              "- The SPICE-in-the-loop optimisers check specs with no margin and end on the bounds "
              "(5T-OTA WEIBO: GBW 20.00 MHz; FDDA WEIBO: gain 72.1 dB, GBW 1.00 MHz); this work designs "
              "inside each spec by the model's tolerance (5T-OTA: GBW 20.59 MHz), which costs it some power.",
              "- SCBO (spice_scbo.py, raw parameters only): the constrained trust-region BO of Eriksson and "
              "Poloczek (AISTATS 2021) on the same GPs as WEIBO: the same 20 initial designs, then batches of 8 "
              "by constrained Thompson sampling on Sobol candidates inside a trust region centred on the best "
              "design; the region doubles after 3 improving batches in a row and halves after max(4, dim) / 8 "
              "batches without one (TuRBO's settings), and restarts when it falls below 0.5^7.",
              "- †: the run ended before that budget (its budget reached, early stop, or -- for this work -- "
              "done); the value is its final best. –: no design meeting every spec yet."]
    (HERE / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
