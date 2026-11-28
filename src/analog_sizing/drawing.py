"""Write Xschem drawings from code: for importing a circuit that exists only as a
SPICE netlist, and for generating testbenches.

Connectivity is by net label, the way Xschem itself resolves it: every pin of
every placed instance gets a ``lab_pin`` exactly on it carrying the net's name
(a ``gnd`` symbol for net ``0``). Instances sit on a grid, so the result opens
and edits in the GUI like any drawing -- it is just laid out for correctness,
not beauty. Check an imported circuit by netlisting it and comparing with its
source (``asz netlist``).

    d = Drawing()
    d.mos("M1", "nfet_01v8", d="OUT", g="IN", s="VSS", b="VSS", L=0.5, W=4)
    d.source("V1", "vsource", "BIAS", "VSS", value="0.75")
    d.port("ipin", "IN"); d.port("iopin", "VSS")
    d.save("topology/cell.sch")
"""

from __future__ import annotations

from pathlib import Path

from .fsutil import write_text

HEADER = ["v {xschem version=3.4.8RC file_version=1.3}", "G {}", "K {}", "V {}", "S {}", "F {}", "E {}"]

#: pin name -> position relative to the symbol's origin, for the symbols used here
PINS = {
    "nmos": {"D": (20, -30), "G": (-20, 0), "S": (20, 30), "B": (20, 0)},
    "pmos": {"D": (20, 30), "G": (-20, 0), "S": (20, -30), "B": (20, 0)},
    "two": {"p": (0, -30), "m": (0, 30)},
    "pnp": {"C": (20, 30), "B": (-20, 0), "E": (20, -30)},      # sky130_fd_pr/pnp_05v5.sym
    "pres": {"P": (0, -30), "M": (0, 30), "B": (-20, 0)},        # sky130_fd_pr/res_*_po_*.sym
    "mim": {"c0": (0, -30), "c1": (0, 30)},                       # sky130_fd_pr/cap_mim_m3_*.sym
    "diode": {"d0": (0, 30), "d1": (0, -30)},                     # sky130_fd_pr/lvsdiode.sym
}
TWO_TERMINAL = {"vsource": "vsource.sym", "isource": "isource.sym", "res": "res.sym",
                "capa": "capa.sym", "ind": "ind.sym"}


