"""gm/ID design charts for an amplifier.

The subject is the whole amplifier, not one transistor. ``topologies/<name>/``
holds the circuit and its ``config.yaml``: the operating conditions it runs at,
the specs *it* has to meet, and the ``vars`` an optimizer is allowed to turn.
This script reads all of that, works out which of the amplifier's transistors
the gm/ID flow sizes, and charts the design space each of them offers against
the amplifier's own targets.

Per sized device it draws the two gm/ID curves straight out of the pre-simulated
lookup tables:

    Av0 = gm/gds         the intrinsic gain     -- left axis,  blue
    fT  = gm/(2*pi*Cgg)  the transit frequency  -- right axis, red

both against gm/ID, one pair of curves for every channel length the table was
swept at, the shade of each colour family running light-to-dark with L.

Four charts per device, each narrowing the picture further:

``curves``     the raw design space, every length the table carries.
``limits``     the same, plus the two floors the *amplifier's* specs impose --
               fT above ``FT_OVER_GBW`` x its gbw spec (green) and Av0 above
               its gain spec as a magnitude (purple).
``feasible``   only the lengths that clear both floors at one and the same
               gm/ID. The rest stay in the legend with no line beside them.
``segments``   those same lengths with the floor lines taken away and each
               curve cut at its own floor instead, so only the part that
               satisfies it is drawn. The floors are then visible as the edge
               where each colour family stops.

The floors are amplifier-level targets applied to each sized device as a
*screen*, not a full amplifier-level feasibility proof: a transistor that
cannot reach the amplifier's gain or speed on its own cannot be the one that
delivers it. For a multi-device amplifier the real gain and bandwidth come from
the whole small-signal network -- several gm and gds together -- so a device
surviving this screen is necessary but not sufficient. The charts are named
after the amplifier for exactly that reason: they are views of one sizing
problem, not independent transistor datasheets.

The same screen is available as data, without going near a file: call
:func:`feasible_ranges` and get back, for each feasible channel length, the
gm/ID span that clears both floors -- named by the amplifier's own optimization
variables, so a caller can act on it directly::

    from testing import feasible_ranges
    for r in feasible_ranges("cs_amp"):
        print(r.length_var, r.length_um, r.gmid, r.av0, r.ft_ghz)

The tables under ``lookup_tables/`` are read with PyGMID and never written to.
No netlist, no ngspice and no container are involved, so this runs on the host
in about a second::

    python gmid_scripts/testing.py                     # cs_amp, all 4 charts
    python gmid_scripts/testing.py cs_amp --show
    python gmid_scripts/testing.py cs_amp -L 0.15 0.5 2 --vds 1.0
    python gmid_scripts/testing.py cs_amp --chart feasible -o window.png
"""

from __future__ import annotations

import argparse
import contextlib
import io
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from pygmid import Lookup

from analog_sizing.config import ReadOnlyPathError, get_config
from analog_sizing.connector import ConnectorError, TopologyConfig
from analog_sizing.plotting import use_style
from analog_sizing.schematic import Schematic
from analog_sizing.units import format_value, to_si, unit_for

#: PyGMID ``.mat`` tables, relative to the repo root. Read-only: config.toml
#: lists ``lookup_tables`` under [workflow] read_only_dirs.
LUT_DIR = "lookup_tables/sky130_lookup"

#: Charts go to ``<PLOT_DIR>/<amplifier>_<chart>.png``: they belong to the
#: amplifier, so it is the amplifier that names them. See :func:`chart_path`.
PLOT_DIR = "gmid_scripts/plots"

#: gm/ID sweep in S/A. Clipped per length to what the table actually reaches.
GMID_MIN, GMID_MAX, GMID_POINTS = 3.0, 25.0, 120

#: Stay this far below the table's largest gm/ID: right at the peak the curve
#: turns over and PyGMID extrapolates into negative gain and negative fT.
GMID_MARGIN = 0.98

#: Channel lengths to draw. ``None`` means every L the table was swept at, so
#: the chart shows the whole grid rather than a hand-picked subset; an explicit
#: list is snapped to that same grid.
DEFAULT_LENGTHS = None

#: One colour family per quantity, sampled light-to-dark across the lengths.
AV0_CMAP, FT_CMAP = "Blues", "Reds"
SHADE_LO, SHADE_HI = 0.32, 0.95

#: How far above the amplifier's gain-bandwidth spec a device's own fT must
#: sit. The usual rule of thumb is a decade: the transistor has to be an order
#: of magnitude faster than the loop the amplifier has to carry.
FT_OVER_GBW = 10.0

#: The third and fourth colours -- the amplifier's two spec floors, kept well
#: away from the blue and red the device data uses, and drawn with a dash of
#: their own so they read as limits rather than as another length.
FT_LIMIT_COLOUR, AV0_LIMIT_COLOUR = "#15803d", "#6d28d9"
LIMIT_DASH = (0, (7, 2, 1, 2))

#: The charts drawn per sized device, in order. The name is also the file-name
#: suffix.
CHARTS = ("curves", "limits", "feasible", "segments")
_CHART_NOTE = {
    "curves": "",
    "limits": "with the amplifier's spec floors",
    "feasible": "lengths clearing those floors at one bias",
    "segments": "",  # built from the floors themselves; see _chart_note
}


