#!/usr/bin/env python3
"""The manuscript's figure of what the 5T-OTA's forward model is, from its saved results.

    conda run -n gmid python docs/figures/ota_model_figure.py   # -> fig_ota_model.tex
    docs/figures/build.sh fig_ota_model                          # -> .pdf (manuscript) and .png

Top row -- the model against SPICE at the drawn sizes (projects/5t-ota/results/forward/
baseline_curves.json): the open-loop gain and phase and the input-referred noise density.
Bottom row -- the calibrated model as a function over the design space: GBW, gain and noise
over the input pair's gm/ID and the tail current, every other variable held at the inverse
design (projects/5t-ota/results/inverse/design.json), with each specification's boundary and
the region it excludes, and the design the inverse flow chose. Nothing is typed in.
Colours follow fig_si_*: blue for the model, grey for SPICE and for excluded regions.
"""

from __future__ import annotations

import json
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PROJECT = "5t-ota"
N = 81                                       # grid per axis of the maps

PREAMBLE = r"""\documentclass[border=2pt]{standalone}
\usepackage{amsmath,amssymb}
\usepackage{mathptmx}
\usepackage[scaled=0.92]{helvet}
\renewcommand{\familydefault}{\sfdefault}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18, set layers}
\usepgfplotslibrary{groupplots}
\definecolor{model}{HTML}{2A78D6}
\definecolor{spice}{HTML}{52514E}
\definecolor{ink}{HTML}{0B0B0B}
\definecolor{ink2}{HTML}{52514E}
\definecolor{gridc}{HTML}{E4E3DF}
\definecolor{cont}{HTML}{8A8984}
\definecolor{outside}{HTML}{EDECE8}
\definecolor{nodc}{HTML}{D6D5D0}
\pgfplotsset{
  base/.style={scale only axis, width=4.35cm, axis line style={draw=ink2, line width=0.4pt},
    tick style={draw=ink2, line width=0.4pt}, every tick label/.append style={font=\footnotesize, text=ink},
    xlabel style={font=\footnotesize, text=ink}, ylabel style={font=\footnotesize, text=ink},
    title style={font=\footnotesize\bfseries, text=ink, yshift=-3pt}, grid style={draw=gridc, line width=0.4pt},
    axis x line*=bottom, axis y line*=left},
}
"""


def _load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def _coords(xs, ys) -> str:
    return " ".join(f"({x:.6g},{y:.6g})" for x, y in zip(xs, ys) if np.isfinite(x) and np.isfinite(y))


# ----------------------------------------------------------------------
# top row: model against SPICE at the drawn sizes
# ----------------------------------------------------------------------
def _curves():
    c = _load(REPO / "projects" / PROJECT / "results/forward/baseline_curves.json")
    ac, nz = c["ac"], c["noise"]
    hm = np.asarray(ac["model"][0]) + 1j * np.asarray(ac["model"][1])
    hs = np.asarray(ac["spice"][0]) + 1j * np.asarray(ac["spice"][1])
    f, fs = np.asarray(ac["f"]), np.asarray(ac["spice_f"])
    db = lambda h: 20 * np.log10(np.abs(h))                       # noqa: E731
    ph = lambda h: np.degrees(np.unwrap(np.angle(h)))             # noqa: E731
    nf, nfs = np.asarray(nz["f"]), np.asarray(nz["spice_f"])
    return dict(f=f, fs=fs, gm=db(hm), gs=db(hs), pm=ph(hm), ps=ph(hs),
                nf=nf, nfs=nfs, nm=np.asarray(nz["model"]) * 1e9, ns=np.asarray(nz["spice"]) * 1e9)


def _sub(x, every):                     # SPICE as markers: one per ``every`` points (log-spaced already)
    return x[::every]


