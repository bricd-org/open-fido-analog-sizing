"""Draws this project from devstdin's schematics -- run once; the drawings are then
ordinary user content.

    python projects/bgr-tt08-zoom/source/make_drawings.py

Source: the bandgap ``bmbg`` of devstdin's Tiny Tapeout 8 chip
``tt_um_devstdin_LDO_OSC`` (https://github.com/devstdin/tt08-ldo-bg-ref-osc,
``tt08/ip/bmbg/xschem``, commit 092864a, Apache-2.0; copies in
``source/devstdin/``). Silicon proven: the chip's LDO (CS2) regulates from it.

``bmbg`` and its OTA ``bmbgota`` (CS1) become one cell, ``bgr_tt08``, with
devstdin's names -- the OTA's devices prefixed ``MA``/``RA``/``CA`` and its
internal nets ``A*``, as the bandgap's own nets are called vl, vr and vt too.
Sizes are checked against ``source/devstdin/`` when this runs. The bandgap's
connectivity was read from the schematic's geometry (its OTA symbol is not in
devstdin's repository, so Xschem cannot netlist it), the resolver checked on
``ldoota.sch`` against Xschem's own netlist.

- **core**: three equal PMOS sources MSIT, MSIT1, MSIT2 (20/1) on the OTA's
  output VT. Left branch: RREF8 (21 um) into Q1 (one substrate PNP). Right
  branch: RREF7 (21 um), then RREF2 (7 um, 10.4 kohm) into eight parallel
  PNPs (Q2, Q4-Q10). The OTA holds VL = VR, so RREF2 carries
  I = VT ln(8) / RREF2 ~ 5.2 uA, PTAT.
- **output**: MSIT2's copy of I through RREF1 (67 um, 99 kohm) into Q3:
  VREF = VEB3 + I RREF1 ~ 1.21 V.
- **startup**: MSIT3 (5 x 20/1) into RSU (640 kohm); while the core is off its
  drain VSU sits low and MSIT4 pulls VT down, turning the sources on.
- **OTA**: CS1's two-stage Miller OTA, INN = VL, INP = VR, out VT; its bias
  current IB (10 uA) leaves through the IB pin to the chip's reference.

Left out: the two dummy PMOS and six dummy resistors (every terminal on a rail).
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT.parents[1] / "src"))

from analog_sizing.drawing import Drawing, symbol  # noqa: E402

P5, N5 = "pfet_g5v0d10v5", "nfet_g5v0d10v5"
#: the bandgap's transistors (devstdin's bmbg nets: #net3 NL, #net4 NR, #net1 E8,
#: #net2 E3, vl VL, vr VR, vt VT, vsu VSU)
CORE = {
    "MSIT": dict(model=P5, d="NL", g="VT", s="VDD", b="VDD", L=1, W=20, mult=1, at=(0, 0)),
    "MSIT1": dict(model=P5, d="NR", g="VT", s="VDD", b="VDD", L=1, W=20, mult=1, at=(300, 0)),
    "MSIT2": dict(model=P5, d="VREF", g="VT", s="VDD", b="VDD", L=1, W=20, mult=1, at=(1500, 0)),
    "MSIT3": dict(model=P5, d="VSU", g="VT", s="VDD", b="VDD", L=1, W=20, mult=5, at=(-400, 0)),
    "MSIT4": dict(model=P5, d="VSS", g="VSU", s="VT", b="VDD", L=0.5, W=20, mult=1, at=(-300, 240)),
}
#: CS1's OTA, prefixed (bmbgota nets vl AVL, vr AVR, vt AVT, net1 ACZ)
OTA = {
    "MAMIR1": dict(model=P5, d="IB", g="IB", s="VDD", b="VDD", L=2, W=5, mult=1, at=(0, 700)),
    "MAMIR2": dict(model=P5, d="AVT", g="IB", s="VDD", b="VDD", L=2, W=5, mult=2, at=(300, 700)),
    "MAMIR3": dict(model=P5, d="VT", g="IB", s="VDD", b="VDD", L=2, W=5, mult=3, at=(800, 700)),
    "MADL": dict(model=P5, d="AVL", g="VL", s="AVT", b="VDD", L=1, W=20, mult=8, at=(200, 860)),
    "MADR": dict(model=P5, d="AVR", g="VR", s="AVT", b="VDD", L=1, W=20, mult=8, at=(460, 860), flip=True),
    "MAMIRL": dict(model=N5, d="AVL", g="AVL", s="VSS", b="VSS", L=2, W=5, mult=4, at=(200, 1020)),
    "MAMIRR": dict(model=N5, d="AVR", g="AVL", s="VSS", b="VSS", L=2, W=5, mult=4, at=(460, 1020), flip=True),
    "MAO": dict(model=N5, d="VT", g="AVR", s="VSS", b="VSS", L=2, W=5, mult=4, at=(800, 1020)),
}
DEVICES = {**CORE, **OTA}
#: poly resistors: model, pins, length, place
RESISTORS = {
    "RREF8": dict(model="res_xhigh_po_1p41", p="NL", m="VL", b="VSS", L=21, at=(20, 160)),
    "RREF7": dict(model="res_xhigh_po_1p41", p="NR", m="VR", b="VSS", L=21, at=(320, 160)),
    "RREF2": dict(model="res_xhigh_po_1p41", p="VR", m="E8", b="VSS", L=7, at=(320, 320)),
    "RREF1": dict(model="res_xhigh_po_1p41", p="VREF", m="E3", b="VSS", L=67, at=(1520, 160)),
    "RSU": dict(model="res_xhigh_po_0p69", p="VSU", m="VSS", b="VSS", L=203, at=(-380, 160)),
    "RA1": dict(model="res_xhigh_po_1p41", p="ACZ", m="AVR", b="VSS", L=7, at=(620, 940)),
}
#: the substrate PNPs (emitter; collector and base both on VSS): Q1 the unit,
#: Q2 and Q4-Q10 the eight in parallel, Q3 under RREF1
PNPS = {"Q1": "VL", **{f"Q{k}": "E8" for k in (2, 4, 5, 6, 7, 8, 9, 10)}, "Q3": "E3"}
PNP_MODEL = "pnp_05v5_W3p40L3p40"
CA1 = dict(c0="ACZ", c1="VT", W=16, L=30, mf=1, at=(700, 860))
PORTS = [("opin", "VREF"), ("iopin", "IB"), ("iopin", "VDD"), ("iopin", "VSS")]


def check_against_source() -> None:
    def attrs(name):
        out = {}
        text = (HERE / "devstdin" / name).read_text()
        for m in re.finditer(r"^C \{sky130_fd_pr/(\w+)\.sym\} [^{]*\{(.*?)\}", text, re.M | re.S):
            kv = dict(re.findall(r"(\w+)=(\S+)", m.group(2)))
            out[kv["name"]] = (m.group(1), kv)
        return out

    core, ota = attrs("bmbg.sch"), attrs("bmbgota.sch")
    for name, dev in DEVICES.items():
        sym, kv = core[name] if name in CORE else ota["M" + name[2:]]
        got = (sym, float(kv["L"]), float(kv["W"]), int(kv.get("mult", 1)))
        assert got == (dev["model"], dev["L"], dev["W"], dev["mult"]), (name, got)
    for name, r in RESISTORS.items():
        sym, kv = core[name] if name in core else ota["R" + name[2:]]
        assert (sym, float(kv["L"])) == (r["model"], r["L"]), (name, sym, kv)
    for name in PNPS:
        assert core[name][1]["model"] == PNP_MODEL, name
    sym, kv = ota["C1"]
    assert (float(kv["W"]), float(kv["L"]), int(kv["MF"])) == (CA1["W"], CA1["L"], CA1["mf"])
    left = sorted(n for n in core if n not in DEVICES and n not in RESISTORS and n not in PNPS)
    assert left == ["MSIT5", "MSIT6", "RREF10", "RREF3", "RREF4", "RREF5", "RREF6", "RREF9"], left


def topology() -> None:
    d = Drawing()
    for name, dev in DEVICES.items():
        kw = {k: v for k, v in dev.items() if k not in ("at", "flip")}
        d.mos(name, **kw, at=dev["at"], flip=dev.get("flip", False))
    for name, r in RESISTORS.items():
        d.resistor(name, r["model"], p=r["p"], m=r["m"], b=r["b"], L=r["L"], at=r["at"])
    for k, (name, e) in enumerate(PNPS.items()):
        x = {"Q1": 0, "Q3": 1500}.get(name, 300 + 100 * (k - 1))
        d.bjt(name, PNP_MODEL, c="VSS", b="VSS", e=e, at=(x, 500))
    d.mim("CA1", c0=CA1["c0"], c1=CA1["c1"], W=CA1["W"], L=CA1["L"], mf=CA1["mf"], at=CA1["at"])
    for k, (kind, net) in enumerate(PORTS):
        d.port(kind, net, at=(-80 + 160 * k, 1240))
    d.save(PROJECT / "topology" / "bgr_tt08.sch")
    sym, _ = symbol(["IB"], ["VREF"], ["VDD"], ["VSS"])
    (PROJECT / "topology" / "bgr_tt08.sym").write_text(sym, newline="\n")


# ----------------------------------------------------------------------
# testbenches: devstdin's (bmbg_tb.sch), at the chip's 3.3 V
# ----------------------------------------------------------------------
SOCKET_SYM, SOCKET_PINS = symbol(["IB"], ["OUT"], ["VDD"], ["VSS"])


def bgr(d: Drawing, s: str, at_x: int, *, vdd: str) -> None:
    """One bandgap with its bias sink and devstdin's 1 fF load; ``s`` suffixes its nets."""
    d.instance("dut_bgr_tt08.sym", f"name=x{s.lower() or '1'}", SOCKET_PINS,
               {"IB": f"IB{s}", "OUT": f"OUT{s}", "VDD": vdd, "VSS": "0"}, (at_x, 0))
    d.source(f"Ib{s}", "isource", f"IB{s}", "0", "'IB_A'", at=(at_x - 120, 260))   # 10 uA out of IB
    d.source(f"CL{s}", "capa", f"OUT{s}", "0", "'CL_F'", at=(at_x + 120, 260))


