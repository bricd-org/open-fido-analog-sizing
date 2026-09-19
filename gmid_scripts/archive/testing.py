"""gm/ID design charts for cs_amp -- the plotting front end.

Superseded by ``cs_amp/cs_amp_inverse.py``, which returns the same screen as
data. This keeps the pictures, and imports the screening from there rather than
carrying a second copy of it: the gm/ID cap, the discrete-L check, the bias
bounds and the VSB read off the drawing all come from that module.

Six charts per sized device, each narrowing the picture further. They are
numbered in the filename because that order is not the alphabetical one:

1 ``curves``     the raw design space, every length the table carries.
2 ``limits``     the same, plus the two floors the circuit's specs impose --
                 fT above ``FT_OVER_GBW`` x its gbw spec (green) and Av0 above
                 its gain spec as a magnitude (purple).
3 ``feasible``   only the lengths that clear both floors at one and the same
                 gm/ID. The rest stay in the legend with no line beside them.
4 ``segments``   those same lengths with the floor lines taken away and each
                 curve cut at its own floor instead, so only the part that
                 satisfies it is drawn.
5 ``power``      the segments chart plus the power budget, as a line (black).
6 ``viable``     the same again, but with both curves cut to the gm/ID where
                 every constraint holds at once -- gain, speed and budget. On
                 ``segments`` and ``power`` each family is cut at its own
                 floor, so the two end at different gm/ID; here they share one
                 mask, so whatever is left is a bias the stage could use.

The power budget is a third constraint, and unlike the other two it does not
sit at a fixed height. Spending ``VDD * ID`` has to stay inside the ``power_uw``
spec, and two more relations tie that current to the speed the stage delivers::

    power_uw >= VDD * ID              the budget
    ID        = gm / (gm/ID)          what gm/ID means
    gm        = 2*pi * (fT / FT_OVER_GBW) * CL    GBW = fT/FT_OVER_GBW into CL

Eliminating ID and gm leaves one inequality between the two axes already on
the chart::

    fT <= (gm/ID) * power_uw * FT_OVER_GBW / (2*pi * VDD * CL)

which is a straight line through the origin. On it the budget is exactly spent;
below it the design fits, above it the current costs more than allowed. Because
the gbw spec puts a *floor* under fT, the two cross, and that crossing puts a
floor under gm/ID as well: nothing more strongly inverted than
``fT_min / slope`` can satisfy both. Raising the budget tilts the line up and
moves that corner left, so the numbers on the chart follow ``config.yaml``.

This line is the Cdd-free form. ``cs_amp_inverse.py`` carries the corrected
one and cuts tighter; see ../README.md.

    python gmid_scripts/archive/testing.py
    python gmid_scripts/archive/testing.py -L 0.15 0.5 2 --vds 1.0
    python gmid_scripts/archive/testing.py --chart viable -o usable.png
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from pygmid import Lookup

from analog_sizing.config import ReadOnlyPathError, get_config
from analog_sizing.connector import ConnectorError, TopologyConfig
from analog_sizing.plotting import use_style

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "cs_amp"))
from cs_amp_inverse import (  # noqa: E402
    DEFAULT_LENGTHS, DESIGN, FT_OVER_GBW, GMID_MAX, GMID_MIN, GMID_POINTS,
    LUT_DIR, Device, SizingError, Specs, check_lengths, read_specs,
)
from cs_amp_forward import si_float  # noqa: E402

#: Charts go to ``<PLOT_DIR>/<circuit>_<n>_<chart>.png``. See :func:`chart_path`.
PLOT_DIR = "gmid_scripts/archive/plots"

#: One colour family per quantity, sampled light-to-dark across the lengths.
AV0_CMAP, FT_CMAP = "Blues", "Reds"
SHADE_LO, SHADE_HI = 0.32, 0.95

#: The third and fourth colours -- the two spec floors, kept well away from the
#: blue and red the device data uses. The power budget takes black: amber sat
#: too close to the light end of the fT family, and a hard budget reads better
#: as a line that belongs to no family at all.
FT_LIMIT_COLOUR, AV0_LIMIT_COLOUR = "#15803d", "#6d28d9"
POWER_COLOUR = "#000000"
LIMIT_DASH = (0, (7, 2, 1, 2))

CHARTS = ("curves", "limits", "feasible", "segments", "power", "viable")
_CHART_NOTE = {
    "curves": "",
    "limits": "with the spec floors",
    "feasible": "lengths clearing those floors at one bias",
    "segments": "",
    "power": "",
    "viable": "",
}


class InfeasibleError(SizingError):
    """No length clears the floors, so there is nothing to draw."""


@dataclass(frozen=True)
class PowerLine:
    """The (gm/ID, fT) line on which the power budget is exactly spent.

    ``power_uw >= VDD*ID``, ``ID = gm/(gm/ID)`` and
    ``gm = 2*pi*(fT/FT_OVER_GBW)*CL`` together give

        fT <= (gm/ID) * power_uw * FT_OVER_GBW / (2*pi * VDD * CL)

    so the budget is a slope, not a height: a weakly inverted device buys its
    speed with less current and may sit further up.
    """

    slope_ghz: float        # GHz of fT per (S/A) of gm/ID
    power_uw: float
    vdd: float
    cl_f: float

    def ft_ghz(self, gmid):
        """The most fT the budget allows at this gm/ID."""
        return self.slope_ghz * np.asarray(gmid, dtype=float)

    def gmid_at(self, ft_ghz: float) -> float:
        """The least gm/ID the budget allows at this fT."""
        return ft_ghz / self.slope_ghz

    @property
    def label(self) -> str:
        return (rf"$f_T \leq$ {self.slope_ghz:.3f}$\times g_m/I_D$   "
                rf"($P \leq$ {self.power_uw:g} $\mu$W)")


def power_line() -> PowerLine | None:
    """Read the power budget out of ``config.yaml``, or ``None`` if none."""
    folder = get_config().input_dir / DESIGN
    topology = TopologyConfig.load(folder / "config.yaml")
    power_uw = (topology.specs.get("power_uw") or {}).get("max")
    vdd = topology.conditions.get("VDD_V")
    cl_f = si_float(topology.conditions.get("CL_F"))
    if power_uw is None or not isinstance(vdd, (int, float)) or not cl_f:
        return None
    power_w, vdd = float(power_uw) * 1e-6, float(vdd)
    slope = power_w * FT_OVER_GBW / (2 * np.pi * vdd * cl_f) / 1e9
    return PowerLine(slope, float(power_uw), vdd, cl_f)


def floors(specs: Specs) -> str:
    """``Av0 >= 31.62 and fT >= 1 GHz`` -- for a title or a message."""
    parts = []
    if specs.av0_min is not None:
        parts.append(f"Av0 >= {specs.av0_min:.4g}")
    if specs.ft_min_ghz is not None:
        parts.append(f"fT >= {specs.ft_min_ghz:.4g} GHz")
    return " and ".join(parts) or "no floors"


def _chart_note(kind: str, specs: Specs) -> str:
    if kind == "segments":
        return f"only where {floors(specs)}"
    return _CHART_NOTE[kind]


@dataclass(frozen=True)
class LengthCurve:
    """One channel length's curves, and what the floors make of it."""

    length: float
    gmid: np.ndarray
    av0: np.ndarray
    ft: np.ndarray
    vgs: np.ndarray
    window: tuple[float, float] | None = None

    @property
    def feasible(self) -> bool:
        return self.window is not None

    @property
    def label(self) -> str:
        return f"{self.length:g}"

    def above(self, specs: Specs) -> tuple[np.ndarray, np.ndarray]:
        """``(Av0, fT)`` with everything below its own floor blanked to NaN.

        Each quantity is cut at the floor that applies to it, so what is left
        of each family stops dead on its floor -- which is why the chart drawn
        from this needs no floor line.
        """
        av0_ok, ft_ok = floor_mask(self.av0, self.ft, specs)
        av0, ft = self.av0.copy(), self.ft.copy()
        av0[~av0_ok] = np.nan
        ft[~ft_ok] = np.nan
        return av0, ft

    def within(self, specs: Specs, budget: "PowerLine | None"):
        """``(Av0, fT)`` kept only where *every* constraint holds at once.

        The difference from :meth:`above` is which mask each curve gets. There,
        each quantity is cut at its own floor, so the two families end at
        different gm/ID. Here both are cut by the same joint mask, so what is
        left of either is a bias the finished stage could actually use.
        """
        ok = viable_mask(self, specs, budget)
        av0, ft = self.av0.copy(), self.ft.copy()
        av0[~ok] = np.nan
        ft[~ok] = np.nan
        return av0, ft

    def viable_window(self, specs: Specs,
                      budget: "PowerLine | None") -> tuple[float, float] | None:
        """The gm/ID span where every constraint holds, or ``None``."""
        ok = viable_mask(self, specs, budget)
        if not ok.any():
            return None
        return float(self.gmid[ok].min()), float(self.gmid[ok].max())


