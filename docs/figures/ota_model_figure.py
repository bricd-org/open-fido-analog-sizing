#!/usr/bin/env python3
"""The manuscript's figure of what the 5T-OTA's forward model is, from its saved results.

    conda run -n gmid python docs/figures/ota_model_figure.py   # -> fig_ota_model.tex
    docs/figures/build.sh fig_ota_model                          # -> .pdf (manuscript) and .png

One IEEE column wide. Top -- the model against SPICE at the drawn sizes (projects/5t-ota-zoom/
results/forward/baseline_curves.json): (a) the open-loop gain, (b) its phase. Bottom -- (c) the calibrated model as a function over the design space: over the
input pair's gm/ID and the tail current, every other variable held at the inverse design
(projects/5t-ota/results/inverse/design.json), the boundaries of the two specifications that
bind (GBW, noise), the region they leave, where the model has no valid design, and the design
the inverse flow chose. Nothing is typed in.
Colours follow fig_si_*: blue for the model, grey for SPICE and for excluded regions; orange marks
the inverse design.
"""

from __future__ import annotations

import json
import os
import warnings
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
#: the 5T-OTA sized from its generic design space with zoom: (c) spans that space and outlines
#: the region zoom settled on (OTA_PROJECT=5t-ota draws the earlier, designer-range version)
PROJECT = os.environ.get("OTA_PROJECT", "5t-ota-zoom")
N = 81                                       # grid per axis of the maps
#: where (c)'s ticks and labels go, per project (axis coordinates: gm/ID in S/A, I_tail in uA)
LAYOUT = {
    "5t-ota": dict(xtick="10,12,14,16,18,20,22", ytick="5,10,20,50,100", nodc=(10.75, 22), nodc_rot=90,
                   meets=(19.4, 62), fails=(15.6, 7.0), arrow_from=(21.0, 21), label_at=(20.4, 21),
                   gbw_pos=0.35, noise_pos=0.72),
    "5t-ota-zoom": dict(xtick="3,5,10,15,20,25", ytick="1,10,100,1000", nodc=(5.0, 20), nodc_rot=90,
                        meets=(19.3, 520), fails=(16.6, 60), arrow_from=(22.6, 4.3), label_at=(21.2, 2.4),
                        gbw_pos=0.06, noise_pos=0.72, gbw_sloped=False, box_label_lift=1.15),
}

