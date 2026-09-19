"""Bind a circuit topology to a standard testbench.

The two halves are drawn independently and never reference each other:

* ``topologies/<name>/<name>.sch`` is the circuit alone -- ports, devices and
  default sizes. No sources, no stimuli, no simulator directives.
* ``testbenches/<tb>.sch`` is a standard, reusable measurement setup. It
  instantiates a *generic placeholder symbol* (``dut_amp.sym``) with fixed
  standard port names, wires the stimuli to it, and carries the ``.control``
  block with the measurements.

Netlisting a testbench on its own therefore yields a call to an **empty**
subcircuit::

    x1 INP INN net1 VDD 0 OUT dut_amp
    .subckt dut_amp INP INN OUTN VDD VSS OUTP
    .ends

The connector fills that wrapper in, mapping the testbench's standard port
names onto the topology's own port names using ``config.yaml``::

    .subckt dut_amp INP INN OUTN VDD VSS OUTP
    XDUT VDD OUTP INP INN VSS example_ota_5t
    .ends
    .subckt example_ota_5t VDD OUTP INP INN VSS
    ...
    .ends

Because the binding happens on the netlist, neither drawing has to match the
other's pin geometry or naming -- only ``config.yaml`` has to say which port is
which.

A standard port the circuit does not have is mapped to ``NC``. It stays a port
of the wrapper, so the testbench can still drive or tie it off in its own
drawing, but it is simply not passed to the circuit. That is what lets one
``dut_amp`` socket serve a differential-in/differential-out amplifier and a
single-ended common-source stage alike.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping

#: Value in ``interface.ports`` for a standard testbench port this topology does
#: not have. The testbench still drives it -- its own drawing ties that pin off
#: with a ``noconn`` -- but the wrapper leaves it unconnected to the circuit.
NC = "NC"

__all__ = [
    "NC",
    "ConnectorError",
    "Interface",
    "Target",
    "TopologyConfig",
    "symbol_pins",
    "build_deck",
    "parse_measurements",
]


class ConnectorError(RuntimeError):
    """Raised when a topology and a testbench cannot be connected."""


_PIN_RE = re.compile(r"^B\s+\d+\s+\S+\s+\S+\s+\S+\s+\S+\s*\{(?P<attrs>.*)\}\s*$")
_NAME_RE = re.compile(r"\bname\s*=\s*(?P<name>[^\s}]+)")
_MEAS_RE = re.compile(r"^\s*MEAS\s+(?P<key>[A-Za-z_][\w]*)\s+(?P<value>\S+)", re.MULTILINE)

#: How an interface description maps onto a testbench file-name prefix.
_INPUT_CODE = {"single_ended": "si", "differential": "di"}
_OUTPUT_CODE = {"single_ended": "so", "differential": "do"}


def symbol_pins(path: str | Path) -> list[str]:
    """Pin names of an Xschem symbol, in file order.

    That order is what ``@pinlist`` expands to, so it is also the port order of
    the ``.subckt`` the symbol stands for.
    """
    path = Path(path)
    if not path.is_file():
        raise ConnectorError(f"symbol not found: {path}")
    pins: list[str] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        match = _PIN_RE.match(line.strip())
        if not match:
            continue
        name = _NAME_RE.search(match.group("attrs"))
        if name:
            pins.append(name.group("name"))
    if not pins:
        raise ConnectorError(f"{path.name} declares no pins (no 'B 5 ... {{name=...}}' lines)")
    return pins


@dataclass(frozen=True)
class Interface:
    """What kind of block this is, and how its ports line up with a testbench."""

    input: str = "differential"
    output: str = "single_ended"
    kind: str = "amp"
    dut_symbol: str = "dut_amp"
    #: standard testbench port -> port name on this topology's symbol, or ``NC``
    ports: Mapping[str, str] = field(default_factory=dict)

    @property
    def connected(self) -> dict[str, str]:
        """The port map with the ``NC`` entries dropped."""
        return {
            standard: str(topology)
            for standard, topology in self.ports.items()
            if str(topology).strip().upper() != NC
        }

    @property
    def unconnected(self) -> list[str]:
        """Standard testbench ports this topology does not have."""
        return [
            standard
            for standard, topology in self.ports.items()
            if str(topology).strip().upper() == NC
        ]

    @property
    def code(self) -> str:
        """File-name prefix for matching testbenches, e.g. ``diso``."""
        try:
            return _INPUT_CODE[self.input] + _OUTPUT_CODE[self.output]
        except KeyError as exc:
            raise ConnectorError(
                f"interface.input must be one of {sorted(_INPUT_CODE)} and "
                f"interface.output one of {sorted(_OUTPUT_CODE)}; got "
                f"{self.input!r}/{self.output!r}"
            ) from exc

    def testbench_name(self, analysis: str) -> str:
        """``diso_amp_AC`` for interface diso/amp and analysis ``AC``."""
        return f"{self.code}_{self.kind}_{analysis}"


@dataclass(frozen=True)
class Target:
    """One ``INSTANCE.PARAM`` an optimization variable drives.

    The same form the sizing configs' ``apply`` maps use, so a variable reaches
    a device dimension (``M1.W``) and a bias source (``I0.value``) alike.
    """

    instance: str
    parameter: str

    @classmethod
    def parse(cls, text: object) -> "Target":
        instance, dot, parameter = str(text).strip().partition(".")
        if not (dot and instance and parameter):
            raise ConnectorError(
                f"target {str(text)!r} must be INSTANCE.PARAM, e.g. M1.W, "
                "M1.gmid or I0.value"
            )
        return cls(instance, parameter)

    def __str__(self) -> str:  # pragma: no cover - cosmetic
        return f"{self.instance}.{self.parameter}"


def _parse_vars(data: object, path: Path) -> dict[str, tuple[Target, ...]]:
    """``{l1: [M1.L]}`` -> ``{"l1": (Target("M1", "L"),)}``."""
    variables: dict[str, tuple[Target, ...]] = {}
    for name, targets in dict(data or {}).items():
        listed = targets if isinstance(targets, (list, tuple)) else [targets]
        if not listed:
            raise ConnectorError(
                f"{path}: var {str(name)!r} names no target; it must list the "
                "instance parameters it drives, e.g. [M1.L]"
            )
        try:
            variables[str(name)] = tuple(Target.parse(t) for t in listed)
        except ConnectorError as exc:
            raise ConnectorError(f"{path}: var {str(name)!r}: {exc}") from None
    return variables


@dataclass(frozen=True)
class TopologyConfig:
    """Contents of a topology's ``config.yaml``."""

    name: str
    description: str = ""
    interface: Interface = field(default_factory=Interface)
    analyses: tuple[str, ...] = ()
    conditions: Mapping[str, object] = field(default_factory=dict)
    specs: Mapping[str, Mapping[str, float]] = field(default_factory=dict)
    #: Optimization variables: the knobs a search may turn, each naming the
    #: ``INSTANCE.PARAM`` targets it drives. One variable can drive several, so
    #: a matched pair moves together. What the ``.sch`` carries is only the
    #: starting point.
    vars: Mapping[str, tuple[Target, ...]] = field(default_factory=dict)
    path: Path | None = None

    @classmethod
    def load(cls, path: str | Path) -> "TopologyConfig":
        import yaml  # imported lazily so the rest of the package needs no yaml

        path = Path(path)
        if not path.is_file():
            raise ConnectorError(f"no config.yaml for this topology: {path}")
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        iface = dict(data.get("interface") or {})
        ports = dict(iface.pop("ports", {}) or {})
        unknown = set(iface) - {"input", "output", "kind", "dut_symbol"}
        if unknown:
            raise ConnectorError(
                f"{path}: unknown interface keys {sorted(unknown)}"
            )
        return cls(
            name=data.get("name") or path.parent.name,
            description=data.get("description", ""),
            interface=Interface(ports=ports, **iface),
            analyses=tuple(data.get("analyses") or ()),
            conditions=dict(data.get("conditions") or {}),
            specs=dict(data.get("specs") or {}),
            vars=_parse_vars(data.get("vars"), path),
            path=path,
        )

    def testbench_names(self) -> list[str]:
        return [self.interface.testbench_name(a) for a in self.analyses]

    def targets(self) -> list[Target]:
        """Every ``INSTANCE.PARAM`` the variables reach, in declaration order."""
        return [target for targets in self.vars.values() for target in targets]

    def vars_driving(self, parameter: str) -> dict[str, str]:
        """``{instance: variable}`` for every var that turns *parameter*.

        ``vars_driving("gmid")`` picks out the devices a gm/ID search sweeps;
        ``vars_driving("L")`` the ones whose length moves. The parameter is
        matched case-insensitively, as Xschem's own instance attributes are.
        """
        wanted = parameter.strip().lower()
        return {
            target.instance: name
            for name, targets in self.vars.items()
            for target in targets
            if target.parameter.lower() == wanted
        }

    def check_specs(self, measured: Mapping[str, float]) -> dict[str, bool]:
        """``{spec: met?}`` for every spec that has a corresponding measurement."""
        verdict: dict[str, bool] = {}
        for key, bound in self.specs.items():
            if key not in measured:
                continue
            value = measured[key]
            ok = True
            if "min" in bound:
                ok = ok and value >= float(bound["min"])
            if "max" in bound:
                ok = ok and value <= float(bound["max"])
            verdict[key] = ok
        return verdict


