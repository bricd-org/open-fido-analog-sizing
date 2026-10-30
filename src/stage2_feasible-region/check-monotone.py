"""Does the GBW-tight surface the sweep explores contain the minimum-area design?

gmid-sweep.py solves for the smallest current that meets the GBW spec at each
(gm/ID, L) point, so the designs it keeps all sit exactly on GBW. That is only the
right surface to search if, holding (gm/ID, L) fixed, more current never helps:

  * the gain must not depend on the current   (then it cannot buy gain)
  * GBW must rise with it                     (so the spec sets a floor, not a window)
  * PM must fall with it                      (so the floor is also the best PM)
  * the total gate area must rise with it     (so the floor is the cheapest)

If all four hold, the feasible currents at a point are an interval whose lower end is
set by GBW, and area is minimised there. This takes feasible designs the sweep found,
rescales their currents and checks all four on stage 1's own equations.
"""

from __future__ import annotations

import sys

import numpy as np

from devices import realizable

SCALES = np.array([0.5, 0.7, 1.0, 1.5, 2.0, 3.0])


def main(argv: list[str]) -> int:
    design = argv[1] if len(argv) > 1 else "5t-ota"
    space, designs = realizable(design)

    # The question is about stage 1's equations, not about the space's own bounds, and
    # rescaling a current moves widths and currents outside them. Open them for the
    # check so the same designs survive every scale and can be compared point by point.
    space.setup.width_um = [0.0, float("inf")]
    space.setup.current_a = [0.0, float("inf")]
    space.setup.ft_over_gbw = 0.0

    rng = np.random.default_rng(0)
    pick = rng.choice(designs.count, size=min(400, designs.count), replace=False)
    length = {g: v[pick] for g, v in designs.group_length.items()}
    vgs = {g: v[pick] for g, v in designs.group_vgs.items()}
    base = {c: v[pick] for c, v in designs.free.items()}

    rows = []
    for s in SCALES:
        got, why = space.evaluate(length, vgs, {c: v * s for c, v in base.items()})
        if why or got.count != pick.size:
            print(f"scale {s}: {pick.size - got.count} designs left the space; "
                  f"comparing only where all scales survive", file=sys.stderr)
            return 2
        area = sum(o["W_um"] * o["L_um"] for o in got.op.values())
        rows.append({"gain_db": got.values["gain_db"], "gbw_mhz": got.values["gbw_mhz"],
                     "pm_deg": got.values["pm_deg"], "area_um2": area})

    print(f"{design}: {pick.size} feasible designs, currents scaled {SCALES.min()}x to "
          f"{SCALES.max()}x\n")
    print(f"{'scale':>6} {'gain_db':>22} {'gbw_mhz':>22} {'pm_deg':>22} {'area_um2':>22}")
    for s, r in zip(SCALES, rows):
        cells = "".join(f"{r[k].min():10.4g}..{r[k].max():<11.4g}"
                        for k in ("gain_db", "gbw_mhz", "pm_deg", "area_um2"))
        print(f"{s:>6g} {cells}")

    stack = {k: np.array([r[k] for r in rows]) for k in rows[0]}
    d = {k: np.diff(v, axis=0) for k, v in stack.items()}

    print()
    checks = {
        "gain does not depend on the current":
            np.max(np.abs(stack["gain_db"] - stack["gain_db"][0])) < 1e-9,
        "GBW rises with the current": bool((d["gbw_mhz"] > 0).all()),
        "PM falls with the current": bool((d["pm_deg"] < 0).all()),
        "gate area rises with the current": bool((d["area_um2"] > 0).all()),
    }
    for text, ok in checks.items():
        print(f"  {'PASS' if ok else 'FAIL'}  {text}")
    worst = np.max(np.abs(stack["gain_db"] - stack["gain_db"][0]))
    print(f"\n  largest gain movement over a 6x current range: {worst:.3e} dB")
    if all(checks.values()):
        print("\nThe feasible currents at a point are an interval whose floor the GBW spec "
              "sets,\nand area is smallest at that floor: the surface gmid-sweep.py "
              "searches holds\nthe minimum-area design of the whole region.")
        return 0
    print("\nAt least one does not hold: the sweep's GBW-tight surface may miss designs.",
          file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
