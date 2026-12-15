#!/usr/bin/env python3
"""The manuscript's Fig. 1: where analog-sizing methods sit in cost (SPICE
simulations per sizing task) and accuracy (error of the model the search trusts,
against SPICE).

    python docs/figures/fig1_cost_accuracy.py      # -> fig1_cost_accuracy.tex
    docs/figures/build.sh fig1_cost_accuracy        # -> .pdf (manuscript) and .png

This work's numbers are read from the projects' results. Every other number is
what the cited paper reports, with the passage it comes from below. Statistics
differ between papers (p90 here; mean, median or worked examples elsewhere): the
caption must say so. A method whose paper does not report a cost per sizing task
(NEMESIS, White-Op) is not placed.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]

# -- prior work, as reported --------------------------------------------------
#: models the search trusts: (label, x range [sims per task], y range [% error vs SPICE],
#:  y marker, how the model is made: "hand" | "auto", source)
MODELS = [
    ("1st-order eqs.", (1, 1), (6.0, 9.4), 9.4, "hand",
     "murmann2024iscas Table I: PM 83.6 deg (eq. 1) vs 76.4 deg SPICE; UGF 99.72 vs 94.05"),
    ("posynomial GP", (1, 1), (4.9, 9.5), 7.0, "hand",
     "hershenson2001gp Tables 6-7: UGB 86 vs 81 MHz, PM 60 vs 64 deg, SR 88 vs 92.5, "
     "noise 300 vs 280 nV/rtHz; level 3: UGB 49.5 vs 45.2, PM 60 vs 65; SPICE only to verify"),
    ("Mosplot", (1, 1), (2.0, 3.5), 2.0, "hand",
     "watfa2026residual abstract: 'agree with SPICE to within 3.5 % (typically under 2 %)'; "
     "'invokes the simulator once, for sign-off' -- ABSTRACT ONLY, check the full text"),
    ("LLM-derived eqs.", (2.2, 8.4), (10.0, 23.0), 20.0, "auto",
     "bujana2026selfcalibrating: 'Round N requires N + 1 total simulations', Table III mean "
     "rounds 1.2-7.4; GBW median error 23 % (round 0), 20 % (round 1), 10 % (round 3)"),
]
#: SPICE in the loop -- the model is SPICE: (label, x low, x high, one-time extra up to, source)
EXACT = [
    ("AutoCkt", 10, 27, 1e4, "settaluri2020autockt: deployment 27 steps (op-amp), 15 (TIA), 10 "
                             "(OTA); training 'on the order 10^4 steps'"),
    ("ADO-LLM", 105, 105, None, "yin2024adollm Tables 3, 5: 5+5x20 HSPICE simulations"),
    ("DNN-Opt", 90, 348, None, "budak2021dnnopt Tables II, IV, V: 132, 330-348, 90-195 to first feasible"),
    ("MACE (BO)", 200, 500, None, "lyu2018mace sec. 4.2-4.3: 200 (sequential) to 500 (batch) HSPICE runs"),
    ("GCN-RL", 300, 1e4, None, "wang2020gcnrl sec. IV: 10000 steps; transfer 300"),
]

# -- this work, from the results ----------------------------------------------------
#: the paper's circuits, each sized from its generic design space with zoom: the benchmarks
#: B1 to B5 (B1 and B5 with their campaigns and their models over the tt, ss and ff corners)
#: and the six taped out
PAPER = ["5t-ota-zoom", "opamp2-zoom", "ldo-zoom", "foldcasc-zoom",
         "fdda-ina-zoom", "5t-ota-corners-zoom", "fdda-ina-corners-zoom",
         "ota-tt08-zoom", "ldo-tt08-zoom", "vthref-tt08-zoom", "bgr-tt08-zoom",
         "opamp3-ttsky25a-zoom", "fdota-mmwave-zoom"]
CAMPAIGNS = ["5t-ota-zoom", "fdda-ina-zoom"]


def _results(project: str, name: str) -> dict:
    return json.loads((REPO / "projects" / project / "results" / name).read_text())


#: every forward model the paper's designs were searched on, converged or not, at its last
#: pass (a circuit whose run has not finished yet is left out)
MODELS_USED = [p for p in PAPER if (REPO / "projects" / p / "results/forward/surrogate.json").is_file()
               and (REPO / "projects" / p / "results/inverse/design.json").is_file()]


def _per_set() -> float:
    """SPICE runs per specification set: every campaign case and every inverse run of
    the paper's circuits (the one-time calibration is counted apart)."""
    runs = sets = 0
    for p in CAMPAIGNS:
        for case in _results(p, "campaign/campaign.json")["cases"]:
            runs += case["spice_designs"]
            sets += 1
    for p in MODELS_USED:
        runs += sum(r["candidates"] for r in _results(p, "inverse/design.json")["rounds"])
        sets += 1
    return runs / sets


