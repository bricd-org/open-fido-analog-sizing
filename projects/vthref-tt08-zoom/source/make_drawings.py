"""Draws this project from devstdin's published schematic -- run once; the drawings
are then ordinary user content.

    python projects/vthref-tt08-zoom/source/make_drawings.py

Source: devstdin's Tiny Tapeout 8 artefacts, ``vthref``
(https://devstdin.github.io/sky130artefacts_tt08/vthref_tt/vthref/): the schematic
as published (``vthref_sch.pdf``, Xschem, Lukas Baumann, 2024-09-01) and its LVS
report (17 devices, 13 nets, "Circuits match uniquely"). The Xschem source is not
published there, so the sizes and connectivity below are read from the schematic
drawing; the device classes and counts check against the LVS report (5 pfet_g5v0d10v5;
nfet_g5v0d10v5 14 parallel -> 5; nfet_01v8 23 -> 4; one xhigh_po_0p69, one
xhigh_po_1p41, one pd2nw diode).

A threshold-referenced current source, 10 uA:

- **core** -- MVTH (a 1.8 V nfet, 20 x 9/5) holds VGS = V(VTH) across RREF1
  (xhigh_po 1.41 um x 40 um, 56.7 kohm), so I = VGS(MVTH) / RREF1. MFB (5 V,
  10 x 9/5) carries it, its gate on MVTH's drain VP: the loop that holds it. The
  PMOS mirror MMIR1R (diode) / MMIR1L (20/10) feeds VP; MSIT copies I out.
- **startup** -- RSU (xhigh_po 0.69 um x 140 um, 406 kohm) pulls VS up and the
  pd2nw diode DSU injects into VP until MSUL (gate on VP) turns on and pulls VS low.
- **outputs** -- MSIT's copy into a cascoded NMOS diode stack (MMCB1 10/2 over
  MMB1 10/20, a 1.8 V nfet), mirrored by MMCB2/MMB2 to the 10 uA sink ISINK and by
  MMCB3/MMB3 into the PMOS diode MSOTL, mirrored by MSOTR to the source ISOURCE.
  The bias voltages VSINKT, VSINKB and VSOURCE are brought out for other blocks.

Sizes as devstdin labels them, "m x W / L" (um).
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT.parents[1] / "src"))

from analog_sizing.drawing import Drawing, symbol  # noqa: E402

P5, N5, N18 = "pfet_g5v0d10v5", "nfet_g5v0d10v5", "nfet_01v8"
DEVICES = {
    # the core and its mirror
    "MMIR1L": dict(model=P5, d="VP", g="VM", s="VDD", b="VDD", L=10, W=20, mult=1, at=(0, 0)),
    "MMIR1R": dict(model=P5, d="VM", g="VM", s="VDD", b="VDD", L=10, W=20, mult=1, at=(300, 0)),
    "MSIT": dict(model=P5, d="VSINKT", g="VM", s="VDD", b="VDD", L=10, W=20, mult=1, at=(600, 0)),
    "MFB": dict(model=N5, d="VM", g="VP", s="VTH", b="VSS", L=5, W=9, mult=10, at=(300, 250)),
    "MVTH": dict(model=N18, d="VP", g="VTH", s="VSS", b="VSS", L=5, W=9, mult=20, at=(0, 350)),
    # the startup
    "MSUL": dict(model=N5, d="VS", g="VP", s="VSS", b="VSS", L=2, W=20, mult=1, at=(-300, 500)),
    # the outputs: the cascoded NMOS stack, the sink, the source
    "MMCB1": dict(model=N5, d="VSINKT", g="VSINKT", s="VSINKB", b="VSS", L=2, W=10, mult=1, at=(600, 300)),
    "MMCB2": dict(model=N5, d="ISINK", g="VSINKT", s="VM2", b="VSS", L=2, W=10, mult=1, at=(900, 300)),
    "MMCB3": dict(model=N5, d="VSOURCE", g="VSINKT", s="VM3", b="VSS", L=2, W=10, mult=1, at=(1200, 300)),
    "MMB1": dict(model=N18, d="VSINKB", g="VSINKB", s="VSS", b="VSS", L=20, W=10, mult=1, at=(600, 500)),
    "MMB2": dict(model=N18, d="VM2", g="VSINKB", s="VSS", b="VSS", L=20, W=10, mult=1, at=(900, 500)),
    "MMB3": dict(model=N18, d="VM3", g="VSINKB", s="VSS", b="VSS", L=20, W=10, mult=1, at=(1200, 500)),
    "MSOTL": dict(model=P5, d="VSOURCE", g="VSOURCE", s="VDD", b="VDD", L=10, W=20, mult=1, at=(1200, 0)),
    "MSOTR": dict(model=P5, d="ISOURCE", g="VSOURCE", s="VDD", b="VDD", L=10, W=20, mult=1, at=(1500, 0)),
}
RESISTORS = {
    "RREF1": dict(model="res_xhigh_po_1p41", p="VTH", m="VSS", b="VSS", L=40, at=(320, 450)),
    "RSU": dict(model="res_xhigh_po_0p69", p="VDD", m="VS", b="VSS", L=140, at=(-280, 200)),
}
#: devstdin's schematic carries the diode symbol's defaults, area=1e12 perim=4e6 --
#: under sky130's scale = 1e-6 a 1 m^2 junction, which in ngspice 47 holds VS and
#: VP at ground so the reference never starts; drawn as the 1 um x 1 um it stands
#: for, in the scaled units
DSU = dict(model="diode_pd2nw_11v0", d0="VS", d1="VP", area="1", perim="4", at=(-150, 350))
PORTS = [("opin", "ISINK"), ("opin", "ISOURCE"), ("opin", "VSINKT"), ("opin", "VSINKB"),
         ("opin", "VSOURCE"), ("iopin", "VDD"), ("iopin", "VSS")]


def check_against_lvs() -> None:
    """The device classes and parallel counts of devstdin's LVS report."""
    count = {}
    for d in DEVICES.values():
        count[d["model"]] = count.get(d["model"], 0) + d["mult"]
    assert count == {P5: 5, N5: 14, N18: 23}, count
    assert sum(1 for d in DEVICES.values() if d["model"] == N5) == 5
    assert sum(1 for d in DEVICES.values() if d["model"] == N18) == 4
    assert len(DEVICES) + len(RESISTORS) + 1 == 17