# ----------------------------------------------------------------------
# deck assembly
# ----------------------------------------------------------------------
def _subckt_body(netlist: str) -> tuple[str, list[str]]:
    """Pull the circuit out of a stand-alone topology netlist.

    Xschem comments the subcircuit markers when a schematic is netlisted on its
    own (``**.subckt name`` / ``**.ends``); this turns them back into a real
    subcircuit definition and returns ``(name, body_lines)``.
    """
    name: str | None = None
    body: list[str] = []
    collecting = False
    for line in netlist.splitlines():
        stripped = line.strip()
        if stripped.startswith("**.subckt"):
            parts = stripped.split()
            if len(parts) < 2:
                raise ConnectorError("malformed '**.subckt' line in topology netlist")
            name = parts[1]
            collecting = True
            continue
        if stripped.startswith("**.ends"):
            collecting = False
            continue
        if collecting:
            # drop xschem's port annotations; the ports come from the symbol
            if stripped.startswith("*.ipin") or stripped.startswith("*.opin") \
                    or stripped.startswith("*.iopin"):
                continue
            body.append(line)
    if name is None:
        raise ConnectorError(
            "topology netlist has no '**.subckt' marker -- is the schematic a "
            "circuit (with ipin/opin/iopin ports) rather than a testbench?"
        )
    return name, body