PER_SET = _per_set()


def _first_design() -> tuple[float, float, float]:
    """SPICE runs to one circuit's first design, its calibration included: the least, the
    median and the most over the models (one specification set each)."""
    n = []
    for p in MODELS_USED:
        calib = sum(q["points"] for q in _results(p, "forward/surrogate.json")["passes"])
        n.append(calib + sum(r["candidates"] for r in _results(p, "inverse/design.json")["rounds"]))
    return float(np.min(n)), float(np.median(n)), float(np.max(n))


def ours():
    errs, calib = [], []
    for p in MODELS_USED:
        s = json.loads((REPO / "projects" / p / "results/forward/surrogate.json").read_text())
        calib.append(sum(q["points"] for q in s["passes"]))
        for m, st in s["passes"][-1]["metrics"].items():
            if s["tolerance"][m]["kind"] in ("rel", "mix"):
                errs.append(st["surrogate"]["p90"])
    return float(np.min(errs)), float(np.median(errs)), float(np.max(errs)), max(calib)


PREAMBLE = r"""\documentclass[border=2pt]{standalone}
\usepackage{amsmath,amssymb}
\usepackage{mathptmx}
\usepackage[scaled=0.92]{helvet}
\renewcommand{\familydefault}{\sfdefault}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18, set layers}
\usetikzlibrary{shapes.geometric, arrows.meta}
\definecolor{ours}{HTML}{2A78D6}
\definecolor{prior}{HTML}{6B6A66}
\definecolor{priorl}{HTML}{E4E3DF}
\definecolor{ink}{HTML}{0B0B0B}
\definecolor{ink2}{HTML}{52514E}
\definecolor{gridc}{HTML}{ECEBE7}
\pgfplotsset{base/.style={scale only axis, clip=false,
    axis line style={draw=ink2, line width=0.4pt}, tick style={draw=ink2, line width=0.4pt},
    every tick label/.append style={font=\scriptsize, text=ink2},
    xlabel style={font=\footnotesize, text=ink}, ylabel style={font=\footnotesize, text=ink},
    grid style={draw=gridc, line width=0.4pt}}}
"""
W, H, HS = 5.6, 3.9, 0.62       # cm: plot width, main height, strip height
XMIN, XMAX = 0.6, 2e4