def _chart_note(kind: str, limits: "Limits") -> str:
    """The clause after the device in a chart's title."""
    if kind == "segments":
        # No floor lines are drawn on this one, so the title has to carry the
        # numbers the curves were cut at.
        return f"only where {limits.summary()}"
    return _CHART_NOTE[kind]

_SI_SUFFIX = {
    "a": 1e-18, "f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6,
    "m": 1e-3, "k": 1e3, "g": 1e9, "t": 1e12,
}
_NUMBER = re.compile(r"([+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?)\s*([a-z]*)")


class ChartError(RuntimeError):
    """Something in the amplifier or the tables makes the chart impossible."""


class InfeasibleError(ChartError):
    """No channel length clears the amplifier's floors, so there is nothing
    to draw."""


@contextlib.contextmanager
def _quiet():
    """Swallow PyGMID's out-of-range chatter; the NaN mask below handles it."""
    with contextlib.redirect_stdout(io.StringIO()):
        yield


def si_float(value: object) -> float | None:
    """``"1p"`` -> ``1e-12``; ``None`` when the value is not a number at all."""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    match = _NUMBER.fullmatch(str(value).strip().lower())
    if match is None:
        return None
    base, suffix = float(match.group(1)), match.group(2)
    if suffix.startswith("meg"):  # SPICE: 'm' is milli, 'meg' is mega
        return base * 1e6
    return base * _SI_SUFFIX.get(suffix[:1], 1.0)


# ----------------------------------------------------------------------
# (1) the amplifier being sized
# ----------------------------------------------------------------------
@dataclass(frozen=True)
class SizedDevice:
    """One transistor of the amplifier that the gm/ID flow sizes.

    It is a part of the circuit, not a subject in its own right: the specs it
    is charted against belong to the amplifier, and ``gmid_var``/``length_var``
    name the amplifier's own optimization variables that reach it.
    """

    instance: str
    model: str
    table: Path
    gmid_var: str | None = None
    length_var: str | None = None


@dataclass(frozen=True)
class Amplifier:
    """The circuit being sized: its ``config.yaml``, drawing and sized devices.

    Everything the charts are read against -- conditions, specs, variables --
    is a property of this whole circuit. A :class:`SizedDevice` only says which
    transistor a particular chart looks through.
    """

    name: str
    folder: Path
    topology: TopologyConfig
    devices: list[SizedDevice]

    @property
    def conditions(self):
        return self.topology.conditions

    @property
    def specs(self):
        """The targets the *amplifier* must meet, not any one device."""
        return self.topology.specs

    @property
    def vars(self):
        return self.topology.vars

    @property
    def kind(self) -> str:
        """What ``config.yaml`` says this circuit is, e.g. ``amp``."""
        return self.topology.interface.kind

    @property
    def interface(self) -> str:
        """``single_ended in, differential out`` and the like."""
        iface = self.topology.interface
        return (f"{iface.input.replace('_', ' ')} in, "
                f"{iface.output.replace('_', ' ')} out ({iface.kind})")

    def condition(self, key: str) -> float | None:
        """A condition as a plain number, or ``None`` if it is not one."""
        return si_float(self.conditions.get(key))

    def position(self, device: SizedDevice) -> str:
        """``1 of 5`` -- where this device sits among the ones being sized."""
        return f"{self.devices.index(device) + 1} of {len(self.devices)}"

    # -- reporting -----------------------------------------------------
    def describe(self, bias: "Bias") -> str:
        """Everything the charts for this amplifier were built from."""
        lines = [
            f"{self.name}  --  the {self.kind} being sized",
            f"  {self.folder / 'config.yaml'}",
            f"  {self.interface}",
            "",
            "operating conditions",
        ]
        for key, value in self.conditions.items():
            unit = unit_for(key)
            suffix = f" {unit.symbol}" if unit else ""
            lines.append(f"  {key:<10} {value}{suffix}")

        lines.append(f"{self.kind} specs (targets for the whole circuit)")
        for key, bound in self.specs.items():
            bounds = ", ".join(
                f"{edge} {format_value(key, float(bound[edge]))}"
                for edge in ("min", "max") if edge in bound
            )
            lines.append(f"  {key:<10} {bounds}")

        lines.append("optimization variables")
        for var, targets in self.vars.items():
            lines.append(f"  {var:<10} -> {', '.join(str(t) for t in targets)}")
        if not self.vars:
            lines.append("  (none declared -- charting every sizable device)")

        lines.append(f"devices the gm/ID flow sizes ({len(self.devices)})")
        for device in self.devices:
            knobs = ", ".join(
                f"{label}={var}" for label, var in
                (("gmid", device.gmid_var), ("L", device.length_var)) if var
            )
            lines.append(
                f"  {device.instance:<10} {device.model:<14} {device.table.name}"
                + (f"   [{knobs}]" if knobs else "")
            )

        lines += [
            "lookup slice (same for every device)",
            f"  VDS        {bias.vds:.3f} V   ({bias.vds_note})",
            f"  VSB        {bias.vsb:.3f} V   ({bias.vsb_note})",
        ]

        limits = Limits.from_amplifier(self)
        lines.append(f"{self.kind} spec floors, screened per device")
        lines += [f"  {line}" for line in limits.describe()]

        implied = self._implied()
        if implied:
            lines.append("also implied")
            lines += [f"  {line}" for line in implied]
        return "\n".join(lines)

    def _implied(self) -> list[str]:
        """Amplifier targets restated as quantities a gm/ID chart is read
        against but does not itself plot."""
        out: list[str] = []
        gbw_mhz = (self.specs.get("gbw_mhz") or {}).get("min")
        cl_f = self.condition("CL_F")
        if gbw_mhz is not None and cl_f:
            gm = 2 * np.pi * to_si("gbw_mhz", float(gbw_mhz)) * cl_f
            out.append(
                f"gm  >= {gm * 1e6:.1f} uA/V   (gbw_mhz >= {gbw_mhz} into "
                f"CL_F = {self.conditions.get('CL_F')}); ID = gm / (gm/ID)"
            )
        return out