# ----------------------------------------------------------------------
# bottom row: the calibrated model over (pair gm/ID, I_tail)
# ----------------------------------------------------------------------
def _maps():
    from analog_sizing.forward.flow import load_surrogate

    surrogate = load_surrogate(PROJECT)
    inv = _load(REPO / "projects" / PROJECT / "results/inverse/design.json")
    p0 = inv["design_point"]
    specs = {s["metric"] if "metric" in s else s["key"]: s for s in inv["specs"]}
    space = surrogate.model.space
    g = next(g for g in space.groups if g.name == "pair")
    cur = next(c for c in space.currents if c.name == "I_tail")
    gx = np.linspace(g.gm_id[0], g.gm_id[1], N)
    iy = np.geomspace(cur.lo, cur.hi, N)
    X, Y = np.meshgrid(gx, iy)
    pts = {k: np.full(X.size, float(v)) for k, v in p0.items()}
    pts["pair.gm_id"] = X.ravel()
    pts["I_tail"] = Y.ravel()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        ev = surrogate.predict(pts)
    valid = np.asarray(ev.valid).reshape(X.shape)
    # metrics are drawn where the model's design exists, and just past its edge (the
    # contours then meet the edge instead of stopping a grid cell short of it)
    Z = {m: np.asarray(ev.metrics[m], float).reshape(X.shape)
         for m in ("gbw_mhz", "gain_db", "vnoise_nv_rthz", "pm_deg")}
    # a continuous version of validity, so its edge is smooth: every transistor's
    # saturation margin over the model's, and every width inside its limits (log decades);
    # negative where the design is not valid, -1 where the DC solve failed
    model = surrogate.model
    sat = np.full(X.size, np.inf)
    for cell, dv in ev.devices.items():
        if cell not in model.triode:
            sat = np.minimum(sat, np.asarray(dv["vds_margin"], float) - model.sat_margin)
    W = np.column_stack([np.asarray(v["W"], float) for v in ev.sizes.values() if "W" in v])
    lo, hi = model.width_limits
    wid = np.minimum(np.log10(W / lo), np.log10(hi / W)).min(axis=1)
    field = np.minimum(sat, 0.1 * wid)
    field = np.where(np.isfinite(field), field, -1.0).reshape(X.shape)
    field = np.where(valid, np.maximum(field, 1e-6), np.minimum(field, -1e-6))
    # the chosen design as SPICE confirmed it
    conf = inv["confirmed"]["measurements"]
    for m in Z:                       # hide metrics where the model has no design
        Z[m] = np.where(field > -0.01, Z[m], np.nan)
    return dict(gx=gx, iy=iy * 1e6, X=X, Y=Y * 1e6, valid=valid, field=field, Z=Z, p0=p0, specs=specs, conf=conf,
                gm_range=g.gm_id, i_range=(cur.lo * 1e6, cur.hi * 1e6))


def _lines(x, y, z, level):
    import contourpy
    gen = contourpy.contour_generator(x, y, np.ma.masked_invalid(z), line_type="Separate")
    return [seg for seg in gen.lines(level) if len(seg) > 1]


def _region(x, y, z, lo, hi):
    """Polygons of lo <= z <= hi (outer boundaries; the maps have no holes there)."""
    import contourpy
    gen = contourpy.contour_generator(x, y, np.ma.masked_invalid(z), fill_type="OuterOffset")
    polys, _ = gen.filled(lo, hi)
    return polys


def _poly(points, style) -> str:
    return rf"\addplot[{style}] coordinates {{{_coords(points[:, 0], points[:, 1])}}} -- cycle;"


def _map_axis(d, metric, title, levels, spec, fmt, last=False) -> str:
    X, Y, z = d["X"], d["Y"], d["Z"][metric]
    out = [rf"\nextgroupplot[title={{{title}}}, xmode=normal, ymode=log, xmin={d['gm_range'][0]}, "
           rf"xmax={d['gm_range'][1]}, ymin={d['i_range'][0]:g}, ymax={d['i_range'][1]:g}, height=3.35cm, "
           r"xlabel={$g_m/I_D$ of $M_{1,2}$ (S/A)}, "
           + (r"ylabel={$I_{\mathrm{tail}}$ ($\mu$A)}, " if metric == "gbw_mhz" else r"yticklabels={}, ")
           + r"log ticks with fixed point, ytick={5,10,20,50,100}, xtick={10,14,18,22}]"]
    # no DC solution / outside saturation: the model has no design there
    # the region this specification excludes
    if spec is not None:
        lo, hi = (-1e9, spec["min"]) if spec.get("min") is not None else (spec["max"], 1e9)
        bound = spec["min"] if spec.get("min") is not None else spec["max"]
        for poly in _region(X, Y, z, lo, hi):
            out.append(_poly(poly, "on layer=axis background, draw=none, fill=outside, forget plot"))
    for poly in _region(X, Y, d["field"], -1e9, 0.0):
        out.append(_poly(poly, "on layer=axis background, draw=none, fill=nodc, forget plot"))
    for lev in levels:
        segs = _lines(X, Y, z, lev)
        if not segs:
            continue
        longest = max(segs, key=len)
        for seg in segs:
            lab = (rf" node[pos=0.5, sloped, fill=white, inner sep=0.6pt, font=\scriptsize, text=ink2] {{{fmt(lev)}}}"
                   if seg is longest and len(seg) >= 12 else "")
            out.append(rf"\addplot[draw=cont, line width=0.5pt, forget plot] coordinates {{{_coords(seg[:, 0], seg[:, 1])}}}{lab};")
    if spec is not None:
        for seg in _lines(X, Y, z, bound):
            out.append(rf"\addplot[draw=ink, line width=1.1pt, dashed, forget plot] coordinates {{{_coords(seg[:, 0], seg[:, 1])}}};")
    p0 = d["p0"]
    out.append(rf"\addplot[only marks, mark=star, mark size=3.2pt, mark options={{draw=model, line width=1.1pt}}, forget plot] "
               rf"coordinates {{({p0['pair.gm_id']:.6g},{p0['I_tail'] * 1e6:.6g})}};")
    return "\n".join(out)


