"""Draws this project from devstdin's schematics -- run once; the drawings are then
ordinary user content.

    python projects/ldo-tt08-zoom/source/make_drawings.py

Source: the LDO of devstdin's Tiny Tapeout 8 chip ``tt_um_devstdin_LDO_OSC``
(https://github.com/devstdin/tt08-ldo-bg-ref-osc, ``tt08/ip/ldo/xschem``,
commit 092864a, Apache-2.0; copies in ``source/devstdin/``). Silicon proven:
devstdin measured 1.842 V out at 20 C and about 160 ohm of output impedance.

The two cells ``ldo`` (divider) and ``ldoota`` (amplifier with its output
stage) become one cell, ``ldo_tt08``, with devstdin's device names and sizes
-- checked against ``source/devstdin/ldoota.sch`` and ``ldo.sch`` when this
runs:

- **error amplifier**: a symmetrical OTA. NMOS pair MDL (VREF) / MDR (FBIN),
  tail MMIR2; PMOS diode loads MMIRL/MMIRR; MMIRR mirrored 1:5 into MO, MMIRL
  1:1 into MMIRL1 and on through the NMOS mirror MMIRL2 -> MMIR3 (1:5): MO and
  MMIR3 meet at VOT.
- **output stage**: PMOS pass device MOT (20 x 20/0.5) from VDD to VLDO, its
  current sink MOB (4 x IB).
- **bias**: IB (10 uA, an input from the chip's reference) into the diode
  MMIR1, mirrored into the tail (1:1) and MOB (1:4).
- **compensation**: C1 (16 MIM units, 13 pF) in series with R1 (3 kohm) from
  VOT to VLDO.
- **divider**: RT 40 um over RB 85 um of xhigh_po (1.41 um wide), so VLDO =
  VREF (1 + RT/RB) = 1.47 VREF. The feedback pin is left open: FBOUT is the
  divider's tap, FBIN the amplifier's input; the chip ties them together, the
  loop testbench breaks the loop between them.

Left out: the ten dummy transistors (all four terminals on a rail), which carry
no current. devstdin's LVS reports one property error: the taped-out layout's
RB is 2 x 40 um in series (80 um), not the schematic's 85 um -- this project
takes the schematic, as devstdin's own simulations do.

Loop polarity: VLDO up -> FBIN (MDR) up -> NR's current up -> MO pulls VOT up
-> MOT's current down -> VLDO down.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT.parents[1] / "src"))

from analog_sizing.drawing import Drawing, symbol  # noqa: E402

#: every transistor: model, d/g/s/b, size (mult = devstdin's unit count) -- and
#: where it sits. devstdin's internal nets are renamed: net1 NL, net2 NR,
#: net3 TAIL, net4 NM, net5 CZ, vot VOT; INP is VREF, INN is FBIN.
DEVICES = {
    "MMIRL1": dict(model="pfet_g5v0d10v5", d="NM", g="NL", s="VDD", b="VDD", L=2, W=20, mult=1, at=(0, 0)),
    "MMIRL": dict(model="pfet_g5v0d10v5", d="NL", g="NL", s="VDD", b="VDD", L=2, W=20, mult=1, at=(260, 0)),
    "MMIRR": dict(model="pfet_g5v0d10v5", d="NR", g="NR", s="VDD", b="VDD", L=2, W=20, mult=1, at=(520, 0),
                  flip=True),
    "MO": dict(model="pfet_g5v0d10v5", d="VOT", g="NR", s="VDD", b="VDD", L=2, W=20, mult=5, at=(780, 0)),
    "MOT": dict(model="pfet_g5v0d10v5", d="VLDO", g="VOT", s="VDD", b="VDD", L=0.5, W=20, mult=20,
                at=(1100, 0)),
    "MDL": dict(model="nfet_g5v0d10v5", d="NL", g="VREF", s="TAIL", b="VSS", L=2, W=20, mult=5, at=(260, 160)),
    "MDR": dict(model="nfet_g5v0d10v5", d="NR", g="FBIN", s="TAIL", b="VSS", L=2, W=20, mult=5, at=(520, 160),
                flip=True),
    "MMIR1": dict(model="nfet_g5v0d10v5", d="IB", g="IB", s="VSS", b="VSS", L=2, W=20, mult=1, at=(0, 320)),
    "MMIR2": dict(model="nfet_g5v0d10v5", d="TAIL", g="IB", s="VSS", b="VSS", L=2, W=20, mult=1, at=(390, 320)),
    "MOB": dict(model="nfet_g5v0d10v5", d="VLDO", g="IB", s="VSS", b="VSS", L=2, W=20, mult=4, at=(1100, 320)),
    "MMIRL2": dict(model="nfet_g5v0d10v5", d="NM", g="NM", s="VSS", b="VSS", L=2, W=20, mult=1, at=(0, 480)),
    "MMIR3": dict(model="nfet_g5v0d10v5", d="VOT", g="NM", s="VSS", b="VSS", L=2, W=20, mult=5, at=(780, 480)),
}
#: the poly resistors: pins, length (um, 1.41 um wide) and place
RESISTORS = {
    "R1": dict(p="CZ", m="VLDO", b="VSS", L=2, at=(1000, 240)),
    "RT": dict(p="VLDO", m="FBOUT", b="VSS", L=40, at=(1300, 160)),
    "RB": dict(p="FBOUT", m="VSS", b="VSS", L=85, at=(1300, 320)),
}
#: the compensation capacitor: 16 units of 20 x 20 um
C1 = dict(c0="CZ", c1="VOT", W=20, L=20, mf=16, at=(920, 160))

PORTS = [("ipin", "VREF"), ("ipin", "FBIN"), ("ipin", "IB"), ("opin", "VLDO"), ("opin", "FBOUT"),
         ("iopin", "VDD"), ("iopin", "VSS")]


def check_against_source() -> None:
    """Every device's model and size as devstdin drew it."""
    attrs = {}
    for name in ("ldoota.sch", "ldo.sch"):
        text = (HERE / "devstdin" / name).read_text()
        for m in re.finditer(r"^C \{sky130_fd_pr/(\w+)\.sym\} [^{]*\{(.*?)\}", text, re.M | re.S):
            kv = dict(re.findall(r"(\w+)=(\S+)", m.group(2)))
            attrs[kv["name"]] = (m.group(1), kv)
    for name, dev in DEVICES.items():
        sym, kv = attrs[name]
        got = (sym, float(kv["L"]), float(kv["W"]), int(kv.get("mult", 1)))
        assert got == (dev["model"], dev["L"], dev["W"], dev["mult"]), (name, got)
    for name, r in RESISTORS.items():
        sym, kv = attrs[name]
        assert (sym, float(kv["L"])) == ("res_xhigh_po_1p41", r["L"]), (name, sym, kv)
    sym, kv = attrs["C1"]
    assert (sym, float(kv["W"]), float(kv["L"]), int(kv["MF"])) == ("cap_mim_m3_1", C1["W"], C1["L"], C1["mf"])
    dummies = sorted(n for n, (s, kv) in attrs.items() if "fet" in s and n not in DEVICES)
    assert len(dummies) == 10, dummies            # the ones left out