def read_amplifier(name: str) -> Amplifier:
    """Load ``topologies/<name>/``: the amplifier, its targets and its devices."""
    config = get_config()
    folder = config.input_dir / name
    if not folder.is_dir():
        raise ChartError(f"no such topology: {folder}")

    # the whole config through the framework's own reader, so this script and a
    # simulation run can never disagree about what the file says
    topology = TopologyConfig.load(folder / "config.yaml")
    schematic = Schematic(folder / f"{name}.sch")
    lut_dir = config.resolve(LUT_DIR)

    # Instances one of the amplifier's vars reaches through a 'gmid' knob are
    # the ones to chart; an amplifier that declares no gm/ID var falls back to
    # every sizable device it has.
    gmid_of = topology.vars_driving("gmid")
    length_of = topology.vars_driving("L")
    names = list(gmid_of) or [d.name for d in schematic.devices]

    devices: list[SizedDevice] = []
    for instance in names:
        if instance not in schematic:
            raise ChartError(f"{name}.sch has no instance {instance!r}")
        model = schematic[instance].model
        if not model:
            raise ChartError(f"{instance} has no model= attribute in {name}.sch")
        table = lut_dir / f"{model}.mat"
        if not table.is_file():
            available = sorted(p.stem for p in lut_dir.glob("*.mat"))
            raise ChartError(
                f"no lookup table for model {model!r}: {table}\n"
                f"available: {available}"
            )
        devices.append(
            SizedDevice(instance, model, table,
                        gmid_of.get(instance), length_of.get(instance))
        )
    if not devices:
        raise ChartError(f"{name} declares no gm/ID vars and has no sizable devices")
    return Amplifier(name, folder, topology, devices)


# ----------------------------------------------------------------------
# (2) the amplifier's floors, and the curves screened against them
# ----------------------------------------------------------------------
@dataclass(frozen=True)
class Limits:
    """The amplifier's two spec floors, as a sized device sees them.

    Both come straight out of the amplifier's ``config.yaml`` ``specs``:

    * ``fT >= FT_OVER_GBW x gbw_mhz`` -- a device in the signal path has to be
      a decade faster than the gain-bandwidth the amplifier must deliver.
    * ``Av0 >= 10**(gain_db/20)`` -- the amplifier's gain spec as a plain
      magnitude. No stage beats the intrinsic gain of the device carrying it.

    Applied per device these are a *screen*, not a proof: they rule a device
    out, they do not size the amplifier. A spec the amplifier does not declare
    leaves its floor ``None``, and that constraint simply does not apply.
    """

    av0_min: float | None = None
    ft_min_ghz: float | None = None
    gain_db: float | None = None
    gbw_mhz: float | None = None

    @classmethod
    def from_amplifier(cls, amp: Amplifier) -> "Limits":
        gain_db = (amp.specs.get("gain_db") or {}).get("min")
        gbw_mhz = (amp.specs.get("gbw_mhz") or {}).get("min")
        return cls(
            av0_min=None if gain_db is None else 10 ** (float(gain_db) / 20),
            # gbw_mhz is MHz by the project's unit convention; fT is plotted
            # in GHz, so the decade of headroom is scaled across at the same
            # time rather than left for the caller to remember
            ft_min_ghz=(None if gbw_mhz is None
                        else FT_OVER_GBW * float(gbw_mhz) / 1e3),
            gain_db=None if gain_db is None else float(gain_db),
            gbw_mhz=None if gbw_mhz is None else float(gbw_mhz),
        )

    @property
    def defined(self) -> bool:
        """Is there any floor at all to draw or to screen on?"""
        return self.av0_min is not None or self.ft_min_ghz is not None

    def describe(self) -> list[str]:
        """One aligned report line per floor, saying where it came from."""
        out: list[str] = []
        if self.av0_min is not None:
            out.append(
                f"Av0 >= {f'{self.av0_min:.4g} V/V':<10}  "
                f"(gain_db min {self.gain_db:g} dB as a magnitude)"
            )
        if self.ft_min_ghz is not None:
            out.append(
                f"fT  >= {f'{self.ft_min_ghz:.4g} GHz':<10}  "
                f"({FT_OVER_GBW:g} x gbw_mhz min {self.gbw_mhz:g} MHz)"
            )
        return out or ["(none: the circuit declares no gain_db or gbw_mhz spec)"]

    def summary(self) -> str:
        """Compact one-line form, for messages."""
        parts = []
        if self.av0_min is not None:
            parts.append(f"Av0 >= {self.av0_min:.4g}")
        if self.ft_min_ghz is not None:
            parts.append(f"fT >= {self.ft_min_ghz:.4g} GHz")
        return " and ".join(parts) or "no floors"