def _format_param(value: object) -> str:
    if isinstance(value, bool):
        return "1" if value else "0"
    return str(value)


def build_deck(
    *,
    testbench_netlist: str,
    topology_netlist: str,
    topology_pins: list[str],
    interface: Interface,
    params: Mapping[str, object],
    lib_line: str,
    temperature: object | None = None,
    title: str = "",
) -> str:
    """Combine a testbench and a topology into one simulatable deck."""
    subckt_name, body = _subckt_body(topology_netlist)

    # locate the empty placeholder wrapper xschem emitted for the DUT symbol
    wrapper = interface.dut_symbol
    lines = testbench_netlist.splitlines()
    start = next(
        (i for i, line in enumerate(lines)
         if line.strip().startswith(f".subckt {wrapper} ")
         or line.strip() == f".subckt {wrapper}"),
        None,
    )
    if start is None:
        raise ConnectorError(
            f"the testbench netlist contains no '.subckt {wrapper}' wrapper.\n"
            f"Its schematic must instantiate {wrapper}.sym as the device under "
            f"test (interface.dut_symbol in config.yaml)."
        )
    end = next((i for i in range(start + 1, len(lines))
                if lines[i].strip().startswith(".ends")), None)
    if end is None:
        raise ConnectorError(f"unterminated '.subckt {wrapper}' in the testbench netlist")

    standard_ports = lines[start].split()[2:]
    connected = interface.connected

    missing = [p for p in connected.values() if p not in topology_pins]
    if missing:
        raise ConnectorError(
            f"config.yaml maps ports {missing} that {subckt_name}'s symbol does "
            f"not have; its pins are {topology_pins}. "
            f"Use {NC} for a testbench port this topology lacks."
        )

    doubled = [p for p in set(connected.values()) if list(connected.values()).count(p) > 1]
    if doubled:
        raise ConnectorError(
            f"config.yaml maps more than one testbench port onto {doubled} of "
            f"{subckt_name}; each topology port takes exactly one."
        )

    # the wrapper calls the topology with the topology's own pin order
    reverse = {v: k for k, v in connected.items()}
    call_nets: list[str] = []
    for pin in topology_pins:
        standard = reverse.get(pin)
        if standard is None:
            raise ConnectorError(
                f"topology port {pin!r} is not mapped in config.yaml "
                f"(interface.ports); the testbench offers {standard_ports}"
            )
        if standard not in standard_ports:
            raise ConnectorError(
                f"config.yaml maps {pin!r} to {standard!r}, which the testbench "
                f"wrapper does not provide; it has {standard_ports}"
            )
        call_nets.append(standard)

    body_call = f"XDUT {' '.join(call_nets)} {subckt_name}"
    out = lines[: start + 1] + [body_call] + lines[end:]

    # header: models, operating conditions, temperature
    header = [f"* {title}" if title else "* generated by analog_sizing", lib_line]
    if params:
        header.append(
            ".param " + " ".join(f"{k}={_format_param(v)}" for k, v in params.items())
        )
    if temperature is not None:
        header.append(f".temp {_format_param(temperature)}")

    # the topology definition goes in just before .end
    tail_index = next(
        (i for i in range(len(out) - 1, -1, -1) if out[i].strip() == ".end"), len(out)
    )
    definition = [f".subckt {subckt_name} {' '.join(topology_pins)}", *body, ".ends"]
    out = out[:tail_index] + definition + out[tail_index:]
    if tail_index == len(out) - len(definition):
        out.append(".end")

    return "\n".join([*header, "", *out]) + "\n"


def parse_measurements(log: str) -> dict[str, float]:
    """Harvest ``MEAS <key> <value>`` lines a testbench echoed into the log.

    This is the contract between a testbench and the framework: whatever a
    testbench measures, it reports one value per line this way.
    """
    out: dict[str, float] = {}
    for match in _MEAS_RE.finditer(log):
        text = match.group("value")
        try:
            out[match.group("key")] = float(text)
        except ValueError:
            continue  # e.g. ngspice printed 'failed' for a measurement
    return out
