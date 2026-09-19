"""gm/ID screening for cs_amp: specs in, feasible variable ranges out.

One row per channel length, carrying the gm/ID and drain-current spans that
length allows. Screens ``topologies/cs_amp/`` and only that. See ../README.md.
"""

from __future__ import annotations

import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from pygmid import Lookup

from analog_sizing.config import get_config
from analog_sizing.connector import ConnectorError, TopologyConfig
from analog_sizing.schematic import Schematic

DESIGN = "cs_amp"
LUT_DIR = "lookup_tables/sky130_lookup"

GMID_MIN, GMID_MAX, GMID_POINTS = 3.0, 23.0, 120
DEFAULT_LENGTHS = [0.15, 0.16, 0.17, 0.18, 0.19, 0.2, 0.3, 0.4,
                   0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 2.0, 3.0]
DEFAULT_VDS, VDS_MIN, VDS_MAX = 0.9, 0.0, 1.8
DEFAULT_VSB, VSB_MIN, VSB_MAX = 0.0, 0.0, 0.4
FT_OVER_GBW = 10.0

#: Source and bulk pin offsets from the PDK symbols, per device type.
PIN_OFFSETS = {
    "nfet_01v8":     {"S": (20.0, 30.0), "B": (20.0, 0.0)},
    "nfet_01v8_lvt": {"S": (20.0, 30.0), "B": (20.0, 0.0)},
    "pfet_01v8":     {"S": (20.0, -30.0), "B": (20.0, 0.0)},
    "pfet_01v8_lvt": {"S": (20.0, -30.0), "B": (20.0, 0.0)},
}

_WIRE = re.compile(r"^N\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+\{lab=([^}]*)\}", re.M)
_PLACED = re.compile(
    r"^C \{[^}]*?([\w]+)\.sym\}\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+\{name=(\w+)", re.M
)


_SI = {"a": 1e-18, "f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6,
       "m": 1e-3, "k": 1e3, "g": 1e9, "t": 1e12}
_NUMBER = re.compile(r"([+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?)\s*([a-z]*)")


class SizingError(RuntimeError):
    """The circuit or the tables make the screen impossible."""


def si_float(value: object) -> float | None:
    """``"1p"`` -> ``1e-12``; ``None`` when not a number."""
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
    return base * _SI.get(suffix[:1], 1.0)


@dataclass(frozen=True)
class Device:
    """A transistor the gm/ID flow sizes, and the vars that reach it."""

    instance: str
    model: str
    table: Path
    length_var: str | None
    gmid_var: str | None
    vsb: float = DEFAULT_VSB
    source_bulk_tied: bool = True


@dataclass(frozen=True)
class Specs:
    """What ``config.yaml`` asks for: the devices, the floors, the bias."""

    devices: list[Device]
    av0_min: float | None
    ft_min_ghz: float | None
    gain_db: float | None
    gbw_mhz: float | None
    vds: float
    vsb: float
    #: The most drain current the power budget allows, in amps.
    current_max_a: float | None = None
    power_uw: float | None = None
    #: Conditions the current calculation needs, in SI units.
    vdd: float | None = None
    cl_f: float | None = None
    current_var: str | None = None

    def summary(self) -> str:
        floors = []
        if self.av0_min is not None:
            floors.append(f"Av0 >= {self.av0_min:.4g} ({self.gain_db:g} dB)")
        if self.ft_min_ghz is not None:
            floors.append(f"fT >= {self.ft_min_ghz:.4g} GHz "
                          f"({FT_OVER_GBW:g} x {self.gbw_mhz:g} MHz)")
        if self.current_max_a is not None:
            floors.append(f"ID <= {self.current_max_a * 1e6:.4g} uA "
                          f"(P <= {self.power_uw:g} uW)")
        lines = [f"{DESIGN}: {' and '.join(floors) or 'no floors'}"
                 f"   at VDS = {self.vds:.2f} V"]
        for d in self.devices:
            why = "source and bulk tied" if d.source_bulk_tied else "bulk on its own net"
            lines.append(f"  {d.instance} ({d.model})  VSB = {d.vsb:.2f} V   [{why}]")
        return "\n".join(lines)


