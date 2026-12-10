#!/usr/bin/env python3
"""The manuscript's figures of the silicon-proven case studies, from their saved results.

Every case is sized from its generic design space (PDK ranges) with zoom: projects/<name>-zoom.

    conda run -n gmid python docs/figures/si_case_studies.py   # -> fig_si_forward.tex, fig_si_inverse.tex
    docs/figures/build.sh fig_si_forward fig_si_inverse         # -> .pdf (manuscript) and .png

Name figures to write only those (`... si_case_studies.py fig_si_forward`). SI_PROJECTS points
the reading at another projects/ tree, e.g. a commit's results unpacked by `git archive`.
SI_CASES=CS2,CS3 draws only those cases and marks the others as pending (while a rerun is on).

fig_si_forward -- the forward model's p90 |error| on unseen SPICE points over each metric's
tolerance, for the model's three versions (bare tables, + the width characterisation,
+ the metric calibration): one row per metric, grouped by case study, in three panels.
Power, being VDD x I_SUP, shares I_SUP's row where the two errors agree.

fig_si_inverse -- one column, two panels side by side sharing the case rows: (a) the inverse
design's objective against the taped-out design's, both SPICE; (b) the surrogate's |error|
over the tolerance at every candidate the inverse flow checked in SPICE. Its legend, the
objective values (Table V) and the point counts are in the caption.

Every number is read from projects/<name>/results/{forward,inverse}/; nothing is typed in.
Colours (checked with the data-viz palette validator on a white surface): an ordinal blue
ramp for the model's three versions, with open / triangle / filled markers as a second
encoding for print; grey for the taped-out reference; blue for this work's forward results, orange for its
designs (Fig. 8(a)).
"""

from __future__ import annotations

import csv
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PROJECTS = Path(os.environ.get("SI_PROJECTS", REPO / "projects"))

#: (id, circuit, project, PDK) -- the silicon-proven designs of docs/case-studies.md
#: (numbered from small to complex). CS5 is sized across tt/ss/ff: the forward panel shows its
#: reference corner (tt), as for every other case; its other corners are in the text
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
PANELS = (CASES[:2], CASES[2:4], CASES[4:])   # the forward figure's three panels

LABEL = {
    "vout_v": r"$V_\mathrm{OUT}$", "isup_ua": r"$I_\mathrm{SUP}$", "iq_ua": r"$I_Q$",
    "load_reg_mv_per_ma": "load regulation", "line_reg_mv_per_v": "line regulation",
    "psrr_db": "PSRR", "lg_db": "loop gain", "ugf_khz": "UGF", "pm_deg": "PM",
    "pm_max_deg": "PM, step top", "vnoise_nv_rthz": "noise", "gain_db": "gain",
    "pm_cl_deg": "PM, 50 pF", "vnoise_1hz_nv_rthz": "noise, 1 Hz",
    "gbw_mhz": "GBW", "power_uw": "power", "vref_v": r"$V_\mathrm{REF}$",
    "line_mv_per_v": "line sensitivity", "vref_pp_mv": "curvature (pk-pk)",
    "tc20_uv_per_c": r"slope at 20\,$^\circ$C", "isink_ua": r"$I_\mathrm{sink}$",
    "isource_ua": r"$I_\mathrm{source}$", "isink_line_pct_per_v": "line sensitivity",
    "isink_pp_ua": r"$I_\mathrm{sink}$ drift", "isource_pp_ua": r"$I_\mathrm{source}$ drift",
    "vocm_v": r"$V_\mathrm{OCM}$",
}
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
# the model's three versions: tier 1 an open triangle large enough to frame the tier-2 dot,
# so both show where tier 2 has nothing to correct and the two coincide
BARE = r"only marks, mark=square*, mark size=1.9pt, mark options={draw=tbare, fill=white, line width=0.8pt}"
# each marker's half-width along a row (pt), for shortening the arrows that join them
EDGE = {"tables": 2.3, "devices": 3.4, "surrogate": 1.6}
ARROW = 4.6           # pt a segment needs, after shortening, to carry an arrowhead
WIDTH = r"only marks, mark=triangle*, mark size=3.6pt, mark options={draw=twidth, fill=white, line width=0.8pt}"
CAL = r"only marks, mark=*, mark size=1.45pt, mark options={fill=tcal, draw=tcal, line width=0.2pt}"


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


