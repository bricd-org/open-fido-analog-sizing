"""The inverse flow's report: ``results/inverse/report.md`` and its figures.

* ``specs.png``     -- per spec, on its own axis: the spec, the margin the search
  designed to, the surrogate's prediction and SPICE's measurement;
* ``tradeoffs.png`` -- the objective against each spec metric over every design
  the search saw: what the specs cost, and where the chosen design sits;
* ``search.png``    -- the best feasible objective as the search went on;
* the framework's own plots of the confirmed design (Bode, noise).

Colours as the forward report: blue the surrogate / feasible designs, grey the
rest, SPICE in ink; specs and margins as reference lines.
"""

from __future__ import annotations

from datetime import datetime

import numpy as np

SURFACE, INK, INK2, GRID, BAND = "#fcfcfb", "#0b0b0b", "#52514e", "#d9d8d4", "#ecebe7"
BLUE, GREY, ORANGE = "#2a78d6", "#b9b8b3", "#eb6834"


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


def _specs_figure(doc, path):
    import matplotlib.pyplot as plt
    specs = doc["specs"]
    nr, nc = _grid(len(specs))
    fig, axes = plt.subplots(nr, nc, figsize=(3.6 * nc, 1.9 * nr), squeeze=False)
    for ax, s in zip(axes.flat, specs):
        vals = [v for v in (s["min"], s["max"], *s["designed_to"], s["surrogate"], s["spice"]) if v is not None
                and np.isfinite(v)]
        lo, hi = min(vals), max(vals)
        pad = 0.25 * (hi - lo or abs(hi) * 0.1 or 1)
        ax.set_xlim(lo - pad, hi + pad)
        for bound, side in ((s["min"], "min"), (s["max"], "max")):
            if bound is None:
                continue
            ax.axvspan(*( (lo - pad, bound) if side == "min" else (bound, hi + pad)), color=BAND, zorder=0)
            ax.axvline(bound, color=INK2, lw=1.2)
        for t in s["designed_to"]:
            if t is not None:
                ax.axvline(t, color=INK2, lw=1, ls=":")
        if s["surrogate"] is not None:
            ax.scatter([s["surrogate"]], [0], s=70, color=BLUE, marker="o", zorder=3, label="surrogate")
        ax.scatter([s["spice"]], [0], s=70, color=INK, marker="D", zorder=4, label="SPICE")
        ax.set_yticks([])
        ax.set_ylim(-1, 1)
        ax.grid(axis="y", visible=False)
        ok = "✓" if s["met"] else "✗"
        ax.set_title(f"{s['metric']}  spec {('≥ ' + format(s['min'], 'g')) if s['min'] is not None else ''}"
                     f"{(' ≤ ' + format(s['max'], 'g')) if s['max'] is not None else ''}  {ok}"
                     + ("  (SPICE only)" if s.get("spice_only") else ""), fontsize=9)
    for ax in list(axes.flat)[len(specs):]:
        ax.axis("off")
    first = next(ax for ax, s in zip(axes.flat, specs) if s["surrogate"] is not None)
    h, lab = first.get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.0))
    fig.text(0.5, 0.005, "grey: outside the spec · solid: the spec · dotted: what the search designed to "
             "(spec + margin)", ha="center", va="bottom", fontsize=8, color=INK2)
    fig.tight_layout(rect=(0, 0.06, 1, 0.88))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _tradeoffs(flow, problem, doc, path):
    import matplotlib.pyplot as plt
    X, obj, viol, valid, stage, metrics = problem.history.arrays()
    keep = np.flatnonzero(valid)
    if keep.size > 5000:
        keep = np.random.default_rng(0).choice(keep, 5000, replace=False)
    feasible = viol[keep] == 0
    specs = [s for s in doc["specs"] if s["metric"] != flow.objective.what   # not the objective against itself
             and not s.get("spice_only")]                                 # nor what the search never saw
    if not specs:
        return
    nr, nc = _grid(len(specs))
    fig, axes = plt.subplots(nr, nc, figsize=(3.6 * nc, 3.1 * nr), squeeze=False)
    y = obj[keep]
    ylog = np.nanmax(y) / max(np.nanmin(y[y > 0]), 1e-30) > 30 if (y > 0).any() else False
    for ax, s in zip(axes.flat, specs):
        x = metrics[s["metric"]][keep]
        ax.scatter(x[~feasible], y[~feasible], s=6, color=GREY, lw=0, label="misses a spec", zorder=1)
        ax.scatter(x[feasible], y[feasible], s=8, color=BLUE, lw=0, label="meets every spec (with margin)", zorder=2)
        for b in (s["min"], s["max"]):
            if b is not None:
                ax.axvline(b, color=INK2, lw=1.2)
        for t in s["designed_to"]:
            if t is not None:
                ax.axvline(t, color=INK2, lw=1, ls=":")
        ax.scatter([s["surrogate"]], [doc["objective"]["surrogate"]], s=160, marker="*", color=ORANGE,
                   edgecolor=INK, lw=0.6, zorder=4, label="chosen design")
        if ylog:
            ax.set_yscale("log")
        ax.set_xlabel(s["metric"])
        ax.set_ylabel(flow.objective.unit)
        ax.set_title(f"{flow.objective.unit} against {s['metric']}")
    for ax in list(axes.flat)[len(specs):]:
        ax.axis("off")
    h, lab = axes.flat[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=3, bbox_to_anchor=(0.5, 1.0), markerscale=1.5)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _progress(flow, problem, path):
    import matplotlib.pyplot as plt
    X, obj, viol, valid, stage, _ = problem.history.arrays()
    feasible = valid & (viol == 0)
    best = np.minimum.accumulate(np.where(feasible, obj, np.inf))
    fig, ax = plt.subplots(figsize=(6.4, 3.0))
    n = np.arange(1, len(obj) + 1)
    ok = np.isfinite(best)
    ax.plot(n[ok], best[ok], color=BLUE, lw=2)
    switch = int(np.sum(stage == "screen"))
    ax.axvline(switch, color=INK2, lw=1, ls="--")
    ax.annotate("screen | optimise", (switch, np.nanmax(best[ok]) if ok.any() else 0),
                textcoords="offset points", xytext=(4, -10), fontsize=8, color=INK2)
    ax.set_xlabel("designs evaluated on the surrogate")
    ax.set_ylabel(f"best feasible {flow.objective.unit}")
    ax.set_title("the search: best design meeting every spec (with margin) so far")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _fmt(v, nd=4):
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "–"
    return f"{v:.{nd}g}"


