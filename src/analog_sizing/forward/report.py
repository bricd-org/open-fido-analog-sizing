"""The forward flow's report: ``results/forward/report.md`` and its figures.

Written for someone who wants to follow -- and question -- every step:

* the workflow, as a diagram of one pass and of the model's levels;
* ``anatomy.png``     -- the drawn circuit through every level, against SPICE:
  Bode magnitude and phase, input noise; plus each transistor's operating point;
* ``devices.png``     -- what the width characterization (tier 1) measured;
* ``coverage.png``    -- where in the design space each pass sampled;
* ``pass-<k>.png``    -- per pass, every metric's error distribution for the three
  versions of the model, against its tolerance;
* ``convergence.png`` -- the error on fresh points, pass by pass;
* ``parity.png``      -- the final surrogate against SPICE on every point;
* ``residuals.png``   -- what is left, against the design variable it follows most.

Colours: the reference palette's categorical slots in fixed order (blue = the
surrogate / the model, orange = bare tables, aqua = + width characterization),
each with its own marker; SPICE, the reference, in ink; passes on one blue ramp.
"""

from __future__ import annotations

import json
from datetime import datetime

import numpy as np

SURFACE, INK, INK2, GRID, BAND = "#fcfcfb", "#0b0b0b", "#52514e", "#d9d8d4", "#ecebe7"
SURROGATE, TABLES, DEVICES = "#2a78d6", "#eb6834", "#1baf7a"
VERSIONS = (("tables", "bare tables", TABLES, "^"),
            ("devices", "+ width characterization", DEVICES, "s"),
            ("surrogate", "+ metric calibration (surrogate)", SURROGATE, "o"))
PASS_RAMP = ("#a9cbf3", "#77aceb", "#4a8fe0", "#2a78d6", "#1d5ea9", "#14457c", "#0c2f56")


def _style(plt):
    plt.rcParams.update({
        "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
        "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
        "text.color": INK, "axes.titlecolor": INK, "axes.titlesize": 10, "axes.labelsize": 9,
        "xtick.labelsize": 8, "ytick.labelsize": 8, "legend.fontsize": 8, "legend.frameon": False,
        "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6, "axes.spines.top": False,
        "axes.spines.right": False, "font.family": "sans-serif",
    })


def _grid(n, cols=3):
    cols = min(cols, n)
    return (n + cols - 1) // cols, cols


def _subplots(plt, n, w=3.4, h=2.9, cols=3):
    nr, nc = _grid(n, cols)
    fig, axes = plt.subplots(nr, nc, figsize=(w * nc, h * nr), squeeze=False)
    for ax in list(axes.flat)[n:]:
        ax.axis("off")
    return fig, axes


def _legend(fig, ax, ncol, top=1.0):
    h, lab = ax.get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=ncol, bbox_to_anchor=(0.5, top))


def _err(flow, m, pred, ref):
    from .flow import error
    return error(flow.kinds[m], pred, ref, flow.crossover.get(m))


# ----------------------------------------------------------------------
# figures
# ----------------------------------------------------------------------
def _anatomy(curves, path):
    import matplotlib.pyplot as plt
    panels = [p for p in ("ac", "noise") if p in curves]
    if not panels:
        return False
    n = 2 * ("ac" in curves) + ("noise" in curves)
    fig, axes = plt.subplots(1, n, figsize=(3.8 * n, 3.1), squeeze=False)
    axes = list(axes.flat)
    i = 0
    if "ac" in curves:
        c = curves["ac"]
        hm = np.asarray(c["model"][0]) + 1j * np.asarray(c["model"][1])
        hs = np.asarray(c["spice"][0]) + 1j * np.asarray(c["spice"][1])
        for ax, fn, label in ((axes[0], lambda h: 20 * np.log10(np.abs(h)), "|H| [dB]"),
                              (axes[1], lambda h: np.degrees(np.unwrap(np.angle(h))), "phase [deg]")):
            ax.plot(c["spice_f"], fn(hs), color=INK, lw=2.5, label="SPICE")
            ax.plot(c["f"], fn(hm), color=SURROGATE, lw=1.5, ls="--", label="model")
            ax.set_xscale("log")
            ax.set_xlabel("frequency [Hz]")
            ax.set_ylabel(label)
        axes[0].axhline(0, color=INK2, lw=0.8)
        axes[0].set_title("AC response (open loop)")
        axes[1].set_title("phase")
        i = 2
    if "noise" in curves:
        c = curves["noise"]
        ax = axes[i]
        ax.plot(c["spice_f"], np.asarray(c["spice"]) * 1e9, color=INK, lw=2.5, label="SPICE")
        ax.plot(c["f"], np.asarray(c["model"]) * 1e9, color=SURROGATE, lw=1.5, ls="--", label="model")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlabel("frequency [Hz]")
        ax.set_ylabel("input noise [nV/√Hz]")
        ax.set_title("input-referred noise density")
    _legend(fig, axes[0], 2)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return True


