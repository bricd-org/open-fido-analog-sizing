"""The test campaign's report: ``results/campaign/report.md`` and its figures.

* ``slack.png``      -- every case, every spec: how far inside (or outside) the
  spec SPICE put the chosen design, in units of the search's margin;
* ``accuracy.png``   -- at every design checked in SPICE, the surrogate's error
  per metric in units of its tolerance, beside the forward flow's p90 on
  random points: is the surrogate as good where the search drives it?
* ``parity.png``     -- the same designs, surrogate against SPICE;
* ``optimality.png`` -- generated cases: the objective found against the
  anchor that defined the case.

Colours: the reference categorical palette in fixed order, one per metric, each
also named in a legend and drawn with its own marker.
"""

from __future__ import annotations

from datetime import datetime

import numpy as np

from .report import BAND, GREY, INK, INK2, _style

SERIES = ("#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948")
MARKERS = ("o", "s", "D", "^", "v", "P", "X", "*")
OUTCOME = {"met": "met in SPICE", "missed": "missed in SPICE", "infeasible": "out of reach (surrogate)"}


def _unit(doc, metric, bound):
    """One unit of slack: the metric's tolerance, or 1 % of the bound."""
    tol = (doc.get("tolerance") or {}).get(metric)
    if tol and tol["kind"] == "abs":
        return tol["value"], tol["value"]
    if tol and tol["kind"] == "mix":
        return max(tol["value"] / 100 * abs(bound), tol.get("floor") or 0.0), tol["value"]
    pct = tol["value"] if tol else 1.0
    return pct / 100 * abs(bound), pct


def _slack(doc, s):
    """Signed distance of SPICE inside the spec, in units of the tolerance."""
    y = s["spice"]
    if y is None or not np.isfinite(y):
        return np.nan
    out = []
    for side, b in (("min", s["min"]), ("max", s["max"])):
        if b is None:
            continue
        unit, _ = _unit(doc, s["metric"], b)
        out.append(((y - b) if side == "min" else (b - y)) / (unit or 1.0))
    return min(out) if out else np.nan


def _error(doc, metric, pred, ref):
    """Surrogate minus SPICE, in units of the tolerance."""
    tol = (doc.get("tolerance") or {}).get(metric)
    if tol is None:
        return np.full_like(ref, np.nan)
    with np.errstate(all="ignore"):
        if tol["kind"] == "abs":
            return (pred - ref) / tol["value"]
        if tol["kind"] == "mix":
            return (pred - ref) / np.maximum(tol["value"] / 100 * np.abs(ref), tol.get("floor") or 0.0)
        return (pred / ref - 1) * 100 / tol["value"]


def _palette(doc) -> dict:
    """One colour and marker per metric, the same in every figure: the
    tolerance's order first, then any other spec metric."""
    names = list(dict.fromkeys([*(doc.get("tolerance") or {}),
                                *(s["metric"] for c in doc["cases"] for s in c["specs"])]))
    return {m: (SERIES[i % len(SERIES)], MARKERS[i % len(MARKERS)]) for i, m in enumerate(names)}


def _metrics(doc, checked):
    keys = [k[len("surrogate."):] for k in (checked[0] if checked else {}) if k.startswith("surrogate.")]
    return [m for m in keys if m in (doc.get("tolerance") or {})]


def _col(checked, key):
    out = []
    for r in checked:
        try:
            out.append(float(r.get(key, "nan")))
        except (TypeError, ValueError):
            out.append(np.nan)
    return np.array(out)


