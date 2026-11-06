"""Draws docs/figures/workflow-overview.png (and .svg): the whole workflow, for a paper.

    python docs/figures/workflow_overview.py

Forward problem (stages 1-2: the analytical model, then its calibration
against ngspice) -> inverse problem (stage 3: search on the surrogate) ->
verification (stage 4: sign-off in ngspice, re-anchoring on a miss). Colours
follow the repository's diagram roles (CLAUDE.md): green user input, blue
host/Python work, amber ngspice, purple what a stage hands on; black text.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon  # noqa: E402

ROLE = {
    "input": ("#dcfce7", "#15803d"),
    "work": ("#ffffff", "#1d4ed8"),
    "spice": ("#fef3c7", "#b45309"),
    "out": ("#ede9fe", "#6d28d9"),
}
HEAD = {"forward": "#1d4ed8", "inverse": "#0f766e", "verify": "#92400e"}
INK, INK2 = "#000000", "#3f3f3f"
FONT = "DejaVu Sans"


def rbox(ax, x, y, w, h, fc, ec, lw=1.4, r=0.1, z=2):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=ec, lw=lw, zorder=z))


def step(ax, x, y, w, title, body, role="work", h=0.86):
    fill, edge = ROLE[role]
    rbox(ax, x, y, w, h, fill, edge)
    ax.text(x + w / 2, y + h - 0.13, title, ha="center", va="top", fontsize=10.2, fontweight="bold",
            color=INK, family=FONT, zorder=3)
    ax.text(x + w / 2, y + h - 0.47, body, ha="center", va="top", fontsize=8.6, color=INK,
            family=FONT, zorder=3, linespacing=1.25)
    return (x, y, w, h)


def chip(ax, x, y, w, h, text, role):
    fill, edge = ROLE[role]
    rbox(ax, x, y, w, h, fill, edge, r=0.12)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=9.2, color=INK,
            family=FONT, zorder=3, linespacing=1.3)
    return (x, y, w, h)


def diamond(ax, cx, cy, w, h, text):
    ax.add_patch(Polygon([(cx - w / 2, cy), (cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2)],
                         closed=True, fc="#ffffff", ec=ROLE["work"][1], lw=1.4, zorder=2))
    ax.text(cx, cy, text, ha="center", va="center", fontsize=9.2, color=INK, family=FONT, zorder=3)


def arrow(ax, p, q, label=None, lpos=(0, 0), ha="left", path=None):
    pts = [p, *(path or []), q]
    for a, b in zip(pts[:-2], pts[1:-1]):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=INK, lw=1.3, zorder=1, solid_capstyle="butt")
    ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=13, lw=1.3,
                                 color=INK, zorder=1, shrinkA=0, shrinkB=0))
    if label:
        ax.text(lpos[0], lpos[1], label, ha=ha, va="center", fontsize=8.6, color=INK2, family=FONT,
                style="italic", zorder=3)


def panel(ax, x, y, w, h, title, kind):
    rbox(ax, x, y, w, h, "#f8fafc", "#94a3b8", lw=1.1, r=0.14, z=0)
    rbox(ax, x + 0.12, y + h - 0.62, w - 0.24, 0.5, HEAD[kind], HEAD[kind], r=0.06, z=1)
    ax.text(x + w / 2, y + h - 0.37, title, ha="center", va="center", fontsize=11.5, fontweight="bold",
            color="#ffffff", family=FONT, zorder=2)


def bracket(ax, x0, x1, y, text, color):
    ax.plot([x0, x0, x1, x1], [y - 0.12, y, y, y - 0.12], color=color, lw=1.6)
    ax.text((x0 + x1) / 2, y + 0.12, text, ha="center", va="bottom", fontsize=13, fontweight="bold",
            color=color, family=FONT)


def mid_bottom(b):
    return (b[0] + b[2] / 2, b[1])


def mid_top(b):
    return (b[0] + b[2] / 2, b[1] + b[3])


def main(out: Path) -> None:
    fig = plt.figure(figsize=(21.5, 10.6))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 21.5)
    ax.set_ylim(0, 10.6)
    ax.axis("off")

    # columns: stage panels and the hand-over chips between them
    S1, S2, S3, S4 = (0.3, 4.3), (6.15, 4.3), (12.0, 3.9), (17.35, 3.85)
    top, bot = 8.05, 0.35
    bracket(ax, S1[0], S2[0] + S2[1], 10.15, "Forward problem (analysis)", HEAD["forward"])
    bracket(ax, S3[0], S3[0] + S3[1], 10.15, "Inverse problem (design)", HEAD["inverse"])
    bracket(ax, S4[0], S4[0] + S4[1], 10.15, "Verification", HEAD["verify"])

    # inputs
    i1 = chip(ax, S1[0], 8.55, 2.1, 1.0, "Drawn topology\n(.sch) and\nproject.yaml", "input")
    i2 = chip(ax, S1[0] + 2.2, 8.55, 2.1, 1.0, "SKY130 gm/ID\nlookup tables", "input")
    i3 = chip(ax, S2[0], 8.55, 2.1, 1.0, "Testbenches with\ntheir own\nmeasurement code", "input")
    i4 = chip(ax, S2[0] + 2.2, 8.55, 2.1, 1.0, "Tolerance per\nmetric", "input")
    i5 = chip(ax, S3[0] + 0.3, 8.55, S3[1] - 0.6, 1.0, "Specs and an objective\n(power, area, ...)", "input")
    i6 = chip(ax, S4[0] + 0.3, 8.55, S4[1] - 0.6, 1.0, "ngspice and the\nSKY130 PDK", "input")
    for b, x in ((i1, None), (i2, None), (i3, None), (i4, None), (i5, None), (i6, None)):
        arrow(ax, mid_bottom(b), (mid_bottom(b)[0], top))

    # ---------------------------------------------------------- stage 1
    panel(ax, S1[0], bot, S1[1], top - bot, "Stage 1: Analytical model", "forward")
    x, w = S1[0] + 0.2, S1[1] - 0.4
    ys = [6.32, 5.27, 4.22, 3.17, 2.12]
    b1 = [step(ax, x, ys[0], w, "Read the decks", "the testbench netlists SPICE runs —\nno templates, no primitive library"),
          step(ax, x, ys[1], w, "Level 0 · device", "gm/ID tables, shifted to each\ntransistor's W (tier 1, measured)"),
          step(ax, x, ys[2], w, "Level 1 · bias, design mode", "Newton: gm/ID, L, I → every W, every\nbias source, every node voltage"),
          step(ax, x, ys[3], w, "Level 2 · small signal", "gm, gds, C, noise of every device;\nMNA for AC, adjoint for noise"),
          step(ax, x, ys[4], w, "Level 3 · metrics", "each testbench's .control code,\nrun on the model")]
    for a, b in zip(b1, b1[1:]):
        arrow(ax, mid_bottom(a), mid_top(b))
    v1 = step(ax, x, 0.85, w, "Baseline check", "the drawn circuit: model vs ngspice", role="spice", h=0.86)
    arrow(ax, mid_bottom(b1[-1]), mid_top(v1))

    o1 = chip(ax, 4.7, 3.78, 1.35, 1.25, "Analytical\nmodel of the\ndrawn circuit", "out")
    arrow(ax, (S1[0] + S1[1], 4.4), (o1[0], 4.4))
    arrow(ax, (o1[0] + o1[2], 4.4), (S2[0], 4.4))

    # ---------------------------------------------------------- stage 2
    panel(ax, S2[0], bot, S2[1], top - bot, "Stage 2: Calibration", "forward")
    x, w = S2[0] + 0.2, S2[1] - 0.4
    b2 = [step(ax, x, ys[0], w, "Sample fresh designs", "Latin hypercube in gm/ID, L, I;\nkeep the realisable ones"),
          step(ax, x, ys[1], w, "Simulate", "the same decks, at the sizes\nthe model solved", role="spice"),
          step(ax, x, ys[2], w, "Score before fitting", "p90 |error| on these fresh\npoints, per metric"),
          step(ax, x, ys[3], w, "Refit tier 2", "per-metric residual: none / offset /\nlinear / quadratic, by CV")]
    for a, b in zip(b2, b2[1:]):
        arrow(ax, mid_bottom(a), mid_top(b))
    cx = x + w / 2
    diamond(ax, cx, 1.95, 2.6, 0.95, "within tolerance?")
    arrow(ax, mid_bottom(b2[-1]), (cx, 1.95 + 0.475))
    arrow(ax, (cx - 1.3, 1.95), (x + 0.05, ys[0] + 0.43), "no: next pass", (x - 0.05, 1.68),
          path=[(x - 0.05, 1.95), (x - 0.05, ys[0] + 0.43)], ha="left")
    ax.text(cx + 0.1, 1.95 - 0.62, "yes", fontsize=8.6, color=INK2, style="italic", family=FONT)

    o2 = chip(ax, 10.55, 3.38, 1.35, 2.05, "Calibrated\nsurrogate\n\nmodel.json\ndevices.json\nsurrogate.json", "out")
    arrow(ax, (cx, 1.95 - 0.475), (o2[0] + o2[2] / 2, o2[1]), path=[(cx, 1.0), (o2[0] + o2[2] / 2, 1.0)])
    arrow(ax, (o2[0] + o2[2], 4.4), (S3[0], 4.4))

    # ---------------------------------------------------------- stage 3
    panel(ax, S3[0], bot, S3[1], top - bot, "Stage 3: Search the surrogate", "inverse")
    x, w = S3[0] + 0.2, S3[1] - 0.4
    b3 = [step(ax, x, ys[0], w, "Move the specs inside", "by each metric's margin —\nthe surrogate's known error"),
          step(ax, x, ys[1], w, "Screen", "thousands of designs a second,\nLatin hypercube over the space"),
          step(ax, x, ys[2], w, "Differential evolution", "discrete L; continuous gm/ID,\nI, V; min objective s.t. specs"),
          step(ax, x, ys[3], w, "Pick the best distinct", "k designs, apart in the\ndesign space")]
    for a, b in zip(b3, b3[1:]):
        arrow(ax, mid_bottom(a), mid_top(b))
    note = step(ax, x, 1.05, w, "Reusable", "one surrogate serves any number\nof spec sets (asz campaign)",
                role="out", h=0.86)

    o3 = chip(ax, 16.05, 3.55, 1.15, 1.0, "Candidates\nx*", "out")
    arrow(ax, (S3[0] + S3[1], b3[-1][1] + 0.43), (o3[0], o3[1] + 0.5), path=[(15.95, b3[-1][1] + 0.43),
                                                                          (15.95, o3[1] + 0.5)])
    arrow(ax, (o3[0] + o3[2], o3[1] + 0.5), (S4[0], o3[1] + 0.5))

    # ---------------------------------------------------------- stage 4
    panel(ax, S4[0], bot, S4[1], top - bot, "Stage 4: Sign-off", "verify")
    x, w = S4[0] + 0.2, S4[1] - 0.4
    b4 = step(ax, x, ys[1], w, "Simulate every testbench", "the candidates, in ngspice", role="spice")
    cx = x + w / 2
    diamond(ax, cx, 4.45, 2.6, 0.95, "all specs met?")
    arrow(ax, mid_bottom(b4), (cx, 4.45 + 0.475))
    re = step(ax, x, ys[0], w, "Re-anchor", "widen each missed spec's margin by\nSPICE's shortfall; search again")
    arrow(ax, (cx + 1.3, 4.45), (x + w, re[1] + 0.43), "no", (cx + 1.38, 4.65),
          path=[(x + w + 0.12, 4.45), (x + w + 0.12, re[1] + 0.43)], ha="left")
    arrow(ax, (x, re[1] + 0.43), (S3[0] + S3[1], ys[2] + 0.43),
          path=[(S4[0] - 0.75, re[1] + 0.43), (S4[0] - 0.75, ys[2] + 0.43)])
    conf = step(ax, x, ys[3] - 0.35, w, "Confirm", "through the framework: sized\nschematic, every testbench, plots")
    arrow(ax, (cx, 4.45 - 0.475), mid_top(conf))
    ax.text(cx + 0.1, 4.45 - 0.62, "yes", fontsize=8.6, color=INK2, style="italic", family=FONT)
    final = chip(ax, x + 0.2, 1.25, w - 0.4, 0.95, "Sized netlist →\nlayout", "out")
    arrow(ax, mid_bottom(conf), mid_top(final))

    fig.savefig(out.with_suffix(".png"), dpi=170, facecolor="#ffffff")
    fig.savefig(out.with_suffix(".svg"), facecolor="#ffffff")
    plt.close(fig)


if __name__ == "__main__":
    main(Path(__file__).resolve().parent / "workflow-overview.png")
    print("wrote docs/figures/workflow-overview.png and .svg")