@dataclass(frozen=True)
class Screen:
    """What the amplifier's floors make of one channel length."""

    #: the gm/ID span where both floors hold at once, or ``None``
    window: tuple[float, float] | None = None
    #: did each floor hold *anywhere* on the sweep? A length can clear both
    #: separately and still fail, if never at the same bias.
    clears_av0: bool = True
    clears_ft: bool = True

    @property
    def feasible(self) -> bool:
        return self.window is not None

    @property
    def verdict(self) -> str:
        """``ok``, or which floor put this length out."""
        if self.feasible:
            return "ok"
        if not self.clears_av0 and not self.clears_ft:
            return "gain and speed"
        if not self.clears_av0:
            return "gain"
        if not self.clears_ft:
            return "speed"
        return "no common bias"  # each holds somewhere, never together


@dataclass(frozen=True)
class LengthCurve:
    """One channel length's pair of curves, and what the floors make of it."""

    length: float
    gmid: np.ndarray
    av0: np.ndarray
    ft: np.ndarray
    screen: Screen = field(default_factory=Screen)

    @property
    def window(self) -> tuple[float, float] | None:
        return self.screen.window

    @property
    def feasible(self) -> bool:
        return self.screen.feasible

    @property
    def label(self) -> str:
        return f"{self.length:g}"

    def above(self, limits: "Limits") -> tuple[np.ndarray, np.ndarray]:
        """``(Av0, fT)`` with everything below its own floor blanked to NaN.

        Each quantity is cut at the floor that applies to *it*: Av0 rises with
        gm/ID so its segment runs to the right, fT falls so its segment runs to
        the left, and the two overlap over :attr:`window`. Because matplotlib
        breaks a line at NaN, what is left of each family stops dead on its
        floor -- which is why the chart drawn from this needs no floor line.
        """
        av0_ok, ft_ok = floor_mask(self.av0, self.ft, limits)
        av0, ft = self.av0.copy(), self.ft.copy()
        av0[~av0_ok] = np.nan
        ft[~ft_ok] = np.nan
        return av0, ft


@dataclass(frozen=True)
class Bias:
    """The (VDS, VSB) slice of the 4-D table the curves are cut from."""

    vds: float
    vsb: float
    vds_note: str = ""
    vsb_note: str = ""


def default_bias(amp: Amplifier) -> Bias:
    """Mid-rail drain, source-tied bulk -- the quiescent point a single-stage
    amplifier is drawn around."""
    vdd = amp.condition("VDD_V")
    if vdd is None:
        raise ChartError(f"{amp.name}: conditions have no numeric VDD_V")
    return Bias(
        vds=vdd / 2,
        vsb=0.0,
        vds_note="VDD_V/2, the mid-rail output operating point",
        vsb_note="source and bulk share a net",
    )


def table_lengths(lut: Lookup) -> list[float]:
    """Every channel length the table was swept at, ascending."""
    return sorted(float(L) for L in lut["L"])


def snap_lengths(lut: Lookup, lengths=None) -> list[float]:
    """Nearest lengths on the table's own L grid, deduplicated and sorted.

    ``None`` asks for the whole grid. Snapping matters because L is one of the
    table's four axes: an in-between length is interpolated, and for the
    decade-wide gaps in this grid (1, 2, 3 um) that is a guess, not data.
    """
    if lengths is None:
        return table_lengths(lut)
    grid = lut["L"]
    return sorted(
        {float(grid[int(np.argmin(np.abs(grid - float(L))))]) for L in lengths}
    )


def gmid_ceiling(lut: Lookup, length: float, bias: Bias) -> float:
    """The largest gm/ID this length and bias actually reach in the table."""
    with _quiet():
        curve = np.asarray(
            lut.lookup("GM_ID", VGS=lut["VGS"], L=length, VDS=bias.vds, VSB=bias.vsb),
            dtype=float,
        )
    return float(np.nanmax(curve))


def curve_at(lut: Lookup, length: float, bias: Bias, gmid: np.ndarray):
    """``(gm/ID, Av0, fT[GHz])`` at one length, non-physical points as NaN.

    NaN rather than dropped: matplotlib breaks the line there, so a gap in the
    picture is a gap in the table rather than a straight segment across it.
    """
    usable = gmid[gmid <= GMID_MARGIN * gmid_ceiling(lut, length, bias)]
    if usable.size == 0:
        return usable, usable, usable
    try:
        with _quiet():
            av0 = np.asarray(
                lut.lookup("GM_GDS", GM_ID=usable, L=length,
                           VDS=bias.vds, VSB=bias.vsb),
                dtype=float,
            )
            wt = np.asarray(
                lut.lookup("GM_CGG", GM_ID=usable, L=length,
                           VDS=bias.vds, VSB=bias.vsb),
                dtype=float,
            )
    except ValueError:
        # To invert gm/ID PyGMID interpolates along the branch past its peak,
        # and at a few (L, VDS, VSB) slices that branch is not strictly
        # monotonic -- sky130's L=2um at VSB=0.2 is one -- so pchip refuses it.
        # The table cannot answer for this length here, which makes it not a
        # candidate rather than a reason to abandon the other fifteen.
        empty = usable[:0]
        return empty, empty, empty
    ft = wt / (2 * np.pi) / 1e9  # gm/Cgg is rad/s; fT here is GHz
    av0[~(np.isfinite(av0) & (av0 > 0))] = np.nan
    ft[~(np.isfinite(ft) & (ft > 0))] = np.nan
    return usable, av0, ft


