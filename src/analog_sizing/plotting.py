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


def plot_loop(run, measured: Mapping[str, float], title: str):
    """Loop gain of a regulator, broken at its feedback pin: one curve per load
    (the testbench's ``lg<x>`` vectors), unity gain and phase margin marked."""
    import matplotlib.pyplot as plt

    ac = run.result.by_name("AC")
    freq = np.abs(np.real(ac["frequency"]))
    tags = {"h": "heavy", "l": "light"}
    fig, (top, bot) = plt.subplots(2, 1, sharex=True, figsize=(6.2, 4.6),
                                   gridspec_kw=dict(height_ratios=[2, 1.3], hspace=0.12))
    for k, (s, tag) in enumerate(tags.items()):
        if f"lg{s}" not in ac:
            continue
        lg = ac[f"lg{s}"]
        mag = 20 * np.log10(np.abs(lg))
        ph = np.degrees(np.unwrap(np.angle(lg)))
        ph = ph - ph[0]                       # relative to the low-frequency phase
        top.semilogx(freq, mag, linewidth=1.4, color=f"C{k}", label=f"{tag} load")
        bot.semilogx(freq, ph, linewidth=1.4, color=f"C{k}")
        ugf, pm = measured.get(f"ugf_{tag}_khz"), measured.get(f"pm_{tag}_deg")
        if ugf is not None and np.isfinite(ugf) and pm is not None and np.isfinite(pm):
            f0 = ugf * 1e3
            top.plot([f0], [0.0], "o", markersize=4, color=f"C{k}", zorder=3)
            p0 = float(np.interp(np.log10(f0), np.log10(freq), ph))
            bot.plot([f0], [p0], "o", markersize=4, color=f"C{k}", zorder=3)
            _annotate(bot, f"PM {tag} = {format_value('pm_deg', pm)}", xy=(f0, p0),
                      xytext=((20, 34), (-150, -30))[k % 2])
    top.axhline(0.0, **_CURSOR)
    bot.axhline(-180.0, **_CURSOR)
    top.set_ylabel("loop gain (dB)")
    top.set_title(title, fontsize=9)
    top.legend(fontsize=7, loc="upper right")
    bot.set_ylabel("phase (deg)")
    bot.set_xlabel("frequency (Hz)")
    top.set_xlim(freq[0], freq[-1])
    return fig


def plot_psrr(run, measured: Mapping[str, float], title: str):
    """Supply rejection against frequency (the testbench's ``psr`` vector, in dB)."""
    import matplotlib.pyplot as plt

    ac = run.result.by_name("AC")
    freq = np.abs(np.real(ac["frequency"]))
    psr = np.real(ac["psr"])
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    ax.semilogx(freq, psr, linewidth=1.4, color="C2")
    spot = measured.get("psrr_db")
    if spot is not None and np.isfinite(spot):
        ax.plot([1e3], [spot], "o", markersize=4, color="C2", zorder=3)
        _annotate(ax, f"{format_value('psrr_db', spot)} at 1 kHz", xy=(1e3, spot), xytext=(30, -30))
    ax.set_xlabel("frequency (Hz)")
    ax.set_ylabel(axis_label("psrr_db"))
    ax.set_title(title, fontsize=9)
    ax.set_xlim(freq[0], freq[-1])
    return fig


def plot_tran(run, measured: Mapping[str, float], title: str):
    """The output through a load step, with the undershoot and overshoot marked."""
    import matplotlib.pyplot as plt

    tr = run.result.by_name("Transient")
    time = np.real(tr["time"]) * 1e6
    vout = np.real(tr["v(out)"])
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    ax.plot(time, vout * 1e3, linewidth=1.2, color="C0")
    lines = [f"{k.replace('_mv', '')}: {format_value(k, measured[k])}"
             for k in ("undershoot_mv", "overshoot_mv") if k in measured and np.isfinite(measured[k])]
    if lines:
        ax.text(0.98, 0.95, "\n".join(lines), transform=ax.transAxes, ha="right", va="top",
                fontsize=7, bbox=_BOX)
    ax.set_xlabel("time (us)")
    ax.set_ylabel("output (mV)")
    ax.set_title(title, fontsize=9)
    ax.set_xlim(time[0], time[-1])
    return fig


#: analysis suffix -> plotter. The extension point for new testbenches.
PLOTTERS: dict[str, Callable] = {
    "AC": plot_ac,
    "NOISE": plot_noise,
    "LOOP": plot_loop,
    "PSRR": plot_psrr,
    "TRAN": plot_tran,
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