def tex() -> str:
    """One point per method (the caption gives the ranges), labelled in plain words."""
    lo, med, hi, calib = ours()
    xt = "xtick={1,10,100,1000,10000}, xticklabels={1,10,100,1000,10\\,000}"
    gm = lambda r: float(np.sqrt(r[0] * r[1]))      # a range's middle, on a log axis   # noqa: E731
    pts = {m[0]: m for m in MODELS}
    hand = (1.0, gm((4.9, 9.5)))                      # first-order eqs. and posynomial GP, together
    mos = (1.0, pts["Mosplot"][3])
    llm = (gm(pts["LLM-derived eqs."][1]), gm(pts["LLM-derived eqs."][2]))
    me = (PER_SET, med)
    first = _first_design()
    main = [rf"\begin{{axis}}[base, name=M, xmode=log, ymode=log, at={{(0,0)}}, anchor=south west, width={W}cm, height={H}cm,",
            rf"  xmin={XMIN}, xmax={XMAX}, ymin=0.3, ymax=40, xmajorgrids, ymajorgrids, {xt}, xticklabels={{}},",
            r"  ytick={1,10}, yticklabels={1,10}, ylabel={model error vs.\ SPICE (\%)}]",
            rf"\fill[ours, opacity=0.07] (axis cs:{XMIN},0.3) rectangle (axis cs:10,5);"]
    for (x, y), label, fill, anchor in ((hand, "hand-derived equations", "white", "west"),
                                        (mos, "hand-derived $g_m/I_D$ eqs.", "white", "south west"),
                                        (llm, "LLM-derived equations", "prior", "west")):
        main.append(rf"\fill[{fill}] (axis cs:{x:.3g},{y:.3g}) circle (2.4pt); "
                    rf"\draw[prior, line width=0.8pt] (axis cs:{x:.3g},{y:.3g}) circle (2.4pt);")
        main.append(rf"\node[anchor={anchor}, font=\scriptsize, text=ink, inner sep=4pt] at (axis cs:{x:.3g},{y:.3g}) {{{label}}};")
    main += [rf"\node[star, star points=5, star point ratio=2.3, fill=ours, draw=white, line width=0.3pt, "
             rf"minimum size=10pt, inner sep=0pt] at (axis cs:{me[0]:.3g},{me[1]:.3g}) {{}};",
             # ... and a circuit's first set, which also pays for its calibration (line: least to most)
             rf"\draw[ours, line width=1.8pt] (axis cs:{first[0]:.4g},{med:.3g}) -- (axis cs:{first[2]:.4g},{med:.3g});",
             rf"\node[star, star points=5, star point ratio=2.3, fill=white, draw=ours, line width=0.7pt, "
             rf"minimum size=9pt, inner sep=0pt] at (axis cs:{first[1]:.4g},{med:.3g}) {{}};",
             rf"\node[anchor=south west, font=\scriptsize, text=ours, inner sep=0pt] at ([xshift=-3pt, yshift=6pt]axis cs:{me[0]:.3g},{med:.3g}) "
             r"{\textbf{this work} (generated from the netlist)};",
             rf"\node[anchor=north, font=\scriptsize, text=ours, inner sep=0pt] at ([yshift=-7pt]axis cs:{me[0]:.3g},{med:.3g}) {{later sets}};",
             rf"\node[anchor=north, font=\scriptsize, text=ours, inner sep=0pt] at ([yshift=-7pt]axis cs:{first[1]:.4g},{med:.3g}) "
             r"{first set, with calibration};",
             r"\end{axis}"]
    strip = [rf"\begin{{axis}}[base, xmode=log, at={{(0,-{HS + 0.1:.2f}cm)}}, anchor=south west, width={W}cm, height={HS}cm,",
             rf"  xmin={XMIN}, xmax={XMAX}, ymin=0, ymax=1, xmajorgrids, {xt},",
             r"  ytick={0.5}, yticklabels={exact}, axis x line*=bottom, axis y line*=left,",
             r"  xlabel={SPICE simulations per design}]",
             r"\draw[prior, line width=3.2pt] (axis cs:10,0.5) -- (axis cs:10000,0.5);",
             r"\node[anchor=south, font=\scriptsize, text=ink, inner sep=2pt] at (axis cs:316,0.5) {SPICE in the loop (BO, RL, NN, LLM)};",
             r"\end{axis}",
             # the key for the shaded corner, outside the axes (a \tikz inside one takes its coordinates)
             r"\node[anchor=north east, font=\scriptsize, text=ink2, inner sep=3pt] at (M.north east) {"
             r"\tikz[baseline=-0.7ex]{\fill[ours, opacity=0.15] (0,-0.09) rectangle (0.3,0.12);}"
             r"~fast and accurate: $<$\,10 runs, $<$\,5\,\% error};"]
    return (PREAMBLE
            + "\\begin{document}\n\\begin{tikzpicture}\n" + "\n".join(main) + "\n"
            + "\n".join(strip) + "\n\\end{tikzpicture}\n\\end{document}\n")


def main() -> None:
    path = HERE / "fig1_cost_accuracy.tex"
    head = "% Generated by docs/figures/fig1_cost_accuracy.py -- edit that, not this.\n% Sources:\n" + "".join(
        f"%   {m[0]}: {m[-1]}\n" for m in MODELS) + "".join(f"%   {e[0]}: {e[-1]}\n" for e in EXACT)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(head + tex())
    lo, med, hi, calib = ours()
    print(f"{path.relative_to(REPO)}  (this work: p90 {lo:.2f}-{hi:.2f} %, median {med:.2f} %; "
          f"{PER_SET:.2f} runs per set; first design with its calibration "
          f"{'/'.join(f'{v:.0f}' for v in _first_design())} (min/median/max); {len(MODELS_USED)} models: "
          f"{', '.join(MODELS_USED)})")


if __name__ == "__main__":
    main()