def _devices(data, path):
    import matplotlib.pyplot as plt
    if not data:
        return False
    names = sorted(data)
    fig, axes = plt.subplots(2, len(names), figsize=(3.9 * len(names), 5.8), squeeze=False)
    colors, markers = (SURROGATE, TABLES, DEVICES), ("o", "^", "s")
    for col, name in enumerate(names):
        d = data[name]
        widths = np.concatenate([np.asarray(b) for b in d["bins"]])
        lengths = d["lengths"]
        pick = sorted({0, len(lengths) // 2, len(lengths) - 1})
        mid = len(d["gm_id_levels"]) // 2
        jv = int(np.argmin(np.abs(np.asarray(d["vds"]) - 0.5)))
        for n, a in enumerate(pick):
            dv = np.asarray(d["dvth"])[a, :, mid, jv, 0] * 1e3
            gf = np.asarray(d["factors"]["GDS"])[a, :, mid, jv, 0]
            start = 0
            for bi, b in enumerate(d["bins"]):          # one segment per bin: never joined across an edge
                seg = slice(start, start + len(b))
                start += len(b)
                lab = f"L = {lengths[a]:g} µm" if bi == 0 else None
                axes[0, col].plot(widths[seg], dv[seg], color=colors[n], lw=2, marker=markers[n], ms=4, label=lab)
                axes[1, col].plot(widths[seg], gf[seg], color=colors[n], lw=2, marker=markers[n], ms=4)
        for row in (0, 1):
            ax = axes[row, col]
            for b in d["bins"][1:]:
                ax.axvline(b[0], color=GRID, lw=1, ls=":")
            ax.axvline(5.0, color=INK2, lw=0.8, ls="--")
            ax.set_xscale("log")
            ax.set_xlabel("W [µm]  (dotted: bin edges; dashed: table width)")
        axes[0, col].axhline(0, color=INK2, lw=0.8)
        axes[1, col].axhline(1, color=INK2, lw=0.8)
        short = name.removeprefix("sky130_fd_pr__")
        axes[0, col].set_title(f"{short}: VGS shift against the table", fontsize=9)
        axes[0, col].set_ylabel("ΔVth [mV]")
        axes[1, col].set_title(f"{short}: gds / table gds", fontsize=9)
        axes[1, col].set_ylabel("factor")
        axes[0, col].legend(loc="best")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return True


def _coverage(model, rows, history, path):
    import matplotlib.pyplot as plt
    names = model.space.names
    fig, axes = _subplots(plt, len(names), w=2.6, h=2.5, cols=4)
    rng = np.random.default_rng(0)
    for ax, name in zip(axes.flat, names):
        f, unit, log = model.space.scale(name)
        for h in history:
            k = h["pass"]
            v = np.array([r[name] for r in rows if r["pass"] == k])
            x = k + rng.uniform(-0.25, 0.25, v.size)
            ax.scatter(x, v * f, s=14,
                       color=PASS_RAMP[min(k, len(PASS_RAMP) - 1)], edgecolor=SURFACE, lw=0.4)
        g = next((g for g in model.space.groups if name.startswith(g.name + ".")), None)
        c = next((c for c in model.space.currents if c.name == name), None)
        lo, hi = (g.L if name.endswith(".L") else g.gm_id) if g else (c.lo, c.hi)
        ax.axhspan(lo * f, hi * f, color=BAND, zorder=0)
        if log:
            ax.set_yscale("log")
        ax.set_title(f"{name} [{unit or 'W/W'}]")
        ax.set_xticks([h["pass"] for h in history])
        ax.set_xlabel("pass")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _pass_errors(flow, rows, entry, path):
    import matplotlib.pyplot as plt
    k = entry["pass"]
    sel = [r for r in rows if r["pass"] == k]
    fig, axes = _subplots(plt, len(flow.metrics))
    rng = np.random.default_rng(k)
    for ax, m in zip(axes.flat, flow.metrics):
        ref = np.array([r[f"spice.{m}"] for r in sel])
        tol = flow.tolerance.get(m)
        if tol is not None:
            ax.axhspan(-tol, tol, color=BAND, zorder=0)
        ax.axhline(0, color=INK2, lw=0.8)
        for x, (key, label, color, marker) in enumerate(VERSIONS):
            e = _err(flow, m, [r[f"{key}.{m}"] for r in sel], ref)
            ax.scatter(x + rng.uniform(-0.18, 0.18, e.size), e, s=16, color=color, marker=marker,
                       edgecolor=SURFACE, lw=0.4, label=label)
            ok = np.isfinite(e)
            if ok.any():
                p = np.percentile(np.abs(e[ok]), 90)
                ax.plot([x - 0.3, x + 0.3], [p, p], color=INK, lw=1.2)
                ax.plot([x - 0.3, x + 0.3], [-p, -p], color=INK, lw=1.2)
        ax.set_xticks(range(3))
        ax.set_xticklabels(["tables", "+ widths", "surrogate"])
        ax.set_title(f"{m}  [{flow._unit(m)}]")
        ax.set_ylabel("model − SPICE")
    _legend(fig, axes.flat[0], 3, top=1.0)
    fig.suptitle(f"pass {k}: error on {len(sel)} fresh points (band: tolerance; bars: ±p90)",
                 y=0.93, fontsize=9, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.9))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _convergence(flow, history, path):
    import matplotlib.pyplot as plt
    fig, axes = _subplots(plt, len(flow.metrics), h=2.8)
    passes = [h["pass"] for h in history]
    for ax, m in zip(axes.flat, flow.metrics):
        for key, label, color, marker in VERSIONS:
            ax.plot(passes, [h["metrics"][m][key].get("p90", np.nan) for h in history],
                    color=color, lw=2, marker=marker, ms=6, label=label)
        tol = flow.tolerance.get(m)
        if tol is not None:
            ax.axhline(tol, color=INK2, lw=1, ls="--")
            ax.annotate("tolerance", (passes[-1], tol), textcoords="offset points", xytext=(0, 3),
                        ha="right", fontsize=7, color=INK2)
        ax.set_title(f"{m}  [{flow._unit(m)}]")
        ax.set_xlabel("pass")
        ax.set_ylabel("p90 |error|, fresh points")
        ax.set_xticks(passes)
        ax.set_ylim(bottom=0)
    _legend(fig, axes.flat[0], 3)
    fig.tight_layout(rect=(0, 0, 1, 0.92))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _parity(flow, rows, final_pred, path):
    import matplotlib.pyplot as plt
    fig, axes = _subplots(plt, len(flow.metrics), h=3.2)
    for ax, m in zip(axes.flat, flow.metrics):
        ref = np.array([r[f"spice.{m}"] for r in rows])
        bare = np.array([r[f"tables.{m}"] for r in rows])
        surr = final_pred[m]
        ok = np.isfinite(ref)
        both = np.concatenate([ref[ok], bare[ok], surr[ok]])
        lo, hi = np.nanmin(both), np.nanmax(both)
        pad = 0.04 * (hi - lo or 1)
        ax.plot([lo - pad, hi + pad], [lo - pad, hi + pad], color=INK2, lw=1, ls="--", zorder=1)
        ax.scatter(ref[ok], bare[ok], s=18, marker="^", color=TABLES, edgecolor=SURFACE, lw=0.5,
                   label="bare tables", zorder=2)
        ax.scatter(ref[ok], surr[ok], s=18, marker="o", color=SURROGATE, edgecolor=SURFACE, lw=0.5,
                   label="final surrogate", zorder=3)
        u = flow._unit(m) if flow.kinds[m] == "abs" else ""
        ax.set_title(m + (f"  [{u}]" if u else ""))
        ax.set_xlabel("SPICE")
        ax.set_ylabel("model")
    _legend(fig, axes.flat[0], 2)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _residual_drivers(flow, model, rows):
    """Per metric: the design variable the width-characterized model's error (what
    tier 2 has to correct) follows most, and r."""
    feats = list(model.space.names) + [f"{g.devices[0]}.W" for g in model.space.groups]
    linear = {c.name for c in model.space.currents if not c.log}
    out = {}
    for m in flow.metrics:
        e = _err(flow, m, [r[f"devices.{m}"] for r in rows], [r[f"spice.{m}"] for r in rows])
        best = (0.0, None, None)
        for f in feats:
            x = np.array([r[f] for r in rows], dtype=float)
            if f.endswith((".L", ".W")) or not (f.endswith(".gm_id") or f in linear):
                x = np.log(np.abs(x))
            ok = np.isfinite(e) & np.isfinite(x)
            if ok.sum() > 5 and np.std(x[ok]) > 0:
                r = float(np.corrcoef(x[ok], e[ok])[0, 1])
                if abs(r) > abs(best[0]):
                    best = (r, f, x)
        out[m] = (best[0], best[1], best[2], e)
    return out


def _residuals(flow, drivers, path):
    import matplotlib.pyplot as plt
    fig, axes = _subplots(plt, len(flow.metrics))
    for ax, m in zip(axes.flat, flow.metrics):
        r, f, x, e = drivers[m]
        tol = flow.tolerance.get(m)
        if tol is not None:
            ax.axhspan(-tol, tol, color=BAND, zorder=0)
        ax.axhline(0, color=INK2, lw=0.8)
        if f is not None:
            ax.scatter(x, e, s=16, color=SURROGATE, edgecolor=SURFACE, lw=0.4)
            log = f.endswith((".L", ".W")) or not f.endswith(".gm_id")
            ax.set_xlabel(f"{'log ' if log else ''}{f}   (r = {r:+.2f})")
        ax.set_title(f"{m}  [{flow._unit(m)}]")
        ax.set_ylabel("model − SPICE (before tier 2)")
    fig.suptitle("what tier 2 corrects: the width-characterized model's error against the design "
                 "variable it follows most (band: tolerance)", fontsize=9, color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(path, dpi=150)
    plt.close(fig)


# ----------------------------------------------------------------------
# the document
# ----------------------------------------------------------------------
def _fmt(v, nd=3):
    return "–" if v is None or (isinstance(v, float) and not np.isfinite(v)) else f"{v:.{nd}f}"


MERMAID_HEAD = ('%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif",'
                '"fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000",'
                '"lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000",'
                '"edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,'
                '"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":300}}}%%')


def write_report(flow, model, surrogate, baseline, history, rows, final, converged_at) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    _style(plt)
    out = flow.out
    plots = out / "plots"
    plots.mkdir(exist_ok=True)

    named = (set(model.cells) | {s.cell for s in model.decks[model.bias_tb].sources if s.cell}
             | {p.cell for p in model.decks[model.bias_tb].passives if p.kind == "R" and p.cell})
    sizes: dict = {}
    for r in rows:
        for key, v in r.items():
            cell, _, param = key.partition(".")
            if cell in named and param in ("W", "L", "value", "nf", "m"):   # as SPICE drew them
                sizes.setdefault(cell, {}).setdefault(param, []).append(v)
    sizes = {c: {p: np.array(v) for p, v in d.items()} for c, d in sizes.items()}
    drawn_as = {}                 # the finger plan, as SPICE ran it: cell -> {W, L, nf, m}
    for r in rows:
        for key, v in r.items():
            cell, _, param = key.partition(".")
            if cell in model.cells and param in ("W", "L", "nf", "m"):
                drawn_as.setdefault(cell, {}).setdefault(param, []).append(v)
    drawn_as = {c: {p: np.array(v, float) for p, v in d.items()} for c, d in drawn_as.items()}
    final_pred = surrogate.predict_sizes(sizes).metrics
    dev_path = out / "model" / "devices.json"
    devices = json.loads(dev_path.read_text()) if dev_path.is_file() else {}

    has_anatomy = _anatomy(baseline.get("curves", {}), plots / "anatomy.png")
    has_devices = _devices(devices, plots / "devices.png")
    _coverage(model, rows, history, plots / "coverage.png")
    for h in history:
        _pass_errors(flow, rows, h, plots / f"pass-{h['pass']}.png")
    _convergence(flow, history, plots / "convergence.png")
    _parity(flow, rows, final_pred, plots / "parity.png")
    drivers = _residual_drivers(flow, model, rows)
    _residuals(flow, drivers, plots / "residuals.png")

    L: list[str] = []
    w = L.append
    unit = flow._unit
    w(f"# Forward model — {flow.design.name}\n")
    w(f"Generated {datetime.now():%Y-%m-%d %H:%M} by `asz forward {flow.design.name}`. Topology "
      f"`{flow.design.cell}`; testbenches {', '.join(f'`{t}`' for t in model.decks)}. The method in "
      f"full: [the forward model](../../../../src/analog_sizing/forward/README.md).\n")
    last = history[-1]
    if converged_at is not None:
        w(f"> **Converged at pass {converged_at}.** Every metric's 90th-percentile error on fresh "
          "points is inside its tolerance.\n")
    else:
        # a metric is outside if it is at any corner: name the corners where it is
        cs = list(getattr(flow, "corners", None) or [])
        per = {c: sub["within_tolerance"] for c, sub in last.get("corners", {}).items()}
        if cs:
            per = {cs[0]: last["within_tolerance"], **per}
        else:
            per = {None: last["within_tolerance"]}
        misses = {m: [c for c, wt in per.items() if not wt[m]] for m in flow.metrics}
        good = [m for m in flow.metrics if not misses[m]]
        bad = [m if len(per) == 1 else f"{m} (at {', '.join(misses[m])})"
               for m in flow.metrics if misses[m]]
        w(f"> **Not converged after {len(history)} passes.** Inside tolerance on fresh points"
          f"{' at every corner' if len(per) > 1 else ''}: "
          f"{', '.join(good) or 'none'}. Still outside: {', '.join(bad)} — see "
          "[where the error is left](#7--where-the-error-is-left).\n")
    w("**Contents** — [1 · Workflow](#1--workflow) · [2 · Design space](#2--design-space) · "
      "[3 · Baseline](#3--baseline--the-circuit-as-drawn) · [4 · Tier 1](#4--tier-1--the-width-characterization) · "
      "[5 · Passes](#5--the-passes) · [6 · Final surrogate](#6--the-final-surrogate) · "
      "[7 · What is left](#7--where-the-error-is-left)\n")

    # 1 workflow
    w("## 1 · Workflow\n")
    w("A design point — one gm/ID and one L per group of matched transistors, and the bias "
      "currents — goes through the model's levels; SPICE runs the same decks at the sizes the "
      "model chose; the difference is what calibration removes.\n")
    w("```mermaid")
    w(MERMAID_HEAD)
    w('''flowchart TB
    subgraph PAGE[" "]
    direction TB
        P["`**design point** — gm/ID, L per group · currents`"]
        L1["`**level 0 · device** — lookup tables, shifted to each transistor's width (tier 1)`"]
        L2["`**level 1 · bias** — DC solve: widths, bias sources, node voltages`"]
        L3["`**level 2 · small signal** — every gm, gds, C, noise → AC, noise`"]
        L4["`**level 3 · metrics** — the testbenches' own measurements`"]
        L5["`**level 4 · metric calibration** (tier 2) — refitted after every pass`"]
        S["`**SPICE** — the same decks at the same sizes`"]
        E["`**error on fresh points** → stop, or another pass`"]
        P --> L1 --> L2 --> L3 --> L4 --> L5 --> E
        L2 --> S --> E
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef input fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000
    classDef work fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef cont fill:#fef3c7,stroke:#b45309,stroke-width:1.5px,color:#000000
    classDef out fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    class P input
    class L1,L2,L3,L4,L5 work
    class S cont
    class E out''')
    w("```\n")
    w("Every pass is scored **before** its points are used for fitting, on three versions of the "
      "model at the same sizes, so each layer's contribution shows separately:\n")
    w("| version | what it is |\n| --- | --- |")
    w("| **bare tables** | the lookup tables as swept (W = 5 µm) |")
    w("| **+ widths** | + tier 1: each transistor's measured VGS shift, gm, gmb, gds and capacitance factors at its own finger width, L, VDS, VSB, and the junction its shared strips save |")
    w("| **surrogate** | + tier 2: the per-metric residual model fitted after the previous pass |")
    w("")

    # 2 design space
    w("## 2 · Design space\n")
    w("| group | devices | gm/ID [S/A] or ID/W | L [µm] |\n| --- | --- | --- | --- |")
    for g in model.space.groups:
        rng_ = (f"ID/W {g.gm_id[0] * 1e6:g} – {g.gm_id[1] * 1e6:g} µA/µm" if g.density
                else f"{g.gm_id[0]:g} – {g.gm_id[1]:g}")
        w(f"| {g.name} | {', '.join(g.devices)} | {rng_} | {g.L[0]:g} – {g.L[1]:g} |")
    for c in model.space.currents:
        how = (f"{c.device}'s drain current, solved through {c.solve}" if c.device else
               f"the voltage at {c.node}, held by solving {c.solve}" if c.node else
               f"the width ratio {c.of[0]}/{c.of[1]}" if c.of else
               f"{c.resistor}'s resistance" if c.resistor else
               f"{c.capacitor}'s capacitance" if c.capacitor else f"{c.source}'s value")
        span = (f"{c.lo:g} – {c.hi:g}" if c.of else f"{c.lo / 1e3:.3g} – {c.hi / 1e3:.3g} kΩ" if c.resistor else
                f"{c.lo * 1e12:.3g} – {c.hi * 1e12:.3g} pF" if c.capacitor else
                f"{c.lo * 1e6:.3g} – {c.hi * 1e6:.3g} µA" if c.log else f"{c.lo:g} – {c.hi:g} V")
        w(f"\n- `{c.name}`: {span} ({how})")
    w("\nWhere each pass sampled (grey band: the declared range):\n")
    w("![Design-space coverage by pass](plots/coverage.png)\n")
    zoomed = [h for h in history if h.get("zoom")]
    if zoomed:
        from .model import DesignSpace
        from .zoom import describe
        w("### Zoom — the region the specs point to\n")
        zs = flow.zoom
        if zs.region == "trust":
            w("After each pass the project's specs were searched on the surrogate so far, over the whole "
              "declared space (no SPICE), and the next pass drew only inside a trust region: a box centred "
              f"on the best design, {zs.radius:.0%} of each range to either side after the first pass, "
              f"shrinking by {zs.shrink:g} per pass down to {zs.min_radius:.0%}.\n")
        else:
            w("After each pass the project's specs were searched on the surrogate so far, over the whole "
              "declared space (no SPICE), and the next pass drew only inside the box around the designs "
              f"that came within {zs.keep:.0%} of the best objective, padded by {zs.pad:.0%} "
              "of each range.\n")
        w("| after pass | designs searched | meet every spec | best objective | of them in the region | region / declared range (mean) | search [s] |")
        w("| ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
        for h in zoomed:
            z = h["zoom"]
            best = f"{z['objective']} {z['best']:.4g}" if np.isfinite(z["best"]) else "none feasible"
            w(f"| {h['pass']} | {z['designs']} | {z['feasible']} | {best} | {z['kept']} | "
              f"{z['fraction']:.0%} | {z['seconds']:.0f} |")
        region = next((h["region"] for h in reversed(history) if h.get("region")), None)
        if region:
            w(f"\nThe last pass drew in, and the inverse flow searches: "
              f"{describe(DesignSpace.from_yaml(region))}.\n")
    w("### How each transistor is drawn — the finger plan\n")
    w(f"{model.finger_rules.describe()[0].upper()}{model.finger_rules.describe()[1:]}. The plan is made "
      "from each point's solved widths, the point solved again with it, and every deck SPICE "
      "runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the "
      "transistor the layout will hold. Across the points SPICE ran:\n")
    w("| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |")
    w("| --- | --- | --- | --- | --- |")
    sd = model.finger_rules.sd
    drawn = model.drawn_sizes()
    for cell in model.cells:
        d0 = drawn[cell]
        wf0 = d0["W"] / (d0["nf"] * d0["m"])
        txt0 = f"{d0['nf']} × {d0['m']} of {wf0:.3g}"
        d = drawn_as.get(cell)
        if not d or "nf" not in d:
            w(f"| {cell} | {txt0} | — | — | — |")
            continue
        F = d["nf"] * d["m"]
        wf = d["W"] / F
        X, Y = d["nf"] * (d["L"] + sd) + sd, d["m"] * wf
        w(f"| {cell} | {txt0} | {np.median(d['nf']):.0f} × {np.median(d['m']):.0f} "
          f"({d['nf'].min():.0f}–{d['nf'].max():.0f} × {d['m'].min():.0f}–{d['m'].max():.0f}) | "
          f"{np.median(wf):.3g} ({wf.min():.3g}–{wf.max():.3g}) | {np.median(X):.3g} × {np.median(Y):.3g} |")
    w("")

    # 3 baseline
    w("## 3 · Baseline — the circuit as drawn\n")
    w("The model (tables + width characterization, no metric calibration) against SPICE at the "
      "schematic's own sizes — the first check that the levels describe this circuit.\n")
    if not baseline.get("valid", True):
        w(f"> The drawn sizes are **outside the model's valid region** ({baseline.get('reason')}): "
          "the comparison below is shown for completeness, not as a measure of the model. "
          "The passes are the measure.\n")
    w("| metric | model | SPICE | error |\n| --- | ---: | ---: | ---: |")
    for m, b in baseline["metrics"].items():
        w(f"| {m} | {b['model']:.4g} | {b['spice']:.4g} | {b['error']:+.3f} {unit(m)} |")
    if baseline.get("devices"):
        w("\nEvery transistor's operating point, model against SPICE:\n")
        w("| device | \\|ID\\| model | \\|ID\\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |")
        w("| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
        for cell, d in baseline["devices"].items():
            w(f"| {cell} | {d['model_id'] * 1e6:.3f} µA | {d['spice_id'] * 1e6:.3f} µA | {d['model_gm_id']:.2f} | "
              f"{d['spice_gm_id']:.2f} | {d['model_vgs']:.4f} | {d['spice_vgs']:.4f} | "
              f"{d['model_vds']:.4f} | {d['spice_vds']:.4f} |")
    if has_anatomy:
        w("\n![The drawn circuit through every level, against SPICE](plots/anatomy.png)\n")

    # 4 tier 1
    w("## 4 · Tier 1 — the width characterization\n")
    w("sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE "
      "operating-point sweep per device type measures, at every width bin, every length the "
      "design space uses, three inversion levels, three VDS and two VSB, the VGS shift that "
      "makes the table carry SPICE's current, and SPICE's gds and capacitances over the "
      "table's. The model interpolates within a bin, never across an edge. Every width is a "
      "finger's — ngspice bins a multi-finger transistor by W/nf — and the same transistor "
      "drawn as three fingers gives the share of Cdd and Css one diffusion strip carries, which "
      "a plan's shared strips save (JD, JS).\n")
    qs = ("GDS", "CGS", "CGD", "CDD")
    js = ("JD", "JS")
    w("| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | " + " | ".join(f"{q.lower()} factor" for q in qs)
      + " | " + " | ".join(f"{q} strip share" for q in js)
      + " |\n| --- | --- | --- | " + " | ".join("---" for _ in qs + js) + " |")
    for name, d in sorted(devices.items()):
        dv = np.asarray(d["dvth"]) * 1e3
        grid = " × ".join(str(s) for s in (dv.shape[1], dv.shape[0], *dv.shape[2:]))
        fs = " | ".join(f"{np.min(d['factors'][q]):.2f} … {np.max(d['factors'][q]):.2f}" for q in qs)
        jn = d.get("junction", {})
        fj = " | ".join(f"{np.min(jn[q]):.2f} … {np.max(jn[q]):.2f}" if q in jn else "—" for q in js)
        w(f"| {name.removeprefix('sky130_fd_pr__')} | {grid} | {dv.min():+.1f} … {dv.max():+.1f} | {fs} | {fj} |")
    if has_devices:
        w("\n![What the width characterization measured](plots/devices.png)\n")

    # 5 passes
    w("## 5 · The passes\n")
    w("The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or "
      "percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.\n")
    w("| pass | points | " + " | ".join(f"{m} ({unit(m)})" for m in flow.metrics) + " |")
    w("| --- | ---: | " + " | ".join("---:" for _ in flow.metrics) + " |")
    for h in history:
        cells = []
        for m in flow.metrics:
            s = h["metrics"][m]
            mark = "" if h["within_tolerance"][m] else " ✗"
            cells.append(f"**{_fmt(s['surrogate'].get('p90'))}**{mark}<br><sub>tables {_fmt(s['tables'].get('p90'))}"
                         f" · widths {_fmt(s['devices'].get('p90'))}</sub>")
        w(f"| {h['pass']} | {h['points']} | " + " | ".join(cells) + " |")
    w("| tolerance | | " + " | ".join(_fmt(flow.tolerance[m]) if flow.tolerance.get(m) is not None
                                       else "–" for m in flow.metrics) + " |")
    w("\n![Error on fresh points, pass by pass](plots/convergence.png)\n")
    space_names = list(model.space.names)
    for h in history:
        k = h["pass"]
        d = h.get("draw", {})
        w(f"### Pass {k}\n")
        sized_by = "the uncalibrated model (tables + widths)" if k == 0 else f"the surrogate of pass {k - 1}"
        rej = ", ".join(f"{r}: {c}" for r, c in d.get("rejected", {}).items()) or "none"
        where = " inside the zoomed region" if h.get("region") else ""
        sk = d.get("seek")
        found = ("" if not sk else
                 f" Random draws found too few, so the model alone was searched for buildable designs "
                 f"(no SPICE): {sk['evaluated']} designs in {sk['generations']} generations, {sk.get('found', 0)} "
                 f"buildable, {sk.get('kept', 0)} of them, spread apart, complete the pass.")
        w(f"1. **Draw.** {h['points']} fresh points from a Latin hypercube{where}, sized by {sized_by}. "
          f"Of {d.get('candidates', '?')} candidates, {d.get('realisable', '?')} were realisable; "
          f"rejected — {rej}.{found}")
        nc, wb = h.get("spice_no_convergence", 0), h.get("spice_wrong_bias", 0)
        note = ("" if not (nc or wb) else
                f" **{nc} did not converge in SPICE and {wb} settled on a bias far from the "
                "circuit's** (a probed transistor's current more than 3× off) — excluded from "
                "scoring and fitting; SPICE's numbers there are not the circuit's.")
        n_tb = len({model.bias_tb, *model.testbench_of.values()})      # the ones the model measures
        w(f"2. **Simulate.** {h['points']} points × {n_tb} testbenches in SPICE.{note}")
        w("3. **Score** — on these points, before any fitting on them:\n")
        w("   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |")
        w("   | --- | ---: | ---: | ---: | ---: | ---: | ---: |")
        for m in flow.metrics:
            s = h["metrics"][m]
            tol = flow.tolerance.get(m)
            ok = "✓" if h["within_tolerance"][m] else "✗"
            w(f"   | {m} ({unit(m)}) | {_fmt(s['tables'].get('p90'))} | {_fmt(s['devices'].get('p90'))} | "
              f"**{_fmt(s['surrogate'].get('p90'))}** {ok} | {_fmt(s['surrogate'].get('mean'))} | "
              f"{_fmt(s['surrogate'].get('max'))} | {_fmt(tol) if tol is not None else '–'} |")
        refit = h.get("refit", {})
        if refit:
            pts = next(iter(refit.values()))["points"]
            w(f"\n4. **Refit tier 2** on all {pts} SPICE points so far — the form cross-validation chose:"
              " " + ", ".join(f"`{m}` {v['form']}" for m, v in refit.items()) + ".")
        sel = [r for r in rows if r["pass"] == k]
        scores = []
        for r in sel:
            worst = 0.0
            for m in flow.metrics:
                tol = flow.tolerance.get(m) or 1.0
                e = _err(flow, m, r[f"surrogate.{m}"], r[f"spice.{m}"])
                if np.isfinite(e):
                    worst = max(worst, abs(float(e)) / tol)
            scores.append(worst)
        top = np.argsort(scores)[::-1][:3]
        w("5. **Worst points** — the largest surrogate error, in multiples of its tolerance:\n")
        w("   | point | " + " | ".join(space_names) + " | worst metric | error |")
        w("   | ---: | " + " | ".join("---:" for _ in space_names) + " | --- | ---: |")
        for i in top:
            r = sel[i]
            errs = {m: abs(float(_err(flow, m, r[f"surrogate.{m}"], r[f"spice.{m}"]))) /
                    (flow.tolerance.get(m) or 1.0) for m in flow.metrics}
            wm = max(errs, key=lambda m: errs[m] if np.isfinite(errs[m]) else -1)
            vals = " | ".join(f"{r[n] * model.space.scale(n)[0]:.3g}" for n in space_names)
            e = float(_err(flow, wm, r[f"surrogate.{wm}"], r[f"spice.{wm}"]))
            w(f"   | {r['point']} | {vals} | {wm} | {e:+.3f} {unit(wm)} |")
        w(f"\n![Pass {k}: error distributions](plots/pass-{k}.png)\n")

    # 6 final
    w("## 6 · The final surrogate\n")
    w("Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point "
      "(in-sample, so optimistic — the per-pass numbers above are the honest ones):\n")
    w("| metric | correction | CV rms | mean | p90 | max | n |\n| --- | --- | ---: | ---: | ---: | ---: | ---: |")
    for m in flow.metrics:
        c = surrogate.metric.get(m)
        s = final[m]
        cv = "" if c is None else (f"{_fmt(c.cv_rmse, 4)}" + ("" if c.kind == "abs" else " (ln)"))
        w(f"| {m} ({unit(m)}) | {c.form if c else '–'} | {cv} | {_fmt(s.get('mean'))} | "
          f"{_fmt(s.get('p90'))} | {_fmt(s.get('max'))} | {s.get('n', 0)} |")
    w("\n![The final surrogate against SPICE, beside the bare tables](plots/parity.png)\n")

    # 7 what is left
    w("## 7 · Where the error is left\n")
    w("What tier 2 has to correct is the error of the width-characterized model (levels 0–3). "
      "For each metric, the design variable that error correlates with most: a strong "
      "correlation is structure the physics is missing — a model improvement there would let "
      "tier 2 do less, and extrapolate better — while a weak one with a large spread is "
      "noise that only more points average down.\n")
    w("| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |")
    w("| --- | --- | ---: | ---: | ---: | --- |")
    for m in flow.metrics:
        r, f, _, _ = drivers[m]
        s = last["metrics"][m]
        w(f"| {m} ({unit(m)}) | {f or '–'} | {r:+.2f} | {_fmt(s['devices'].get('p90'))} | "
          f"{_fmt(s['surrogate'].get('p90'))} | {'yes' if last['within_tolerance'][m] else 'no'} |")
    w("\n![What tier 2 corrects, against the variable it follows most](plots/residuals.png)\n")
    w("**Reading it.** |r| above about 0.5 against a group's L or W points at the device level "
      "(tier 1 — a quantity the characterization does not yet measure, such as the "
      "transcapacitances or flicker noise per bin, or a VDS/VSB at the edge of its grid); against a gm/ID or a current it points at "
      "the circuit level (a missing element, or the operating-point solve); a weak correlation "
      "with a large spread is binning or sampling noise, which more passes average down.\n")

    w("## Files\n")
    w("| file | holds |\n| --- | --- |")
    w("| `surrogate.json` | the metric calibration, the design space, tolerances, every pass's statistics and draw counts |")
    w("| `model/` | the testbench decks the model reads, `model.json`, `devices.json` (tier 1), and the characterization decks |")
    w("| `samples.csv` | every SPICE point: design variables, sizes, SPICE, and the three versions of the model |")
    w("| `baseline_curves.json` | the drawn circuit's AC and noise curves, model and SPICE |")
    w("| `plots/` | the figures above |")
    w("| `spice/` | the decks and logs of every SPICE run (git-ignored, regenerated) |")
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