PREAMBLE = r"""\documentclass[border=2pt]{standalone}
\usepackage{amsmath,amssymb}
\usepackage{mathptmx}
\usepackage[scaled=0.92]{helvet}
\renewcommand{\familydefault}{\sfdefault}
\usepackage{pgfplots}
\pgfplotsset{compat=1.18, set layers}
\usepgfplotslibrary{groupplots}
\definecolor{model}{HTML}{2A78D6}
\definecolor{design}{HTML}{D4600A}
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

    from analog_sizing.forward.model import ForwardModel

    surrogate = load_surrogate(PROJECT)
    inv = _load(REPO / "projects" / PROJECT / "results/inverse/design.json")
    p0 = inv["design_point"]
    specs = {s["metric"] if "metric" in s else s["key"]: s for s in inv["specs"]}
    # the declared space (a zoomed surrogate's own is the region it was verified in)
    region = surrogate.model.space
    space = ForwardModel.load(REPO / "projects" / PROJECT / "results/forward/model").space
    box = None
    if _load(REPO / "projects" / PROJECT / "results/forward/surrogate.json").get("region"):
        rg = next(g for g in region.groups if g.name == "pair")
        rc = next(c for c in region.currents if c.name == "I_tail")
        box = (rg.gm_id[0], rg.gm_id[1], rc.lo * 1e6, rc.hi * 1e6)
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
                gm_range=g.gm_id, i_range=(cur.lo * 1e6, cur.hi * 1e6), box=box)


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


def _seg_coords(seg) -> str:
    return _coords(seg[:, 0], seg[:, 1])


def figure() -> str:
    c, d = _curves(), _maps()
    lay = LAYOUT[PROJECT]
    sp = d["specs"]
    X, Y, Z = d["X"], d["Y"], d["Z"]
    g_lo, n_hi = sp["gbw_mhz"]["min"], sp["vnoise_nv_rthz"]["max"]
    spice = r"only marks, mark=o, mark size=1.3pt, mark options={draw=spice, line width=0.45pt}"
    out = [
        r"\begin{groupplot}[base, width=2.75cm, height=2.05cm, group style={group size=2 by 1, horizontal sep=1.5cm}]",
        # (a) gain
        r"\nextgroupplot[title={(a) Open-loop gain}, xmode=log, xmin=1, xmax=1e9, ymin=-40, ymax=45, "
        r"xlabel={frequency (Hz)}, ylabel={$|A_v|$ (dB)}, xtick={1,1e3,1e6,1e9}, ytick={-40,0,40}, xmajorgrids, ymajorgrids, "
        r"legend style={at={(0.02,0.03)}, anchor=south west, draw=none, fill=white, fill opacity=0.85, text opacity=1, "
        r"font=\scriptsize, inner sep=1pt, row sep=-1.5pt, nodes={inner sep=1pt}}, legend cell align=left]",
        rf"\addplot[draw=model, line width=0.9pt] coordinates {{{_coords(c['f'], c['gm'])}}};",
        rf"\addplot[{spice}] coordinates {{{_coords(_sub(c['fs'], 16), _sub(c['gs'], 16))}}};",
        r"\legend{model, SPICE}",
        # (b) noise
        r"\nextgroupplot[title={(b) Phase}, xmode=log, xmin=1, xmax=1e9, ymin=-200, ymax=10, "
        r"xlabel={frequency (Hz)}, ylabel={$\angle A_v$ ($^\circ$)}, xtick={1,1e3,1e6,1e9}, ytick={-180,-90,0}, "
        r"xmajorgrids, ymajorgrids]",
        rf"\addplot[draw=model, line width=0.9pt] coordinates {{{_coords(c['f'], c['pm'])}}};",
        rf"\addplot[{spice}] coordinates {{{_coords(_sub(c['fs'], 16), _sub(c['ps'], 16))}}};",
        r"\end{groupplot}",
        # (c) the design space
        r"\begin{axis}[base, at={($(group c1r1.south west)+(0,-1.5cm)$)}, anchor=north west, width=7.2cm, height=2.95cm, "
        r"title={(c) Design space}, "
        rf"xmin={d['gm_range'][0]}, xmax={d['gm_range'][1]}, ymode=log, ymin={d['i_range'][0]:g}, ymax={d['i_range'][1]:g}, "
        r"xlabel={$g_m/I_D$ of the pair $M_{1,2}$ (S/A)}, ylabel={$I_{\mathrm{tail}}$ ($\mu$A)}, "
        rf"log ticks with fixed point, ytick={{{lay['ytick']}}}, xtick={{{lay['xtick']}}}, clip=true]",
    ]
    # the regions: where a spec fails (light), where the model has no valid design (dark)
    for metric, lo, hi in (("gbw_mhz", -1e9, g_lo), ("vnoise_nv_rthz", n_hi, 1e9)):
        for poly in _region(X, Y, Z[metric], lo, hi):
            out.append(_poly(poly, "on layer=axis background, draw=none, fill=outside, forget plot"))
    for poly in _region(X, Y, d["field"], -1e9, 0.0):
        out.append(_poly(poly, "on layer=axis background, draw=none, fill=nodc, forget plot"))
    # the two boundaries, each labelled on its own side (GBW below, noise above) so the labels
    # sit apart, clear of the other line (the noise line's points run from high to low gm/ID)
    gseg = max(_lines(X, Y, Z["gbw_mhz"], g_lo), key=len)
    nseg = max(_lines(X, Y, Z["vnoise_nv_rthz"], n_hi), key=len)
    lab = r"node[pos={p}, {slope}{side}=2.4pt, inner sep=0.8pt, font=\scriptsize, text=ink] {{{t}}}"
    out.append(rf"\addplot[draw=ink, line width=0.9pt, dashed] coordinates {{{_seg_coords(gseg)}}} "
               + lab.format(p=lay["gbw_pos"], slope="sloped, " if lay.get("gbw_sloped", True) else "",
                            side="below", t=rf"GBW $={g_lo:g}$\,MHz") + ";")
    out.append(rf"\addplot[draw=ink, line width=0.9pt, densely dotted] coordinates {{{_seg_coords(nseg)}}} "
               + lab.format(p=lay["noise_pos"], slope="sloped, ", side="above",
                            t=rf"$v_n={n_hi:g}$\,nV/$\sqrt{{\mathrm{{Hz}}}}$") + ";")
    # region names
    (nx, ny), (mx, my), (fx, fy) = lay["nodc"], lay["meets"], lay["fails"]
    out += [
        rf"\node[font=\scriptsize, text=ink2, align=center, rotate={lay['nodc_rot']}] at (axis cs:{nx},{ny}) {{no valid design}};",
        rf"\node[font=\scriptsize\bfseries, text=ink, align=center] at (axis cs:{mx},{my}) {{meets every spec}};",
        rf"\node[font=\scriptsize, text=ink2, align=center] at (axis cs:{fx},{fy}) {{fails a spec}};",
    ]
    if d["box"] is not None:          # the region zoom drew its last pass in, and the search ran in
        x0b, x1b, y0b, y1b = d["box"]
        out += [rf"\draw[draw=model, line width=0.9pt, dash pattern=on 3pt off 1.5pt] (axis cs:{x0b:.6g},{y0b:.6g}) "
                rf"rectangle (axis cs:{x1b:.6g},{y1b:.6g});",
                # above the box, flush with its right edge, in the region that meets every spec:
                # two lines, so it stays clear of the noise boundary bending over the box
                rf"\node[anchor=south east, align=right, font=\scriptsize, text=model, inner sep=1.5pt] "
                rf"at (axis cs:{x1b:.6g},{y1b * lay.get('box_label_lift', 1.0):.6g}) "
                r"{zoomed\\region};"]
    p0 = d["p0"]
    x0, y0 = p0["pair.gm_id"], p0["I_tail"] * 1e6
    out += [
        rf"\addplot[only marks, mark=star, mark size=3pt, mark options={{draw=design, line width=1.0pt}}] coordinates {{({x0:.6g},{y0:.6g})}};",
        # the label above the star, in the open region: no boundary runs there
        rf"\draw[-{{Stealth[length=4.2pt, width=3.4pt]}}, draw=design, line width=0.8pt] (axis cs:{lay['arrow_from'][0]},{lay['arrow_from'][1]}) -- (axis cs:{x0 - 0.15:.4g},{y0 * 1.12:.4g});",
        rf"\node[anchor=south, font=\scriptsize, text=design, inner sep=1pt] at (axis cs:{lay['label_at'][0]},{lay['label_at'][1]}) {{inverse design}};",
        r"\end{axis}",
    ]
    return (PREAMBLE + "\\usetikzlibrary{calc,arrows.meta}\n\\begin{document}\n\\begin{tikzpicture}\n"
            + "\n".join(out) + "\n\\end{tikzpicture}\n\\end{document}\n")


def main() -> None:
    path = HERE / "fig_ota_model.tex"
    path.write_text(f"% Generated by docs/figures/ota_model_figure.py from projects/{PROJECT}/results -- edit that, not this.\n"
                    + figure(), encoding="utf-8", newline="\n")
    print(path.relative_to(REPO))


if __name__ == "__main__":
    main()