def floor_mask(av0: np.ndarray, ft: np.ndarray, specs: Specs):
    """``(av0_ok, ft_ok)`` -- where each floor holds."""
    with np.errstate(invalid="ignore"):
        finite = np.isfinite(av0) & np.isfinite(ft) & (av0 > 0) & (ft > 0)
        av0_ok = finite & (av0 >= specs.av0_min) if specs.av0_min is not None else finite
        ft_ok = finite & (ft >= specs.ft_min_ghz) if specs.ft_min_ghz is not None else finite
    return av0_ok, ft_ok


def viable_mask(curve: "LengthCurve", specs: Specs,
                budget: "PowerLine | None") -> np.ndarray:
    """Where the gain floor, the fT floor and the power budget all hold."""
    av0_ok, ft_ok = floor_mask(curve.av0, curve.ft, specs)
    ok = av0_ok & ft_ok
    if budget is not None:
        with np.errstate(invalid="ignore"):
            ok = ok & (curve.ft <= budget.ft_ghz(curve.gmid))
    return ok


def sweep(lut: Lookup, device: Device, lengths: list[float],
          specs: Specs) -> list[LengthCurve]:
    """Every length's full curves, unmasked, plus its feasible window.

    The screener returns only the points that survive; a chart needs the whole
    sweep, so the lookups are repeated here -- same three PyGMID calls, same
    mode 3, just without the mask applied.
    """
    gmid = np.linspace(GMID_MIN, GMID_MAX, GMID_POINTS)
    out: list[LengthCurve] = []
    for length in lengths:
        try:
            av0 = np.asarray(lut.lookup("GM_GDS", GM_ID=gmid, VDS=specs.vds,
                                        VSB=device.vsb, L=length), dtype=float)
            ft_w = np.asarray(lut.lookup("GM_CGG", GM_ID=gmid, VDS=specs.vds,
                                         VSB=device.vsb, L=length), dtype=float)
            vgs = np.asarray(lut.lookupVGS(GM_ID=gmid, VDS=specs.vds,
                                           VSB=device.vsb, L=length), dtype=float)
        except ValueError:
            continue
        if not (av0.shape == ft_w.shape == vgs.shape == gmid.shape):
            continue
        ft = ft_w / (2 * np.pi) / 1e9  # gm/Cgg is omega_T
        av0[~(np.isfinite(av0) & (av0 > 0))] = np.nan
        ft[~(np.isfinite(ft) & (ft > 0))] = np.nan
        both = np.logical_and(*floor_mask(av0, ft, specs))
        window = ((float(gmid[both].min()), float(gmid[both].max()))
                  if both.any() else None)
        out.append(LengthCurve(length, gmid, av0, ft, vgs, window))
    return out


