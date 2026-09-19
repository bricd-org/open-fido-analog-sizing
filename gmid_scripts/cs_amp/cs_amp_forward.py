"""gm/ID forward pass for cs_amp: (gm/ID, L, ID) in, gain, GBW and power out.

Reports what a choice gives; it does not read the circuit's specs. The command
line names its three inputs after the circuit's own ``vars``. See ../README.md.
"""

from __future__ import annotations

import argparse
import math
import re
import sys
from dataclasses import dataclass

import numpy as np
from pygmid import Lookup

from analog_sizing.config import get_config
from analog_sizing.connector import ConnectorError, TopologyConfig
from analog_sizing.schematic import Schematic

from cs_amp_inverse import (
    DEFAULT_LENGTHS, DEFAULT_VDS, DEFAULT_VSB, DESIGN,
    SizingError, check_lengths, read_specs,
)

_SI = {"a": 1e-18, "f": 1e-15, "p": 1e-12, "n": 1e-9, "u": 1e-6,
       "m": 1e-3, "k": 1e3, "g": 1e9, "t": 1e12}
_NUMBER = re.compile(r"([+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?)\s*([a-z]*)")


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


def si_arg(text: str) -> float:
    """``si_float`` as an argparse type, so ``--ib1 100u`` reads like the .sch."""
    value = si_float(text)
    if value is None:
        raise argparse.ArgumentTypeError(f"{text!r} is not a number")
    return value


@dataclass(frozen=True)
class Operating:
    """What one (gm/ID, L, ID) choice gives, and what it costs."""

    gmid: float
    length_um: float
    id_a: float
    gain_db: float
    gbw_mhz: float
    power_uw: float
    av0: float
    gm_s: float
    w_um: float
    vgs_v: float
    #: the circuit's own names for the three inputs, from config.yaml's vars
    gmid_var: str | None = None
    length_var: str | None = None
    current_var: str | None = None

    def __str__(self) -> str:
        return (f"{self.gmid_var or 'gm/ID'} {self.gmid:g} S/A, "
                f"{self.length_var or 'L'} {self.length_um:g} um, "
                f"{self.current_var or 'ID'} {self.id_a * 1e6:g} uA\n"
                f"  gain_db   {self.gain_db:8.2f} dB\n"
                f"  gbw_mhz   {self.gbw_mhz:8.2f} MHz\n"
                f"  power_uw  {self.power_uw:8.2f} uW\n"
                f"  Av0       {self.av0:8.2f} V/V\n"
                f"  gm        {self.gm_s * 1e3:8.3f} mS\n"
                f"  W         {self.w_um:8.3f} um\n"
                f"  VGS       {self.vgs_v:8.4f} V")


@dataclass(frozen=True)
class Bias:
    """The drain current: which source sets it, and which var turns it."""

    instance: str
    var: str | None
    drawn_a: float

    @property
    def name(self) -> str:
        """What to call the current, on the command line and in errors."""
        return self.var or "id"


def read_bias(folder, topology: TopologyConfig) -> Bias:
    """The circuit's current source, named by the var that drives it.

    A current-source load sets the drain current directly, so ID is a variable
    of the circuit exactly as L and gm/ID are: ``config.yaml`` names it, and
    the ``value`` drawn on the source is only its default.
    """
    schematic = Schematic(folder / f"{DESIGN}.sch")
    sources = {i.name: i for i in schematic.instances
               if not i.is_device and i.get("value") is not None}

    driving = topology.vars_driving("value")
    for instance, var in driving.items():
        if instance not in sources:
            raise SizingError(
                f"{DESIGN}: var {var!r} drives {instance}.value, but "
                f"{DESIGN}.sch has no bias source {instance!r}"
            )
    if len(driving) > 1:
        raise SizingError(
            f"{DESIGN}: vars drive {len(driving)} bias sources "
            f"({', '.join(sorted(driving))}); the forward pass sizes one stage"
        )

    if driving:
        instance, var = next(iter(driving.items()))
    elif len(sources) == 1:
        instance, var = next(iter(sources)), None
    else:
        raise SizingError(
            f"{DESIGN}.sch has {len(sources)} bias sources "
            f"({', '.join(sorted(sources)) or 'none'}) and config.yaml names "
            f"none of them in vars; give the drain current with --id"
        )

    drawn = si_float(sources[instance].get("value"))
    if drawn is None or drawn <= 0:
        raise SizingError(
            f"{instance} has a non-numeric value "
            f"{sources[instance].get('value')!r}; "
            f"give the drain current with --{var or 'id'}"
        )
    return Bias(instance, var, drawn)


