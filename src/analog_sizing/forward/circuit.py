"""The circuit the model analyses: a testbench deck, flattened.

The model reads **the same deck SPICE simulates** -- the testbench with the
topology inside it, as :meth:`analog_sizing.Design.build_deck` writes it -- so
the stimulus, the load, any bias loop the testbench closes and the circuit
itself are exactly SPICE's, for any topology. Only the transistors are
replaced: by the lookup tables at DC, and by their small-signal model in AC.

Supported elements: PDK transistors (``X... sky130_fd_pr__nfet_01v8``), PDK
xhigh_po resistors and MIM capacitors (as an ideal R or C of the model's nominal
value: :func:`pdk_passive`), V and I sources, R, C, L, and the XSPICE ``limit``
block testbenches use as a DC servo. Subcircuits are expanded with dotted names
(``x1.xdut.xm1``).
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from pathlib import Path

from .lut import PDK_PREFIX

GROUND = "0"
_SUFFIX = {"t": 1e12, "g": 1e9, "meg": 1e6, "k": 1e3, "m": 1e-3, "u": 1e-6,
           "n": 1e-9, "p": 1e-12, "f": 1e-15, "a": 1e-18}
_NUMBER = re.compile(r"^([+-]?(?:\d+\.?\d*|\.\d+)(?:e[+-]?\d+)?)(meg|[tgkmunpfa])?[a-z]*$", re.I)


class CircuitError(RuntimeError):
    pass


def spice_number(token: str, params: dict[str, float] | None = None) -> float:
    """``1p`` -> 1e-12, ``'VDD_V'`` -> its .param value, ``4G`` -> 4e9."""
    tok = token.strip().strip("'\"{}")
    m = _NUMBER.match(tok)
    if m:
        return float(m.group(1)) * _SUFFIX.get((m.group(2) or "").lower(), 1.0)
    params = params or {}
    names = {k.lower(): v for k, v in params.items()}
    expr = re.sub(r"[A-Za-z_]\w*", lambda w: repr(names[w.group(0).lower()])
                  if w.group(0).lower() in names else w.group(0), tok)
    try:
        return float(eval(expr, {"__builtins__": {}}, {"pi": math.pi}))  # noqa: S307
    except Exception as exc:  # noqa: BLE001
        raise CircuitError(f"cannot evaluate {token!r}") from exc


@dataclass
class Mosfet:
    name: str            # flat name, e.g. x1.xdut.xm1
    d: str
    g: str
    s: str
    b: str
    model: str           # sky130_fd_pr__nfet_01v8
    L: float             # um
    W: float             # um, one instance: the total of its fingers
    m: int = 1           # instances in parallel (the transistor is W * m wide)
    cell: str = ""       # the schematic instance it came from (M1), if in the DUT
    nf: int = 1          # fingers of each instance

    @property
    def polarity(self) -> int:
        """+1 for an nfet, -1 for a pfet."""
        return -1 if "pfet" in self.model else 1


@dataclass
class Bjt:
    """A PDK bipolar transistor (``X... c b e [s] sky130_fd_pr__pnp_05v5_W3p40L3p40``),
    ``m`` in parallel. The substrate pin of a four-terminal one is not modelled."""
    name: str
    c: str
    b: str
    e: str
    model: str
    m: float = 1.0
    cell: str = ""

    @property
    def polarity(self) -> int:
        return -1 if "pnp" in self.model.lower() else 1


@dataclass
class Source:
    name: str
    kind: str            # "V" or "I"
    pos: str
    neg: str
    dc: float = 0.0
    ac: complex = 0.0
    cell: str = ""


@dataclass
class Passive:
    name: str
    kind: str            # "R", "C" or "L"
    a: str
    b: str
    value: float
    cell: str = ""       # the schematic instance it came from (RREF2), if in the DUT


def cell_of(name: str) -> str:
    """A DUT element's schematic name from its netlist name: Xschem prefixes PDK
    devices with X (``XM1`` -> ``M1``, ``XRREF2`` -> ``RREF2``, ``XQ1`` -> ``Q1``)."""
    return name[1:] if name[:2].upper() in ("XM", "XR", "XC", "XQ") else name


@dataclass
class Limiter:
    """XSPICE ``limit``: out = clip(gain * (in + in_offset), lo, hi) + out_offset."""
    name: str
    inp: str
    inn: str
    outp: str
    outn: str
    gain: float = 1.0
    lo: float = 0.0
    hi: float = 1.0
    in_offset: float = 0.0
    out_offset: float = 0.0


@dataclass
class Circuit:
    title: str
    params: dict[str, float]
    temp_c: float
    mosfets: list[Mosfet] = field(default_factory=list)
    bjts: list[Bjt] = field(default_factory=list)
    sources: list[Source] = field(default_factory=list)
    passives: list[Passive] = field(default_factory=list)
    limiters: list[Limiter] = field(default_factory=list)
    control: str = ""

    # -- topology ------------------------------------------------------
    @property
    def nodes(self) -> list[str]:
        """Every node but ground, in first-seen order."""
        seen: dict[str, None] = {}
        for m in self.mosfets:
            for n in (m.d, m.g, m.s, m.b):
                seen[n] = None
        for q in self.bjts:
            for n in (q.c, q.b, q.e):
                seen[n] = None
        for s in self.sources:
            seen[s.pos] = seen[s.neg] = None
        for p in self.passives:
            seen[p.a] = seen[p.b] = None
        for lim in self.limiters:
            for n in (lim.inp, lim.inn, lim.outp, lim.outn):
                seen[n] = None
        seen.pop(GROUND, None)
        return list(seen)

    def mosfet(self, cell: str) -> Mosfet:
        for m in self.mosfets:
            if m.cell.lower() == cell.lower():
                return m
        raise CircuitError(f"no transistor {cell!r} in the topology "
                           f"(has {[m.cell for m in self.mosfets if m.cell]})")

    def source(self, name: str) -> Source:
        for s in self.sources:
            if s.cell.lower() == name.lower() or s.name.lower() == name.lower():
                return s
        raise CircuitError(f"no source {name!r} (has {[s.cell or s.name for s in self.sources]})")

    # -- the measurement the testbench makes ---------------------------
    @property
    def reports(self) -> list[str]:
        """The MEAS keys this testbench echoes."""
        return re.findall(r"echo\s+MEAS\s+(\w+)", self.control, re.I)

    def sweep(self, analysis: str) -> tuple[int, float, float] | None:
        """``(points_per_decade, fstart, fstop)`` of its ``ac`` or ``noise`` line."""
        if analysis == "ac":
            m = re.search(r"^\s*ac\s+dec\s+(\S+)\s+(\S+)\s+(\S+)", self.control, re.I | re.M)
        else:
            m = re.search(r"^\s*noise\s+\S+\s+\S+\s+dec\s+(\S+)\s+(\S+)\s+(\S+)",
                          self.control, re.I | re.M)
        if not m:
            return None
        return int(spice_number(m.group(1))), spice_number(m.group(2)), spice_number(m.group(3))

    def noise_setup(self) -> tuple[tuple[str, str | None], str] | None:
        """``((output, reference or None), input source)`` of its ``noise v(OUT) Vinp``
        or ``noise v(OP,ON) Vid`` line."""
        m = re.search(r"^\s*noise\s+v\((\w+)(?:\s*,\s*(\w+))?\)\s+(\w+)", self.control, re.I | re.M)
        return ((m.group(1), m.group(2)), m.group(3)) if m else None

    def let(self, name: str, default: float) -> float:
        m = re.search(rf"^\s*let\s+{name}\s*=\s*(\S+)\s*$", self.control, re.I | re.M)
        return spice_number(m.group(1)) if m else default

    def probe(self, default: str = "OUT") -> tuple[str, str | None]:
        """The output the AC measurements read: (node, reference or None) --
        from ``vdb(a)``, ``vdb(a,b)``, ``v(a,b)`` or ``v(a) - v(b)``."""
        c = self.control
        for pattern in (r"vdb\(\s*(\w+)\s*(?:,\s*(\w+)\s*)?\)",
                        r"\bv\(\s*(\w+)\s*\)\s*-\s*v\(\s*(\w+)\s*\)",
                        r"\bv\(\s*(\w+)\s*,\s*(\w+)\s*\)"):
            m = re.search(pattern, c, re.I)
            if m:
                return m.group(1), m.group(2)
        return default, None

    def probe_node(self, default: str = "OUT") -> str:
        return self.probe(default)[0]


# ----------------------------------------------------------------------
# parsing
# ----------------------------------------------------------------------
def _logical_lines(text: str) -> tuple[list[str], str]:
    """Netlist lines with continuations joined, and the .control block apart."""
    lines: list[str] = []
    control: list[str] = []
    in_control = False
    for raw in text.splitlines():
        line = raw.rstrip()
        low = line.strip().lower()
        if low.startswith(".control"):
            in_control = True
            continue
        if low.startswith(".endc"):
            in_control = False
            continue
        if in_control:
            control.append(line)
            continue
        if not line.strip() or line.lstrip().startswith("*"):
            continue
        if line.lstrip().startswith("+") and lines:
            lines[-1] += " " + line.lstrip()[1:]
        else:
            lines.append(line.strip())
    return lines, "\n".join(control)


def _split(line: str) -> list[str]:
    """Whitespace-separated tokens, a quoted ('...') or braced ({...}) expression
    kept whole: ``V1 a b 'VOUT_V - VCM_V'`` is four tokens."""
    out, cur, depth, quote = [], "", 0, False
    for ch in line:
        if ch == "'":
            quote = not quote
        elif ch == "{" and not quote:
            depth += 1
        elif ch == "}" and not quote:
            depth = max(0, depth - 1)
        if ch.isspace() and not quote and depth == 0:
            if cur:
                out.append(cur)
            cur = ""
        else:
            cur += ch
    if cur:
        out.append(cur)
    return out


def _kv(tokens: list[str]) -> tuple[list[str], dict[str, str]]:
    pos, kv = [], {}
    for t in tokens:
        if "=" in t:
            k, v = t.split("=", 1)
            kv[k.lower()] = v
        else:
            pos.append(t)
    return pos, kv


def _model_params(text: str) -> dict[str, float]:
    return {k.lower(): float(spice_number(v)) for k, v in
            re.findall(r"(\w+)\s*=\s*([^\s()]+)", text)}


#: sky130's xhigh_po resistor at the tt corner (models_resistors.spice): the
#: body's sheet resistance. Its model cards carry temperature coefficients, but
#: ngspice does not apply them to the behavioural body -- the value SPICE uses
#: moves by < 0.1 % from 27 to 77 C -- so neither does this.
XHIGH_PO_RS = 2000.0
#: sky130's MIM capacitor (models_capacitors.spice, parameters_cap_nom.spice):
#: F/um^2 and the drawn-to-effective growth of each side, um
CAP_MIM = dict(ca=2e-15, dw=0.15)


def xhigh_po_length(sub: str, R: float) -> float:
    """The length (um) of an xhigh_po resistor of model ``sub`` that has value R:
    :func:`pdk_passive` inverted."""
    tag = sub.lower().removeprefix(PDK_PREFIX).removeprefix("res_xhigh_po").lstrip("_")
    w = {"0p35": 0.35, "0p69": 0.69, "1p41": 1.41, "2p85": 2.85, "5p73": 5.73}[tag]
    weff = w - 0.056 - 0.0672 * max(0.69 - w, 0.0)
    head = 188.2 / (weff + 1.41)
    return (R - 2 * head) * weff / XHIGH_PO_RS + 0.0592


def pdk_passive(sub: str, kv: dict[str, str], params: dict[str, float]) -> tuple[str, float] | None:
    """A PDK resistor or capacitor instance as ``("R"|"C", value)`` -- the model's
    nominal value, without its voltage coefficients or substrate parasitics -- or
    None if ``sub`` is not one. ``m`` (Xschem's MF/mult) multiplies a capacitor,
    divides a resistor."""
    low = sub.lower().removeprefix(PDK_PREFIX)
    m = spice_number(kv.get("m", kv.get("mult", "1")), params)
    w_tags = {"0p35": 0.35, "0p69": 0.69, "1p41": 1.41, "2p85": 2.85, "5p73": 5.73}
    if low.startswith("res_xhigh_po"):
        tag = low.removeprefix("res_xhigh_po").lstrip("_")
        w = w_tags[tag] if tag in w_tags else spice_number(kv["w"], params)
        length = spice_number(kv.get("l", "1"), params)
        leff, weff = length - 0.0592, w - 0.056
        crowd = 0.0672 * max(0.69 - w, 0.0)                  # current crowding below w = 0.69
        head = 188.2 / (weff - crowd + 1.41)
        body = XHIGH_PO_RS * leff / (weff - crowd)
        return "R", (body + 2 * head) / m
    if low.startswith("cap_mim_m3"):
        w = spice_number(kv.get("w", "1"), params)
        length = spice_number(kv.get("l", "1"), params)
        c = CAP_MIM
        return "C", c["ca"] * (w + c["dw"]) * (length + c["dw"]) * m
    if low.startswith(("res_", "cap_")):
        raise CircuitError(f"PDK passive {sub!r} is not modelled (xhigh_po resistors and MIM "
                           "capacitors are)")
    return None


def parse_deck(text: str, *, dut_subckt: str | None = None, title: str = "") -> Circuit:
    """Flatten a deck. Elements inside ``dut_subckt`` keep their schematic name
    in ``.cell`` (``XM1`` -> ``M1``), so a design can address them."""
    lines, control = _logical_lines(text)
    params: dict[str, float] = {}
    temp_c = 27.0
    subckts: dict[str, tuple[list[str], list[str]]] = {}
    models: dict[str, tuple[str, dict[str, float]]] = {}
    top: list[str] = []
    current: tuple[str, list[str], list[str]] | None = None
    for line in lines:
        low = line.lower()
        if low.startswith(".subckt"):
            tok = line.split()
            current = (tok[1], [p for p in tok[2:] if "=" not in p], [])
        elif low.startswith(".ends"):
            if current:
                subckts[current[0].lower()] = (current[1], current[2])
            current = None
        elif low.startswith(".param"):
            for k, v in re.findall(r"(\w+)\s*=\s*('[^']*'|\S+)", line[6:]):
                params[k] = spice_number(v, params)
        elif low.startswith(".temp"):
            temp_c = float(spice_number(line.split()[1], params))
        elif low.startswith(".model"):
            m = re.match(r"\.model\s+(\S+)\s+(\w+)\s*\((.*)\)", line, re.I)
            if m:
                models[m.group(1).lower()] = (m.group(2).lower(), _model_params(m.group(3)))
        elif low.startswith("."):
            continue
        elif current is not None:
            current[2].append(line)
        else:
            top.append(line)

    circuit = Circuit(title=title or (text.splitlines()[0].lstrip("* ") if text else ""),
                      params=params, temp_c=temp_c, control=control)
    dut = (dut_subckt or "").lower()

    def expand(body: list[str], prefix: str, nodemap: dict[str, str], in_dut: bool) -> None:
        def node(n: str) -> str:
            if n == GROUND or n.lower() == "gnd":
                return GROUND
            return nodemap.get(n, f"{prefix}{n}" if prefix else n)

        for line in body:
            tok = _split(line)
            name = tok[0]
            kind = name[0].upper()
            flat = f"{prefix}{name}".lower()
            cell = cell_of(name) if in_dut else ""
            if kind == "X":
                pos, kv = _kv(tok[1:])
                sub = pos[-1]
                passive = pdk_passive(sub, kv, params)
                if passive is not None:
                    pkind, value = passive
                    circuit.passives.append(Passive(flat, pkind, node(pos[0]), node(pos[1]), value, cell))
                    continue
                low = sub.lower().removeprefix(PDK_PREFIX)
                if sub.lower().startswith(PDK_PREFIX) and low.startswith(("pnp_", "npn_")):
                    c, bb, e = (node(n) for n in pos[:3])
                    mult = spice_number(kv.get("m", kv.get("mult", "1")), params)
                    circuit.bjts.append(Bjt(flat, c, bb, e, sub.lower(), mult, cell))
                    continue
                if sub.lower().startswith(PDK_PREFIX):
                    d, g, s, b = (node(n) for n in pos[:4])
                    nf = int(spice_number(kv.get("nf", "1"), params))
                    mult = int(spice_number(kv.get("mult", kv.get("m", "1")), params))
                    circuit.mosfets.append(Mosfet(
                        flat, d, g, s, b, sub.lower(),
                        L=spice_number(kv["l"], params), W=spice_number(kv["w"], params),
                        m=mult, cell=cell, nf=max(1, nf)))
                    continue
                if sub.lower() not in subckts:
                    raise CircuitError(f"{name}: subcircuit {sub!r} is not in the deck")
                ports, inner = subckts[sub.lower()]
                actual = pos[:-1]
                if len(actual) != len(ports):
                    raise CircuitError(f"{name}: {len(actual)} nodes for {len(ports)} ports of {sub}")
                expand(inner, f"{flat}.", {p: node(a) for p, a in zip(ports, actual)},
                       sub.lower() == dut)
            elif kind in "VI":
                pos, _ = _kv(tok[1:])
                p, n, rest = node(pos[0]), node(pos[1]), [t.lower() for t in pos[2:]]
                dc, ac = 0.0, 0.0
                i, has_dc = 0, False
                while i < len(rest):
                    fn = re.match(r"(pulse|sin|pwl|exp|sffm|am)\s*\(?\s*(.*)$", rest[i])
                    if fn:
                        # a transient waveform: DC and AC see its initial value
                        # (unless a 'dc' says otherwise); skip to its closing ')'
                        first = fn.group(2).rstrip(")").strip()
                        if not first and i + 1 < len(rest):
                            first = rest[i + 1].strip("()")
                        if not has_dc and first:
                            dc = spice_number(first, params)
                        while i < len(rest) and ")" not in rest[i]:
                            i += 1
                        i += 1
                    elif rest[i] == "dc":
                        has_dc = True
                        dc = spice_number(rest[i + 1], params); i += 2
                    elif rest[i] == "ac":
                        mag = spice_number(rest[i + 1], params)
                        phase = 0.0
                        if i + 2 < len(rest) and _NUMBER.match(rest[i + 2].strip("'")):
                            phase = spice_number(rest[i + 2], params); i += 1
                        ac = mag * complex(math.cos(math.radians(phase)), math.sin(math.radians(phase)))
                        i += 2
                    else:
                        dc = spice_number(rest[i], params); i += 1
                circuit.sources.append(Source(flat, kind, p, n, dc, ac, cell))
            elif kind in "RCL":
                circuit.passives.append(Passive(flat, kind, node(tok[1]), node(tok[2]),
                                                spice_number(tok[3], params), cell))
            elif kind == "A":
                m = re.match(r"\S+\s+%vd\s*\(\s*(\S+)\s+(\S+)\s*\)\s+%vd\s*\(\s*(\S+)\s+(\S+)\s*\)\s+(\S+)",
                             line, re.I)
                if not m or m.group(5).lower() not in models or models[m.group(5).lower()][0] != "limit":
                    raise CircuitError(f"unsupported XSPICE element: {line}")
                mp = models[m.group(5).lower()][1]
                circuit.limiters.append(Limiter(
                    flat, node(m.group(1)), node(m.group(2)), node(m.group(3)), node(m.group(4)),
                    gain=mp.get("gain", 1.0), lo=mp.get("out_lower_limit", 0.0),
                    hi=mp.get("out_upper_limit", 1.0), in_offset=mp.get("in_offset", 0.0),
                    out_offset=mp.get("out_offset", 0.0)))
            else:
                raise CircuitError(f"unsupported element {name}: {line}")

    expand(top, "", {}, False)
    return circuit


def load_deck(path: str | Path, *, dut_subckt: str | None = None) -> Circuit:
    path = Path(path)
    return parse_deck(path.read_text(encoding="utf-8", errors="replace"),
                      dut_subckt=dut_subckt, title=path.stem)