@dataclass(frozen=True)
class VarRange:
    """One feasible design point: a length and the gm/ID span that works."""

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
    vgs_lo: float
    vgs_hi: float
    #: Drain current the window implies, in amps.
    current_var: str | None = None
    current_lo_a: float | None = None
    current_hi_a: float | None = None

    @property
    def gmid(self) -> tuple[float, float]:
        return self.gmid_lo, self.gmid_hi

    @property
    def current(self) -> tuple[float, float] | None:
        """The drain current span, in amps -- what ``I0.value`` takes."""
        if self.current_lo_a is None or self.current_hi_a is None:
            return None
        return self.current_lo_a, self.current_hi_a

    def __str__(self) -> str:
        def span(lo: float, hi: float, digits: int, width: int = 0) -> str:
            """``[lo .. hi]``, padded on the outside so columns still line up."""
            return f"{f'[{lo:.{digits}f} .. {hi:.{digits}f}]':<{width}}"

        length = "{}={:g}".format(self.length_var or "L", self.length_um)
        current = ""
        if self.current is not None:
            # Amps on the way out, microamps on the way to a reader.
            current = (f"{(self.current_var or 'ID') + '_uA':<7} "
                       f"{span(self.current_lo_a * 1e6, self.current_hi_a * 1e6, 1, 18)}  ")
        return (f"{self.device:<4} {length:<12} "
                f"{self.gmid_var or 'gmid':<7} {span(self.gmid_lo, self.gmid_hi, 2, 16)}  "
                f"{current}"
                f"Av0 {span(self.av0_lo, self.av0_hi, 1, 16)}  "
                f"fT_GHz {span(self.ft_lo_ghz, self.ft_hi_ghz, 2, 16)}  "
                f"VGS_V {span(self.vgs_lo, self.vgs_hi, 3)}")


def source_bulk_tied(path: Path) -> dict[str, bool]:
    """Which devices have source and bulk on one net, read off the drawing."""
    text = path.read_text(encoding="utf-8")
    wires = [(float(a), float(b), float(c), float(d), lab.lstrip("#"))
             for a, b, c, d, lab in _WIRE.findall(text)]

    def net_at(x: float, y: float) -> str | None:
        for x1, y1, x2, y2, lab in wires:
            if (abs(x1 - x) < 1e-6 and abs(y1 - y) < 1e-6) or \
                    (abs(x2 - x) < 1e-6 and abs(y2 - y) < 1e-6):
                return lab
        return None

    tied: dict[str, bool] = {}
    for model, x, y, rot, flip, name in _PLACED.findall(text):
        if model not in PIN_OFFSETS:
            continue
        ox, oy, rot, flip = float(x), float(y), int(rot), int(flip)
        nets = {}
        for pin, (dx, dy) in PIN_OFFSETS[model].items():
            if flip:
                dx = -dx
            for _ in range(rot):
                dx, dy = -dy, dx
            nets[pin] = net_at(ox + dx, oy + dy)
        loose = [pin for pin, net in nets.items() if net is None]
        if loose:
            raise SizingError(
                f"{path.name}: no wire endpoint meets {name}'s "
                f"{'/'.join(sorted(loose))} pin, so its back bias cannot be "
                f"read off the drawing"
            )
        tied[name] = nets["S"] == nets["B"]
    return tied