# ----------------------------------------------------------------------
def _slack_figure(doc, path):
    import matplotlib.pyplot as plt
    cases = doc["cases"]
    metrics = list(dict.fromkeys(s["metric"] for c in cases for s in c["specs"]))
    pal = _palette(doc)
    color = {m: pal[m][0] for m in metrics}
    marker = {m: pal[m][1] for m in metrics}
    fig, ax = plt.subplots(figsize=(7.4, 0.26 * len(cases) + 1.4))
    for y, c in enumerate(cases):
        if c["outcome"] == "infeasible":
            ax.axhspan(y - 0.45, y + 0.45, color=BAND, zorder=0)
        for s in c["specs"]:
            v = _slack(doc, s)
            if np.isfinite(v):
                ax.scatter([np.clip(v, -6, 30)], [y], s=26, color=color[s["metric"]], marker=marker[s["metric"]],
                           edgecolor="white", lw=0.5, zorder=3)
    ax.axvline(0, color=INK, lw=1.1)
    ax.axvline(1, color=INK2, lw=0.8, ls=":")
    ax.set_yticks(range(len(cases)))
    ax.set_yticklabels([f"{c['name']}{'  ✗' if c['outcome'] == 'missed' else ''}" for c in cases], fontsize=7)
    ax.invert_yaxis()
    ax.set_xlabel("SPICE's distance inside the spec, in tolerances (left of 0: missed; clipped at −6 and 30)")
    ax.grid(axis="y", visible=False)
    for m in metrics:
        ax.scatter([], [], s=26, color=color[m], marker=marker[m], label=m)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.0 + 0.9 / max(len(cases), 8)), ncol=min(len(metrics), 4))
    ax.text(1.02, 0.0, "grey rows: the surrogate\nfound the case out of reach", transform=ax.transAxes,
            fontsize=7, color=INK2, va="bottom")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _accuracy_figure(doc, checked, metrics, path):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(7.4, 3.3))
    rng = np.random.default_rng(0)
    pal = _palette(doc)
    for j, m in enumerate(metrics):
        e = _error(doc, m, _col(checked, f"surrogate.{m}"), _col(checked, f"spice.{m}"))
        e = e[np.isfinite(e)]
        if not e.size:
            continue
        x = j + rng.uniform(-0.28, 0.28, e.size)
        ax.scatter(x, np.clip(e, -4, 4), s=8, color=pal[m][0], marker=pal[m][1], lw=0, alpha=0.75, zorder=2)
        p90 = np.percentile(np.abs(e), 90)
        ax.plot([j - 0.36, j + 0.36], [p90, p90], color=INK, lw=1.6, zorder=3)
        ax.plot([j - 0.36, j + 0.36], [-p90, -p90], color=INK, lw=1.6, zorder=3)
    ax.axhspan(-1, 1, color=BAND, zorder=0)
    ax.axhline(0, color=INK2, lw=0.8)
    ax.set_xticks(range(len(metrics)))
    ax.set_xticklabels(metrics, fontsize=8, rotation=20)
    ax.set_ylabel("surrogate − SPICE, in tolerances")
    ax.set_title("At every design the search sent to SPICE (band: the tolerance; bars: ±p90)", fontsize=9)
    ax.set_ylim(-4.2, 4.2)
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _parity_figure(doc, checked, metrics, path):
    import matplotlib.pyplot as plt
    n = len(metrics)
    cols = min(3, n)
    rows = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(3.3 * cols, 3.0 * rows), squeeze=False)
    passed = np.array([str(r.get("passes")) == "True" for r in checked])
    for ax, m in zip(axes.flat, metrics):
        p, s = _col(checked, f"surrogate.{m}"), _col(checked, f"spice.{m}")
        ok = np.isfinite(p) & np.isfinite(s)
        if not ok.any():
            ax.axis("off")
            continue
        lo, hi = np.nanmin(np.r_[p[ok], s[ok]]), np.nanmax(np.r_[p[ok], s[ok]])
        ax.plot([lo, hi], [lo, hi], color=INK2, lw=0.8)
        ax.scatter(s[ok & ~passed], p[ok & ~passed], s=12, color=GREY, lw=0, label="candidate")
        ax.scatter(s[ok & passed], p[ok & passed], s=14, color=SERIES[0], lw=0, label="met every spec")
        ax.set_xlabel(f"SPICE {m}")
        ax.set_ylabel("surrogate")
        ax.set_title(m, fontsize=9)
    for ax in list(axes.flat)[n:]:
        ax.axis("off")
    h, lab = axes.flat[0].get_legend_handles_labels()
    fig.legend(h, lab, loc="upper center", ncol=2, bbox_to_anchor=(0.5, 1.0))
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(path, dpi=150)
    plt.close(fig)