class Drawing:
    """An Xschem schematic built instance by instance."""

    def __init__(self, columns: int = 6, pitch: tuple[int, int] = (260, 200)):
        self.lines: list[str] = list(HEADER)
        self.columns, self.pitch = columns, pitch
        self.slot = 0
        self.labels = 0

    # -- placement -----------------------------------------------------
    def _next(self) -> tuple[int, int]:
        r, c = divmod(self.slot, self.columns)
        self.slot += 1
        return c * self.pitch[0], r * self.pitch[1]

    def label(self, net: str, x: float, y: float, left: bool = False) -> None:
        self.labels += 1
        if net == "0":
            self.lines.append(f"C {{devices/gnd.sym}} {x:g} {y:g} 0 0 {{name=lg{self.labels} lab=0}}")
        else:
            self.lines.append(f"C {{devices/lab_pin.sym}} {x:g} {y:g} 0 {1 if not left else 0} "
                              f"{{name=l{self.labels} sig_type=std_logic lab={net}}}")

    def instance(self, symbol: str, attrs: str, pins: dict[str, tuple[float, float]],
                 nets: dict[str, str], at: tuple[float, float] | None = None, flip: bool = False,
                 label: set | None = None) -> dict[str, tuple[float, float]]:
        """Place any symbol (``flip``: mirrored left-right) and label its pins with
        their nets -- every pin, or only those in ``label`` (the rest are wired).
        Returns each pin's position."""
        x, y = at if at is not None else self._next()
        self.lines.append(f"C {{{symbol}}} {x:g} {y:g} 0 {1 if flip else 0} {{{attrs}}}")
        where = {}
        for pin, net in nets.items():
            dx, dy = pins[pin]
            dx = -dx if flip else dx
            where[pin] = (x + dx, y + dy)
            if label is None or pin in label:
                self.label(net, x + dx, y + dy, left=dx < 0)
        return where

    def wire(self, *points: tuple[float, float], net: str = "") -> None:
        """An orthogonal wire through ``points``. Connectivity is geometric: every
        end must land on a pin or another wire's end -- split at T-junctions."""
        for (x1, y1), (x2, y2) in zip(points, points[1:]):
            self.lines.append(f"N {x1:g} {y1:g} {x2:g} {y2:g} {{lab={net}}}")

    # -- the parts -------------------------------------------------------
    def mos(self, name: str, model: str, *, d: str, g: str, s: str, b: str, L: float, W: float,
            nf: int = 1, mult: int = 1, at=None, flip: bool = False,
            label: set | None = None) -> dict[str, tuple[float, float]]:
        kind = "pmos" if model.startswith("pfet") else "nmos"
        attrs = (f"name={name}\nL={L:g}\nW={W:g}\nnf={nf}\nmult={mult}\nmodel={model}\n"
                 f"spiceprefix=X")
        return self.instance(f"sky130_fd_pr/{model}.sym", attrs, PINS[kind],
                             {"D": d, "G": g, "S": s, "B": b}, at, flip, label)

    def bjt(self, name: str, model: str, *, c: str, b: str, e: str, m: int = 1, at=None,
            flip: bool = False, label: set | None = None) -> dict[str, tuple[float, float]]:
        """A sky130 bipolar transistor -- ``model`` e.g. ``pnp_05v5_W3p40L3p40``, ``m`` in parallel."""
        attrs = f"name={name}\nmodel={model}\nm={m}\nspiceprefix=X"
        return self.instance("sky130_fd_pr/pnp_05v5.sym", attrs, PINS["pnp"], {"C": c, "B": b, "E": e},
                             at, flip, label)

    def resistor(self, name: str, model: str, *, p: str, m: str, b: str, L: float, mult: int = 1,
                 at=None, flip: bool = False, label: set | None = None) -> dict[str, tuple[float, float]]:
        """A sky130 poly resistor -- ``model`` e.g. ``res_xhigh_po_1p41`` (its width in
        the name), ``L`` its length in um, body ``b``."""
        w = model.rsplit("_", 1)[-1].replace("p", ".")
        attrs = f"name={name}\nW={w}\nL={L:g}\nmodel={model}\nspiceprefix=X\nmult={mult}"
        return self.instance(f"sky130_fd_pr/{model}.sym", attrs, PINS["pres"], {"P": p, "M": m, "B": b},
                             at, flip, label)

    def mim(self, name: str, *, c0: str, c1: str, W: float, L: float, mf: int = 1,
            model: str = "cap_mim_m3_1", at=None, label: set | None = None) -> dict[str, tuple[float, float]]:
        """A sky130 MIM capacitor, ``mf`` units of W x L um in parallel."""
        attrs = f"name={name}\nmodel={model}\nW={W:g}\nL={L:g}\nMF={mf}\nspiceprefix=X"
        return self.instance(f"sky130_fd_pr/{model}.sym", attrs, PINS["mim"], {"c0": c0, "c1": c1},
                             at, False, label)

    def stack(self, x: float, y: float, devices: list[dict], nets: list[str], pitch: float = 140,
              flip: bool = False) -> list[dict]:
        """Transistors in series, top to bottom, wired drain to source: ``nets``
        are the nodes from the top terminal to the bottom one (len(devices)+1);
        each device dict holds ``mos``'s keyword arguments but d/s. The series
        pins sit on the vertical line at ``x``; every gate, bulk and node is labelled."""
        placed = []
        for i, dev in enumerate(devices):
            p = dev["model"].startswith("pfet")
            top, bot = ("S", "D") if p else ("D", "S")
            kind = "pmos" if p else "nmos"
            dx = PINS[kind][top][0] * (-1 if flip else 1)
            origin = (x - dx, y + i * pitch)
            conn = {top.lower(): nets[i], bot.lower(): nets[i + 1]}
            pins = self.mos(**{k: v for k, v in dev.items()}, **conn, at=origin, flip=flip)
            if placed:
                self.wire(placed[-1][bot_prev], pins[top], net=nets[i])
            placed.append(pins)
            bot_prev = bot
        return placed

    def diode(self, name: str, model: str, *, d0: str, d1: str, area: str = "1e12", perim: str = "4e6",
              at=None, flip: bool = False, label: set | None = None) -> dict[str, tuple[float, float]]:
        """A sky130 junction diode (``lvsdiode.sym``) -- ``model`` e.g.
        ``diode_pd2nw_11v0``; d0 its p side (anode), d1 its n side."""
        attrs = f"name={name}\nmodel={model}\narea={area}\nperim={perim}\nspiceprefix=X"
        return self.instance("sky130_fd_pr/lvsdiode.sym", attrs, PINS["diode"], {"d0": d0, "d1": d1},
                             at, flip, label)

    # -- IHP SG13G2 ---------------------------------------------------------
    def mos_ihp(self, name: str, model: str, *, d: str, g: str, s: str, b: str, L: float, W: float,
                ng: int = 1, m: int = 1, at=None, flip: bool = False,
                label: set | None = None) -> dict[str, tuple[float, float]]:
        """An IHP SG13G2 transistor -- ``model`` e.g. ``sg13_lv_nmos``; W the total of
        its ``ng`` fingers and L in um, ``m`` in parallel."""
        kind = "pmos" if model.endswith("pmos") else "nmos"
        attrs = (f"name={name}\nl={L:g}u\nw={W:g}u\nng={ng}\nm={m}\nmodel={model}\n"
                 f"spiceprefix=X")
        return self.instance(f"sg13g2_pr/{model}.sym", attrs, PINS[kind],
                             {"D": d, "G": g, "S": s, "B": b}, at, flip, label)

    def rppd(self, name: str, *, p: str, m: str, W: float, L: float, b: int = 0, mult: int = 1,
             body: str = "sub!", at=None, label: set | None = None) -> dict[str, tuple[float, float]]:
        """An IHP rppd poly resistor, W x L um, ``b`` bends."""
        attrs = (f"name={name}\nw={W:g}e-6\nl={L:g}e-6\nmodel=rppd\nbody={body}\nspiceprefix=X\n"
                 f"b={b}\nm={mult}")
        return self.instance("sg13g2_pr/rppd.sym", attrs, PINS["two"], {"p": p, "m": m}, at, False, label)

    def cmim(self, name: str, *, c0: str, c1: str, W: float, L: float, m: int = 1, at=None,
             label: set | None = None) -> dict[str, tuple[float, float]]:
        """An IHP MIM capacitor, W x L um."""
        attrs = f"name={name}\nmodel=cap_cmim\nw={W:g}e-6\nl={L:g}e-6\nm={m}\nspiceprefix=X"
        return self.instance("sg13g2_pr/cap_cmim.sym", attrs, PINS["mim"], {"c0": c0, "c1": c1},
                             at, False, label)

    def source(self, name: str, kind: str, p: str, m: str, value: str, at=None) -> None:
        """A V/I source, R, C or L: ``kind`` in vsource, isource, res, capa, ind."""
        val = value if " " not in value else f'"{value}"'
        self.instance(TWO_TERMINAL[kind], f"name={name} value={val}", PINS["two"], {"p": p, "m": m}, at)

    def port(self, kind: str, net: str, at=None) -> None:
        """A port of the drawing: ``kind`` in ipin, opin, iopin."""
        x, y = at if at is not None else self._next()
        self.labels += 1
        self.lines.append(f"C {{devices/{kind}.sym}} {x:g} {y:g} 0 0 {{name=p{self.labels} lab={net}}}")

    def code(self, text: str, name: str = "COMMANDS", at=None) -> None:
        """A ``code_shown`` block, e.g. a testbench's ``.control`` section."""
        x, y = at if at is not None else self._next()
        body = text.replace('"', '\\"')
        self.lines.append(f"C {{devices/code_shown.sym}} {x:g} {y:g} 0 0 {{name={name}\n"
                          f"only_toplevel=false\nvalue=\"{body}\"}}")

    def text(self) -> str:
        return "\n".join(self.lines) + "\n"

    def save(self, path: str | Path) -> Path:
        return write_text(Path(path), self.text())