def floor_mask(
    av0: np.ndarray, ft: np.ndarray, limits: Limits
) -> tuple[np.ndarray, np.ndarray]:
    """``(av0_ok, ft_ok)`` -- where each of the amplifier's floors holds."""
    with np.errstate(invalid="ignore"):
        av0_ok = (np.isfinite(av0) & (av0 >= limits.av0_min)
                  if limits.av0_min is not None else np.isfinite(av0))
        ft_ok = (np.isfinite(ft) & (ft >= limits.ft_min_ghz)
                 if limits.ft_min_ghz is not None else np.isfinite(ft))
    return av0_ok, ft_ok


def screen_curve(
    gmid: np.ndarray, av0: np.ndarray, ft: np.ndarray, limits: Limits
) -> Screen:
    """Judge one length against the amplifier's floors.

    Av0 climbs with gm/ID while fT falls, so the two floors close in from
    opposite sides: the gain floor says how weakly this device may be inverted,
    the fT floor how strongly. Both have to hold at *the same* gm/ID -- the
    device sits at one bias in the finished amplifier, so clearing them at two
    different ones is no use. That is what makes this a single test rather than
    two independent ones, and why "no common bias" is a distinct verdict.
    """
    if gmid.size == 0:
        return Screen(None, False, False)
    av0_ok, ft_ok = floor_mask(av0, ft, limits)
    both = av0_ok & ft_ok
    window = ((float(gmid[both].min()), float(gmid[both].max()))
              if both.any() else None)
    return Screen(window, bool(av0_ok.any()), bool(ft_ok.any()))


def sweep_device(
    lut: Lookup, lengths: list[float], bias: Bias, limits: Limits
) -> list[LengthCurve]:
    """Every length's curves and screen result, computed once for all charts."""
    gmid = np.linspace(GMID_MIN, GMID_MAX, GMID_POINTS)
    out: list[LengthCurve] = []
    for length in lengths:
        x, av0, ft = curve_at(lut, length, bias, gmid)
        if x.size == 0:
            continue  # nothing in the table at this length and bias
        out.append(LengthCurve(length, x, av0, ft, screen_curve(x, av0, ft, limits)))
    return out


@dataclass(frozen=True)
class VarRange:
    """One surviving design point: a channel length and the gm/ID span that
    works with it, named by the amplifier's own optimization variables.

    This is what the screen is *for*. ``length_var`` and ``gmid_var`` are the
    names ``config.yaml`` gave the knobs, so a caller can act on a result
    without mapping anything back through the config itself::

        for r in feasible_ranges("cs_amp"):
            search(**{r.length_var: r.length_um,
                      r.gmid_var: (r.gmid_lo, r.gmid_hi)})

    ``av0`` and ``ft_ghz`` are what the device actually delivers inside that
    window, so points can be ranked without recomputing anything.
    """

    device: str
    model: str
    length_var: str | None
    gmid_var: str | None
    length_um: float
    gmid_lo: float
    gmid_hi: float
    av0_lo: float
    av0_hi: float
    ft_lo_ghz: float
    ft_hi_ghz: float

    @property
    def gmid(self) -> tuple[float, float]:
        """The gm/ID span as a pair, for anything that takes bounds."""
        return self.gmid_lo, self.gmid_hi

    @property
    def av0(self) -> tuple[float, float]:
        return self.av0_lo, self.av0_hi

    @property
    def ft_ghz(self) -> tuple[float, float]:
        return self.ft_lo_ghz, self.ft_hi_ghz

    def __str__(self) -> str:  # pragma: no cover - cosmetic
        length = f"{self.length_var or 'L'}={self.length_um:g}"
        return (f"{self.device:<4} {length:<12} "
                f"{self.gmid_var or 'gmid'} {self.gmid_lo:6.2f} .. "
                f"{self.gmid_hi:<6.2f}  "
                f"Av0 {self.av0_lo:.1f}..{self.av0_hi:.1f}  "
                f"fT {self.ft_lo_ghz:.2f}..{self.ft_hi_ghz:.2f} GHz")


def ranges_for(
    results: list[tuple[SizedDevice, list[LengthCurve]]], limits: Limits
) -> list[VarRange]:
    """Turn a screen into the design points that survived it.

    Values are rounded on the way out. The lengths are grid points the table
    was swept at, and a float straight off the ``.mat`` reads back as
    ``0.16999999999999998``; a caller setting ``M1.L`` wants ``0.17``. The
    rounding is far finer than the sweep step, so no bound moves anywhere it
    matters, and a rounded length still snaps to the same grid point.
    """
    def r(value, digits=4) -> float:
        return float(round(float(value), digits))

    out: list[VarRange] = []
    for device, curves in results:
        for curve in curves:
            if not curve.feasible:
                continue
            av0_ok, ft_ok = floor_mask(curve.av0, curve.ft, limits)
            both = av0_ok & ft_ok
            low, high = curve.window
            out.append(VarRange(
                device=device.instance,
                model=device.model,
                length_var=device.length_var,
                gmid_var=device.gmid_var,
                length_um=r(curve.length, 6),
                gmid_lo=r(low),
                gmid_hi=r(high),
                av0_lo=r(np.nanmin(curve.av0[both])),
                av0_hi=r(np.nanmax(curve.av0[both])),
                ft_lo_ghz=r(np.nanmin(curve.ft[both]), 6),
                ft_hi_ghz=r(np.nanmax(curve.ft[both]), 6),
            ))
    return out