# ----------------------------------------------------------------------
# Fig. A -- forward accuracy
# ----------------------------------------------------------------------
PITCH = 0.27          # cm per row
AXW = 3.25            # cm, each panel's plot width
LABW = 2.45           # cm, its label column
GAP = 0.3             # cm between a panel's plot and the next panel's labels
XMIN, XMAX = 0.01, 50.0


def _case_rows(s: dict) -> list:
    """A case's rows: (label, p90 / tolerance of the bare tables, tier 1, tier 2), one per metric
    of the last pass. Power is VDD x I_SUP: where both are modelled and their errors agree to
    1 %, they share I_SUP's row."""
    m, tol = s["passes"][-1]["metrics"], s["tolerance"]
    ratio = {k: [m[k][v]["p90"] / tol[k]["value"] for v in ("tables", "devices", "surrogate")] for k in m}
    share = ("isup_ua" in m and "power_uw" in m
             and all(abs(a / b - 1) < 0.01 for a, b in zip(ratio["isup_ua"], ratio["power_uw"])))
    rows = []
    for k in m:
        if share and k == "power_uw":
            continue
        lab = LABEL.get(k, k.replace("_", r"\_")) + (", power" if share and k == "isup_ua" else "")
        rows.append((lab, *ratio[k]))
    return rows


def _panel_rows(cases) -> int:
    """A panel's rows: a header per case and a row per metric."""
    return sum(1 + (len(_case_rows(_load(PROJECTS / p / "results/forward/surrogate.json"))) if c in DONE else 0)
               for c, _, p, _ in cases)


def _forward_panel(cases, name: str, at: str, n: int, xlabel: bool) -> str:
    """One panel; ``n`` rows tall (the tallest panel's), so the x axes line up."""
    rows, headers, ticks, labels = [], [], [], []
    y = 0
    for cid, circuit, project, pdk in cases:
        if cid not in DONE:
            headers.append((y, f"{cid} $\\cdot$ {circuit} $\\cdot$ (pending)"))
            y += 1
            continue
        s = _load(PROJECTS / project / "results/forward/surrogate.json")
        headers.append((y, f"{cid} $\\cdot$ {circuit} $\\cdot$ {pdk}"))
        y += 1
        for lab, *ratios in _case_rows(s):
            rows.append((y, [min(max(v, XMIN), XMAX) for v in ratios]))
            ticks.append(y)
            labels.append(lab)
            y += 1
    y0, y1 = -0.6, n - 0.4
    out = [rf"\begin{{axis}}[sizing, xmode=log, name={name}, at={{{at}}}, anchor=north west,",
           rf"  width={AXW}cm, height={n * PITCH:.2f}cm, xmin={XMIN}, xmax={XMAX}, ymin={y0}, ymax={y1},",
           f"  {_ticks([0.01, 0.1, 1, 10])}, xlabel={{{'p90 $|$error$|$ on unseen points / tolerance' if xlabel else ''}}},",
           "  ytick={" + ",".join(map(str, ticks)) + "},",
           "  yticklabels={" + ",".join("{" + lab + "}" for lab in labels) + "}]",
           # outside tolerance, under the grid
           rf"\addplot[on layer=axis background, draw=none, fill=outside, forget plot] coordinates "
           rf"{{(1,{y0}) ({XMAX},{y0}) ({XMAX},{y1}) (1,{y1}) (1,{y0})}};",
           rf"\draw[ink2, dashed, line width=0.6pt] (axis cs:1,{y0}) -- (axis cs:1,{y1});"]
    for yh, title in headers:
        if yh:
            out.append(rf"\draw[gridc, line width=0.6pt] ([xshift=-{LABW}cm]axis cs:{XMIN},{yh - 0.5}) "
                       rf"-- (axis cs:{XMAX},{yh - 0.5});")
        # on white: a header runs across the tolerance line and its shading
        out.append(rf"\node[anchor=west, font=\footnotesize\bfseries, text=ink, fill=white, inner xsep=1pt, "
                   rf"inner ysep=0.4pt, xshift=-1pt] at ([xshift=-{LABW}cm]axis cs:{XMIN},{yh}) {{{title}}};")
    # bare tables -> tier 1 -> tier 2, each step an arrow where the markers leave room for one
    pt_per_decade = AXW / 2.54 * 72.27 / math.log10(XMAX / XMIN)
    steps = (("tables", "devices"), ("devices", "surrogate"))
    for yr, r in rows:
        x = dict(zip(("tables", "devices", "surrogate"), r))
        for a, b in steps:
            gap = abs(math.log10(x[b] / x[a])) * pt_per_decade - EDGE[a] - EDGE[b]
            if gap <= 0.5:
                continue                      # the markers touch: nothing to draw
            tip = r", -{Stealth[length=3.2pt,width=2.8pt,color=ink2]}" if gap >= ARROW else ""
            out.append(rf"\draw[conn, line width=0.8pt{tip}, shorten <={EDGE[a]:.1f}pt, shorten >={EDGE[b]:.1f}pt] "
                       rf"(axis cs:{x[a]:.6g},{yr}) -- (axis cs:{x[b]:.6g},{yr});")
    out.append(rf"\addplot[{BARE}] coordinates {{{_coords((r[0], yr) for yr, r in rows)}}};")
    out.append(rf"\addplot[{WIDTH}] coordinates {{{_coords((r[1], yr) for yr, r in rows)}}};")
    out.append(rf"\addplot[{CAL}] coordinates {{{_coords((r[2], yr) for yr, r in rows)}}};")
    out.append(r"\end{axis}")
    return "\n".join(out)