def main(
    gmid: float,
    length: float,
    *,
    current: float | None = None,
    vds: float | None = None,
    vsb: float | None = None,
) -> Operating:
    """Gain, gain-bandwidth and power for one (gm/ID, L, ID) choice."""
    length = check_lengths([length])[0]
    specs = read_specs(vds, vsb)
    device = specs.devices[0]

    folder = get_config().input_dir / DESIGN
    topology = TopologyConfig.load(folder / "config.yaml")
    bias = read_bias(folder, topology)
    current = bias.drawn_a if current is None else float(current)
    if not (math.isfinite(current) and current > 0):
        raise SizingError(
            f"{bias.name} must be a positive current, got {current:g} A"
        )

    load_f = si_float(topology.conditions.get("CL_F"))
    vdd = si_float(topology.conditions.get("VDD_V"))
    if not load_f:
        raise SizingError(f"{DESIGN}: conditions have no numeric CL_F")
    if not vdd:
        raise SizingError(f"{DESIGN}: conditions have no numeric VDD_V")

    lut = Lookup(str(device.table))
    where = dict(VDS=specs.vds, VSB=device.vsb, L=length)
    av0 = float(np.asarray(lut.lookup("GM_GDS", GM_ID=gmid, **where), dtype=float))
    id_w = float(np.asarray(lut.lookup("ID_W", GM_ID=gmid, **where), dtype=float))
    vgs = float(np.asarray(lut.lookupVGS(GM_ID=gmid, **where), dtype=float))
    gm_cdd = float(np.asarray(lut.lookup("GM_CDD", GM_ID=gmid, **where), dtype=float))
    if not (math.isfinite(av0) and av0 > 0 and math.isfinite(id_w) and id_w > 0):
        raise SizingError(
            f"the table has no usable answer at gm/ID = {gmid:g} S/A, "
            f"L = {length:g} um, VDS = {specs.vds:g} V, VSB = {device.vsb:g} V"
        )

    gm = gmid * current
    gain_db = 20.0 * math.log10(av0)   # ideal load: the stage gain is Av0
    load_self = gm / gm_cdd            # the device's own drain capacitance
    gbw_mhz = gm / (2.0 * math.pi * (load_f + load_self)) / 1e6
    power_uw = vdd * current * 1e6     # the source draws ID off the supply

    return Operating(
        gmid=float(gmid), length_um=length, id_a=round(current, 12),
        gain_db=round(gain_db, 4), gbw_mhz=round(gbw_mhz, 4),
        power_uw=round(power_uw, 4),
        av0=round(av0, 4), gm_s=round(gm, 9),
        w_um=round(current / id_w, 4), vgs_v=round(vgs, 4),
        gmid_var=device.gmid_var, length_var=device.length_var,
        current_var=bias.var,
    )


def _cli(argv: list[str] | None = None) -> int:
    # The flags carry the circuit's own variable names, so the command line
    # speaks the same vocabulary as config.yaml and the inverse script's rows.
    gmid_flag, length_flag, current_flag = "gmid", "length", "id"
    try:
        device = read_specs().devices[0]
        folder = get_config().input_dir / DESIGN
        bias = read_bias(folder, TopologyConfig.load(folder / "config.yaml"))
        gmid_flag = device.gmid_var or gmid_flag
        length_flag = device.length_var or length_flag
        current_flag = bias.name
    except (SizingError, ConnectorError):
        pass  # keep the generic names; main() reports why below

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(f"--{gmid_flag}", dest="gmid", type=float, required=True,
                        metavar=gmid_flag.upper(),
                        help="transconductance efficiency, S/A")
    parser.add_argument(f"--{length_flag}", dest="length", type=float, required=True,
                        metavar=length_flag.upper(),
                        help="channel length, um, from: "
                             + ", ".join(format(g, "g") for g in DEFAULT_LENGTHS))
    parser.add_argument(f"--{current_flag}", dest="current", type=si_arg,
                        required=True, metavar=current_flag.upper(),
                        help="drain current, A, SPICE notation allowed")
    parser.add_argument("--vds", type=float, default=None,
                        help=f"drain-source bias, V (default: {DEFAULT_VDS:g})")
    parser.add_argument("--vsb", type=float, default=None,
                        help=f"source-bulk bias, V (default: {DEFAULT_VSB:g}, "
                             "and 0 for a source-tied bulk whatever is asked)")
    args = parser.parse_args(argv)

    try:
        print(main(args.gmid, args.length, current=args.current,
                   vds=args.vds, vsb=args.vsb))
    except (SizingError, ConnectorError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
