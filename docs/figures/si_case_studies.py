#!/usr/bin/env python3
"""The manuscript's figure of the silicon-proven case studies, from their saved results.

Every case is sized from its generic design space (PDK ranges) with zoom: projects/<name>-zoom.

    conda run -n gmid python docs/figures/si_case_studies.py   # -> fig_si_inverse.tex
    docs/figures/build.sh fig_si_inverse                        # -> .pdf (manuscript) and .png

SI_PROJECTS points the reading at another projects/ tree, e.g. a commit's results unpacked by
`git archive`. SI_CASES=CS2,CS3 draws only those cases and marks the others as pending (while a
rerun is on).

One column, two panels side by side sharing the case rows: (a) the inverse design's objective
against the taped-out design's, both SPICE; (b) the surrogate's |error| over the tolerance at
every candidate the inverse flow checked in SPICE. Its legend, the objective values (Table V)
and the point counts are in the caption.

Every number is read from projects/<name>/results/{forward,inverse}/; nothing is typed in.
"""

from __future__ import annotations

import csv
import json
import math
import os
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PROJECTS = Path(os.environ.get("SI_PROJECTS", REPO / "projects"))

#: (id, circuit, project, PDK) -- the silicon-proven designs, numbered from small to complex
CASES = [
    ("CS1", "Two-stage OTA", "ota-tt08-zoom", "SKY130"),
    ("CS2", "LDO", "ldo-tt08-zoom", "SKY130"),
    ("CS3", r"$V_\mathrm{th}$ current ref.", "vthref-tt08-zoom", "SKY130"),
    ("CS4", "Bandgap", "bgr-tt08-zoom", "SKY130"),
    ("CS5", "FD folded-cascode OTA", "fdota-mmwave-zoom", "SKY130"),
    ("CS6", "Three-stage op-amp", "opamp3-ttsky25a-zoom", "SKY130"),
]
#: the cases to draw; the others are marked pending
DONE = set(os.environ["SI_CASES"].split(",")) if os.environ.get("SI_CASES") else {c[0] for c in CASES}

#: the inverse objectives: (what it is, unit)
OBJECTIVE = {
    "area_um2": ("gate area", r"$\mu$m$^2$"), "power_uw": ("power", r"$\mu$W"),
    "vref_pp_mv": ("curvature", "mV"), "isup_ua": ("supply current", r"$\mu$A"),
    "isink_pp_ua": ("drift", r"$\mu$A"),
}

PREAMBLE = r"""\documentclass[border=2pt]{standalone}
\usepackage{amsmath,amssymb}
\usepackage{mathptmx}
\usepackage[scaled=0.92]{helvet}
\renewcommand{\familydefault}{\sfdefault}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18, set layers}
\usetikzlibrary{arrows.meta}
\definecolor{tbare}{HTML}{86B6EF}
\definecolor{twidth}{HTML}{2A78D6}
\definecolor{tcal}{HTML}{104281}
\definecolor{ours}{HTML}{2A78D6}
\definecolor{design}{HTML}{D4600A}
\definecolor{taped}{HTML}{8A8984}
\definecolor{ink}{HTML}{0B0B0B}
\definecolor{ink2}{HTML}{52514E}
\definecolor{gridc}{HTML}{E4E3DF}
\definecolor{conn}{HTML}{C9C8C3}
\definecolor{outside}{HTML}{F3F2EF}
\pgfplotsset{
  sizing/.style={scale only axis, clip=false, y dir=reverse,
    axis line style={draw=ink2, line width=0.4pt}, tick style={draw=ink2, line width=0.4pt},
    axis x line*=bottom, axis y line*=left, ytick style={draw=none},
    xmajorgrids, grid style={draw=gridc, line width=0.4pt},
    every tick label/.append style={font=\footnotesize, text=ink},
    xticklabel style={text=ink2}, xlabel style={font=\footnotesize, text=ink}},
}
"""


def _ticks(values) -> str:
    """x ticks typeset as text (sans), not as math (Times)."""
    return "xtick={" + ",".join(map(str, values)) + "}, xticklabels={" + ",".join(map(str, values)) + "}"


# ----------------------------------------------------------------------
def _load(path: Path):
    return json.loads(path.read_text()) if path.is_file() else None


