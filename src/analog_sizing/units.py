"""The project's default units for design measurements.

Every measurement carries its unit **in its own name** -- `gbw_mhz`, `power_uw`,
`vnoise_nv_rthz`. A testbench echoes the number already in that unit, so the
value in the ngspice log, in `measurements.json`, in a `config.yaml` spec and on
a plot axis are all the same number. Nothing is silently rescaled anywhere.

This module is the registry that says what those names mean: the symbol to print,
and the factor that converts to SI when a calculation needs it.

Defaults for this project:

===========================  ==================  ====================
quantity                     unit                key suffix
===========================  ==================  ====================
gain, CMRR, PSRR             dB                  ``_db``
gain-bandwidth product       MHz                 ``_mhz``
power                        microwatt           ``_uw``
voltage noise density        nV/sqrt(Hz)         ``_nv_rthz``
current noise density        pA/sqrt(Hz)         ``_pa_rthz``
===========================  ==================  ====================
"""

from __future__ import annotations

from dataclasses import dataclass

__all__ = [
    "Unit",
    "UNITS",
    "SUFFIX_UNITS",
    "unit_for",
    "format_value",
    "axis_label",
    "to_si",
    "from_si",
]


@dataclass(frozen=True)
class Unit:
    """A display unit, and how it relates to SI."""

    symbol: str
    #: multiply a value in this unit by this to get SI
    si_scale: float = 1.0
    #: the SI unit it scales to (empty for dimensionless/logarithmic units)
    si_symbol: str = ""
    #: what the quantity is called on a plot axis
    quantity: str = ""

    def to_si(self, value: float) -> float:
        return value * self.si_scale

    def from_si(self, value: float) -> float:
        return value / self.si_scale


#: Unit by key suffix, so a new measurement gets its unit for free as long as it
#: is named by the convention. Matched longest-suffix-first.
SUFFIX_UNITS: dict[str, Unit] = {
    "db": Unit("dB", 1.0, "", "level"),
    "deg": Unit("deg", 1.0, "deg", "phase"),
    "mhz": Unit("MHz", 1e6, "Hz", "frequency"),
    "khz": Unit("kHz", 1e3, "Hz", "frequency"),
    "hz": Unit("Hz", 1.0, "Hz", "frequency"),
    "uw": Unit("uW", 1e-6, "W", "power"),
    "mw": Unit("mW", 1e-3, "W", "power"),
    "nv_rthz": Unit("nV/sqrt(Hz)", 1e-9, "V/sqrt(Hz)", "voltage noise density"),
    "pa_rthz": Unit("pA/sqrt(Hz)", 1e-12, "A/sqrt(Hz)", "current noise density"),
    "uv_rms": Unit("uVrms", 1e-6, "V", "integrated noise"),
    "v_per_us": Unit("V/us", 1e6, "V/s", "slew rate"),
    "ua": Unit("uA", 1e-6, "A", "current"),
    "ma": Unit("mA", 1e-3, "A", "current"),
    "v": Unit("V", 1.0, "V", "voltage"),
    "mv": Unit("mV", 1e-3, "V", "voltage"),
    "f": Unit("F", 1.0, "F", "capacitance"),
    "pf": Unit("pF", 1e-12, "F", "capacitance"),
    "um2": Unit("um^2", 1e-12, "m^2", "area"),
    "um": Unit("um", 1e-6, "m", "length"),
}

#: Units for specific measurement keys, where the name alone is not enough or a
#: better plot label is wanted. Takes precedence over the suffix table.
UNITS: dict[str, Unit] = {
    "gain_db": Unit("dB", 1.0, "", "open-loop gain"),
    "cmrr_db": Unit("dB", 1.0, "", "CMRR"),
    "psrr_db": Unit("dB", 1.0, "", "PSRR"),
    # For a fully differential stage the classical figures divide by a
    # conversion that is zero by symmetry in a matched netlist. These divide by
    # the common-mode response instead, which does depend on the devices.
    "cmrr_cm_db": Unit("dB", 1.0, "", "CMRR (common-mode referred)"),
    "psrr_cm_db": Unit("dB", 1.0, "", "PSRR (common-mode referred)"),
    "gbw_mhz": Unit("MHz", 1e6, "Hz", "gain-bandwidth product"),
    "bw_mhz": Unit("MHz", 1e6, "Hz", "bandwidth"),
    "pm_deg": Unit("deg", 1.0, "deg", "phase margin"),
    "power_uw": Unit("uW", 1e-6, "W", "supply power"),
    "isup_ua": Unit("uA", 1e-6, "A", "supply current"),
    "vout_v": Unit("V", 1.0, "V", "output operating point"),
    "vout_cm_v": Unit("V", 1.0, "V", "output common-mode level"),
    "vout_diff_v": Unit("V", 1.0, "V", "output differential offset"),
    "vswing_v": Unit("V", 1.0, "V", "output differential swing"),
    "area_um2": Unit("um^2", 1e-12, "m^2", "active area"),
    "vnoise_nv_rthz": Unit("nV/sqrt(Hz)", 1e-9, "V/sqrt(Hz)",
                           "input-referred voltage noise density"),
    "inoise_pa_rthz": Unit("pA/sqrt(Hz)", 1e-12, "A/sqrt(Hz)",
                           "input-referred current noise density"),
    "vnoise_rms_uv_rms": Unit("uVrms", 1e-6, "V", "integrated input noise"),
    "sr_v_per_us": Unit("V/us", 1e6, "V/s", "slew rate"),
}


def unit_for(key: str) -> Unit | None:
    """The unit a measurement key is expressed in, or ``None`` if unknown."""
    if key in UNITS:
        return UNITS[key]
    lowered = key.lower()
    for suffix in sorted(SUFFIX_UNITS, key=len, reverse=True):
        if lowered.endswith("_" + suffix):
            return SUFFIX_UNITS[suffix]
    return None


def format_value(key: str, value: float, digits: int = 4) -> str:
    """``"104.5 MHz"`` -- a measurement with its unit."""
    unit = unit_for(key)
    text = f"{value:.{digits}g}"
    return f"{text} {unit.symbol}" if unit else text


def axis_label(key: str) -> str:
    """``"gain-bandwidth product (MHz)"`` -- for a plot axis."""
    unit = unit_for(key)
    if unit is None:
        return key
    name = unit.quantity or key.rsplit("_", 1)[0].replace("_", " ")
    return f"{name} ({unit.symbol})"


def to_si(key: str, value: float) -> float:
    unit = unit_for(key)
    return unit.to_si(value) if unit else value


def from_si(key: str, value: float) -> float:
    unit = unit_for(key)
    return unit.from_si(value) if unit else value