def forward_figure() -> str:
    n = max(_panel_rows(c) for c in PANELS)
    step = AXW + GAP + LABW
    panels = "\n".join(_forward_panel(c, f"P{i}", f"({i * step:.2f}cm,0)", n, xlabel=(i == 1))
                        for i, c in enumerate(PANELS))
    mid = (-LABW + (len(PANELS) - 1) * step + AXW) / 2      # the middle of the panels' span
    legend = (
        rf"\node[anchor=south, font=\footnotesize, text=ink, inner sep=0pt] at ({mid:.2f}cm,0.35cm) {{"
        r"\tikz[baseline=-0.6ex]\draw[tbare, fill=white, line width=0.8pt] (-1.9pt,-1.9pt) rectangle (1.9pt,1.9pt);~bare tables\quad"
        r"\tikz[baseline=-0.6ex]\draw[twidth, fill=white, line width=0.8pt] (90:3.6pt) -- (210:3.6pt) -- (330:3.6pt) -- cycle;~+ width characterization (tier 1)\quad"
        r"\tikz[baseline=-0.6ex]\fill[tcal] (0,0) circle (1.45pt);~+ metric calibration (tier 2)\quad"
        r"\tikz[baseline=-0.6ex]{\fill[outside] (0,-0.1) rectangle (0.4,0.12); \draw[ink2, dashed, line width=0.6pt] (0,-0.1) -- (0,0.12);}"
        r"~outside tolerance};")
    return (PREAMBLE + "\\begin{document}\n\\begin{tikzpicture}\n" + panels + "\n" + legend
            + "\n\\end{tikzpicture}\n\\end{document}\n")


# ----------------------------------------------------------------------
# Fig. B -- inverse outcome
# ----------------------------------------------------------------------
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


# ----------------------------------------------------------------------
# Fig. C -- where the inverse design moved each transistor, in the gm/ID plane
# ----------------------------------------------------------------------
CW, CH, CGAP = 2.55, 3.1, 0.42          # cm: panel width, height, gap
GOAL = {"area_um2": "min.\\ area", "power_uw": "min.\\ power", "vref_pp_mv": "min.\\ curvature",
        "isup_ua": "min.\\ supply", "isink_pp_ua": "min.\\ drift"}
I_OFF = 1e-8                             # A: a device below this is off (a startup device)


def _gmid_points(project: str):
    """Per transistor of the circuit, (taped-out, this work) operating points as
    (gm/ID in S/A, ID/W in uA/um), both from the calibrated model -- the taped-out
    one at the drawn sizes (the forward baseline), this work's at the inverse
    design. Devices meant to sit in triode, and devices that are off, are left out."""
    from analog_sizing.forward.model import ForwardModel
    R = PROJECTS / project / "results"
    m = ForwardModel.load(R / "forward/model")
    s = _load(R / "forward/surrogate.json")
    d = _load(R / "inverse/design.json")
    goal = None
    if d is not None:
        goal = GOAL.get(d["objective"].get("minimize") or d["objective"].get("maximize"))
    out = []
    for cell, v in m.drawn_sizes().items():
        b = s["baseline"]["devices"].get(cell)
        if cell in m.triode or b is None or abs(b["model_id"]) < I_OFF:
            continue
        taped = (b["model_gm_id"], abs(b["model_id"]) / v["W"] * 1e6)
        ours = None
        if d is not None and cell in d["devices"] and abs(d["devices"][cell]["id"]) >= I_OFF:
            o = d["devices"][cell]
            ours = (o["gm_id"], abs(o["id"]) / d["sizes"][cell]["W"] * 1e6)
        out.append((cell, taped, ours))
    return out, goal