def symbol(pins_left: list[str], pins_right: list[str], top: list[str], bottom: list[str]):
    """A box symbol, pins in port order: left, right, top, bottom. Returns the
    .sym text and each pin's position, for placing the symbol in a drawing."""
    width = 140
    n = max(len(pins_left), len(pins_right), 1)
    height = 20 * (n + 1)
    top_y, bot_y = -height // 2, height // 2
    out = ["v {xschem version=3.4.8RC file_version=1.3}", "G {}",
           'K {type=subcircuit\nformat="@name @pinlist @symname"\ntemplate="name=x1"\n}',
           "V {}", "S {}", "F {}", "E {}",
           f"P 4 5 {-width} {top_y} {width} {top_y} {width} {bot_y} {-width} {bot_y} {-width} {top_y} {{}}"]

    def pin(name, x, y, lx, ly, direction):
        out.append(f"B 5 {x - 2.5:g} {y - 2.5:g} {x + 2.5:g} {y + 2.5:g} {{name={name} dir={direction}}}")
        out.append(f"L 4 {x:g} {y:g} {lx:g} {ly:g} {{}}")

    order = []
    for k, p in enumerate(pins_left):
        y = top_y + 20 * (k + 1)
        order.append((p, -width - 20, y, -width, y, "in", -width + 5, y - 4, 0))
    for k, p in enumerate(pins_right):
        y = top_y + 20 * (k + 1)
        order.append((p, width + 20, y, width, y, "out", width - 5, y - 4, 1))
    for k, p in enumerate(top):
        x = -width // 2 + 60 * k
        order.append((p, x, top_y - 20, x, top_y, "inout", x - 10, top_y + 4, 0))
    for k, p in enumerate(bottom):
        x = -width // 2 + 60 * k
        order.append((p, x, bot_y + 20, x, bot_y, "inout", x - 10, bot_y - 14, 0))
    for name, x, y, lx, ly, direction, tx, ty, flip in order:
        pin(name, x, y, lx, ly, direction)
        out.append(f"T {{{name}}} {tx:g} {ty:g} 0 {flip} 0.2 0.2 {{}}")
    out.append(f"T {{@symname}} {-60} {-6} 0 0 0.3 0.3 {{}}")
    out.append(f"T {{@name}} {width - 30} {top_y - 18} 0 0 0.2 0.2 {{}}")
    return "\n".join(out) + "\n", {name: (x, y) for name, x, y, *_ in order}