def _error(kind: str, pred: float, ref: float, c: float | None) -> float:
    """The forward flow's error (analog_sizing.forward.flow.error), for one value."""
    if kind == "abs":
        return pred - ref
    if kind == "mix":
        return 100.0 * (pred - ref) / max(abs(ref), c or 0.0)
    return 100.0 * (pred / ref - 1.0)


def _crossover(tol: dict) -> float | None:
    v, f = tol.get("value"), tol.get("floor")
    return f / (v / 100) if (v and f) else None


def _coords(points) -> str:
    return " ".join(f"({x:.6g},{y:g})" for x, y in points)


def _drawn_area(project: str) -> float:
    from analog_sizing.forward.model import ForwardModel
    m = ForwardModel.load(PROJECTS / project / "results/forward/model")
    return float(sum(v["W"] * v["L"] for v in m.drawn_sizes().values()))


BWA, BWB, BGAP, BPITCH = 2.35, 2.95, 0.45, 0.34  # cm: (a)'s and (b)'s plot widths, the gap, row pitch


def _objective(R: Path, key: str, d: dict) -> float:
    """The confirmed design's objective: its sized schematic through the testbenches (or its
    gate area, from its geometry)."""
    if key == "area_um2":
        return sum(v["W"] * v["L"] for v in d["sizes"].values() if "W" in v and "L" in v)
    return d["confirmed"]["measurements"].get(key, d["objective"]["spice"])


def _inverse_data():
    out = []
    for cid, circuit, project, pdk in CASES:
        R = PROJECTS / project / "results"
        d = _load(R / "inverse/design.json")
        s = _load(R / "forward/surrogate.json")
        if cid not in DONE or d is None or s is None:
            out.append((cid, None, None))
            continue
        key = d["objective"].get("minimize") or d["objective"].get("maximize")
        # the design as confirmed: its sized schematic through the testbenches (or its geometry)
        ours = _objective(R, key, d)
        if key == "area_um2":
            taped = _drawn_area(project)
        else:
            taped = s["baseline"]["metrics"][key]["spice"]
        # the surrogate's error at every SPICE-checked candidate, over the tolerance, and
        # whether that candidate met every spec in SPICE -- except a SPICE-only spec SPICE
        # reported nothing for (not modelled, not measured: CS3's startup, whose transient
        # stalls), which is unverified, not failed; the caption says so
        errs = []

        def _num(v):
            try:
                return float(v)
            except (TypeError, ValueError):
                return math.nan

        with open(R / "inverse/candidates.csv", newline="") as fh:
            for row in csv.DictReader(fh):
                passed = all(row[k] == "True" for k in row if k.startswith("meets.")
                             and not (math.isnan(_num(row.get("spice." + k[6:])))
                                      and math.isnan(_num(row.get("surrogate." + k[6:])))))
                for m, tol in s["tolerance"].items():
                    a, b = row.get(f"surrogate.{m}"), row.get(f"spice.{m}")
                    try:
                        a, b = float(a), float(b)
                    except (TypeError, ValueError):
                        continue
                    if not (math.isfinite(a) and math.isfinite(b)):
                        continue
                    e = abs(_error(tol["kind"], a, b, _crossover(tol))) / tol["value"]
                    errs.append((m, e, passed))
        out.append((cid, (key, ours, taped), errs))
    return out


def _fmt(v: float) -> str:
    return f"{v:.3g}" if v < 10 else f"{v:.0f}"