def write_report(flow, problem, doc) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    _style(plt)
    out = flow.out
    plots = out / "plots"
    plots.mkdir(exist_ok=True)
    _specs_figure(doc, plots / "specs.png")
    _tradeoffs(flow, problem, doc, plots / "tradeoffs.png")
    _progress(flow, problem, plots / "search.png")

    L: list[str] = []
    w = L.append
    obj = doc["objective"]
    w(f"# Inverse design — {doc['project']}\n")
    w(f"Generated {datetime.now():%Y-%m-%d %H:%M} by `asz inverse {doc['project']}`: the specs in "
      f"`project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: "
      f"[the inverse flow](../../../../src/analog_sizing/inverse/README.md).\n")
    if doc["all_specs_met"]:
        w(f"> **Every spec met in SPICE.** Minimising {obj['minimize']}: "
          f"{_fmt(obj['spice'] if obj['spice'] is not None else obj['surrogate'])} "
          f"(surrogate {_fmt(obj['surrogate'])}). Sized schematic: "
          f"[`{doc['topology']}_sized.sch`]({doc['topology']}_sized.sch).\n")
    else:
        missed = [s["metric"] for s in doc["specs"] if not s["met"]]
        w(f"> **Not every spec met in SPICE**: {', '.join(missed)}. The closest design is below; see "
          "[how it was found](#3--how-it-was-found) for whether the specs are within this design "
          "space's reach.\n")

    w("## 1 · Specs\n")
    w("Each spec is designed to with a margin — the forward model's tolerance for that metric, "
      "widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.\n")
    blind = [s["metric"] for s in doc["specs"] if s.get("spice_only")]
    if blind:
        w(f"{', '.join(blind)}: not predicted by the forward model, so not searched — checked in SPICE "
          "only (*surrogate* —).\n")
    w("| metric | spec | designed to | surrogate | SPICE | confirmed | met |\n| --- | --- | --- | ---: | ---: | ---: | --- |")
    for s in doc["specs"]:
        spec = " ".join(([f"≥ {s['min']:g}"] if s["min"] is not None else []) + ([f"≤ {s['max']:g}"] if s["max"] is not None else []))
        tgt = " ".join(([f"≥ {s['designed_to'][0]:.4g}"] if s["designed_to"][0] is not None else []) +
                       ([f"≤ {s['designed_to'][1]:.4g}"] if s["designed_to"][1] is not None else []))
        w(f"| {s['metric']} | {spec} | {tgt} | {_fmt(s['surrogate'])} | {_fmt(s['spice'])} | "
          f"{_fmt(s['confirmed'])} | {'✓' if s['met'] else '✗'} |")
    w("\n*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun "
      "through the framework (`Design.measure`), which also wrote the sized schematic.\n")
    w("![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)\n")

    w("## 2 · The design\n")
    w("| design variable | value |\n| --- | ---: |")
    for n, v in doc["design_point"].items():
        f, u, _ = problem.space.scale(n)
        w(f"| {n} | {v * f:.4g} {u} |")
    w("\n| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |\n| --- | ---: | ---: | ---: | ---: | ---: |")
    for cell, p in doc["sizes"].items():
        if "W" in p:
            d = doc["devices"].get(cell, {})
            w(f"| {cell} | {p['W']:.4g} | {p['L']:.4g} | {d.get('gm_id', float('nan')):.3g} | "
              f"{d.get('id', float('nan')) * 1e6:.3g} | {d.get('vds_margin', float('nan')):.3f} |")
    for cell, p in doc["sizes"].items():
        if "value" in p:
            w(f"\nBias source `{cell}` = {p['value']:.6g}")
    w("")

    w("## 3 · How it was found\n")
    sr = doc["search"]
    w(f"1. **Screen** — {sr['screen']} designs from a Latin hypercube over the design space, on the "
      f"surrogate: {sr['realisable']} realisable over the whole search, {sr['feasible']} meeting every "
      "spec with its margin.")
    w(f"2. **Optimise** — differential evolution from the screen's best: {sr['optimise']} more designs.")
    w(f"3. **Check in SPICE** — the best distinct designs, each round:\n")
    w("   | round | candidates | passed in SPICE | margins |\n   | ---: | ---: | ---: | --- |")
    for r in doc["rounds"]:
        margins = ", ".join(f"{m} {v:.3g}" for m, v in r["margins"].items())
        stage = {"ladder": " (ladder)", "learned": " (learned)"}.get(r.get("stage"), "")
        w(f"   | {r['round']}{stage} | {r['candidates']} | {r['passed_in_spice']} | {margins} |")
    w("\n   A round where none passed widened each missed spec's margin by SPICE's shortfall, or by "
      "the surrogate's error at the candidates where that was larger, and searched again, skipping "
      "the designs SPICE had checked.")
    if any(r.get("stage") for r in doc["rounds"]):
        w("   Candidates that met every modelled spec but missed a SPICE-only one started the "
          "learned rounds: a *ladder* of designs at rising cost, then *learned* rounds that fit each "
          "missed metric on every design SPICE had checked and searched the surrogate under it; the "
          "cheapest design that met every spec in SPICE was kept.")
    w(f"   Total: {sr['seconds']:.0f} s.\n")
    w("![The search](plots/search.png)\n")
    w("![What the specs cost](plots/tradeoffs.png)\n")

    w("## 4 · Candidates checked in SPICE\n")
    import csv
    with open(out / "candidates.csv", newline="") as f:
        rows = list(csv.DictReader(f))
    names = [s["metric"] for s in doc["specs"]]
    w(f"| round | # | {obj['minimize']} (surrogate → SPICE) | " + " | ".join(names) + " |")
    w("| ---: | ---: | --- | " + " | ".join("---" for _ in names) + " |")
    for r in rows:
        cells = [f"{_fmt(float(r[f'surrogate.{m}']))} → {float(r[f'spice.{m}']):.4g} "
                 f"{'✓' if r[f'meets.{m}'] == 'True' else '✗'}" for m in names]
        w(f"| {r['round']} | {r['candidate']} | {float(r['objective_surrogate']):.4g} → "
          f"{float(r['objective_spice']):.4g} | " + " | ".join(cells) + " |")
    w("")

    conf = doc["confirmed"]
    w("## 5 · Confirmed through the testbenches\n")
    w("| measurement | value |\n| --- | ---: |")
    for k, v in conf["measurements"].items():
        w(f"| {k} | {v:.6g} |")
    for p in conf.get("plots", []):
        w(f"\n![{p}](plots/{p})")
    w("\n## Files\n")
    w("| file | holds |\n| --- | --- |")
    w(f"| `{doc['topology']}_sized.sch` / `.sym` | the sized circuit — open it in Xschem |")
    w("| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |")
    w("| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |")
    w("| `search.csv` | every design the search evaluated on the surrogate |")
    w("| `plots/` | the figures above, and the confirmed design's testbench plots |")
    w("| `spice/` | the SPICE decks and logs of the checks (git-ignored) |")
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")