def gmid_figure() -> str:
    panels = []
    for k, (cid, circuit, project, pdk) in enumerate([c for c in CASES if c[0] in DONE]):
        pts, goal = _gmid_points(project)
        x0 = k * (CW + CGAP)
        first = k == 0
        title = rf"\textbf{{{cid}}} {circuit}\\{{\color{{ink2}}{goal or '(inverse pending)'}}}"
        p = [rf"\begin{{axis}}[sizing, y dir=normal, xmode=linear, ymode=log, at={{({x0:.2f}cm,0)}}, anchor=south west,",
             rf"  width={CW}cm, height={CH}cm, xmin=0, xmax=26, ymin=0.02, ymax=10,",
             r"  xtick={0,10,20}, xticklabels={0,10,20}, ymajorgrids,",
             r"  ytick={0.1,1,10}, " + (r"yticklabels={0.1,1,10}" if first else r"yticklabels={}") + "]",
             rf"\node[anchor=south west, font=\footnotesize, text=ink, inner sep=0pt, align=left] at (rel axis cs:0,1.04) {{{title}}};"]
        for _, (ax, ay), ours in pts:
            if ours is not None:
                p.append(rf"\draw[conn, line width=0.6pt, -{{Stealth[length=3.2pt,width=2.6pt]}}, shorten <=1.9pt, shorten >=2.1pt] "
                         rf"(axis cs:{ax:.4g},{ay:.4g}) -- (axis cs:{ours[0]:.4g},{ours[1]:.4g});")
        p.append(r"\addplot[only marks, mark=*, mark size=1.7pt, mark options={draw=taped, fill=white, line width=0.7pt}] "
                 f"coordinates {{{_coords(t for _, t, _ in pts)}}};")
        ours = [o for _, _, o in pts if o is not None]
        if ours:
            p.append(r"\addplot[only marks, mark=*, mark size=1.7pt, mark options={fill=ours, draw=white, line width=0.3pt}] "
                     f"coordinates {{{_coords(ours)}}};")
        p.append(rf"\node[anchor=north east, font=\footnotesize, text=ink2, inner sep=2pt] at (rel axis cs:1,1) {{{len(pts)} MOS}};")
        p.append(r"\end{axis}")
        panels.append("\n".join(p))
    width = 5 * CW + 4 * CGAP
    labels = (
        rf"\node[font=\footnotesize, text=ink, rotate=90, anchor=south] at (-0.75cm,{CH / 2:.2f}cm) {{$I_D/W$ ($\mu$A/$\mu$m)}};"
        "\n"
        rf"\node[font=\footnotesize, text=ink, anchor=north] at ({width / 2:.2f}cm,-0.55cm) {{$g_m/I_D$ (S/A)\quad"
        r"{\color{ink2}(stronger inversion $\leftarrow$ $\rightarrow$ weaker inversion)}};"
        "\n"
        rf"\node[anchor=south, font=\footnotesize, text=ink, inner sep=0pt] at ({width / 2:.2f}cm,{CH + 1.0:.2f}cm) {{"
        r"\tikz[baseline=-0.6ex]\draw[taped, fill=white, line width=0.7pt] (0,0) circle (1.7pt);~taped-out design"
        r"~\tikz[baseline=-0.6ex]\draw[conn, line width=0.6pt, -{Stealth[length=3.2pt,width=2.6pt]}] (0,0) -- (0.5,0);~"
        r"\tikz[baseline=-0.6ex]\fill[ours] (0,0) circle (1.7pt);~this work (inverse design), one arrow per transistor;"
        r"~operating points from the calibrated model};")
    return (PREAMBLE + "\\begin{document}\n\\begin{tikzpicture}\n" + "\n".join(panels) + "\n" + labels
            + "\n\\end{tikzpicture}\n\\end{document}\n")


def main(wanted=()) -> None:
    figures = {"fig_si_forward": forward_figure, "fig_si_inverse": inverse_figure, "fig_si_gmid": gmid_figure}
    for name in wanted or figures:
        text = figures[name]()
        path = HERE / f"{name}.tex"
        path.write_text("% Generated by docs/figures/si_case_studies.py from the projects' results -- edit that, not this.\n"
                        + text, encoding="utf-8", newline="\n")
        print(path.relative_to(REPO))


if __name__ == "__main__":
    main(sys.argv[1:])