# ----------------------------------------------------------------------
# the charts
# ----------------------------------------------------------------------
def _shades(name: str, count: int):
    """``count`` tints of one colour family, light to dark."""
    import matplotlib as mpl

    cmap = mpl.colormaps[name]
    if count == 1:
        return [cmap(SHADE_HI)]
    return [cmap(s) for s in np.linspace(SHADE_LO, SHADE_HI, count)]


def _stack_legends(fig, ax, sections, *, x=1.04, top=1.0, gap=0.035):
    """Stack legend boxes down the right margin, each at its natural width.

    They share a left edge; a box is only as wide as its own longest label.
    What needs measuring is the vertical: a gap guessed from the row count
    drifts every time the rows change -- and they do, since the floor entries
    appear only on some charts. So the boxes are drawn once, then each is hung
    from the real height of the one above it.

    *sections* is ``(handles, labels, kwargs)`` per box, top to bottom.

    They go on the *figure*, not the axes: ``Axes.add_artist`` clips what it
    is given to the axes patch, and these boxes sit outside it.
    """
    common = dict(loc="upper left", bbox_transform=ax.transAxes,
                  fontsize=8, frameon=True, borderaxespad=0.0)
    legends = [fig.legend(handles, labels, bbox_to_anchor=(x, top),
                          **common, **kw) for handles, labels, kw in sections]

    fig.canvas.draw()
    to_axes = ax.transAxes.inverted()
    heights = [lg.get_window_extent().transformed(to_axes).height
               for lg in legends]
    y = top
    for legend, height in zip(legends, heights):
        legend.set_bbox_to_anchor((x, y), transform=ax.transAxes)
        y -= height + gap
    return legends