def topology() -> None:
    d = Drawing()
    for name, dev in DEVICES.items():
        kw = {k: v for k, v in dev.items() if k != "at"}
        d.mos(name, **kw, at=dev["at"])
    for name, r in RESISTORS.items():
        d.resistor(name, r["model"], p=r["p"], m=r["m"], b=r["b"], L=r["L"], at=r["at"])
    d.diode("DSU", DSU["model"], d0=DSU["d0"], d1=DSU["d1"], area=DSU["area"], perim=DSU["perim"],
            at=DSU["at"])
    for k, (kind, net) in enumerate(PORTS):
        d.port(kind, net, at=(-80 + 160 * k, 800))
    d.save(PROJECT / "topology" / "vthref_tt08.sch")
    sym, _ = symbol([], ["ISINK", "ISOURCE", "VSINKT", "VSINKB", "VSOURCE"], ["VDD"], ["VSS"])
    (PROJECT / "topology" / "vthref_tt08.sym").write_text(sym, newline="\n")


# ----------------------------------------------------------------------
# testbenches: 3.3 V, each output into a source at VDD/2 that measures it
# ----------------------------------------------------------------------
SOCKET_SYM, SOCKET_PINS = symbol([], ["ISINK", "ISOURCE", "VSINKT", "VSINKB", "VSOURCE"], ["VDD"], ["VSS"])


def ref(d: Drawing, s: str, at_x: int, *, vdd: str, vout: str = "'VOUT_V'") -> None:
    """One reference, its sink and source each held at VOUT_V by a voltage source
    (Vk{s}: the sink's current, Vr{s}: the source's); ``s`` suffixes its nets.
    ``vout``: the sources' value (the startup bench ramps them with the supply)."""
    d.instance("dut_vthref_tt08.sym", f"name=x{s.lower() or '1'}", SOCKET_PINS,
               {"ISINK": f"ISINK{s}", "ISOURCE": f"ISOURCE{s}", "VSINKT": f"VSINKT{s}", "VSINKB": f"VSINKB{s}",
                "VSOURCE": f"VSOURCE{s}", "VDD": vdd, "VSS": "0"}, (at_x, 0))
    d.source(f"Vk{s}", "vsource", f"ISINK{s}", "0", vout, at=(at_x - 120, 260))
    d.source(f"Vr{s}", "vsource", f"ISOURCE{s}", "0", vout, at=(at_x + 120, 260))