def read_specs(vds: float | None = None, vsb: float | None = None) -> Specs:
    """Read ``topologies/cs_amp/config.yaml`` and its schematic."""
    config = get_config()
    folder = config.input_dir / DESIGN
    if not folder.is_dir():
        raise SizingError(f"no such topology: {folder}")

    topology = TopologyConfig.load(folder / "config.yaml")
    schematic = Schematic(folder / f"{DESIGN}.sch")
    lut_dir = config.resolve(LUT_DIR)

    vds = DEFAULT_VDS if vds is None else float(vds)
    if not VDS_MIN < vds < VDS_MAX:
        raise SizingError(
            f"VDS = {vds:g} V is outside the table's drain sweep "
            f"(between {VDS_MIN:g} and {VDS_MAX:g} V, neither end included)"
        )
    vsb = DEFAULT_VSB if vsb is None else float(vsb)
    if not VSB_MIN <= vsb <= VSB_MAX:
        raise SizingError(
            f"VSB = {vsb:g} V is outside the table's back-bias grid "
            f"({VSB_MIN:g} to {VSB_MAX:g} V)"
        )

    gmid_of = topology.vars_driving("gmid")
    length_of = topology.vars_driving("L")
    tied = source_bulk_tied(folder / f"{DESIGN}.sch")
    devices = []
    for instance in gmid_of or [d.name for d in schematic.devices]:
        model = schematic[instance].model if instance in schematic else None
        if not model:
            raise SizingError(f"{DESIGN}.sch has no sizable instance {instance!r}")
        table = lut_dir / f"{model}.mat"
        if not table.is_file():
            raise SizingError(f"no lookup table for model {model!r}: {table}")
        if instance not in tied:
            raise SizingError(
                f"no pin geometry for {instance}'s symbol ({model}); "
                f"add it to PIN_OFFSETS"
            )
        devices.append(Device(instance, model, table,
                              length_of.get(instance), gmid_of.get(instance),
                              0.0 if tied[instance] else vsb, tied[instance]))
    if not devices:
        raise SizingError(f"{DESIGN} names no device to size")

    gain_db = (topology.specs.get("gain_db") or {}).get("min")
    gbw_mhz = (topology.specs.get("gbw_mhz") or {}).get("min")

    vdd = si_float(topology.conditions.get("VDD_V"))
    cl_f = si_float(topology.conditions.get("CL_F"))

    # The power cap is a ceiling on the drain current. See ../README.md.
    power_uw = (topology.specs.get("power_uw") or {}).get("max")
    current_max_a = None
    if power_uw is not None:
        if not vdd or not cl_f:
            raise SizingError(
                f"{DESIGN} caps power at {power_uw} uW, but its conditions "
                f"give no numeric VDD_V and CL_F to turn that into a current"
            )
        current_max_a = float(power_uw) * 1e-6 / vdd

    return Specs(
        devices=devices,
        av0_min=None if gain_db is None else 10 ** (float(gain_db) / 20),
        ft_min_ghz=None if gbw_mhz is None else FT_OVER_GBW * float(gbw_mhz) / 1e3,
        gain_db=None if gain_db is None else float(gain_db),
        gbw_mhz=None if gbw_mhz is None else float(gbw_mhz),
        vds=vds,
        vsb=vsb,
        current_max_a=current_max_a,
        power_uw=None if power_uw is None else float(power_uw),
        vdd=vdd,
        cl_f=cl_f,
        current_var=next(iter(topology.vars_driving("value").values()), None),
    )


def check_lengths(lengths) -> list[float]:
    """Reject any length the PDK was not swept at. Order is the caller's."""
    values = [float(v) for v in lengths]
    stray = [v for v in values
             if not any(abs(g - v) < 1e-9 for g in DEFAULT_LENGTHS)]
    if stray:
        raise SizingError(
            f"not a swept length: {', '.join(format(v, 'g') for v in stray)} um; "
            f"sky130A holds {', '.join(format(g, 'g') for g in DEFAULT_LENGTHS)}"
        )
    return values


def implied_current(gmid: np.ndarray, ft_ghz: np.ndarray, gm_cdd: np.ndarray,
                    cl_f: float | None) -> np.ndarray | None:
    """The drain current each point needs, in amps, or ``None``.

    NaN once GBW reaches the device's own ``f_dd``. See ../README.md.
    """
    if not cl_f:
        return None
    gbw = ft_ghz * 1e9 / FT_OVER_GBW
    with np.errstate(invalid="ignore", divide="ignore"):
        headroom = 1.0 - 2 * np.pi * gbw / gm_cdd     # 1 - GBW/f_dd
        gm = np.where(headroom > 0, 2 * np.pi * gbw * cl_f / headroom, np.nan)
        return gm / gmid