def write(d: Drawing, name: str, control: str, at=(900, -200)) -> None:
    d.code(".control\n  save all\n" + control.strip("\n") + "\n  write\n  quit 0\n.endc", at=at)
    d.save(PROJECT / "testbenches" / f"{name}.sch")


def testbenches() -> None:
    (PROJECT / "testbenches" / "dut_bgr_tt08.sym").write_text(SOCKET_SYM, newline="\n")

    # OP -- the bias testbench: 3.3 V, 27 C
    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    bgr(d, "", 0, vdd="VDD")
    write(d, "siso_ref_OP", """
  op
  * reference [V] and supply current [uA] (IB, from the bench, not counted)
  let vref_v = v(OUT)
  let isup_ua = abs(i(vsup)) * 1e6
  echo MEAS vref_v $&vref_v
  echo MEAS isup_ua $&isup_ua""")

    # LINE -- two copies, at VDD_LO_V and VDD_HI_V
    d = Drawing()
    d.source("Vlo", "vsource", "VLO", "0", "'VDD_LO_V'", at=(-400, 0))
    d.source("Vhi", "vsource", "VHI", "0", "'VDD_HI_V'", at=(-400, 200))
    bgr(d, "l", 0, vdd="VLO")
    bgr(d, "h", 600, vdd="VHI")
    write(d, "siso_ref_LINE", """
  op
  * line sensitivity [mV/V] between the two supplies
  let line_mv_per_v = (v(OUTh) - v(OUTl)) * 1e3 / (v(VHI) - v(VLO))
  echo MEAS line_mv_per_v $&line_mv_per_v""")

    # TEMP -- devstdin's range, -40 to 140 C: curvature (peak to peak), the
    # reference and its slope at 20 C. In 5 C steps where devstdin steps 1 C:
    # ngspice falls back to gmin stepping at many of the 181 points (6 min a
    # deck), and the forward and inverse flows run this deck at every point.
    # At the drawn sizes 5 C gives tc20 -3.08 against -3.10 uV/C and the
    # curvature 7.39 against 7.60 mV.
    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    bgr(d, "", 0, vdd="VDD")
    write(d, "siso_ref_TEMP", """
  dc temp -40 140 5
  let vr = v(OUT)
  let vref_pp_mv = (maximum(vr) - minimum(vr)) * 1e3
  meas dc vref_t20_v find vr at=20
  let dvr = deriv(vr)
  meas dc tc20 find dvr at=20
  let tc20_uv_per_c = tc20 * 1e6
  echo MEAS vref_pp_mv $&vref_pp_mv
  echo MEAS vref_t20_v $&vref_t20_v
  echo MEAS tc20_uv_per_c $&tc20_uv_per_c""")

    # PSRR -- supply to reference at 10 Hz
    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "dc 'VDD_V' ac 1", at=(-400, 0))
    bgr(d, "", 0, vdd="VDD")
    write(d, "siso_ref_PSRR", """
  ac dec 20 1 100meg
  * supply rejection at 10 Hz [dB]
  let psr = -db(v(OUT))
  meas ac psrr_db find psr at=10
  echo MEAS psrr_db $&psrr_db""")

    # START -- the supply ramps from 0 to VDD_V in 10 us: does the reference
    # come up, and how fast (to within 1 % of its final value)
    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "pwl(0 0 10u 'VDD_V')", at=(-400, 0))
    bgr(d, "", 0, vdd="VDD")
    write(d, "siso_ref_START", """
  tran 20n 100u
  meas tran vref_end_v find v(OUT) at=100u
  let lo = 0.99 * vref_end_v
  meas tran t_up when v(OUT)=lo cross=1
  let startup_us = t_up * 1e6
  echo MEAS vref_end_v $&vref_end_v
  echo MEAS startup_us $&startup_us""")


if __name__ == "__main__":
    check_against_source()
    for sub in ("topology", "testbenches"):
        (PROJECT / sub).mkdir(parents=True, exist_ok=True)
    topology()
    testbenches()
    print("wrote", PROJECT / "topology", "and", PROJECT / "testbenches")