def screen_amplifier(
    amp: Amplifier,
    *,
    bias: Bias | None = None,
    limits: Limits | None = None,
    lengths=DEFAULT_LENGTHS,
    devices: list[SizedDevice] | None = None,
) -> list[tuple[SizedDevice, list[LengthCurve]]]:
    """Sweep every sized device and judge each length against the floors.

    The curves come back with it, so a caller that wants to plot as well as
    screen pays for the table lookups once.
    """
    bias = bias or default_bias(amp)
    limits = limits if limits is not None else Limits.from_amplifier(amp)
    out = []
    for device in (devices if devices is not None else amp.devices):
        lut = Lookup(str(device.table))
        curves = sweep_device(lut, snap_lengths(lut, lengths), bias, limits)
        if not curves:
            # Not "nothing survived the floors" -- the table answered for no
            # length at all, which is a bad slice or a bad length list, and
            # worth saying so rather than returning a silent empty result.
            raise ChartError(
                f"{amp.name} / {device.instance} ({device.model}): the lookup "
                f"table answers for no channel length at VDS = {bias.vds:.3f} V, "
                f"VSB = {bias.vsb:.3f} V"
            )
        out.append((device, curves))
    return out


def feasible_ranges(
    amplifier: str | Amplifier = "cs_amp",
    *,
    lengths=DEFAULT_LENGTHS,
    vds: float | None = None,
    vsb: float | None = None,
    device: str | None = None,
) -> list[VarRange]:
    """The amplifier's surviving search space, ready to hand to an optimizer.

    The whole point of the charts, as data::

        from testing import feasible_ranges
        for r in feasible_ranges("cs_amp"):
            print(r.length_var, r.length_um, r.gmid)

    *amplifier* is a topology name or an already-loaded :class:`Amplifier`.
    *vds* and *vsb* override the default lookup slice, *lengths* the channel
    lengths considered (``None`` means every one the table carries), and
    *device* narrows a multi-device amplifier to one instance.
    """
    amp = amplifier if isinstance(amplifier, Amplifier) else read_amplifier(amplifier)
    bias = default_bias(amp)
    if vds is not None:
        bias = Bias(vds, bias.vsb, "given by the caller", bias.vsb_note)
    if vsb is not None:
        bias = Bias(bias.vds, vsb, bias.vds_note, "given by the caller")
    limits = Limits.from_amplifier(amp)

    devices = None
    if device is not None:
        devices = [d for d in amp.devices if d.instance == device]
        if not devices:
            raise ChartError(
                f"{amp.name} sizes no device called {device!r}; it sizes "
                f"{', '.join(d.instance for d in amp.devices)}"
            )
    return ranges_for(
        screen_amplifier(amp, bias=bias, limits=limits, lengths=lengths,
                         devices=devices),
        limits,
    )


def feasibility_report(
    amp: Amplifier, device: SizedDevice, curves: list[LengthCurve]
) -> list[str]:
    """Which lengths clear the amplifier's floors, and over what gm/ID span."""
    lines = [
        f"{amp.name} / {device.instance} ({device.model}), "
        f"device {amp.position(device)}: gm/ID window meeting the "
        f"{amp.kind} floors (S/A)"
    ]
    for curve in curves:
        if curve.window is None:
            lines.append(f"  L = {curve.label:<6} --")
        else:
            low, high = curve.window
            lines.append(f"  L = {curve.label:<6} {low:.2f} .. {high:.2f}")
    kept = sum(1 for c in curves if c.feasible)
    lines.append(f"  {kept} of {len(curves)} lengths usable")
    return lines


# ----------------------------------------------------------------------
# (3) the charts
# ----------------------------------------------------------------------
def _shades(name: str, count: int):
    """``count`` tints of one colour family, light to dark."""
    import matplotlib as mpl

    cmap = mpl.colormaps[name]
    if count == 1:
        return [cmap(SHADE_HI)]
    return [cmap(s) for s in np.linspace(SHADE_LO, SHADE_HI, count)]


def _include(axis, value: float | None) -> None:
    """Widen a log axis so *value* sits inside it, with a little headroom.

    A floor drawn off the edge of the frame is worse than no floor at all, and
    for a comfortably-met spec -- cs_amp's 10 dB is Av0 = 3.2, far below every
    curve -- that is exactly where it would land.
    """
    if value is None or value <= 0:
        return
    low, high = axis.get_ylim()
    if value < low:
        axis.set_ylim(value / 1.6, high)
    elif value > high:
        axis.set_ylim(low, value * 1.6)


def chart_path(amp: Amplifier, device: SizedDevice, kind: str) -> Path:
    """``<PLOT_DIR>/<amplifier>_<chart>.png``.

    The chart characterises the amplifier, so the amplifier names the file.
    Only an amplifier that sizes more than one device carries the instance as
    well -- without it those charts would overwrite each other.
    """
    stem = amp.name if len(amp.devices) == 1 else f"{amp.name}_{device.instance}"
    return get_config().resolve(PLOT_DIR) / f"{stem}_{kind}.png"


