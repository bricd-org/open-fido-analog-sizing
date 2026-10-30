"""Stage 2, step 4: every transistor's feasible gm/ID, L and drain current.

    python src/stage2_feasible-region/gmid-ranges.py 5t-ota

Over the realizable designs that meet the specs: per transistor, the lengths it takes
and, per length, the span of gm/ID and of the drain current, with the width each
implies; per group, what its transistors share; the free currents. That is stage 2's
output, results/<design>/feasible-region/gmid-ranges.json. A sample of the designs
themselves goes to feasible-designs.csv, which step 5 draws from. The method: README.md.
"""

from __future__ import annotations

import argparse
import csv
import io
import sys

import numpy as np

from devices import realizable
from region import (inputs, load_json, meets, out_dir, rounded, save, save_json, shown, si, span,
                    within)

LEVEL0 = "level-0_ranges.json"
CSV = "feasible-designs.csv"
KEPT = 200   # feasible designs written to the CSV, at most
OP = {"L_um": "L_um", "gmid": "gmid", "ID": "ID_A", "W_um": "W_um", "VGS": "VGS_V",
      "VDS": "VDS_V", "VSB": "VSB_V"}   # an operating-point quantity -> its CSV column suffix


def by_length(o: dict[str, np.ndarray], mask: np.ndarray) -> list[dict]:
    """One row per length: how many feasible designs use it, and its spans."""
    rows = []
    for L in np.unique(o["L_um"][mask]):
        at = mask & (o["L_um"] == L)
        rows.append({"L_um": rounded(float(L)), "designs": int(at.sum()),
                     "gmid": span(o["gmid"][at]), "ID_A": span(o["ID"][at]),
                     "W_um": span(o["W_um"][at]), "VGS_V": span(o["VGS"][at])})
    return rows


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("design", help="a design level-ranges.py has run on: 5t-ota")
    args = parser.parse_args(argv[1:])

    run = inputs(args.design)
    space, designs = realizable(args.design, run)
    dc, folder = space.dc, out_dir(args.design)
    feasible = meets(run.guarded, designs.values)
    if not feasible.any():
        raise SystemExit(f"{args.design}: no realizable design meets the specs")
    level0 = load_json(folder / LEVEL0, f"level-ranges.py {args.design} 0")
    inside = within(designs.values, level0["blocks"])

    transistors = {}
    for t, o in designs.op.items():
        transistors[t] = {
            "model": dc.transistors[t].model,
            "group": dc.group_of(t),
            "L_um": sorted({rounded(float(x)) for x in o["L_um"][feasible]}),
            "gmid": span(o["gmid"][feasible]),
            "ID_A": span(o["ID"][feasible]),
            "W_um": span(o["W_um"][feasible]),
            "VGS_V": span(o["VGS"][feasible]),
            "VDS_V": span(o["VDS"][feasible]),
            "VSB_V": span(o["VSB"][feasible]),
            "fT_Hz": span(o["fT_Hz"][feasible]),
            "inside_level_0_ranges": {"L_um": sorted({rounded(float(x)) for x in o["L_um"][inside]}),
                                      "gmid": span(o["gmid"][inside]), "ID_A": span(o["ID"][inside])},
            "by_length": by_length(o, feasible),
        }
    performance = {k: span(designs.values[k][feasible])
                   for k in ("gain_db", "gbw_mhz", "pm_deg", "power_uw")}
    path = save_json(folder / "gmid-ranges.json", {
        "design": args.design,
        "specs": run.specs,
        "held_to": run.guarded,
        "conditions": run.conditions,
        "note": "Over the realizable designs meeting the specs: each transistor's lengths, and "
                "the spans of its gm/ID (S/A), drain current (A), width (um) and bias (V); "
                "by_length gives them per length. The spans are a box around the feasible "
                "designs, not every point in it is one: transistors of one group share L and "
                "VGS, the drain currents are tied as currents gives them, and the specs couple "
                "the rest. feasible-designs.csv holds feasible designs themselves. "
                "inside_level_0_ranges: the same spans over the realizable designs inside every "
                "range level-0_ranges.json gives, as if only those were handed down.",
        "designs": {"realizable": designs.count, "meeting_specs": int(feasible.sum()),
                    "inside_level_0_ranges": int(inside.sum()),
                    "of_which_meet_specs": int((inside & feasible).sum())},
        "groups": {g: {"transistors": m, "share": "VGS and L"} for g, m in dc.groups.items()},
        "currents": {t: str(dc.current[t]) for t in dc.transistors},
        "free_currents_A": {c: span(v[feasible]) for c, v in designs.free.items()},
        "bias_ports_A": {p: span(designs.currents[f"I_{p}"][feasible]) for p in dc.bias_ports},
        "performance": performance,
        "transistors": transistors,
    })

    # a sample of the feasible designs, for step 5 and for reading
    rng = np.random.default_rng(run.seed)
    rows = np.flatnonzero(feasible)
    rows = np.sort(rng.choice(rows, min(KEPT, rows.size), replace=False))
    output = dc.outputs[0] if len(dc.outputs) == 1 else None  # one output's DC level
    columns = ["design"]
    for t in designs.op:
        columns += [f"{t}.{c}" for c in OP.values()]
    columns += [f"I_{p}_A" for p in dc.bias_ports]
    columns += ["vout_v", "gain_db", "gbw_mhz", "pm_deg", "power_uw"]
    text = io.StringIO()
    writer = csv.writer(text, lineterminator="\n")
    writer.writerow(columns)
    for i in rows:
        line = [int(i)]
        for t, o in designs.op.items():
            line += [f"{o[k][i]:.6g}" for k in OP]
        line += [f"{designs.currents[f'I_{p}'][i]:.6g}" for p in dc.bias_ports]
        line += [f"{designs.nodes[output][i]:.6g}" if output else ""]
        line += [f"{designs.values[k][i]:.6g}" for k in ("gain_db", "gbw_mhz", "pm_deg", "power_uw")]
        writer.writerow(line)
    csv_path = save(folder / CSV, text.getvalue())

    print(f"{args.design}: {int(feasible.sum())} of {designs.count} realizable designs meet "
          f"the specs; {int(inside.sum())} lie inside level 0's ranges")
    for g, members in dc.groups.items():
        print(f"{' and '.join(members)} share VGS and L")
    for t, r in transistors.items():
        print(f"{t} ({r['model'].removeprefix('sky130_fd_pr__')}), ID = {dc.current[t]}")
        for row in r["by_length"]:
            print(f"  L={row['L_um']:<5g} gm/ID {row['gmid'][0]:5.2f} .. {row['gmid'][1]:5.2f}"
                  f"   ID {si(row['ID_A'][0], 'A'):>8} .. {si(row['ID_A'][1], 'A'):<8}"
                  f"   W {row['W_um'][0]:6.2f} .. {row['W_um'][1]:6.2f} um   ({row['designs']})")
    print("performance over them: " + ", ".join(f"{k} {v[0]:.4g} .. {v[1]:.4g}"
                                               for k, v in performance.items()))
    print(f"wrote {shown(path)}, {shown(csv_path)} ({rows.size} designs)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