def _include(axis, value: float | None) -> None:
    """Widen a log axis so *value* sits inside it, with a little headroom."""
    if value is None or value <= 0:
        return
    low, high = axis.get_ylim()
    if value < low:
        axis.set_ylim(value / 1.6, high)
    elif value > high:
        axis.set_ylim(low, value * 1.6)


def chart_path(specs: Specs, device: Device, kind: str) -> Path:
    """``<PLOT_DIR>/<circuit>_<n>_<chart>.png``, with the instance only when
    the circuit sizes more than one device.

    The number is the chart's place in :data:`CHARTS`. Each chart narrows the
    one before it, and that order is not the alphabetical one, so without the
    number a directory listing shuffles them out of the sequence that makes
    them readable.
    """
    stem = DESIGN if len(specs.devices) == 1 else f"{DESIGN}_{device.instance}"
    return get_config().resolve(PLOT_DIR) / f"{stem}_{CHARTS.index(kind) + 1}_{kind}.png"


def plot_chart(
    specs: Specs,
    device: Device,
    curves: list[LengthCurve],
    *,
    kind: str,
    out_path: Path | None = None,
    show: bool = False,
) -> Path:
    """Draw one chart for one of the circuit's sized devices."""
    import matplotlib.pyplot as plt
    from matplotlib.legend_handler import HandlerTuple
    from matplotlib.lines import Line2D

    if kind not in CHARTS:
        raise SizingError(f"unknown chart {kind!r}; pick one of {list(CHARTS)}")
    show_limits = kind in ("limits", "feasible")
    drop_missing = kind in ("feasible", "segments", "power", "viable")
    clip_to_floors = kind in ("segments", "power")
    clip_to_budget = kind == "viable"
    # 'viable' needs the budget to mask with, but not to draw: there the curves
    # already stop on it, so the line would only retrace their own ends.
    draw_budget = kind == "power"
    budget = power_line() if kind in ("power", "viable") else None
    if kind in ("power", "viable") and budget is None:
        raise InfeasibleError(f"{DESIGN} declares no power_uw spec to draw")

    config = get_config()
    use_style()

    if not curves:
        raise SizingError(
            f"{DESIGN} / {device.instance} ({device.model}): no usable data"
        )
    if clip_to_budget:
        # A length only earns a line here if some single gm/ID satisfies the
        # gain floor, the fT floor and the power budget together.
        drawn = {i for i, c in enumerate(curves)
                 if c.viable_window(specs, budget) is not None}
    else:
        drawn = {i for i, c in enumerate(curves) if c.feasible or not drop_missing}
    if not drawn:
        raise InfeasibleError(
            f"{DESIGN} / {device.instance} ({device.model}): no channel length "
            f"clears {floors(specs)}"
            + (f" within {budget.power_uw:g} uW" if clip_to_budget else "")
            + f" anywhere in gm/ID {GMID_MIN:g}..{GMID_MAX:g} S/A"
        )

    # Shades span the full set of lengths, so a length keeps the same colour on
    # all four charts even when the feasible one leaves some of them out.
    av_shades = _shades(AV0_CMAP, len(curves))
    ft_shades = _shades(FT_CMAP, len(curves))

    # Both quantities share one log axis. They carry different units, so the
    # axis cannot be labelled with either one alone -- what separates them is
    # the colour family and the dash, which the legend spells out.
    fig, ax = plt.subplots(figsize=(7.4, 4.8))
    ax.set_yscale("log")

    for i in sorted(drawn):
        curve = curves[i]
        if clip_to_budget:
            av0, ft = curve.within(specs, budget)
        elif clip_to_floors:
            av0, ft = curve.above(specs)
        else:
            av0, ft = curve.av0, curve.ft
        ax.plot(curve.gmid, av0, color=av_shades[i], linewidth=1.5,
                solid_capstyle="round")
        ax.plot(curve.gmid, ft, color=ft_shades[i], linewidth=1.5,
                linestyle="--", dash_capstyle="round")

    av_base, ft_base = av_shades[-1], ft_shades[-1]
    ax.set_xlabel(r"$g_m/I_D$   (S/A)")
    ax.set_ylabel(r"$A_{v0}$  (V/V)      and      $f_T$  (GHz)")
    ax.set_xlim(GMID_MIN, GMID_MAX)
    position = f"{specs.devices.index(device) + 1} of {len(specs.devices)}"
    note = _chart_note(kind, specs)
    if kind == "power":
        note = f"{floors(specs)}, within {budget.power_uw:g} uW"
    elif kind == "viable":
        note = (f"only gm/ID meeting {floors(specs)} "
                f"and {budget.power_uw:g} uW together")
    ax.set_title(
        f"{DESIGN}  --  {device.instance} ({device.model}), sized device {position}"
        + (f"  --  {note}" if note else "")
        + f"\nVDS = {specs.vds:.2f} V,  VSB = {device.vsb:.2f} V,  "
        f"{LUT_DIR}/{device.table.name}",
        fontsize=9,
    )

    floor_handles: list[Line2D] = []
    if show_limits:
        # Both floors are heights on the one axis now, and both have to fit
        # inside it -- a floor drawn outside the frame says nothing.
        _include(ax, specs.av0_min)
        _include(ax, specs.ft_min_ghz)
        if specs.ft_min_ghz is not None:
            ax.axhline(specs.ft_min_ghz, color=FT_LIMIT_COLOUR, linewidth=1.6,
                       linestyle=LIMIT_DASH, zorder=4)
            floor_handles.append(Line2D(
                [], [], color=FT_LIMIT_COLOUR, linewidth=1.6, linestyle=LIMIT_DASH,
                label=rf"$f_T \geq$ {specs.ft_min_ghz:.4g} GHz "
                      rf"({FT_OVER_GBW:g}$\times$ GBW)",
            ))
        if specs.av0_min is not None:
            ax.axhline(specs.av0_min, color=AV0_LIMIT_COLOUR, linewidth=1.6,
                       linestyle=LIMIT_DASH, zorder=4)
            floor_handles.append(Line2D(
                [], [], color=AV0_LIMIT_COLOUR, linewidth=1.6, linestyle=LIMIT_DASH,
                label=rf"$A_{{v0}} \geq$ {specs.av0_min:.4g} "
                      rf"(gain {specs.gain_db:g} dB)",
            ))

    if draw_budget:
        # The budget is a slope in fT, not a height: the line marks where
        # VDD*ID exactly equals power_uw, and usable designs sit below it. It
        # bounds fT only -- it says nothing about the Av0 curves sharing the axis.
        span = np.linspace(GMID_MIN, GMID_MAX, 64)
        ax.plot(span, budget.ft_ghz(span), color=POWER_COLOUR, linewidth=1.6,
                linestyle=LIMIT_DASH, zorder=4)
        floor_handles.append(Line2D([], [], color=POWER_COLOUR, linewidth=1.6,
                                    linestyle=LIMIT_DASH, label=budget.label))
        # Where it crosses the fT floor is the least gm/ID that can meet both.
        if specs.ft_min_ghz is not None:
            corner = budget.gmid_at(specs.ft_min_ghz)
            if GMID_MIN < corner < GMID_MAX:
                ax.plot([corner], [specs.ft_min_ghz], marker="o", markersize=5,
                        color=POWER_COLOUR, zorder=5)
                ax.annotate(
                    f"$g_m/I_D \\geq$ {corner:.2f}", xy=(corner, specs.ft_min_ghz),
                    xytext=(6, -12), textcoords="offset points",
                    fontsize=7, color=POWER_COLOUR,
                )

    # With one axis for both, the legend is the only place the units are
    # stated, so each quantity carries its own here.
    quantities = [
        Line2D([], [], color=av_base, linewidth=1.8,
               label=r"$A_{v0} = g_m/g_{ds}$   (V/V)"),
        Line2D([], [], color=ft_base, linewidth=1.8, linestyle="--",
               label=r"$f_T = g_m/2\pi C_{gg}$   (GHz)"),
        *floor_handles,
    ]
    # A length left out of the feasible chart keeps its legend row but loses its
    # swatch: blank handles hold the column width so the labels stay aligned.
    rows = [
        (curve.label,
         (Line2D([], [], color=av_shades[i], linewidth=1.8),
          Line2D([], [], color=ft_shades[i], linewidth=1.8, linestyle="--"))
         if i in drawn else
         (Line2D([], [], linestyle="none"), Line2D([], [], linestyle="none")),
         i in drawn)
        for i, curve in enumerate(curves)
    ]

    # Legends outside the axes: Av0 rises to the right and fT falls, so every
    # corner inside the frame is occupied by one family or the other.
    fig.subplots_adjust(right=0.78)
    _, lengths_legend = _stack_legends(fig, ax, [
        (quantities, [handle.get_label() for handle in quantities], {}),
        ([handles for _, handles, _ in rows],
         [label for label, _, _ in rows],
         dict(title=r"$L$  ($\mu$m)", title_fontsize=8, handlelength=2.6,
              ncol=1 + len(rows) // 18,
              handler_map={tuple: HandlerTuple(ndivide=None, pad=0.35)})),
    ])
    for text, (_, _, kept) in zip(lengths_legend.get_texts(), rows):
        if not kept:
            text.set_color("0.55")

    out_path = config.check_writable(  # lookup_tables/ stays read-only
        out_path if out_path is not None else chart_path(specs, device, kind)
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    if show:
        plt.show()
    plt.close(fig)
    return out_path


def report(device: Device, curves: list[LengthCurve], specs: Specs,
           budget: "PowerLine | None" = None) -> list[str]:
    """Which lengths clear the floors, over what gm/ID span, and -- when a
    power budget exists -- how much of that span it leaves."""
    head = f"{device.instance} ({device.model}): gm/ID window per length (S/A)"
    lines = [head if budget is None
             else f"{head}{'':>10}within {budget.power_uw:g} uW"]
    for curve in curves:
        span = ("--" if curve.window is None
                else f"{curve.window[0]:.2f} .. {curve.window[1]:.2f}")
        row = f"  L = {curve.label:<6} {span:<16}"
        if budget is not None:
            usable = curve.viable_window(specs, budget)
            row += ("  over budget" if usable is None
                    else f"  {usable[0]:.2f} .. {usable[1]:.2f}")
        lines.append(row)
    kept = sum(1 for c in curves if c.feasible)
    lines.append(f"  {kept} of {len(curves)} lengths clear gain and speed")
    if budget is not None:
        within = sum(1 for c in curves
                     if c.viable_window(specs, budget) is not None)
        lines.append(f"  {within} of {len(curves)} also fit the power budget")
    return lines


# ----------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("-L", "--lengths", type=float, nargs="+",
                        default=DEFAULT_LENGTHS, metavar="L",
                        help="channel lengths, um, from: "
                             + ", ".join(format(g, "g") for g in DEFAULT_LENGTHS))
    parser.add_argument("-c", "--chart", choices=("all", *CHARTS), default="all",
                        help="which chart to draw (default: all six)")
    parser.add_argument("-d", "--device", default=None,
                        help="chart only this instance (default: every one)")
    parser.add_argument("--vds", type=float, default=None,
                        help="drain-source bias, V (default: 0.9)")
    parser.add_argument("--vsb", type=float, default=None,
                        help="source-bulk bias, V (default: 0, and 0 for a "
                             "source-tied bulk whatever is asked)")
    parser.add_argument("-o", "--out", type=Path, default=None,
                        help="output PNG; needs a single device and a single "
                             f"--chart (default: {PLOT_DIR}/<circuit>_<n>_<chart>.png)")
    parser.add_argument("--show", action="store_true", help="also open the figure")
    args = parser.parse_args(argv)

    charts = CHARTS if args.chart == "all" else (args.chart,)
    try:
        lengths = check_lengths(args.lengths)
        specs = read_specs(args.vds, args.vsb)
        devices = specs.devices
        if args.device is not None:
            devices = [d for d in specs.devices if d.instance == args.device]
            if not devices:
                raise SizingError(
                    f"{DESIGN} sizes no device called {args.device!r}; it sizes "
                    f"{', '.join(d.instance for d in specs.devices)}"
                )
        if args.out is not None and len(devices) * len(charts) > 1:
            raise SizingError(
                f"--out names one file but this run would write "
                f"{len(devices) * len(charts)}: {len(devices)} x {len(charts)} "
                f"(devices x charts). Narrow it with --device and --chart."
            )

        print(specs.summary())
        print()
        for device in devices:
            lut = Lookup(str(device.table))
            curves = sweep(lut, device, lengths, specs)
            print("\n".join(report(device, curves, specs, power_line())))
            for kind in charts:
                try:
                    path = plot_chart(specs, device, curves, kind=kind,
                                      out_path=args.out, show=args.show)
                except InfeasibleError as exc:
                    print(f"skipped {kind}: {exc}")
                    continue
                print(f"wrote {path}")
            print()
    except (SizingError, ConnectorError, ReadOnlyPathError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