def _optimality_figure(doc, path):
    import matplotlib.pyplot as plt
    gen = [c for c in doc["cases"] if c["kind"] == "generated" and c["anchor_objective"] is not None]
    if not gen:
        return False
    a = np.array([c["anchor_objective"] for c in gen])
    f = np.array([c["objective_spice"] if c["objective_spice"] is not None else np.nan for c in gen])
    met = np.array([c["outcome"] == "met" for c in gen])
    fig, ax = plt.subplots(figsize=(4.6, 4.0))
    lo, hi = np.nanmin(np.r_[a, f]) * 0.8, np.nanmax(np.r_[a, f]) * 1.25
    ax.plot([lo, hi], [lo, hi], color=INK2, lw=0.8)
    ax.scatter(a[met], f[met], s=26, color=SERIES[0], lw=0, label="met in SPICE")
    ax.scatter(a[~met], f[~met], s=26, color=SERIES[1], marker="s", lw=0, label="missed")
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi)
    obj = gen[0]["objective"]
    ax.set_xlabel(f"anchor's {obj} (the case was built from it)")
    ax.set_ylabel(f"{obj} found, in SPICE")
    ax.set_title("Below the line: cheaper than the design\nthat defined the case", fontsize=9)
    ax.legend(loc="upper left")
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return True


