#!/usr/bin/env python3
"""The manuscript's figure of what Table IV's "p90 |error|" is, from data/lut_errors_tt.csv.

    conda run -n gmid python docs/figures/lut_error_figure.py   # -> fig_lut_errors.tex
    docs/figures/build.sh fig_lut_errors                         # -> .pdf (manuscript) and .png

One IEEE column wide. For each metric (gain, GBW, phase margin) and each predictor (the
first-order script, Mosplot, this work's model at tier 1), every one of Mosplot's 40 random
5T-OTA designs at tt as a dot at its |error| against SPICE, and a bar at the 90th percentile --
the number Table IV gives: 36 of the 40 dots lie left of it. Tier 1 (the tables with the width
characterization) because the zoomed model's tier 2 is fitted inside its region, which none of
these designs lies in. The CSV is written by reproduce/mosplot/score_tt.py (SPICE, Mosplot and
the script from the comparison run; this work's model re-evaluated at the same sizes and bias,
both tiers). Nothing is typed in.
Colours follow fig_si_*: blue for this work, greys for the others.
"""

from __future__ import annotations

import csv
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DATA = HERE / "data" / "lut_errors_tt.csv"

#: (key, title, unit, relative, x max, ticks)
METRICS = (("gain_db", "(a) Gain", "dB", False, 4.0, (0, 1, 2, 3, 4)),
           ("gbw_mhz", "(b) GBW", r"\%", True, 30.0, (0, 10, 20, 30)),
           ("pm_deg", "(c) Phase margin", r"$^\circ$", False, 10.0, (0, 5, 10)))
#: (column prefix, row label, colour); top to bottom, Table IV's column order and names
#: (Murmann: the first-order equations; Watfa et al.: Mosplot)
PREDICTORS = (("script", "Murmann", "script"), ("mosplot", "Watfa et al.", "mosplot"), ("tier1", "This work", "ours"))

PREAMBLE = r"""\documentclass[border=2pt]{standalone}
\usepackage{amsmath,amssymb}
\usepackage{mathptmx}
\usepackage[scaled=0.92]{helvet}
\renewcommand{\familydefault}{\sfdefault}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18, set layers}
\usepgfplotslibrary{groupplots}
\definecolor{ours}{HTML}{2A78D6}
\definecolor{mosplot}{HTML}{52514E}
\definecolor{script}{HTML}{8A8984}
\definecolor{ink}{HTML}{0B0B0B}
\definecolor{ink2}{HTML}{52514E}
\definecolor{gridc}{HTML}{E4E3DF}
\pgfplotsset{
  base/.style={scale only axis, width=2.05cm, height=1.75cm, axis line style={draw=ink2, line width=0.4pt},
    tick style={draw=ink2, line width=0.4pt}, every tick label/.append style={font=\scriptsize, text=ink},
    xlabel style={font=\scriptsize, text=ink, yshift=2pt}, title style={font=\footnotesize\bfseries, text=ink, yshift=-4pt},
    grid style={draw=gridc, line width=0.4pt}, xmajorgrids, axis x line*=bottom, axis y line*=left,
    ymin=0.45, ymax=3.55, ytick={1,2,3}, y dir=reverse, ytick style={draw=none}, xmin=0, clip=false},
}
"""


def _rows():
    lines = [ln for ln in DATA.read_text(encoding="utf-8").splitlines() if not ln.startswith("#")]
    return list(csv.DictReader(lines))


def _errors(rows, prefix, key, rel):
    s = np.array([float(r[f"spice.{key}"]) for r in rows])
    y = np.array([float(r[f"{prefix}.{key}"]) for r in rows])
    e = 100 * (y / s - 1) if rel else y - s
    return np.abs(e)


def figure() -> str:
    rows = _rows()
    n = len(rows)
    jitter = np.random.default_rng(7).uniform(-0.26, 0.26, n)        # fixed: the figure is reproducible
    out = [r"\begin{groupplot}[base, group style={group size=3 by 1, horizontal sep=0.42cm}]"]
    for col, (key, title, unit, rel, xmax, ticks) in enumerate(METRICS):
        opts = [f"title={{{title}}}", f"xmax={xmax:g}", f"xtick={{{','.join(map(str, ticks))}}}",
                f"xlabel={{$|$error$|$ ({unit})}}"]
        opts.append("yticklabels={" + ", ".join(label for _, label, _ in PREDICTORS) + r"}, yticklabel style={font=\scriptsize, text=ink}"
                    if col == 0 else "yticklabels={}")
        out.append(rf"\nextgroupplot[{', '.join(opts)}]")
        for row, (prefix, _, colour) in enumerate(PREDICTORS, start=1):
            e = _errors(rows, prefix, key, rel)
            p90 = float(np.percentile(e, 90))
            pts = " ".join(f"({min(v, xmax * 1.04):.5g},{row + j:.4f})" for v, j in zip(e, jitter))
            out.append(rf"\addplot[only marks, mark=*, mark size=1.05pt, mark options={{draw=white, line width=0.25pt, fill={colour}, fill opacity=0.8}}] "
                       rf"coordinates {{{pts}}};")
            # the bar on the axis foreground: markers are drawn after every path of the main layer
            out.append(rf"\addplot[draw=ink, line width=0.9pt, on layer=axis foreground, forget plot] "
                       rf"coordinates {{({p90:.5g},{row - 0.36:.2f}) ({p90:.5g},{row + 0.36:.2f})}};")
            lab = f"{p90:.2g}" if p90 < 10 else f"{p90:.0f}"
            out.append(rf"\node[anchor=south west, xshift=-1.2pt, font=\tiny, text=ink, inner sep=0.8pt] at (axis cs:{p90:.5g},{row - 0.36:.2f}) {{{lab}}};")
    out.append(r"\end{groupplot}")
    legend = (r"\node[anchor=north, font=\scriptsize, text=ink, inner sep=0pt] at ($(group c2r1.south)+(0,-0.78cm)$) {"
              r"\tikz[baseline=-0.6ex]\fill[ink2, fill opacity=0.8] (0,0) circle (1.05pt);~one design\quad"
              r"\tikz[baseline=-0.6ex]\draw[ink, line width=0.9pt] (0,-0.12) -- (0,0.12);~p90: 36 of 40 lie left of it};")
    return (PREAMBLE + "\\usetikzlibrary{calc}\n\\begin{document}\n\\begin{tikzpicture}\n"
            + "\n".join(out) + "\n" + legend + "\n\\end{tikzpicture}\n\\end{document}\n")


def main() -> None:
    path = HERE / "fig_lut_errors.tex"
    path.write_text("% Generated by docs/figures/lut_error_figure.py from data/lut_errors_tt.csv -- edit that, not this.\n"
                    + figure(), encoding="utf-8", newline="\n")
    print(path.relative_to(REPO))


if __name__ == "__main__":
    main()
