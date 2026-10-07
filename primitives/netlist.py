"""What the primitives scripts share: reading their SPICE subcircuits.

netlist-gen.py, extract-primitives.py, build-hierarchy.py and merge_models.py
all read netlists through here. solve.py keeps its own reader, which turns
elements into symbols. It also says where the models netlist-gen.py makes of a
design's primitives go, for build-hierarchy.py to find them.
"""

from __future__ import annotations

import re
import textwrap
from dataclasses import dataclass, field
from pathlib import Path

REPO = Path(__file__).parent.parent
TOPOLOGIES = REPO / "topologies"
RESULTS = REPO / "results"
MODELS = "primitive-models"  # in results/<design>/: the models made of its primitives

GND = "GND"
GROUND = {"0", "gnd"}  # SPICE's own names for ground: always ground
RAILS = ["VDD", "VSS", "VCC", "VEE", "AVDD", "AVSS", "DVDD", "DVSS"]

# Nodes each element connects. Whatever follows them (values, a model name,
# parameters, an F/H controlling source) is carried along untouched.
NODE_COUNT = {"M": 4, "R": 2, "C": 2, "L": 2, "V": 2, "I": 2, "E": 4, "G": 4, "F": 2, "H": 2}
MOSFET = ("d", "g", "s", "b")  # a transistor's terminals, in SPICE order

# A model or cell name that says which kind of transistor it is: NMOS, PMOS,
# or a sky130 cell such as sky130_fd_pr__nfet_01v8.
POLARITY = re.compile(r"(?i)([np])(fet|mos)")


@dataclass
class Element:
    name: str
    nodes: list[str]                               # as written
    rest: list[str] = field(default_factory=list)  # everything after the nodes
    origin: str = ""                               # the transistor line it came from
    call: bool = False                             # calls a subcircuit of its netlist

    @property
    def kind(self) -> str:
        """Its SPICE letter: X for a call to one of its netlist's own subcircuits,
        M for every transistor, a call to a MOSFET cell included."""
        letter = self.name[0].upper()
        return ("X" if self.call else "M") if letter == "X" else letter

    @property
    def polarity(self) -> str | None:
        """A transistor's ``n`` or ``p``, read off its model name."""
        found = POLARITY.search(self.rest[0]) if self.kind == "M" and self.rest else None
        return found.group(1).lower() if found else None

    def line(self) -> str:
        return " ".join([self.name, *self.nodes, *self.rest])


@dataclass
class Subckt:
    name: str
    ports: list[str]
    elements: list[Element] = field(default_factory=list)


def read_subckt(path: Path) -> Subckt:
    """The one ``.subckt`` in a netlist, keeping spelling and values."""
    found = read_subckts(path)
    if len(found) != 1:
        raise SystemExit(f"{path}: expected one .subckt, found {len(found)}")
    return found[0]


def read_lines(path: Path, within: tuple[Path, ...] = ()) -> list[str]:
    """A netlist's lines -- comments dropped, continuations joined -- with every
    file it ``.include``-s read in where it is included, relative to the netlist."""
    path = path.resolve()
    if path in within:
        raise SystemExit(f"{path}: includes itself")
    lines: list[str] = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.split(";")[0].strip()
        if line.startswith("+") and lines:
            lines[-1] += " " + line[1:]
        elif line and not line.startswith("*"):
            lines.append(line)
    expanded: list[str] = []
    for line in lines:
        words = line.split(maxsplit=1)
        if words[0].lower() in (".include", ".inc"):
            expanded += read_lines(path.parent / words[1].strip().strip("\"'"),
                                   (*within, path))
        else:
            expanded.append(line)
    return expanded


def read_subckts(path: Path) -> list[Subckt]:
    """Every ``.subckt`` in a netlist and what it includes, in order, keeping
    spelling and values."""
    lines = read_lines(path)
    defined = {line.split()[1].lower() for line in lines
               if line.split()[0].lower() == ".subckt"}

    found: list[Subckt] = []
    inside = False
    for line in lines:
        tokens = line.split()
        word = tokens[0].lower()
        if word == ".subckt":
            ports = []
            for token in tokens[2:]:
                if token.lower() == "params:" or "=" in token:
                    break
                ports.append(token)
            found.append(Subckt(tokens[1], ports))
            inside = True
        elif word == ".ends":
            inside = False
        elif inside and not word.startswith("."):
            name, kind = tokens[0], tokens[0][0].upper()
            if kind == "X":
                found[-1].elements.append(subckt_call(path, tokens, defined))
                continue
            if kind not in NODE_COUNT:
                raise SystemExit(f"{path}: {name}: unsupported element "
                                 f"(allowed: {', '.join(NODE_COUNT)}, and MOSFET-cell calls)")
            count = NODE_COUNT[kind]
            if len(tokens) < 1 + count + (kind in "FH"):
                raise SystemExit(f"{path}: {name}: too few fields")
            found[-1].elements.append(Element(name, tokens[1:1 + count], tokens[1 + count:]))
    return found


def subckt_call(path: Path, tokens: list[str], defined: set[str]) -> Element:
    """A subcircuit call: to one of the netlist's own subcircuits, or else to a
    MOSFET cell, the way Xschem netlists sky130 devices --
    ``XM1 d g s b sky130_fd_pr__nfet_01v8 l=0.15 w=1 nf=1 m=1``."""
    k = len(tokens)
    while k > 1 and "=" in tokens[k - 1]:
        k -= 1  # tokens[k:] are the parameters, tokens[k - 1] the subcircuit
    cell, nodes = tokens[k - 1], tokens[1:k - 1]
    if cell.lower() in defined:
        return Element(tokens[0], nodes, tokens[k - 1:], call=True)
    if not POLARITY.search(cell) or len(nodes) != len(MOSFET):
        raise SystemExit(f"{path}: {tokens[0]}: calls {cell}, which is neither a "
                         f"subcircuit of this netlist nor a MOSFET cell with D G S B")
    return Element(tokens[0], nodes, tokens[k - 1:])


def comment(text: str) -> list[str]:
    """`text` as SPICE comment lines, wrapped at 80 columns -- between words only, so
    a file name stays whole."""
    return [f"* {line}" for line in textwrap.wrap(text, 78, break_long_words=False,
                                                    break_on_hyphens=False)]


def primitive_model(design: str, primitive: str, mode: str = "DM") -> Path:
    """Where netlist-gen.py writes a design's model of one of its primitives, for one
    analysis: ``results/<design>/primitive-models/<primitive>_<mode>.spice``, DM being
    differential mode."""
    return RESULTS / design / MODELS / f"{primitive}_{mode}.spice"


def shown(path: Path) -> str:
    """`path` as messages print it: relative to the repo when it is inside."""
    try:
        return path.resolve().relative_to(REPO.resolve()).as_posix()
    except ValueError:
        return str(path)


def topology(arg: str) -> tuple[str, Path]:
    """``(design, circuit.spice)`` for a topology given by name, folder or file."""
    path = Path(arg)
    if not path.exists() and (TOPOLOGIES / arg).is_dir():
        path = TOPOLOGIES / arg
    if path.is_dir():
        path = path / "circuit.spice"
    if not path.is_file():
        raise SystemExit(f"{arg}: no such topology (looked for {path})")
    return path.parent.name, path
