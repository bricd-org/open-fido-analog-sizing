"""Draws this project's topology -- run once; the drawing is then ordinary user content.

    python projects/bgr/source/make_drawings.py

A current-mode (Banba) bandgap reference -- the proposal in ../DESIGN.md:

- **core**: substrate PNPs Q1 (x1) and Q2 (x8), each fed by one leg of the
  PMOS mirror M1/M2; R0 carries the PTAT current VT ln 8 / R0 from VX to Q2's
  emitter, R1a / R1b the CTAT currents VBE / R1 from VA and VX to ground;
- **error amplifier**: a five-transistor OTA -- low-Vt PMOS pair MA1 (VX,
  the non-inverting input) / MA2 (VA), NMOS mirror MA3/MA4, PMOS tail MAT
  self-biased from the mirror's gate -- forcing VA = VX by driving VG;
- **output**: M3 mirrors the branch current into R2:
  VREF = (R2 / R1) (VBE + (R1 / R0) VT ln 8), about 0.6 V;
- **start-up**: MS1 (always on, weak) pulls SU up while VA is low, MS3 then
  pulls VG down; once the core runs, MS2 (gate VA) holds SU low and MS3 off.

Loop polarity: VG up -> less current -> VX falls more than VA (R0 in its path)
-> VX - VA falls -> the OTA (non-inverting from VX) pulls VG back down.

Sizes are a hand-derived starting point (DESIGN.md); not simulated yet.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT.parents[1] / "src"))

from analog_sizing.drawing import Drawing, symbol  # noqa: E402

#: transistors: model, d/g/s/b, size, and where each sits (origin, mirrored)
MOS = {
    # the mirror: two core legs and the output leg
    "M1": dict(model="pfet_01v8", d="VA", g="VG", s="VDD", b="VDD", L=2, W=8, at=(0, 0)),
    "M2": dict(model="pfet_01v8", d="VX", g="VG", s="VDD", b="VDD", L=2, W=8, at=(300, 0)),
    "M3": dict(model="pfet_01v8", d="VREF", g="VG", s="VDD", b="VDD", L=2, W=8, at=(600, 0)),
    # the error amplifier
    "MAT": dict(model="pfet_01v8", d="TAIL", g="VG", s="VDD", b="VDD", L=2, W=8, at=(900, 0)),
    "MA1": dict(model="pfet_01v8_lvt", d="N2", g="VX", s="TAIL", b="VDD", L=1, W=10, at=(820, 140)),
    "MA2": dict(model="pfet_01v8_lvt", d="VG", g="VA", s="TAIL", b="VDD", L=1, W=10, at=(1000, 140), flip=True),
    "MA3": dict(model="nfet_01v8", d="N2", g="N2", s="VSS", b="VSS", L=2, W=4, at=(820, 280)),
    "MA4": dict(model="nfet_01v8", d="VG", g="N2", s="VSS", b="VSS", L=2, W=4, at=(1000, 280), flip=True),
    # start-up
    "MS1": dict(model="pfet_01v8", d="SU", g="VSS", s="VDD", b="VDD", L=20, W=0.42, at=(1300, 0)),
    "MS2": dict(model="nfet_01v8", d="SU", g="VA", s="VSS", b="VSS", L=1, W=2, at=(1300, 140)),
    "MS3": dict(model="nfet_01v8", d="VG", g="SU", s="VSS", b="VSS", L=1, W=0.42, at=(1480, 140)),
}
#: the substrate PNPs: collector and base to ground, as sky130's vertical PNP is built
BJT = {
    "Q1": dict(model="pnp_05v5_W3p40L3p40", c="VSS", b="VSS", e="VA", m=1, at=(0, 200)),
    "Q2": dict(model="pnp_05v5_W3p40L3p40", c="VSS", b="VSS", e="VB", m=8, at=(300, 320)),
}
#: resistors: between, value, where (ideal for now; sky130 res_xhigh_po in DESIGN.md)
RES = {
    "R1A": ("VA", "VSS", "200k", (120, 200)),
    "R0": ("VX", "VB", "20k", (320, 230)),
    "R1B": ("VX", "VSS", "200k", (420, 200)),
    "R2": ("VREF", "VSS", "100k", (620, 200)),
}


def net_of(dev: str, pin: str) -> str:
    if dev in MOS:
        return MOS[dev][pin.lower()]
    if dev in BJT:
        return BJT[dev][pin.lower()]
    p, m, _, _ = RES[dev]
    return {"p": p, "m": m}[pin]


def topology() -> None:
    d = Drawing()
    pins = {}
    for name, dev in MOS.items():
        kw = {k: v for k, v in dev.items() if k not in ("at", "flip")}
        pins[name] = d.mos(name, **kw, at=dev["at"], flip=dev.get("flip", False))
    for name, q in BJT.items():
        pins[name] = d.bjt(name, q["model"], c=q["c"], b=q["b"], e=q["e"], m=q["m"], at=q["at"])
    for name, (p, m, value, at) in RES.items():
        d.source(name, "res", p, m, value, at=at)
        pins[name] = {"p": (at[0], at[1] - 30), "m": (at[0], at[1] + 30)}

    def route(net, *points):
        """A wire through pins ("M1", "D") and corners; every pin on it must carry ``net``."""
        xy = []
        for pt in points:
            if isinstance(pt[0], str):
                assert net_of(*pt) == net, (pt, net)
                xy.append(pins[pt[0]][pt[1]])
            else:
                xy.append(pt)
        d.wire(*xy, net=net)

    # the core: each mirror leg down to its PNP, the resistors off each node
    route("VA", ("M1", "D"), (20, 100))
    route("VA", (20, 100), ("Q1", "E"))
    route("VA", (20, 100), (120, 100), ("R1A", "p"))
    route("VX", ("M2", "D"), (320, 100))
    route("VX", (320, 100), ("R0", "p"))
    route("VX", (320, 100), (420, 100), ("R1B", "p"))
    route("VB", ("R0", "m"), ("Q2", "E"))
    route("VREF", ("M3", "D"), ("R2", "p"))
    # the error amplifier: the pair under its tail, each side over its mirror half
    route("TAIL", ("MAT", "D"), (920, 70))
    route("TAIL", (920, 70), (840, 70), ("MA1", "S"))
    route("TAIL", (920, 70), (980, 70), ("MA2", "S"))
    route("N2", ("MA1", "D"), ("MA3", "D"))
    route("VG", ("MA2", "D"), ("MA4", "D"))
    # start-up
    route("SU", ("MS1", "D"), ("MS2", "D"))
    for k, (kind, net) in enumerate((("opin", "VREF"), ("iopin", "VDD"), ("iopin", "VSS"))):
        d.port(kind, net, at=(0 + 300 * k, 520))
    (PROJECT / "topology").mkdir(exist_ok=True)
    d.save(PROJECT / "topology" / "bgr_banba.sch")
    sym, _ = symbol([], ["VREF"], ["VDD"], ["VSS"])
    (PROJECT / "topology" / "bgr_banba.sym").write_text(sym, newline="\n")


if __name__ == "__main__":
    topology()
    print("wrote", PROJECT / "topology")