def plot_chart(
    amp: Amplifier,
    device: SizedDevice,
    curves: list[LengthCurve],
    *,
    kind: str,
    bias: Bias,
    limits: Limits,
    out_path: Path | None = None,
    show: bool = False,
) -> Path:
    """Draw one chart -- ``curves``, ``limits`` or ``feasible`` -- for one of
    the amplifier's sized devices.

    All three share the same axes and colour scheme; ``kind`` only decides
    whether the amplifier's spec floors are drawn and whether the lengths that
    miss them are drawn.
    """
    import matplotlib.pyplot as plt
    from matplotlib.legend_handler import HandlerTuple
    from matplotlib.lines import Line2D

    if kind not in CHARTS:
        raise ChartError(f"unknown chart {kind!r}; pick one of {list(CHARTS)}")
    show_limits = kind in ("limits", "feasible")
    drop_missing = kind in ("feasible", "segments")
    clip_to_floors = kind == "segments"

    config = get_config()
    use_style()

    if not curves:
        raise ChartError(
            f"{amp.name} / {device.instance} ({device.model}): "
            f"no usable data at this bias"
        )
    drawn = {i for i, c in enumerate(curves) if c.feasible or not drop_missing}
    if not drawn:
        raise InfeasibleError(
            f"{amp.name} / {device.instance} ({device.model}): no channel "
            f"length clears {limits.summary()} anywhere in "
            f"gm/ID {GMID_MIN:g}..{GMID_MAX:g} S/A"
        )

    # Shades span the full set of lengths, so a length keeps the same colour on
    # all three charts even when the feasible one leaves some of them out.
    av_shades = _shades(AV0_CMAP, len(curves))
    ft_shades = _shades(FT_CMAP, len(curves))

    fig, ax_av = plt.subplots(figsize=(7.4, 4.8))
    ax_ft = ax_av.twinx()
    for axis in (ax_av, ax_ft):
        axis.set_yscale("log")
    ax_ft.grid(False)  # one grid only; two log grids on top of each other is soup

    for i in sorted(drawn):
        curve = curves[i]
        av0, ft = curve.above(limits) if clip_to_floors else (curve.av0, curve.ft)
        ax_av.plot(curve.gmid, av0, color=av_shades[i], linewidth=1.5,
                   solid_capstyle="round")
        ax_ft.plot(curve.gmid, ft, color=ft_shades[i], linewidth=1.5,
                   linestyle="--", dash_capstyle="round")

    av_base, ft_base = av_shades[-1], ft_shades[-1]
    ax_av.set_xlabel(r"$g_m/I_D$   (S/A)")
    ax_av.set_ylabel(r"intrinsic gain   $A_{v0} = g_m/g_{ds}$   (V/V)", color=av_base)
    ax_ft.set_ylabel(r"transit frequency   $f_T = g_m/2\pi C_{gg}$   (GHz)",
                     color=ft_base)
    ax_av.tick_params(axis="y", which="both", colors=av_base)
    ax_ft.tick_params(axis="y", which="both", colors=ft_base)
    ax_av.spines["left"].set_color(av_base)
    ax_ft.spines["right"].set_color(ft_base)
    ax_av.set_xlim(GMID_MIN, GMID_MAX)
    # The amplifier leads the title: the device named after it is one of its
    # parts, and the chart is one view of sizing the whole circuit.
    note = _chart_note(kind, limits)
    ax_av.set_title(
        f"{amp.name}  --  {device.instance} ({device.model}), "
        f"sized device {amp.position(device)}"
        + (f"  --  {note}" if note else "")
        + f"\nVDS = {bias.vds:.2f} V,  VSB = {bias.vsb:.2f} V,  "
        f"{LUT_DIR}/{device.table.name}",
        fontsize=9,
    )

    floors: list[Line2D] = []
    if show_limits:
        # Each floor belongs to its own axis, so each is drawn on that axis --
        # the twin pair share an x but nothing else.
        _include(ax_av, limits.av0_min)
        _include(ax_ft, limits.ft_min_ghz)
        if limits.ft_min_ghz is not None:
            ax_ft.axhline(limits.ft_min_ghz, color=FT_LIMIT_COLOUR, linewidth=1.6,
                          linestyle=LIMIT_DASH, zorder=4)
            floors.append(Line2D(
                [], [], color=FT_LIMIT_COLOUR, linewidth=1.6, linestyle=LIMIT_DASH,
                label=rf"$f_T \geq$ {limits.ft_min_ghz:.4g} GHz "
                      rf"({FT_OVER_GBW:g}$\times$ {amp.kind} GBW)",
            ))
        if limits.av0_min is not None:
            ax_av.axhline(limits.av0_min, color=AV0_LIMIT_COLOUR, linewidth=1.6,
                          linestyle=LIMIT_DASH, zorder=4)
            floors.append(Line2D(
                [], [], color=AV0_LIMIT_COLOUR, linewidth=1.6, linestyle=LIMIT_DASH,
                label=rf"$A_{{v0}} \geq$ {limits.av0_min:.4g} "
                      rf"({amp.kind} gain {limits.gain_db:g} dB)",
            ))

    quantities = [
        Line2D([], [], color=av_base, linewidth=1.8,
               label=r"$A_{v0} = g_m/g_{ds}$  (left)"),
        Line2D([], [], color=ft_base, linewidth=1.8, linestyle="--",
               label=r"$f_T = g_m/2\pi C_{gg}$  (right)"),
        *floors,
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
    # corner inside the frame is occupied by one family or the other. Anchored
    # in axes coordinates, clear of the right-hand tick labels and ylabel, and
    # pulled back into the canvas by savefig's tight bounding box.
    fig.subplots_adjust(right=0.78)
    legend = fig.legend(handles=quantities, loc="upper left",
                        bbox_to_anchor=(1.14, 1.0), bbox_transform=ax_ft.transAxes,
                        fontsize=8, frameon=True, borderaxespad=0.0)
    fig.add_artist(legend)
    lengths_legend = fig.legend(
        [handles for _, handles, _ in rows],
        [label for label, _, _ in rows],
        loc="upper left", bbox_to_anchor=(1.14, 1.0 - 0.085 * len(quantities)),
        bbox_transform=ax_ft.transAxes, fontsize=8,
        title=r"$L$  ($\mu$m)", title_fontsize=8, frameon=True,
        borderaxespad=0.0, handlelength=2.6,
        # every length the table carries gets a row, so a table swept at more
        # of them than fit beside the axes wraps into further columns
        ncol=1 + len(rows) // 18,
        handler_map={tuple: HandlerTuple(ndivide=None, pad=0.35)},
    )
    for text, (_, _, kept) in zip(lengths_legend.get_texts(), rows):
        if not kept:
            text.set_color("0.55")

    out_path = config.check_writable(  # lookup_tables/ stays read-only
        out_path if out_path is not None else chart_path(amp, device, kind)
    )
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=200, bbox_inches="tight")
    if show:
        plt.show()
    plt.close(fig)
    return out_path