def topology() -> None:
    d = Drawing()
    for name, dev in DEVICES.items():
        kw = {k: v for k, v in dev.items() if k not in ("at", "flip")}
        d.mos(name, **kw, at=dev["at"], flip=dev.get("flip", False))
    for name, r in RESISTORS.items():
        d.resistor(name, "res_xhigh_po_1p41", p=r["p"], m=r["m"], b=r["b"], L=r["L"], at=r["at"])
    d.mim("C1", c0=C1["c0"], c1=C1["c1"], W=C1["W"], L=C1["L"], mf=C1["mf"], at=C1["at"])
    for k, (kind, net) in enumerate(PORTS):
        d.port(kind, net, at=(-80 + 160 * k, 660))
    d.save(PROJECT / "topology" / "ldo_tt08.sch")
    sym, _ = symbol(["VREF", "FBIN", "IB"], ["VLDO", "FBOUT"], ["VDD"], ["VSS"])
    (PROJECT / "topology" / "ldo_tt08.sym").write_text(sym, newline="\n")


# ----------------------------------------------------------------------
# testbenches: devstdin's conditions (ldo_tb.sch) at the chip's 3.3 V supply
# ----------------------------------------------------------------------
SOCKET_SYM, SOCKET_PINS = symbol(["REF", "FBIN", "IB"], ["OUT", "FBOUT"], ["VIN"], ["VSS"])