def figure() -> str:
    c, d = _curves(), _maps()
    sp = d["specs"]
    top = [
        r"\begin{groupplot}[base, group style={group size=3 by 2, horizontal sep=1.25cm, vertical sep=1.55cm}]",
        # (a) gain
        r"\nextgroupplot[title={(a) Open-loop gain}, xmode=log, height=2.6cm, xmin=1, xmax=1e9, ymin=-40, ymax=45, "
        r"xlabel={frequency (Hz)}, ylabel={$|A_v|$ (dB)}, xtick={1,1e3,1e6,1e9}, ytick={-40,-20,0,20,40}, xmajorgrids, ymajorgrids]",
        rf"\addplot[draw=model, line width=1.0pt] coordinates {{{_coords(c['f'], c['gm'])}}};",
        rf"\addplot[only marks, mark=o, mark size=1.5pt, mark options={{draw=spice, line width=0.5pt}}] coordinates {{{_coords(_sub(c['fs'], 12), _sub(c['gs'], 12))}}};",
        # (b) phase
        r"\nextgroupplot[title={(b) Phase}, xmode=log, height=2.6cm, xmin=1, xmax=1e9, ymin=-200, ymax=10, "
        r"xlabel={frequency (Hz)}, ylabel={$\angle A_v$ ($^\circ$)}, xtick={1,1e3,1e6,1e9}, ytick={-180,-135,-90,-45,0}, xmajorgrids, ymajorgrids]",
        rf"\addplot[draw=model, line width=1.0pt] coordinates {{{_coords(c['f'], c['pm'])}}};",
        rf"\addplot[only marks, mark=o, mark size=1.5pt, mark options={{draw=spice, line width=0.5pt}}] coordinates {{{_coords(_sub(c['fs'], 12), _sub(c['ps'], 12))}}};",
        # (c) noise
        r"\nextgroupplot[title={(c) Input-referred noise}, xmode=log, ymode=log, height=2.6cm, xmin=1, xmax=1e9, "
        r"xlabel={frequency (Hz)}, ylabel={$v_n$ (nV/$\sqrt{\mathrm{Hz}}$)}, xtick={1,1e3,1e6,1e9}, xmajorgrids, ymajorgrids]",
        rf"\addplot[draw=model, line width=1.0pt] coordinates {{{_coords(c['nf'], c['nm'])}}};",
        rf"\addplot[only marks, mark=o, mark size=1.5pt, mark options={{draw=spice, line width=0.5pt}}] coordinates {{{_coords(_sub(c['nfs'], 6), _sub(c['ns'], 6))}}};",
    ]
    bottom = [
        _map_axis(d, "gbw_mhz", "(d) GBW (MHz)", [5, 10, 40, 80, 160], sp.get("gbw_mhz"), lambda v: f"{v:g}"),
        _map_axis(d, "gain_db", "(e) Gain (dB)", [34, 35, 36, 37, 38], sp.get("gain_db"), lambda v: f"{v:g}"),
        _map_axis(d, "vnoise_nv_rthz", r"(f) Noise at 1\,kHz (nV/$\sqrt{\mathrm{Hz}}$)", [300, 500, 700, 1000],
                  sp.get("vnoise_nv_rthz"), lambda v: f"{v:g}", last=True),
        r"\end{groupplot}",
    ]
    legend = (
        r"\node[anchor=north, font=\footnotesize, text=ink, inner sep=0pt, align=center] at ($(group c2r2.south)+(0,-1.05cm)$) {"
        r"\tikz[baseline=-0.6ex]\draw[model, line width=1pt] (0,0) -- (0.45,0);~model\quad"
        r"\tikz[baseline=-0.6ex]\draw[spice, line width=0.5pt] (0.1,0) circle (1.5pt);~SPICE\quad"
        r"\tikz[baseline=-0.6ex]\draw[ink, line width=1.1pt, dashed] (0,0) -- (0.5,0);~specification\quad"
        r"\tikz[baseline=-0.6ex]\fill[outside] (0,-0.1) rectangle (0.4,0.12);~excluded by it\quad"
        r"\tikz[baseline=-0.6ex]\fill[nodc] (0,-0.1) rectangle (0.4,0.12);~no valid design\quad"
        r"\tikz[baseline=-0.6ex]\draw[model, line width=1.1pt] plot[mark=star, mark size=3.2pt] coordinates {(0,0)};~inverse design};")
    body = "\n".join(top + bottom) + "\n" + legend
    return (PREAMBLE + "\\usetikzlibrary{calc,shapes.geometric}\n\\begin{document}\n\\begin{tikzpicture}\n"
            + body + "\n\\end{tikzpicture}\n\\end{document}\n")


def main() -> None:
    path = HERE / "fig_ota_model.tex"
    path.write_text("% Generated by docs/figures/ota_model_figure.py from projects/5t-ota/results -- edit that, not this.\n"
                    + figure(), encoding="utf-8", newline="\n")
    print(path.relative_to(REPO))


if __name__ == "__main__":
    main()
