"""gm/ID forward pass for cs_amp: (gm/ID, L) in, gain and GBW out.

Reports what a choice gives; it does not read the circuit's specs. The command
line names its two inputs after the circuit's own ``vars``. See ../README.md.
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


@dataclass(frozen=True)
class Operating:
    """What one (gm/ID, L) choice gives, and what it costs."""

    gmid: float
    length_um: float
    gain_db: float
    gbw_mhz: float
    av0: float
    gm_s: float
    id_a: float
    w_um: float
    vgs_v: float

    def __str__(self) -> str:
        return (f"gm/ID {self.gmid:g} S/A, L {self.length_um:g} um\n"
                f"  gain_db   {self.gain_db:8.2f} dB\n"
                f"  gbw_mhz   {self.gbw_mhz:8.2f} MHz\n"
                f"  Av0       {self.av0:8.2f} V/V\n"
                f"  gm        {self.gm_s * 1e3:8.3f} mS\n"
                f"  ID        {self.id_a * 1e6:8.1f} uA\n"
                f"  W         {self.w_um:8.3f} um\n"
                f"  VGS       {self.vgs_v:8.4f} V")


def bias_current(folder) -> float:
    """The drain current: the ``value`` on the circuit's own current source."""
    schematic = Schematic(folder / f"{DESIGN}.sch")
    sources = [i for i in schematic.instances
               if not i.is_device and i.get("value") is not None]
    if len(sources) != 1:
        raise SizingError(
            f"{DESIGN}.sch has {len(sources)} bias sources "
            f"({', '.join(i.name for i in sources) or 'none'}); "
            f"give the drain current with --id"
        )
    current = si_float(sources[0].get("value"))
    if current is None or current <= 0:
        raise SizingError(
            f"{sources[0].name} has a non-numeric value "
            f"{sources[0].get('value')!r}; give the drain current with --id"
        )
    return current


def main(
    gmid: float,
    length: float,
    *,
    drain_current: float | None = None,
    vds: float | None = None,
    vsb: float | None = None,
) -> Operating:
    """Gain and gain-bandwidth for one (gm/ID, L) choice."""
    length = check_lengths([length])[0]
    specs = read_specs(vds, vsb)
    device = specs.devices[0]

    folder = get_config().input_dir / DESIGN
    current = bias_current(folder) if drain_current is None else float(drain_current)
    if current <= 0:
        raise SizingError(f"drain current must be positive, got {current:g} A")

    load_f = si_float(TopologyConfig.load(folder / "config.yaml").conditions.get("CL_F"))
    if not load_f:
        raise SizingError(f"{DESIGN}: conditions have no numeric CL_F")

    lut = Lookup(str(device.table))
    where = dict(VDS=specs.vds, VSB=device.vsb, L=length)
    av0 = float(np.asarray(lut.lookup("GM_GDS", GM_ID=gmid, **where), dtype=float))
    id_w = float(np.asarray(lut.lookup("ID_W", GM_ID=gmid, **where), dtype=float))
    vgs = float(np.asarray(lut.lookupVGS(GM_ID=gmid, **where), dtype=float))
    if not (math.isfinite(av0) and av0 > 0 and math.isfinite(id_w) and id_w > 0):
        raise SizingError(
            f"the table has no usable answer at gm/ID = {gmid:g} S/A, "
            f"L = {length:g} um, VDS = {specs.vds:g} V, VSB = {device.vsb:g} V"
        )

    gm = gmid * current
    gain_db = 20.0 * math.log10(av0)   # ideal load: the stage gain is Av0
    gbw_mhz = gm / (2.0 * math.pi * load_f) / 1e6

    return Operating(
        gmid=float(gmid), length_um=length,
        gain_db=round(gain_db, 4), gbw_mhz=round(gbw_mhz, 4),
        av0=round(av0, 4), gm_s=round(gm, 9),
        id_a=round(current, 12), w_um=round(current / id_w, 4),
        vgs_v=round(vgs, 4),
    )


def _cli(argv: list[str] | None = None) -> int:
    # The two flags carry the circuit's own variable names, so the command line
    # speaks the same vocabulary as config.yaml and the inverse script's rows.
    try:
        device = read_specs().devices[0]
        gmid_flag = device.gmid_var or "gmid"
        length_flag = device.length_var or "length"
    except (SizingError, ConnectorError):
        gmid_flag, length_flag = "gmid", "length"  # main() reports why below

    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(f"--{gmid_flag}", dest="gmid", type=float, required=True,
                        metavar=gmid_flag.upper(),
                        help="transconductance efficiency, S/A")
    parser.add_argument(f"--{length_flag}", dest="length", type=float, required=True,
                        metavar=length_flag.upper(),
                        help="channel length, um, from: "
                             + ", ".join(format(g, "g") for g in DEFAULT_LENGTHS))
    parser.add_argument("--id", dest="drain_current", type=float, default=None,
                        help="drain current, A (default: the circuit's own "
                             "current source)")
    parser.add_argument("--vds", type=float, default=None,
                        help=f"drain-source bias, V (default: {DEFAULT_VDS:g})")
    parser.add_argument("--vsb", type=float, default=None,
                        help=f"source-bulk bias, V (default: {DEFAULT_VSB:g}, "
                             "and 0 for a source-tied bulk whatever is asked)")
    args = parser.parse_args(argv)

    try:
        print(main(args.gmid, args.length, drain_current=args.drain_current,
                   vds=args.vds, vsb=args.vsb))
    except (SizingError, ConnectorError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