def feasible_range(lut: Lookup, device: Device, length: float,
                   gmid: np.ndarray, specs: Specs):
    """``(gm/ID, Av0, fT, VGS, ID)`` where every constraint holds, or ``None``."""
    try:
        av0 = np.asarray(lut.lookup("GM_GDS", GM_ID=gmid, VDS=specs.vds,
                                    VSB=device.vsb, L=length), dtype=float)
        ft_w = np.asarray(lut.lookup("GM_CGG", GM_ID=gmid, VDS=specs.vds,
                                     VSB=device.vsb, L=length), dtype=float)
        vgs = np.asarray(lut.lookupVGS(GM_ID=gmid, VDS=specs.vds,
                                       VSB=device.vsb, L=length), dtype=float)
        gm_cdd = np.asarray(lut.lookup("GM_CDD", GM_ID=gmid, VDS=specs.vds,
                                       VSB=device.vsb, L=length), dtype=float)
    except ValueError:
        return None
    if not (av0.shape == ft_w.shape == vgs.shape == gm_cdd.shape == gmid.shape):
        return None

    ft = ft_w / (2 * np.pi) / 1e9  # gm/Cgg is omega_T
    current = implied_current(gmid, ft, gm_cdd, specs.cl_f)
    with np.errstate(invalid="ignore"):
        ok = np.isfinite(av0) & np.isfinite(ft) & (av0 > 0) & (ft > 0)
        if specs.av0_min is not None:
            ok &= av0 >= specs.av0_min
        if specs.ft_min_ghz is not None:
            ok &= ft >= specs.ft_min_ghz
        if current is not None:
            ok &= np.isfinite(current)   # a point past its own f_dd
            if specs.current_max_a is not None:
                ok &= current <= specs.current_max_a
    if not ok.any():
        return None
    return (gmid[ok], av0[ok], ft[ok], vgs[ok],
            None if current is None else current[ok])


def current_range(current: np.ndarray | None,
                  specs: Specs) -> tuple[float, float] | None:
    """The span of drain currents the kept points imply, in amps."""
    if current is None or not current.size:
        return None
    hi = (float(current.max()) if specs.current_max_a is None
          else specs.current_max_a)
    return float(current.min()), hi


def main(
    *,
    lengths: list[float] = DEFAULT_LENGTHS,
    vds: float | None = None,
    vsb: float | None = None,
    verbose: bool = False,
) -> list[VarRange]:
    """Feasible gm/ID range per channel length. Empty means none survive."""
    lengths = check_lengths(lengths)
    specs = read_specs(vds, vsb)
    if verbose:
        print(specs.summary())

    def r(value, digits=4) -> float:
        return float(round(float(value), digits))

    gmid = np.linspace(GMID_MIN, GMID_MAX, GMID_POINTS)
    out: list[VarRange] = []
    for device in specs.devices:
        lut = Lookup(str(device.table))
        for length in lengths:
            kept = feasible_range(lut, device, length, gmid, specs)
            if kept is None:
                continue
            g, av0, ft, vgs, id_a = kept
            current = current_range(id_a, specs)
            out.append(VarRange(
                device=device.instance, model=device.model,
                length_var=device.length_var, gmid_var=device.gmid_var,
                length_um=r(length),
                gmid_lo=r(g.min()), gmid_hi=r(g.max()),
                av0_lo=r(av0.min()), av0_hi=r(av0.max()),
                ft_lo_ghz=r(ft.min()), ft_hi_ghz=r(ft.max()),
                vgs_lo=r(vgs.min()), vgs_hi=r(vgs.max()),
                current_var=specs.current_var,
                # amps: far finer rounding than the 4 places the rest use
                current_lo_a=None if current is None else r(current[0], 12),
                current_hi_a=None if current is None else r(current[1], 12),
            ))
    return out


def _cli(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("-L", "--lengths", type=float, nargs="+",
                        default=DEFAULT_LENGTHS, metavar="L",
                        help="channel lengths, um, from: "
                             + ", ".join(format(g, "g") for g in DEFAULT_LENGTHS))
    parser.add_argument("--vds", type=float, default=None,
                        help=f"drain-source bias, V, between {VDS_MIN:g} and "
                             f"{VDS_MAX:g} exclusive (default: {DEFAULT_VDS:g})")
    parser.add_argument("--vsb", type=float, default=None,
                        help=f"source-bulk bias, V, {VSB_MIN:g} to {VSB_MAX:g} "
                             f"(default: {DEFAULT_VSB:g})")
    parser.add_argument("-q", "--quiet", action="store_true",
                        help="print only the ranges")
    args = parser.parse_args(argv)

    try:
        ranges = main(lengths=args.lengths, vds=args.vds, vsb=args.vsb,
                      verbose=not args.quiet)
    except (SizingError, ConnectorError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    if not args.quiet:
        print(f"{len(ranges)} of {len(args.lengths)} lengths feasible")
    for entry in ranges:
        print(f"  {entry}")
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
