"""Measurement plots for a sized design.

One plotter per analysis, keyed by the analysis suffix of the testbench name
(``diso_amp_AC`` -> ``AC``). Each draws the curve the testbench swept, puts
measurement cursors on it, and annotates the values the specs are written
against, so the picture and ``measurements.json`` cannot disagree.

Adding a plot for a new analysis means adding one function and one entry to
:data:`PLOTTERS`; nothing else in the framework changes.

Figures are saved as PNG under ``results/<design>/plots/``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Callable, Mapping

import numpy as np

from .units import axis_label, format_value, from_si

__all__ = ["PLOTTERS", "use_style", "plot_design", "analysis_of"]

#: Boxed-annotation styling shared by every plot.
_BOX = dict(boxstyle="round,pad=0.35", facecolor="white", alpha=0.85, linewidth=0.6)
_CURSOR = dict(color="0.35", linestyle="--", linewidth=0.8, zorder=1)


def use_style() -> None:
    """Apply the scienceplots look, falling back if it is unavailable.

    ``no-latex`` is deliberate: the styles otherwise shell out to LaTeX, which
    is not part of this project's environment.
    """
    import matplotlib.pyplot as plt

    try:
        # importing it is what registers the styles with matplotlib
        import scienceplots  # noqa: F401
    except ImportError:
        pass

    for style in (["science", "no-latex", "grid"], ["science", "no-latex"], ["ggplot"]):
        try:
            plt.style.use(style)
            return
        except OSError:
            continue  # style not installed; try the next fallback


def analysis_of(testbench: str) -> str:
    """``diso_amp_AC`` -> ``AC``."""
    return testbench.rsplit("_", 1)[-1].upper()


def _annotate(ax, text: str, xy, xytext, **kwargs):
    ax.annotate(
        text, xy=xy, xytext=xytext, textcoords="offset points",
        bbox=_BOX, fontsize=7,
        arrowprops=dict(arrowstyle="->", linewidth=0.7, color="0.35"),
        **kwargs,
    )


def _ac_output(run, ac):
    """The AC output the testbench measures: ``v(out)``, or what its control
    block reads -- ``vdb(x)``, ``v(a,b)`` or ``v(a) - v(b)`` (a differential output)."""
    if "v(out)" in ac:
        return ac["v(out)"]
    from .forward.circuit import load_deck

    node, ref = load_deck(run.deck).probe()
    vec = ac[f"v({node.lower()})"]
    return vec - ac[f"v({ref.lower()})"] if ref else vec


# ----------------------------------------------------------------------
# plotters
# ----------------------------------------------------------------------
def plot_ac(run, measured: Mapping[str, float], title: str):
    """Open-loop frequency response, with DC gain, GBW and phase margin marked."""
    import matplotlib.pyplot as plt

    ac = run.result.by_name("AC")
    freq = np.abs(np.real(ac["frequency"]))
    vout = _ac_output(run, ac)
    mag_db = 20 * np.log10(np.abs(vout))
    phase_deg = np.degrees(np.angle(vout))

    gain_db = measured.get("gain_db")
    gbw_mhz = measured.get("gbw_mhz")
    pm_deg = measured.get("pm_deg")
    gbw_hz = gbw_mhz * 1e6 if gbw_mhz is not None and np.isfinite(gbw_mhz) else None

    fig, (top, bot) = plt.subplots(
        2, 1, sharex=True, figsize=(6.2, 4.6),
        gridspec_kw=dict(height_ratios=[2, 1.3], hspace=0.12),
    )

    top.semilogx(freq, mag_db, linewidth=1.4)
    top.set_ylabel(axis_label("gain_db"))
    top.set_title(title, fontsize=9)

    # cursors: unity gain, DC gain, and the gain-bandwidth product
    top.axhline(0.0, **_CURSOR)
    if gain_db is not None:
        top.axhline(gain_db, **_CURSOR)
        _annotate(top, f"DC gain = {format_value('gain_db', gain_db)}",
                  xy=(freq[0], gain_db), xytext=(24, -22))
    if gbw_hz:
        for ax in (top, bot):
            ax.axvline(gbw_hz, **_CURSOR)
        top.plot([gbw_hz], [0.0], "o", markersize=4, zorder=3)
        _annotate(top, f"GBW = {format_value('gbw_mhz', gbw_mhz)}",
                  xy=(gbw_hz, 0.0), xytext=(-96, 26))

    bot.semilogx(freq, phase_deg, linewidth=1.4, color="C1")
    bot.set_ylabel("phase (deg)")
    bot.set_xlabel("frequency (Hz)")
    # Zero-margin line. Phase margin is measured relative to the low-frequency
    # phase, so for an inverting stage -- which starts at 180 deg -- the danger
    # line sits 180 deg below that, not at -180.
    bot.axhline(float(phase_deg[0]) - 180.0, **_CURSOR)
    if gbw_hz and pm_deg is not None and np.isfinite(pm_deg):
        phase_at_gbw = float(np.interp(gbw_hz, freq, phase_deg))
        bot.plot([gbw_hz], [phase_at_gbw], "o", markersize=4, color="C1", zorder=3)
        _annotate(bot, f"PM = {format_value('pm_deg', pm_deg)}",
                  xy=(gbw_hz, phase_at_gbw), xytext=(-100, -30))

    top.set_xlim(freq[0], freq[-1])
    return fig


def plot_noise(run, measured: Mapping[str, float], title: str):
    """Input-referred noise density, with the quoted spot value marked."""
    import matplotlib.pyplot as plt

    spectrum = run.result.by_name("Noise Spectral")
    freq = np.abs(np.real(spectrum["frequency"]))
    # ngspice reports amplitude densities in V/sqrt(Hz); show them in nV/sqrt(Hz)
    density = from_si("vnoise_nv_rthz", np.abs(np.real(spectrum["inoise_spectrum"])))

    spot = measured.get("vnoise_nv_rthz")
    rms = measured.get("vnoise_rms_uv_rms")

    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    ax.loglog(freq, density, linewidth=1.4, color="C2")
    ax.set_xlabel("frequency (Hz)")
    ax.set_ylabel(axis_label("vnoise_nv_rthz"))
    ax.set_title(title, fontsize=9)
    ax.set_xlim(freq[0], freq[-1])

    if spot is not None and np.isfinite(spot):
        # the testbench quotes its density at this frequency
        spot_hz = float(freq[int(np.argmin(np.abs(density - spot)))]) if spot else 0.0
        spot_hz = 1e3 if freq[0] <= 1e3 <= freq[-1] else spot_hz
        ax.axvline(spot_hz, **_CURSOR)
        ax.axhline(spot, **_CURSOR)
        ax.plot([spot_hz], [spot], "o", markersize=4, color="C2", zorder=3)
        _annotate(ax, f"{format_value('vnoise_nv_rthz', spot)}\nat {spot_hz:g} Hz",
                  xy=(spot_hz, spot), xytext=(30, 26))

    if rms is not None and np.isfinite(rms):
        ax.text(0.98, 0.95,
                f"integrated: {format_value('vnoise_rms_uv_rms', rms)}\n"
                f"({freq[0]:g} Hz to {freq[-1]:g} Hz)",
                transform=ax.transAxes, ha="right", va="top", fontsize=7, bbox=_BOX)
    return fig


#: analysis suffix -> plotter. The extension point for new testbenches.
PLOTTERS: dict[str, Callable] = {
    "AC": plot_ac,
    "NOISE": plot_noise,
}


# ----------------------------------------------------------------------
def plot_design(design, *, runs=None, dpi: int = 200) -> list[Path]:
    """Plot every analysis of *design* that has a plotter. Returns the files."""
    import matplotlib
    matplotlib.use("Agg")  # headless, like the rest of the flow
    import matplotlib.pyplot as plt

    use_style()
    runs = runs if runs is not None else design._last
    measured = design.measurements()
    out_dir = design.plot_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    written: list[Path] = []
    for testbench, run in runs.items():
        plotter = PLOTTERS.get(analysis_of(testbench))
        if plotter is None or not run.ok:
            continue
        title = f"{design.name} - {testbench}"
        try:
            fig = plotter(run, measured, title)
        except (KeyError, ValueError) as exc:
            print(f"  {testbench}: cannot plot ({exc})")
            continue
        path = out_dir / f"{testbench}.png"
        fig.savefig(path, dpi=dpi, bbox_inches="tight")
        plt.close(fig)
        written.append(path)
    return written