# ----------------------------------------------------------------------
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("amplifier", nargs="?", default="cs_amp",
                        help="the circuit to chart: a folder under topologies/ "
                             "(default: cs_amp)")
    parser.add_argument("-L", "--lengths", type=float, nargs="+",
                        default=DEFAULT_LENGTHS,
                        help="channel lengths in um, snapped to the table's "
                             "grid (default: every L the table carries)")
    parser.add_argument("-c", "--chart", choices=("all", *CHARTS), default="all",
                        help="which chart to draw: curves (1), limits (2), "
                             "feasible (3), or all three (default)")
    parser.add_argument("-d", "--device", default=None,
                        help="chart only this instance of the amplifier "
                             "(default: every device the gm/ID flow sizes)")
    parser.add_argument("--vds", type=float, default=None,
                        help="drain-source bias (default: VDD_V/2 from config.yaml)")
    parser.add_argument("--vsb", type=float, default=None,
                        help="source-bulk bias (default: 0)")
    parser.add_argument("-o", "--out", type=Path, default=None,
                        help="output PNG; needs a single device and a single "
                             f"--chart (default: {PLOT_DIR}/"
                             "<amplifier>_<chart>.png)")
    parser.add_argument("--show", action="store_true", help="also open the figure")
    args = parser.parse_args(argv)

    charts = CHARTS if args.chart == "all" else (args.chart,)
    try:
        amp = read_amplifier(args.amplifier)
        devices = amp.devices
        if args.device is not None:
            devices = [d for d in amp.devices if d.instance == args.device]
            if not devices:
                raise ChartError(
                    f"{amp.name} sizes no device called {args.device!r}; it "
                    f"sizes {', '.join(d.instance for d in amp.devices)}"
                )

        bias = default_bias(amp)
        if args.vds is not None:
            bias = Bias(args.vds, bias.vsb, "given on the command line", bias.vsb_note)
        if args.vsb is not None:
            bias = Bias(bias.vds, args.vsb, bias.vds_note, "given on the command line")
        limits = Limits.from_amplifier(amp)

        print(amp.describe(bias))
        print()
        if args.out is not None and len(devices) * len(charts) > 1:
            raise ChartError(
                f"--out names one file but this run would write "
                f"{len(devices) * len(charts)}: "
                f"{len(devices)} x {len(charts)} (devices x charts). "
                f"Narrow it with --device and --chart, or drop --out to write "
                f"them all under {PLOT_DIR}/"
            )
        if not limits.defined and {"feasible", "segments"} & set(charts):
            print(f"note: {amp.name} declares no gain_db or gbw_mhz spec, so "
                  "there is nothing to screen or cut on and the feasible and "
                  "segments charts repeat the curves one\n")

        results: list[tuple[SizedDevice, list[LengthCurve]]] = []
        for device in devices:
            lut = Lookup(str(device.table))
            curves = sweep_device(lut, snap_lengths(lut, args.lengths), bias, limits)
            results.append((device, curves))
            if limits.defined:
                print("\n".join(feasibility_report(amp, device, curves)))
            for kind in charts:
                try:
                    path = plot_chart(amp, device, curves, kind=kind, bias=bias,
                                      limits=limits, out_path=args.out,
                                      show=args.show)
                except InfeasibleError as exc:
                    print(f"skipped {kind}: {exc}")
                    continue
                print(f"wrote {path}")
            print()

        # What feasible_ranges() hands a caller, shown so the CLI and the
        # API can never drift apart.
        ranges = ranges_for(results, limits)
        print(f"{amp.name}: {len(ranges)} feasible design point"
              f"{'' if len(ranges) == 1 else 's'} "
              f"-- feasible_ranges({amp.name!r}) returns these")
        for entry in ranges:
            print(f"  {entry}")
    except (ChartError, ConnectorError, ReadOnlyPathError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
