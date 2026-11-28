"""CS5's figure: the reference's sink current over -40..140 C in SPICE, the drawn
design under three resistor models and the sized design, each from the project's
own TEMP testbench.

    python docs/report/cs5_drift.py      # -> docs/report/fig/cs5_drift.png, cs5/drift.csv

* drawn, ngspice as is -- the PDK's library: xhigh_po does not move with temperature
* drawn, open_pdks' card -- the body's tc1 as open_pdks' library writes it,
  -1.47e-3 - 5e-7 rs (-2.47e-3 at 2 kohm/sq)
* drawn, SkyWater's card -- pdk_fixes: [xhigh_po_tc], the project's own setting
* sized -- the inverse flow's design (results/inverse/design.json), same setting
"""

from __future__ import annotations

import csv
import json
import re
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
WORK = HERE / "cs5"
TB = "siso_ref_TEMP"


def run(design, text: str, name: str) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(T, sink uA, source uA) of one TEMP deck."""
    from analog_sizing.rawfile import read_raw

    deck = WORK / f"{name}.spice"
    deck.write_text(text, encoding="utf-8", newline="\n")
    raw = WORK / f"{name}.raw"
    c = design.container
    c.run_script(f"ngspice -b -r {c.to_container(raw)} {c.to_container(deck)} > {name}.log 2>&1",
                 workdir=WORK, check=False)
    p = read_raw(raw)[0]
    T = np.real(p.get(p.variables[0]))
    return T, np.abs(np.real(p.get("i(vk)"))) * 1e6, np.abs(np.real(p.get("i(vr)"))) * 1e6


def main() -> Path:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    from analog_sizing import pdk as pdks
    from analog_sizing.inverse.flow import drawing_sizes
    from analog_sizing.workflow import Design

    WORK.mkdir(exist_ok=True)
    d = Design("vthref-tt08")
    d.reset_sizes()
    drawn = d.build_deck(TB).read_text(encoding="utf-8")
    lib_line = re.search(r"^\.lib (\S+) (\S+)$", drawn, re.M)
    fixed_lib = Path(pdks.FIX_DIR / "sky130A_xhigh_po_tc.lib.spice")
    # the PDK's own library, and a copy of the fix with open_pdks' tc1
    plain = drawn.replace(f".param {pdks.XHIGH_PO_TC_PARAM}=1\n", "").replace(
        lib_line.group(0), f".lib $PDK_ROOT/sky130A/libs.tech/combined/sky130.lib.spice {lib_line.group(2)}")
    res = (pdks.FIX_DIR / "sky130A_models_resistors_xhigh_po_tc.spice").read_text(encoding="utf-8")
    res_op = res.replace("+ tcb1 = {-1.47e-3-5e-7*(sw_sky130_fd_pr__res_xhigh_po_rs-2000)}",
                         "+ tcb1 = {-1.47e-3-5e-7*sw_sky130_fd_pr__res_xhigh_po_rs}")
    assert res_op != res
    # (names of their own: ngspice looks for a relative include in the run directory
    # first, so a copy under the fix's own name would shadow the fix in every run here)
    (WORK / "openpdks_models_resistors.spice").write_text(res_op, encoding="utf-8", newline="\n")
    lib_op = fixed_lib.read_text(encoding="utf-8").replace(
        ".include sky130A_models_resistors_xhigh_po_tc.spice", ".include openpdks_models_resistors.spice")
    (WORK / "openpdks.lib.spice").write_text(lib_op, encoding="utf-8", newline="\n")
    openpdks = drawn.replace(lib_line.group(1), d.container.to_container(WORK / "openpdks.lib.spice"))

    runs = {"drawn, ngspice as is (no resistor TC)": run(d, plain, "drawn_plain"),
            "drawn, open_pdks card (tc1 = -2.47e-3)": run(d, openpdks, "drawn_openpdks"),
            "drawn, SkyWater card (tc1 = -1.47e-3)": run(d, drawn, "drawn_fixed")}
    design = REPO / "projects/vthref-tt08/results/inverse/design.json"
    if design.is_file():
        sizes = json.loads(design.read_text())["sizes"]
        d.reset_sizes()
        d.set_sizes(drawing_sizes(d, sizes))
        runs["sized, SkyWater card"] = run(d, d.build_deck(TB).read_text(encoding="utf-8"), "sized_fixed")
    d.reset_sizes()

    with open(WORK / "drift.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["case", "temp_c", "isink_ua", "isource_ua"])
        for name, (T, ik, ir) in runs.items():
            for row in zip(T, ik, ir):
                w.writerow([name, *(f"{x:.6g}" for x in row)])

    # one hue per case, fixed order; the sized design is the one the eye should find
    colors = ["#8a8f98", "#c2410c", "#1d4ed8", "#15803d"]
    fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=160)
    for (name, (T, ik, _)), col in zip(runs.items(), colors):
        pp = ik.max() - ik.min()
        ax.plot(T, ik, color=col, lw=2 if name.startswith("sized") else 1.6,
                ls="--" if "as is" in name else "-", label=f"{name}: {pp:.2f} uA pk-pk")
    ax.axhspan(9, 11, color="#e5e7eb", zorder=0, lw=0)
    ax.set_xlabel("temperature (C)")
    ax.set_ylabel("sink current (uA)")
    ax.set_xlim(-40, 140)
    ax.grid(color="#e5e7eb", lw=0.6)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.legend(fontsize=7, frameon=False, loc="best")
    ax.set_title("CS5: the sink current over temperature (SPICE; grey band: the 9-11 uA spec)", fontsize=8)
    fig.tight_layout()
    out = HERE / "fig" / "cs5_drift.png"
    out.parent.mkdir(exist_ok=True)
    fig.savefig(out)
    for name, (T, ik, ir) in runs.items():
        print(f"{name:42s} sink {ik.min():.3f}..{ik.max():.3f} ({ik.max() - ik.min():.3f}) "
              f"source {ir.min():.3f}..{ir.max():.3f} ({ir.max() - ir.min():.3f}) uA")
    return out


if __name__ == "__main__":
    print(main())
