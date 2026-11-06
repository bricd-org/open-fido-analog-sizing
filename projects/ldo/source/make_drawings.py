"""Draws this project -- run once; the drawings are then ordinary user content.

    python projects/ldo/source/make_drawings.py

A textbook low-dropout regulator, drawn here rather than imported:

- **error amplifier**: a five-transistor OTA -- low-Vt NMOS pair M1/M2 (so a
  0.9 V reference leaves its tail headroom), PMOS mirror load M3/M4, NMOS
  tail M5 biased by V1;
- **pass device**: PMOS MP from VIN to VOUT, its gate driven by the OTA;
- **feedback**: the FB pin. The divider is outside, as on an adjustable LDO:
  each testbench sets VOUT with RT/RB, and the loop testbench can break the
  loop at FB without touching the circuit.

Loop polarity: VOUT up -> FB (M1, the diode side) up -> gate up -> MP's
current down -> VOUT down. VREF goes to M2.

Starting sizes, from the lookup tables (the flows re-size everything): the
OTA at 10 uA (pair gm/ID 16, load and tail 10), MP at gm/ID 8 for 10 mA with
0.6 V across it.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT.parents[1] / "src"))

from analog_sizing.drawing import Drawing, symbol  # noqa: E402


#: every device: model, d/g/s/b, size -- and where it sits (origin, mirrored)
DEVICES = {
    "M3": dict(model="pfet_01v8", d="N1", g="N1", s="VIN", b="VIN", L=0.3, W=1.4, at=(0, 0)),
    "M1": dict(model="nfet_01v8_lvt", d="N1", g="FB", s="TAIL", b="VSS", L=0.5, W=1.8, at=(0, 140)),
    "M4": dict(model="pfet_01v8", d="GATE", g="N1", s="VIN", b="VIN", L=0.3, W=1.4, at=(260, 0), flip=True),
    "M2": dict(model="nfet_01v8_lvt", d="GATE", g="VREF", s="TAIL", b="VSS", L=0.5, W=1.8, at=(260, 140),
               flip=True),
    "M5": dict(model="nfet_01v8", d="TAIL", g="VB", s="VSS", b="VSS", L=1, W=2.4, at=(110, 280)),
    # 1116 um in all: two instances, as sky130's model bins stop at 1.01 mm each
    "MP": dict(model="pfet_01v8", d="VOUT", g="GATE", s="VIN", b="VIN", L=0.15, W=558, mult=2, at=(460, 0)),
}


def route(d: Drawing, pins: dict, net: str, *points) -> None:
    """A wire through pins ``("M1", "D")`` and corners ``(x, y)``; every pin on it
    must already carry ``net`` (connectivity is by name -- the wire only shows it)."""
    xy = []
    for p in points:
        if isinstance(p[0], str):
            dev, pin = p
            assert DEVICES[dev][pin.lower()] == net, (dev, pin, net)
            xy.append(pins[dev][pin])
        else:
            xy.append(p)
    d.wire(*xy, net=net)


def topology() -> None:
    d = Drawing()
    pins = {}
    for name, dev in DEVICES.items():
        kw = {k: v for k, v in dev.items() if k not in ("at", "flip")}
        pins[name] = d.mos(name, **kw, at=dev["at"], flip=dev.get("flip", False))
    d.source("V1", "vsource", "VB", "VSS", "0.77", at=(20, 340))
    # the OTA: each side's load over its input, the tail under both
    route(d, pins, "N1", ("M3", "D"), ("M1", "D"))
    route(d, pins, "GATE", ("M4", "D"), ("M2", "D"))
    route(d, pins, "TAIL", ("M1", "S"), (20, 210), (130, 210))
    route(d, pins, "TAIL", ("M2", "S"), (240, 210), (130, 210))
    route(d, pins, "TAIL", (130, 210), ("M5", "D"))
    for k, (kind, net) in enumerate((("ipin", "VREF"), ("ipin", "FB"), ("opin", "VOUT"),
                                     ("iopin", "VIN"), ("iopin", "VSS"))):
        d.port(kind, net, at=(-80 + 140 * k, 480))
    d.save(PROJECT / "topology" / "ldo_pmos.sch")
    sym, _ = symbol(["VREF", "FB"], ["VOUT"], ["VIN"], ["VSS"])
    (PROJECT / "topology" / "ldo_pmos.sym").write_text(sym, newline="\n")


# ----------------------------------------------------------------------
# testbenches
# ----------------------------------------------------------------------
SOCKET_SYM, SOCKET_PINS = symbol(["REF", "FB"], ["OUT"], ["VIN"], ["VSS"])


def ldo(d: Drawing, s: str, at_x: int, *, vin: str, load: str, fb: str | None = None,
        gnd: str = "0", cap: bool = True, meter: bool = False) -> None:
    """One regulator with its divider and load. ``s`` suffixes every net, so a
    bench can hold several copies; ``fb`` other than the divider breaks the loop."""
    out, div = f"OUT{s}", f"DIV{s}"
    d.instance("dut_ldo.sym", f"name=x{s.lower() or '1'}", SOCKET_PINS,
               {"REF": "REF", "FB": fb or div, "OUT": out, "VIN": vin, "VSS": gnd}, (at_x, 0))
    y = 260
    d.source(f"RT{s}", "res", out, div, "'RT_OHM'", at=(at_x - 120, y))
    d.source(f"RB{s}", "res", div, "0", "'RB_OHM'", at=(at_x - 40, y))
    if meter:                                     # a 0 V source reads the load current
        d.source(f"VM{s}", "vsource", out, f"LD{s}", "0", at=(at_x + 40, y))
        d.source(f"IL{s}", "isource", f"LD{s}", "0", load, at=(at_x + 40, y + 160))
    else:
        d.source(f"IL{s}", "isource", out, "0", load, at=(at_x + 40, y))
    if cap:
        d.source(f"CL{s}", "capa", out, f"ESR{s}", "'CL_F'", at=(at_x + 120, y))
        d.source(f"RESR{s}", "res", f"ESR{s}", "0", "'ESR_OHM'", at=(at_x + 120, y + 160))


def write(d: Drawing, name: str, control: str, at=(900, -200)) -> None:
    d.code(".control\n  save all\n" + control.strip("\n") + "\n  write\n  quit 0\n.endc", at=at)
    d.save(PROJECT / "testbenches" / f"{name}.sch")


def testbenches() -> None:
    (PROJECT / "testbenches" / "dut_ldo.sym").write_text(SOCKET_SYM, newline="\n")

    # OP -- the bias testbench: full load, nominal supply
    d = Drawing()
    d.source("Vsup", "vsource", "VIN", "0", "'VIN_V'", at=(-400, 0))
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    d.source("Vgnd", "vsource", "GQ", "0", "0", at=(-400, 400))
    ldo(d, "", 0, vin="VIN", load="'ILOAD_MAX_A'", gnd="GQ")
    write(d, "siso_ldo_OP", """
  op
  * output voltage [V] and ground current [uA] at full load
  let vout_v = v(OUT)
  let ignd_ua = abs(i(vgnd)) * 1e6
  echo MEAS vout_v $&vout_v
  echo MEAS ignd_ua $&ignd_ua""")

    # REG -- four copies: a full load, b no load, c low supply, d at dropout
    d = Drawing()
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    d.source("Vgndb", "vsource", "GQb", "0", "0", at=(-400, 400))
    for k, (s, vin, load) in enumerate((("a", "'VIN_V'", "'ILOAD_MAX_A'"), ("b", "'VIN_V'", "'ILOAD_MIN_A'"),
                                        ("c", "'VIN_LO_V'", "'ILOAD_MAX_A'"), ("d", "'VIN_DO_V'", "'ILOAD_MAX_A'"))):
        d.source(f"Vin{s}", "vsource", f"IN{s}", "0", vin, at=(-400 + 0 * k, 600 + 200 * k))
        ldo(d, s, 600 * k, vin=f"IN{s}", load=load, gnd="GQb" if s == "b" else "0",
            cap=False, meter=s in "ab")
    write(d, "siso_ldo_REG", """
  op
  * each a magnitude: the output moving either way is a regulation error
  * load regulation [mV/mA]: no load (b) to full load (a), over the load current change
  let load_reg_mv_per_ma = abs(v(OUTb) - v(OUTa)) / abs(i(vma) - i(vmb))
  * line regulation [mV/V]: low supply (c) to nominal (a), at full load
  let line_reg_mv_per_v = abs(v(OUTa) - v(OUTc)) * 1e3 / (v(INa) - v(INc))
  * dropout [mV]: how far the output moves at VIN_DO_V (d), full load
  let dropout_err_mv = abs(v(OUTa) - v(OUTd)) * 1e3
  * quiescent (ground) current at no load [uA]
  let iq_ua = abs(i(vgndb)) * 1e6
  echo MEAS load_reg_mv_per_ma $&load_reg_mv_per_ma
  echo MEAS line_reg_mv_per_v $&line_reg_mv_per_v
  echo MEAS dropout_err_mv $&dropout_err_mv
  echo MEAS iq_ua $&iq_ua""", at=(2600, -200))

    # LOOP -- the loop gain, broken at FB: DC closes through 4 GH, AC enters
    # through 4 GF; at heavy (h) and light (l) load
    d = Drawing()
    d.source("Vsup", "vsource", "VIN", "0", "'VIN_V'", at=(-400, 0))
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    for k, (s, load) in enumerate((("h", "'ILOAD_MAX_A'"), ("l", "'ILOAD_MIN_A'"))):
        x = 900 * k
        ldo(d, s, x, vin="VIN", load=load, fb=f"FB{s}")
        d.source(f"LFB{s}", "ind", f"DIV{s}", f"FB{s}", "4G", at=(x + 200, 260))
        d.source(f"CFB{s}", "capa", f"FB{s}", f"AC{s}", "4G", at=(x + 280, 260))
        d.source(f"Vac{s}", "vsource", f"AC{s}", "0", "dc 0 ac 1", at=(x + 280, 420))
    lines = ["  ac dec 20 1m 100meg",
             "  * loop gain T = -v(DIV)/v(FB): DC gain [dB], unity-gain frequency [kHz],",
             "  * phase margin [deg] relative to the low-frequency phase"]
    for s, tag in (("h", "heavy"), ("l", "light")):
        lines += [f"  let lg{s} = v(DIV{s}) / v(FB{s})", f"  let lg{s}_db = db(lg{s})",
                  f"  let ph{s} = 180/pi * cph(lg{s})",
                  f"  meas ac lg_{tag}_db find lg{s}_db at=1m", f"  meas ac ugf{s} when lg{s}_db=0",
                  f"  meas ac ph{s}_dc find ph{s} at=1m", f"  meas ac ph{s}_u find ph{s} when lg{s}_db=0",
                  f"  let ugf_{tag}_khz = ugf{s} / 1e3", f"  let pm_{tag}_deg = 180 + (ph{s}_u - ph{s}_dc)",
                  f"  echo MEAS lg_{tag}_db $&lg_{tag}_db", f"  echo MEAS ugf_{tag}_khz $&ugf_{tag}_khz",
                  f"  echo MEAS pm_{tag}_deg $&pm_{tag}_deg"]
    write(d, "siso_ldo_LOOP", "\n".join(lines), at=(2000, -200))

    # PSRR -- supply to output at full load, closed loop
    d = Drawing()
    d.source("Vsup", "vsource", "VIN", "0", "dc 'VIN_V' ac 1", at=(-400, 0))
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    ldo(d, "", 0, vin="VIN", load="'ILOAD_MAX_A'")
    write(d, "siso_ldo_PSRR", """
  ac dec 20 1 100meg
  * power-supply rejection at 1 kHz, full load [dB]
  let psr = -db(v(OUT))
  meas ac psrr_db find psr at=1e3
  echo MEAS psrr_db $&psrr_db""")

    # TRAN -- a load step, no load to full load and back, 1 us edges
    d = Drawing()
    d.source("Vsup", "vsource", "VIN", "0", "'VIN_V'", at=(-400, 0))
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    ldo(d, "", 0, vin="VIN",
        load="pulse('ILOAD_MIN_A' 'ILOAD_MAX_A' 20u 1u 1u 100u 400u)")
    write(d, "siso_ldo_TRAN", """
  tran 50n 220u
  * load-transient undershoot and overshoot [mV]: each excursion past the level
  * the output settles to after the step -- full load (vfl), then no load (vnl)
  * -- so the static load regulation is not counted twice
  meas tran vnl find v(OUT) at=19u
  meas tran vmin min v(OUT) from=20u to=120u
  meas tran vfl find v(OUT) at=119u
  meas tran vmax max v(OUT) from=121u to=220u
  let undershoot_mv = (vfl - vmin) * 1e3
  let overshoot_mv = (vmax - vnl) * 1e3
  echo MEAS undershoot_mv $&undershoot_mv
  echo MEAS overshoot_mv $&overshoot_mv""")


if __name__ == "__main__":
    for sub in ("topology", "testbenches"):
        (PROJECT / sub).mkdir(parents=True, exist_ok=True)
    topology()
    testbenches()
    print("wrote", PROJECT / "topology", "and", PROJECT / "testbenches")