def inverse_figure() -> str:
    """(a) and (b) side by side, one column wide, sharing the case rows; their legend, the
    objective values (Table V) and the point counts are in the caption."""
    data = _inverse_data()
    n = len(data)
    y0, y1 = -0.6, n - 0.4
    ticks = ",".join(str(i) for i in range(n))
    # (a) the objective, against the taped-out design
    labels_a = []
    lines_a, ours_a, taped_a = [], [], []
    for i, (cid, obj, _) in enumerate(data):
        if obj is None:
            labels_a.append(f"{{{cid} $\\cdot$ (pending)}}")
            continue
        key, ours, taped = obj
        what, unit = OBJECTIVE.get(key, (key, ""))
        labels_a.append(f"{{{cid} $\\cdot$ {what}}}")
        ratio = ours / taped
        lines_a.append(rf"\draw[conn, line width=0.8pt] (axis cs:{ratio:.6g},{i}) -- (axis cs:1,{i});")
        ours_a.append((ratio, i))
        taped_a.append((1.0, i))
    tag = r"\node[anchor=south west, font=\footnotesize\bfseries, text=ink, inner sep=0pt] at (rel axis cs:0,1) [yshift=2pt] {{{}}};"
    a = [r"\begin{axis}[sizing, xmode=log, name=A, at={(0,0)}, anchor=north west,",
         rf"  width={BWA}cm, height={n * BPITCH:.2f}cm, xmin=0.03, xmax=1.6, ymin={y0}, ymax={y1},",
         f"  {_ticks([0.03, 0.1, 0.3, 1])}, xlabel={{this work / taped out}},",
         f"  ytick={{{ticks}}}, yticklabels={{{','.join(labels_a)}}}]",
         *lines_a,
         r"\addplot[only marks, mark=*, mark size=2.1pt, mark options={draw=taped, fill=white, line width=0.8pt}] "
         f"coordinates {{{_coords(taped_a)}}};",
         r"\addplot[only marks, mark=*, mark size=2.1pt, mark options={fill=design, draw=white, line width=0.4pt}] "
         f"coordinates {{{_coords(ours_a)}}};",
         tag.format("(a)"),
         r"\end{axis}"]
    # (b) the surrogate at the SPICE-checked candidates
    XB0, XB1 = 1e-3, 30.0
    pts, rejected, p90s = [], [], []
    for i, (cid, obj, errs) in enumerate(data):
        if not errs:
            continue
        es = [min(max(e, XB0), XB1) for _, e, _ in errs]
        k = len(es)
        for j, ((_, _, ok), e) in enumerate(zip(errs, es)):
            (pts if ok else rejected).append((e, i + (j / max(k - 1, 1) - 0.5) * 0.56))
        p90s.append((float(np.percentile(es, 90)), i))      # every point, rejected candidates' too
    b = [rf"\begin{{axis}}[sizing, xmode=log, name=B, at={{({BWA + BGAP:.2f}cm,0)}}, anchor=north west,",
         rf"  width={BWB}cm, height={n * BPITCH:.2f}cm, xmin={XB0}, xmax={XB1}, ymin={y0}, ymax={y1},",
         f"  {_ticks([0.001, 0.01, 0.1, 1, 10])}, xlabel={{$|$error$|$ / tolerance}},",
         f"  ytick={{{ticks}}}, yticklabels={{}}]",
         rf"\addplot[on layer=axis background, draw=none, fill=outside, forget plot] coordinates "
         rf"{{(1,{y0}) ({XB1},{y0}) ({XB1},{y1}) (1,{y1}) (1,{y0})}};",
         rf"\draw[ink2, dashed, line width=0.6pt] (axis cs:1,{y0}) -- (axis cs:1,{y1});",
         r"\addplot[only marks, mark=*, mark size=1.3pt, mark options={fill=ours, draw=white, line width=0.3pt}] "
         f"coordinates {{{_coords(pts)}}};",
         *([r"\addplot[only marks, mark=x, mark size=2.2pt, mark options={draw=ink2, line width=0.8pt}] "
            f"coordinates {{{_coords(rejected)}}};"] if rejected else []),
         # the p90 bars on the axis foreground, over the markers (drawn after the main layer's paths)
         *[rf"\addplot[draw=ink, line width=1.2pt, on layer=axis foreground, forget plot] "
           rf"coordinates {{({p:.6g},{i - 0.36}) ({p:.6g},{i + 0.36})}};" for p, i in p90s],
         tag.format("(b)"),
         r"\end{axis}"]
    return (PREAMBLE + "\\begin{document}\n\\begin{tikzpicture}\n" + "\n".join(a) + "\n" + "\n".join(b)
            + "\n\\end{tikzpicture}\n\\end{document}\n")


def main() -> None:
    path = HERE / "fig_si_inverse.tex"
    path.write_text("% Generated by docs/figures/si_case_studies.py from the projects' results -- edit that, not this.\n"
                    + inverse_figure(), encoding="utf-8", newline="\n")
    print(path.relative_to(REPO))


if __name__ == "__main__":
    main()