def write(d: Drawing, name: str, control: str, at=(900, -200), options: str = "") -> None:
    d.code((options + "\n" if options else "") + ".control\n  save all\n" + control.strip("\n")
           + "\n  write\n  quit 0\n.endc", at=at)
    d.save(PROJECT / "testbenches" / f"{name}.sch")


def testbenches() -> None:
    (PROJECT / "testbenches" / "dut_vthref_tt08.sym").write_text(SOCKET_SYM, newline="\n")

    d = Drawing()                       # OP -- the bias testbench: 3.3 V, 27 C
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    ref(d, "", 0, vdd="VDD")
    write(d, "siso_ref_OP", """
  op
  * the sink's and the source's current [uA], and the supply's (the source's included)
  let isink_ua = abs(i(vk)) * 1e6
  let isource_ua = abs(i(vr)) * 1e6
  let isup_ua = abs(i(vsup)) * 1e6
  echo MEAS isink_ua $&isink_ua
  echo MEAS isource_ua $&isource_ua
  echo MEAS isup_ua $&isup_ua""")

    d = Drawing()                       # LINE -- two copies, at VDD_LO_V and VDD_HI_V
    d.source("Vlo", "vsource", "VLO", "0", "'VDD_LO_V'", at=(-400, 0))
    d.source("Vhi", "vsource", "VHI", "0", "'VDD_HI_V'", at=(-400, 200))
    ref(d, "l", 0, vdd="VLO")
    ref(d, "h", 600, vdd="VHI")
    write(d, "siso_ref_LINE", """
  op
  * the sink current's sensitivity to the supply [%/V]
  let ikl = abs(i(vkl))
  let ikh = abs(i(vkh))
  let isink_line_pct_per_v = (ikh - ikl) / (0.5 * (ikh + ikl)) * 100 / (v(VHI) - v(VLO))
  echo MEAS isink_line_pct_per_v $&isink_line_pct_per_v""")

    d = Drawing()                       # TEMP -- -40 to 140 C: each output's spread (curvature)
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    ref(d, "", 0, vdd="VDD")
    write(d, "siso_ref_TEMP", """
  dc temp -40 140 5
  let ik = abs(i(vk)) * 1e6
  let ir = abs(i(vr)) * 1e6
  let isink_pp_ua = maximum(ik) - minimum(ik)
  let isource_pp_ua = maximum(ir) - minimum(ir)
  echo MEAS isink_pp_ua $&isink_pp_ua
  echo MEAS isource_pp_ua $&isource_pp_ua""")

    d = Drawing()                       # START -- the supply ramps 0 -> VDD_V in 10 us
    d.source("Vsup", "vsource", "VDD", "0", "pwl(0 0 10u 'VDD_V')", at=(-400, 0))
    # the outputs ramp with it: held at VOUT_V while VDD is still 0, the source's
    # output would forward-bias MSOTR's drain junction (~10 mA)
    ref(d, "", 0, vdd="VDD", vout="pwl(0 0 10u 'VOUT_V')")
    # ngspice's default abstol/vntol (1 pA, 1 uV) stall this transient near VDD ~ 0.8 V:
    # the startup diode's nA current and the 406 kohm node it feeds chatter at the 1 %
    # level and the step collapses to ps (100 us of transient ran for hours); at 1 nA
    # and 100 uV it runs in minutes and the startup moves by 3 %
    write(d, "siso_ref_START", options=".option abstol=1e-9 vntol=1e-4", control="""
  tran 20n 100u
  let ik = abs(i(vk))
  meas tran ik_end find ik at=100u
  let lo = 0.99 * ik_end
  meas tran t_up when ik=lo cross=1
  let startup_us = t_up * 1e6
  echo MEAS startup_us $&startup_us""")


if __name__ == "__main__":
    check_against_lvs()
    for sub in ("topology", "testbenches"):
        (PROJECT / sub).mkdir(parents=True, exist_ok=True)
    topology()
    testbenches()
    print("wrote", PROJECT / "topology", "and", PROJECT / "testbenches")
