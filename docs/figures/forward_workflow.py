"""Draws docs/figures/forward-workflow.png (and .svg): the forward flow at a glance.

    python docs/figures/forward_workflow.py

Three bands: the flow end to end, what the model does to one design point, and
what one calibration pass does. Colours follow the repository's diagram roles
(CLAUDE.md): green user input, blue host/Python work, amber the container and its
SPICE, purple generated output, grey plumbing; black text and arrows.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402

ROLE = {
    "input": ("#dcfce7", "#15803d"),
    "work": ("#dbeafe", "#1d4ed8"),
    "spice": ("#fef3c7", "#b45309"),
    "out": ("#ede9fe", "#6d28d9"),
    "plain": ("#f1f5f9", "#475569"),
}
INK, INK2, PAGE = "#000000", "#3f3f3f", "#ffffff"
FONT = "DejaVu Sans"


def box(ax, x, y, w, h, title, body, role, fs=10.0):
    fill, edge = ROLE[role]
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12",
                                fc=fill, ec=edge, lw=1.6, zorder=2))
    ax.text(x + 0.14, y + h - 0.16, title, ha="left", va="top", fontsize=fs + 1.2,
            fontweight="bold", color=INK, family=FONT, zorder=3)
    ax.text(x + 0.14, y + h - 0.55, body, ha="left", va="top", fontsize=fs, color=INK,
            family=FONT, linespacing=1.35, zorder=3)
    return (x, y, w, h)


def arrow(ax, p, q, label=None, style="-|>", ls="-", rad=None, off=(0, 0.12)):
    kw = dict(arrowstyle=style, mutation_scale=14, lw=1.4, color=INK, zorder=1, linestyle=ls)
    if rad is not None:
        kw["connectionstyle"] = f"arc3,rad={rad}"
    ax.add_patch(FancyArrowPatch(p, q, **kw))
    if label:
        ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], label, ha="center",
                va="bottom", fontsize=8, color=INK2, family=FONT, zorder=3)


def right(b, dy=0.0):
    x, y, w, h = b
    return (x + w, y + h / 2 + dy)


def left(b, dy=0.0):
    x, y, w, h = b
    return (x, y + h / 2 + dy)


def top(b, dx=0.0):
    x, y, w, h = b
    return (x + w / 2 + dx, y + h)


def bottom(b, dx=0.0):
    x, y, w, h = b
    return (x + w / 2 + dx, y)


def band(ax, y, h, label):
    ax.add_patch(FancyBboxPatch((0.15, y), 19.7, h, boxstyle="round,pad=0,rounding_size=0.15",
                                fc="#fafafa", ec="#d4d4d4", lw=1.0, zorder=0))
    ax.text(0.35, y + h - 0.12, label, ha="left", va="top", fontsize=11.5, fontweight="bold",
            color=INK2, family=FONT)


def main(out: Path) -> None:
    fig = plt.figure(figsize=(20, 11.4))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 20)
    ax.set_ylim(0, 11.4)
    ax.axis("off")
    fig.patch.set_facecolor(PAGE)
    ax.text(0.2, 11.2, "The forward flow — from a drawn topology to a calibrated surrogate",
            fontsize=17, fontweight="bold", color=INK, family=FONT, va="top")
    ax.text(0.2, 10.78, "asz forward <project>   ·   method: src/analog_sizing/forward/README.md   ·   "
            "every run: projects/<name>/results/forward/report.md", fontsize=10, color=INK2,
            family=FONT, va="top")

    # ---- band A: end to end -------------------------------------------------
    band(ax, 7.2, 3.25, "A · End to end")
    h, yA = 2.2, 7.9
    b1 = box(ax, 0.45, yA, 2.9, h, "1 · Your project",
             "projects/<name>/\n• topology/<cell>.sch, .sym\n• testbenches/*.sch\n• project.yaml:\n"
             "   design: gm/ID, L per group,\n   currents · forward:\n   metrics, tolerances", "input")
    b2 = box(ax, 3.75, yA, 3.25, h, "2 · Build the model",
             "• decks: the testbenches with\n   the topology inside (Xschem)\n• flicker exponent ef (PDK)\n"
             "• tier 1: width characterization\n   one SPICE sweep per device\n   type, every W/L bin", "work")
    b3 = box(ax, 7.4, yA, 2.95, h, "3 · Baseline",
             "the circuit as drawn:\nmodel vs SPICE —\nmetrics, Bode, noise,\nevery transistor's\noperating point", "work")
    b4 = box(ax, 10.75, yA, 3.25, h, "4 · Calibration passes",
             "each pass (band C):\nfresh points → SPICE →\nscore on unseen points →\nrefit tier 2\n"
             "until every metric's p90\nerror ≤ its tolerance", "work")
    b5 = box(ax, 14.4, yA, 2.75, h, "5 · Outputs",
             "results/forward/\n• surrogate.json\n• samples.csv\n• report.md + figures\n• model/ (decks,\n   devices.json)", "out")
    b6 = box(ax, 17.5, yA, 2.15, h, "6 · Inverse",
             "asz inverse:\nspecs in →\nsearch the\nsurrogate →\nsized .sch,\nchecked in SPICE", "work")
    for a, b in ((b1, b2), (b2, b3), (b3, b4), (b4, b5), (b5, b6)):
        arrow(ax, right(a), left(b))
    sp = box(ax, 3.75, 7.35, 10.25, 0.42, "", "", "spice")
    ax.text(3.9, 7.56, "SPICE in the container (ngspice, sky130): the characterization sweeps, the "
            "baseline, every pass's points — always the same decks the model reads",
            fontsize=8.6, color=INK, family=FONT, va="center")

    # ---- band B: inside the model --------------------------------------------
    band(ax, 3.75, 3.3, "B · Inside the model — one design point")
    hB, yB = 2.3, 4.0
    dp = box(ax, 0.45, yB, 2.35, hB, "design point",
             "gm/ID and L\nper matched group\n+ the bias currents\n\n(5T OTA: 7 numbers)", "input")
    l0 = box(ax, 3.1, yB, 2.75, hB, "level 0 · device",
             "lookup tables (W = 5 µm)\nas ratios to ID: gm/ID,\ngds/ID, C/ID, noise/ID\n"
             "+ tier 1: VGS shift, gds\nand C factors at the\ntransistor's own W", "work")
    l1 = box(ax, 6.15, yB, 2.75, hB, "level 1 · bias",
             "Newton DC solve (KCL)\nunknowns: node voltages,\none width per group,\nsolved bias sources\n"
             "→ every W, V1, VDS, VSB", "work")
    l2 = box(ax, 9.2, yB, 2.75, hB, "level 2 · small signal",
             "every transistor →\ngm, gmb, gds, Cgs, Cgd,\nCgb, Cdb, Csb, noise\nMNA: AC response,\nadjoint: noise", "work")
    l3 = box(ax, 12.25, yB, 2.6, hB, "level 3 · metrics",
             "each testbench's own\nmeasurement, read from\nits .control block:\ngain, GBW, PM, power,\nVout, noise", "work")
    l4 = box(ax, 15.15, yB, 2.4, hB, "level 4 · tier 2",
             "per-metric residual\nr(gm/ID, log L, log W,\nlog I), form chosen by\ncross-validation", "work")
    o = box(ax, 17.85, yB, 1.8, hB, "out",
            "sizes:\nW, L, V1\n\nmetrics,\ncalibrated", "out")
    for a, b in ((dp, l0), (l0, l1), (l1, l2), (l2, l3), (l3, l4), (l4, o)):
        arrow(ax, right(a), left(b))

    # ---- band C: one pass -------------------------------------------------------
    band(ax, 0.2, 3.4, "C · Inside one calibration pass")
    hC, yC = 1.75, 1.1
    c1 = box(ax, 0.45, yC, 2.9, hC, "1 · Draw",
             "fresh points: a Latin\nhypercube over design:\n(new seed every pass)", "work")
    c2 = box(ax, 3.7, yC, 3.0, hC, "2 · Size",
             "the current surrogate\nsolves each point; reject\nno DC solution, not\nsaturated, W out of range", "work")
    c3 = box(ax, 7.05, yC, 3.05, hC, "3 · Simulate",
             "the same decks at those\nsizes, in parallel; flag\nany point whose SPICE\nbias did not converge", "spice")
    c4 = box(ax, 10.45, yC, 3.25, hC, "4 · Score — before fitting",
             "p90 |error| on these unseen\npoints for three versions:\nbare tables · + widths ·\nsurrogate", "work")
    c5 = box(ax, 14.05, yC, 2.55, hC, "5 · Stop?",
             "every metric ≤ its\ntolerance → save;\nor max_passes", "out")
    c6 = box(ax, 16.95, yC, 2.7, hC, "6 · Refit tier 2",
             "on every SPICE point\nso far; then the next\npass draws again", "work")
    for a, b in ((c1, c2), (c2, c3), (c3, c4), (c4, c5)):
        arrow(ax, right(a), left(b))
    arrow(ax, right(c5), left(c6), "no")
    # back to Draw, under the row
    ax.add_patch(FancyArrowPatch(bottom(c6), (bottom(c6)[0], 0.5), arrowstyle="-", lw=1.4, color=INK))
    ax.add_patch(FancyArrowPatch((bottom(c6)[0], 0.5), (bottom(c1)[0], 0.5), arrowstyle="-", lw=1.4, color=INK))
    ax.add_patch(FancyArrowPatch((bottom(c1)[0], 0.5), bottom(c1), arrowstyle="-|>", mutation_scale=14,
                                 lw=1.4, color=INK))
    ax.text(10.0, 0.56, "next pass", ha="center", va="bottom", fontsize=8.5, color=INK2, family=FONT)
    arrow(ax, top(c5), (top(c5)[0], 3.15))
    ax.text(top(c5)[0] + 0.12, 3.0, "yes → save the outputs (A5)", ha="left", va="center",
            fontsize=9, color=INK2, family=FONT)

    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out.with_suffix(".png"), dpi=110, facecolor=PAGE)
    fig.savefig(out.with_suffix(".svg"), facecolor=PAGE)
    plt.close(fig)


if __name__ == "__main__":
    main(Path(__file__).resolve().parent / "forward-workflow")