def ldo(d: Drawing, s: str, at_x: int, *, vin: str, load: str, cap: str = "'CL_F'",
        fbin: str | None = None, step: str | None = None, meter: bool = False) -> None:
    """One regulator with its bias current, load and capacitor. ``s`` suffixes every
    net, so a bench can hold several copies; ``fbin`` other than the divider's tap
    breaks the loop; ``step`` adds a transient load current on top of ``load``;
    ``meter`` reads the load current through a 0 V source VM<s>."""
    out, fb = f"OUT{s}", f"FB{s}"
    d.instance("dut_ldo_tt08.sym", f"name=x{s.lower() or '1'}", SOCKET_PINS,
               {"REF": "REF", "FBIN": fbin or fb, "IB": f"IB{s}", "OUT": out, "FBOUT": fb,
                "VIN": vin, "VSS": "0"}, (at_x, 0))
    y = 260
    d.source(f"Ib{s}", "isource", "0", f"IB{s}", "'IB_A'", at=(at_x - 120, y))   # 10 uA into IB
    if meter:
        d.source(f"VM{s}", "vsource", out, f"LD{s}", "0", at=(at_x + 40, y))
        d.source(f"IL{s}", "isource", f"LD{s}", "0", load, at=(at_x + 40, y + 160))
    else:
        d.source(f"IL{s}", "isource", out, "0", load, at=(at_x + 40, y))
    if step:
        d.source(f"ILT{s}", "isource", out, "0", step, at=(at_x + 40, y + 160))
    d.source(f"CL{s}", "capa", out, "0", cap, at=(at_x + 120, y))


def write(d: Drawing, name: str, control: str, at=(900, -200)) -> None:
    d.code(".control\n  save all\n" + control.strip("\n") + "\n  write\n  quit 0\n.endc", at=at)
    d.save(PROJECT / "testbenches" / f"{name}.sch")