# ----------------------------------------------------------------------
def write_report(campaign, doc, checked) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    _style(plt)
    out = campaign.out
    plots = out / "plots"
    plots.mkdir(exist_ok=True)
    cases = doc["cases"]
    metrics = _metrics(doc, checked)
    _slack_figure(doc, plots / "slack.png")
    if checked and metrics:
        _accuracy_figure(doc, checked, metrics, plots / "accuracy.png")
        _parity_figure(doc, checked, metrics, plots / "parity.png")
    has_opt = _optimality_figure(doc, plots / "optimality.png")

    n = len(cases)
    by = {k: [c for c in cases if c["outcome"] == k] for k in OUTCOME}
    asked_feasible = [c for c in cases if c["kind"] != "infeasible"]
    met_feasible = [c for c in asked_feasible if c["outcome"] == "met"]
    expected_out = [c for c in cases if c["kind"] == "infeasible"]
    expected_ok = [c for c in expected_out if c["outcome"] != "met"]
    sims = sum(c["spice_designs"] for c in cases)
    first = [c for c in met_feasible if c["rounds_used"] == 1]

    L: list[str] = []
    w = L.append
    w(f"# Test campaign — {doc['project']}\n")
    w(f"Generated {datetime.now():%Y-%m-%d %H:%M} by `asz campaign {doc['project']}`: {n} spec sets sized on "
      f"**one** calibrated surrogate, every answer checked in SPICE. Method: "
      f"[the campaign](../../../../src/analog_sizing/inverse/README.md#test-campaign).\n")
    w(f"> **{len(met_feasible)} of {len(asked_feasible)} achievable cases met every spec in SPICE**"
      f" ({len(first)} in the first round); {len(expected_ok)} of {len(expected_out)} impossible cases were "
      f"recognised as such. {sims} designs simulated in all — {sims / max(n, 1):.1f} per case — "
      f"in {doc['seconds'] / 60:.0f} min.\n")

    w("## 1 · The cases\n")
    w("*hand*: written for a purpose; *generated*: built from a design the surrogate can realise "
      "(achievable by construction — its own objective is an upper bound); *impossible*: asked "
      "for what the circuit cannot do.\n")
    w("| case | kind | specs | minimise | outcome | objective, surrogate → SPICE | rounds | SPICE designs |")
    w("| --- | --- | --- | --- | --- | --- | ---: | ---: |")
    for c in cases:
        specs = "; ".join(f"{m} {(_bound(b))}" for m, b in c["specs_asked"].items())
        kind = "impossible" if c["kind"] == "infeasible" else c["kind"]
        anchor = f" (anchor {c['anchor_objective']:.4g})" if c.get("anchor_objective") else ""
        w(f"| {c['name']} | {kind} | {specs} | {c['objective']} | {OUTCOME[c['outcome']]} | "
          f"{_f(c['objective_surrogate'])} → {_f(c['objective_spice'])}{anchor} | {c['rounds_used']} | "
          f"{c['spice_designs']} |")
    w("")

    w("## 2 · Did SPICE agree?\n")
    w("For each case's chosen design, how far inside each spec SPICE measured it, in units of the "
      "metric's tolerance — the margin the search designs inside by. A point left of 0 is a miss.\n")
    w("![Slack per case and spec](plots/slack.png)\n")
    missed = by["missed"]
    if missed:
        w("Missed cases:\n")
        for c in missed:
            bad = [s for s in c["specs"] if not s["met"]]
            w(f"- **{c['name']}** — " + "; ".join(
                f"{s['metric']}: SPICE {_f(s['spice'])} against {_bound(s)}"
                + (" (SPICE only)" if s["spice_only"] else f", surrogate said {_f(s['surrogate'])}")
                for s in bad))
        w("")

    if checked and metrics:
        w("## 3 · How accurate is the surrogate where the search drives it?\n")
        w("The forward flow measures its error on *random* fresh points. The search, though, sends "
          "designs to the edges of the feasible region — where specs are active. Here is the error "
          "at every design the campaign checked in SPICE, against the forward flow's own figure:\n")
        w("| metric | tolerance | forward p90 (random points) | campaign p50 | campaign p90 | campaign max | n |")
        w("| --- | ---: | ---: | ---: | ---: | ---: | ---: |")
        fwd = (campaign.forward.get("passes") or [{}])[-1].get("metrics", {})
        for m in metrics:
            tol = doc["tolerance"][m]
            e = _error(doc, m, _col(checked, f"surrogate.{m}"), _col(checked, f"spice.{m}"))
            e = np.abs(e[np.isfinite(e)]) * tol["value"]
            unit = "%" if tol["kind"] in ("rel", "mix") else ""
            fp = (fwd.get(m) or {}).get("surrogate", {}).get("p90")
            w(f"| {m} | {tol['value']:g}{unit} | {_f(fp)}{unit if fp is not None else ''} | "
              f"{_f(np.percentile(e, 50))}{unit} | **{_f(np.percentile(e, 90))}{unit}** | "
              f"{_f(e.max())}{unit} | {e.size} |")
        w("\n![Error at the checked designs, in tolerances](plots/accuracy.png)\n")
        w("![Surrogate against SPICE at the checked designs](plots/parity.png)\n")

    if has_opt:
        gen = [c for c in cases if c["kind"] == "generated"]
        better = [c for c in gen if c["outcome"] == "met" and c["objective_spice"] is not None
                  and c["objective_spice"] <= c["anchor_objective"] * 1.0001]
        w("## 4 · Is the answer good?\n")
        w(f"Each generated case was built from a realisable design, so that design's objective is "
          f"an upper bound on the best answer. In {len(better)} of {len(gen)} cases the search "
          f"found a design at least as cheap, confirmed in SPICE:\n")
        w("![Objective found against the anchor](plots/optimality.png)\n")

    w("## 5 · What it cost\n")
    w(f"- one shared screen of {doc['settings']['screen']} surrogate designs, then per case "
      f"{doc['settings']['generations']} generations of differential evolution;")
    w(f"- {sims} SPICE designs over {n} cases ({sims / max(n, 1):.1f} each) — besides the forward "
      "flow's one-off calibration set, which every case reused;")
    w(f"- {doc['seconds'] / 60:.1f} min in all.\n")
    w("## Files\n")
    w("| file | holds |\n| --- | --- |")
    w("| `campaign.json` | every case: specs asked, outcome, chosen design, per-spec surrogate and SPICE |")
    w("| `cases.csv` | one row per case |")
    w("| `checked.csv` | every design checked in SPICE, every metric surrogate against SPICE |")
    w("| `cases/<case>/log.txt` | the case's search and SPICE rounds, as the inverse flow logs them |")
    w("| `plots/` | the figures above |")
    (out / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")


def _f(v, nd=4):
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "–"
    return f"{v:.{nd}g}"


def _bound(b) -> str:
    lo, hi = b.get("min"), b.get("max")
    return " and ".join(([f"≥ {lo:g}"] if lo is not None else []) + ([f"≤ {hi:g}"] if hi is not None else []))