def testbenches() -> None:
    (PROJECT / "testbenches" / "dut_ldo_tt08.sym").write_text(SOCKET_SYM, newline="\n")

    # OP -- the bias testbench: nominal load, nominal supply
    d = Drawing()
    d.source("Vsup", "vsource", "VIN", "0", "'VDD_V'", at=(-400, 0))
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    ldo(d, "", 0, vin="VIN", load="'ILOAD_A'")
    write(d, "siso_ldo_OP", """
  op
  * output voltage [V] and supply current [uA] at the nominal load
  let vout_v = v(OUT)
  let isup_ua = abs(i(vsup)) * 1e6
  echo MEAS vout_v $&vout_v
  echo MEAS isup_ua $&isup_ua""")

    # REG -- four copies: a nominal load, b no load, c the load step's top, d low supply
    d = Drawing()
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    for k, (s, vin, load) in enumerate((("a", "'VDD_V'", "'ILOAD_A'"), ("b", "'VDD_V'", "'ILOAD_MIN_A'"),
                                        ("c", "'VDD_V'", "'ILOAD_MAX_A'"), ("d", "'VDD_LO_V'", "'ILOAD_A'"))):
        d.source(f"Vin{s}", "vsource", f"IN{s}", "0", vin, at=(-400, 400 + 200 * k))
        ldo(d, s, 600 * k, vin=f"IN{s}", load=load, meter=s in "bc")
    write(d, "siso_ldo_REG", """
  op
  * each a magnitude: the output moving either way is a regulation error
  * load regulation [mV/mA = ohm]: no load (b) to the step's top (c)
  let load_reg_mv_per_ma = abs(v(OUTb) - v(OUTc)) / abs(i(vmc) - i(vmb))
  * line regulation [mV/V]: low supply (d) to nominal (a), nominal load
  let line_reg_mv_per_v = abs(v(OUTa) - v(OUTd)) * 1e3 / (v(INa) - v(INd))
  * quiescent current from the supply at no load [uA] (IB comes from the bench)
  let iq_ua = abs(i(vinb)) * 1e6
  echo MEAS load_reg_mv_per_ma $&load_reg_mv_per_ma
  echo MEAS line_reg_mv_per_v $&line_reg_mv_per_v
  echo MEAS iq_ua $&iq_ua""", at=(2600, -200))

    # LOOP -- the loop gain, broken between FBOUT and FBIN: DC closes through
    # 4 GH, AC enters through 4 GF; devstdin's 50 pF; nominal (n) and top (h) load
    d = Drawing()
    d.source("Vsup", "vsource", "VIN", "0", "'VDD_V'", at=(-400, 0))
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    for k, (s, load) in enumerate((("n", "'ILOAD_A'"), ("h", "'ILOAD_MAX_A'"))):
        x = 900 * k
        ldo(d, s, x, vin="VIN", load=load, cap="'CL_LOOP_F'", fbin=f"FBI{s}")
        d.source(f"LFB{s}", "ind", f"FB{s}", f"FBI{s}", "4G", at=(x + 220, 260))
        d.source(f"CFB{s}", "capa", f"FBI{s}", f"AC{s}", "4G", at=(x + 300, 260))
        d.source(f"Vac{s}", "vsource", f"AC{s}", "0", "dc 0 ac 1", at=(x + 300, 420))
    lines = ["  ac dec 20 1m 1g",
             "  * loop gain T = -v(FBOUT)/v(FBIN): DC gain [dB], unity-gain frequency [kHz],",
             "  * phase margin [deg] relative to the low-frequency phase"]
    for s, tag in (("n", ""), ("h", "_max")):
        lines += [f"  let lg{s} = v(FB{s}) / v(FBI{s})", f"  let lg{s}_db = db(lg{s})",
                  f"  let ph{s} = 180/pi * cph(lg{s})",
                  f"  meas ac lg{tag}_db find lg{s}_db at=1m", f"  meas ac ugf{s} when lg{s}_db=0",
                  f"  meas ac ph{s}_dc find ph{s} at=1m", f"  meas ac ph{s}_u find ph{s} when lg{s}_db=0",
                  f"  let ugf{tag}_khz = ugf{s} / 1e3", f"  let pm{tag}_deg = 180 + (ph{s}_u - ph{s}_dc)",
                  f"  echo MEAS lg{tag}_db $&lg{tag}_db", f"  echo MEAS ugf{tag}_khz $&ugf{tag}_khz",
                  f"  echo MEAS pm{tag}_deg $&pm{tag}_deg"]
    write(d, "siso_ldo_LOOP", "\n".join(lines), at=(2000, -200))

    # PSRR -- supply to output at the nominal load, closed loop; devstdin's 10 Hz
    d = Drawing()
    d.source("Vsup", "vsource", "VIN", "0", "dc 'VDD_V' ac 1", at=(-400, 0))
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    ldo(d, "", 0, vin="VIN", load="'ILOAD_A'")
    write(d, "siso_ldo_PSRR", """
  ac dec 20 1 100meg
  * power-supply rejection at 10 Hz, nominal load [dB]
  let psr = -db(v(OUT))
  meas ac psrr_db find psr at=10
  echo MEAS psrr_db $&psrr_db""")

    # NOISE -- the regulator's own noise, referred to its reference input (the
    # reference itself noiseless, as in devstdin's noise simulation); x1.47 at VLDO
    d = Drawing()
    d.source("Vsup", "vsource", "VIN", "0", "'VDD_V'", at=(-400, 0))
    d.source("Vref", "vsource", "REF", "0", "dc 'VREF_V' ac 1", at=(-400, 200))
    ldo(d, "", 0, vin="VIN", load="'ILOAD_A'")
    write(d, "siso_ldo_NOISE", """
  let npd = 20
  let fstart = 1
  let fspot = 10e3
  noise v(OUT) Vref dec 20 1 100meg
  * noise density referred to VREF at fspot [nV/sqrt(Hz)]
  setplot noise1
  let idx = npd * log10(fspot/fstart)
  let vnoise_nv_rthz = inoise_spectrum[$&idx] * 1e9
  echo MEAS vnoise_nv_rthz $&vnoise_nv_rthz
  write
  set appendwrite
  setplot noise2
  let vnoise_rms_uv_rms = inoise_total * 1e6
  echo MEAS vnoise_rms_uv_rms $&vnoise_rms_uv_rms""")

    # TRAN -- devstdin's two transients: a load step of +200 uA on the nominal
    # load (l), and a 1 V supply step (v), 4 us edges; each the output's peak to peak
    d = Drawing()
    d.source("Vsup", "vsource", "VIN", "0", "'VDD_V'", at=(-400, 0))
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    ldo(d, "l", 0, vin="VIN", load="'ILOAD_A'",
        step="pwl(0 0 1u 0 5u 'ILOAD_MAX_A - ILOAD_A' 10u 'ILOAD_MAX_A - ILOAD_A' 15u 0)")
    d.source("Vsupv", "vsource", "INv", "VSTEP", "'VDD_V'", at=(-400, 600))
    d.source("Vstep", "vsource", "VSTEP", "0", "pwl(0 0 1u 0 5u 1 10u 1 15u 0)", at=(-400, 800))
    ldo(d, "v", 900, vin="INv", load="'ILOAD_A'")
    write(d, "siso_ldo_TRAN", """
  tran 50n 20u
  * peak-to-peak output over the load step and the line step [mV]
  meas tran lmax max v(OUTl) from=0.5u to=20u
  meas tran lmin min v(OUTl) from=0.5u to=20u
  meas tran vmax max v(OUTv) from=0.5u to=20u
  meas tran vmin min v(OUTv) from=0.5u to=20u
  let load_tran_mv = (lmax - lmin) * 1e3
  let line_tran_mv = (vmax - vmin) * 1e3
  echo MEAS load_tran_mv $&load_tran_mv
  echo MEAS line_tran_mv $&line_tran_mv""", at=(2000, -200))


if __name__ == "__main__":
    check_against_source()
    for sub in ("topology", "testbenches"):
        (PROJECT / sub).mkdir(parents=True, exist_ok=True)
    topology()
    testbenches()
    print("wrote", PROJECT / "topology", "and", PROJECT / "testbenches")
