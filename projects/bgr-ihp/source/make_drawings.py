"""Draws this project from IHP's schematics -- run once; the drawings are then
ordinary user content.

    python projects/bgr-ihp/source/make_drawings.py

Source: IHP-AnalogAcademy, module 1 (https://github.com/IHP-GmbH/IHP-AnalogAcademy,
``modules/module_1_bandgap_reference``: ``part_2_full_bgr/schematic/bandgap_reference.sch``
and ``part_1_OTA/schematic/two_stage_OTA.sch``; Apache-2.0; fetched 2026-11-26
from main, d1c892d at the time of writing; copies in ``source/ihp/``). On IHP
SG13G2, 1.2 V.

The bandgap and its OTA become one cell, ``bgr_ihp``, with IHP's names -- the
OTA's devices prefixed ``MA``/``CA`` and its internal nets ``A*``. Sizes and
connectivity are read from the copies when this runs (``source/sch_nets.py``, from
the schematics' geometry: they are read as data, not netlisted).

- **core** -- all CMOS, a delta-VGS reference: the OTA holds VP = VM; M1 (4
  fingers, 7.14 um x 5 um) carries M3's current at VGS = VP, M2 (8 fingers,
  21 um), diode-connected under R3, carries part of M4's at a lower density, so
  R3 sees VGS1 - VGS2 -- PTAT in weak inversion -- while R1 carries VGS1/R1 --
  CTAT. M5 copies the sum into R2: VREF ~ VDD/2.
- **startup** -- M6-M9 and C1: until the core runs, M9 pulls VM up.
- **OTA** -- IHP's two-stage Miller OTA (part 1), PMOS input, 80 uA of bias
  sunk from its IB pin by the testbench (IHP's I1).

Two liberties, both electrically neutral: IHP drew every NMOS turned through
180 degrees, its drain on the low rail -- PSP is symmetric, so they are drawn
here the usual way round (drain on the signal, source on VSS); and the rppd
bodies, on IHP's global ``sub!``, sit on VSS. Left out: IHP's own source and
supply (I1, V1) and its plots -- the testbenches here hold them.
"""

import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT.parents[1] / "src"))

from analog_sizing.drawing import Drawing, symbol  # noqa: E402

N, P = "sg13_lv_nmos", "sg13_lv_pmos"
#: the bandgap's (IHP's nets: v+ VP, v- VM, Vo1 VO, VBG VREF, #net4 N4 -- M2's
#: diode; the startup's #net1 SN1, #net2 SN2)
CORE = {
    "M1": dict(model=N, d="VM", g="VP", s="VSS", b="VSS", L=5, W=7.14, ng=4, m=1, at=(0, 400)),
    "M2": dict(model=N, d="N4", g="N4", s="VSS", b="VSS", L=5, W=21, ng=8, m=1, at=(300, 400)),
    "M3": dict(model=P, d="VM", g="VO", s="VDD", b="VDD", L=5, W=15, ng=8, m=1, at=(0, 0)),
    "M4": dict(model=P, d="VP", g="VO", s="VDD", b="VDD", L=5, W=15, ng=8, m=1, at=(300, 0)),
    "M5": dict(model=P, d="VREF", g="VO", s="VDD", b="VDD", L=5, W=16, ng=8, m=1, at=(600, 0)),
    "M6": dict(model=P, d="SN1", g="SN1", s="VDD", b="VDD", L=1, W=1, ng=1, m=1, at=(-700, 0)),
    "M7": dict(model=P, d="SN2", g="SN1", s="VDD", b="VDD", L=1, W=1, ng=1, m=1, at=(-500, 0)),
    "M8": dict(model=N, d="SN1", g="VM", s="VSS", b="VSS", L=10, W=0.15, ng=1, m=1, at=(-700, 300)),
    "M9": dict(model=P, d="VM", g="SN2", s="VDD", b="VDD", L=4, W=0.2, ng=1, m=1, at=(-300, 0)),
}
#: IHP's OTA (two_stage_OTA nets: #net1 AN1 -- the mirror's diode, #net2 AN2 -- the
#: tail, #net3 AN3 -- the first stage's output; iout IB, v+ VP, v- VM, vout VO)
OTA = {
    "MA1": dict(model=P, d="AN1", g="VM", s="AN2", b="VDD", L=3.7, W=3.64, ng=1, m=2, at=(0, 900)),
    "MA2": dict(model=P, d="AN3", g="VP", s="AN2", b="VDD", L=3.7, W=3.64, ng=1, m=2, at=(300, 900)),
    "MA3": dict(model=N, d="AN1", g="AN1", s="VSS", b="VSS", L=9.75, W=0.72, ng=1, m=1, at=(0, 1100)),
    "MA4": dict(model=N, d="AN3", g="AN1", s="VSS", b="VSS", L=9.75, W=0.72, ng=1, m=1, at=(300, 1100)),
    "MA5": dict(model=P, d="AN2", g="IB", s="VDD", b="VDD", L=1.95, W=5.3, ng=1, m=1, at=(150, 750)),
    "MA6": dict(model=N, d="VO", g="AN3", s="VSS", b="VSS", L=9.75, W=28.8, ng=4, m=1, at=(700, 1100)),
    "MA7": dict(model=P, d="VO", g="IB", s="VDD", b="VDD", L=2.08, W=75, ng=8, m=1, at=(700, 750)),
    "MA9": dict(model=P, d="IB", g="IB", s="VDD", b="VDD", L=2.08, W=75, ng=8, m=1, at=(-300, 750)),
}
DEVICES = {**CORE, **OTA}
RESISTORS = {      # rppd, W x L um
    "R1": dict(p="VP", m="VSS", W=0.6, L=194.345, at=(150, 200)),
    "R2": dict(p="VREF", m="VSS", W=0.5, L=192.395, at=(620, 200)),
    "R3": dict(p="VP", m="N4", W=0.5, L=194.345, at=(320, 200)),
}
CAPS = {           # cmim, W x L um
    "C1": dict(c0="SN2", c1="VSS", W=18.195, L=18.195, at=(-500, 300)),
    "C3": dict(c0="VREF", c1="VSS", W=72.965, L=72.965, at=(800, 200)),
    "CA2": dict(c0="AN3", c1="VO", W=22.295, L=22.295, at=(500, 1000)),
}
PORTS = [("opin", "VREF"), ("iopin", "IB"), ("iopin", "VDD"), ("iopin", "VSS")]
#: IHP's net names -> these
BGR_NETS = {"v+": "VP", "v-": "VM", "Vo1": "VO", "VBG": "VREF", "#net4": "N4", "#net1": "SN1",
            "#net2": "SN2", "vdd": "VDD", "GND": "VSS", "#net3": "IB"}
OTA_NETS = {"#net1": "AN1", "#net2": "AN2", "#net3": "AN3", "iout": "IB", "v+": "VP", "v-": "VM",
            "vout": "VO", "vdd": "VDD", "vss": "VSS"}


def _resolve(name: str) -> dict:
    out = subprocess.run([sys.executable, "-I", str(HERE / "sch_nets.py"), str(HERE / "ihp" / name)],
                         capture_output=True, text=True, check=True).stdout
    devs = {}
    for line in out.splitlines():
        m = re.match(r"(\w+): (\w+) (\{.*?\}) ?(.*)$", line)
        if m:
            nets = eval(m.group(3), {"__builtins__": {}})  # noqa: S307 -- our own printout
            devs[m.group(1)] = (m.group(2), nets, dict(re.findall(r"(\w+)=(\S+)", m.group(4))))
    return devs


def _um(v: str) -> float:
    v = v.strip('"')
    for s, f in (("u", 1.0), ("n", 1e-3)):
        if v.endswith(s):
            return round(float(v[:-1]) * f, 9)
    return round(float(v) * 1e6, 9)


def check_against_source() -> None:
    """Sizes and connectivity as IHP drew them (an NMOS's drain and source may be
    swapped, as above)."""
    for source, own, nets, prefix in (("bandgap_reference.sch", CORE, BGR_NETS, "M"),
                                      ("two_stage_OTA.sch", OTA, OTA_NETS, "MA")):
        devs = _resolve(source)
        for name, dev in own.items():
            sym, pins, kv = devs[name if prefix == "M" else "M" + name[2:]]
            assert sym == dev["model"], (name, sym)
            got = (_um(kv["l"]), _um(kv["w"]), int(kv["ng"]), int(kv["m"]))
            assert got == (dev["L"], dev["W"], dev["ng"], dev["m"]), (name, got)
            conn = {p: nets.get(n, n) for p, n in pins.items()}
            want = {"D": dev["d"], "G": dev["g"], "S": dev["s"], "B": dev["b"]}
            swapped = {**want, "D": want["S"], "S": want["D"]}
            assert conn in (want, swapped), (name, conn, want)
    bgr = _resolve("bandgap_reference.sch")
    for name, r in RESISTORS.items():
        _, pins, kv = bgr[name]
        assert (_um(kv["w"]), _um(kv["l"])) == (r["W"], r["L"]), (name, kv)
        assert {BGR_NETS.get(n, n) for n in pins.values()} == {r["p"], r["m"]}, (name, pins)
    ota = _resolve("two_stage_OTA.sch")
    for name, c in CAPS.items():
        _, pins, kv = (ota["C2"] if name == "CA2" else bgr[name])
        nets = OTA_NETS if name == "CA2" else BGR_NETS
        assert (_um(kv["w"]), _um(kv["l"])) == (c["W"], c["L"]), (name, kv)
        assert {nets.get(n, n) for n in pins.values()} == {c["c0"], c["c1"]}, (name, pins)
    assert bgr["I1"][2]["value"] == "80u"


def topology() -> None:
    d = Drawing()
    for name, dev in DEVICES.items():
        kw = {k: v for k, v in dev.items() if k != "at"}
        d.mos_ihp(name, **kw, at=dev["at"])
    for name, r in RESISTORS.items():
        d.rppd(name, p=r["p"], m=r["m"], W=r["W"], L=r["L"], body="VSS", at=r["at"])
    for name, c in CAPS.items():
        d.cmim(name, c0=c["c0"], c1=c["c1"], W=c["W"], L=c["L"], at=c["at"])
    for k, (kind, net) in enumerate(PORTS):
        d.port(kind, net, at=(-80 + 160 * k, 1340))
    d.save(PROJECT / "topology" / "bgr_ihp.sch")
    sym, _ = symbol(["IB"], ["VREF"], ["VDD"], ["VSS"])
    (PROJECT / "topology" / "bgr_ihp.sym").write_text(sym, newline="\n")


# ----------------------------------------------------------------------
# testbenches: IHP's conditions -- 1.2 V, 80 uA into the OTA, -50 to 100 C
# ----------------------------------------------------------------------
SOCKET_SYM, SOCKET_PINS = symbol(["IB"], ["OUT"], ["VDD"], ["VSS"])


def bgr(d: Drawing, s: str, at_x: int, *, vdd: str) -> None:
    """One bandgap with its bias sink and a 1 fF load; ``s`` suffixes its nets."""
    d.instance("dut_bgr_ihp.sym", f"name=x{s.lower() or '1'}", SOCKET_PINS,
               {"IB": f"IB{s}", "OUT": f"OUT{s}", "VDD": vdd, "VSS": "0"}, (at_x, 0))
    d.source(f"Ib{s}", "isource", f"IB{s}", "0", "'IB_A'", at=(at_x - 120, 260))   # IHP's I1, out of IB
    d.source(f"CL{s}", "capa", f"OUT{s}", "0", "'CL_F'", at=(at_x + 120, 260))


def write(d: Drawing, name: str, control: str, at=(900, -200)) -> None:
    d.code(".control\n  save all\n" + control.strip("\n") + "\n  write\n  quit 0\n.endc", at=at)
    d.save(PROJECT / "testbenches" / f"{name}.sch")


def testbenches() -> None:
    (PROJECT / "testbenches" / "dut_bgr_ihp.sym").write_text(SOCKET_SYM, newline="\n")

    d = Drawing()                       # OP -- the bias testbench: 1.2 V, 27 C
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    bgr(d, "", 0, vdd="VDD")
    write(d, "siso_ref_OP", """
  op
  * reference [V] and supply current [uA] (IB, from the bench, not counted)
  let vref_v = v(OUT)
  let isup_ua = abs(i(vsup)) * 1e6
  echo MEAS vref_v $&vref_v
  echo MEAS isup_ua $&isup_ua""")

    d = Drawing()                       # LINE -- two copies, at VDD_LO_V and VDD_HI_V
    d.source("Vlo", "vsource", "VLO", "0", "'VDD_LO_V'", at=(-400, 0))
    d.source("Vhi", "vsource", "VHI", "0", "'VDD_HI_V'", at=(-400, 200))
    bgr(d, "l", 0, vdd="VLO")
    bgr(d, "h", 600, vdd="VHI")
    write(d, "siso_ref_LINE", """
  op
  * line sensitivity [mV/V] between the two supplies
  let line_mv_per_v = (v(OUTh) - v(OUTl)) * 1e3 / (v(VHI) - v(VLO))
  echo MEAS line_mv_per_v $&line_mv_per_v""")

    d = Drawing()                       # TEMP -- IHP's range, -50 to 100 C in 5 C steps
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    bgr(d, "", 0, vdd="VDD")
    write(d, "siso_ref_TEMP", """
  dc temp -50 100 5
  let vr = v(OUT)
  let vref_pp_mv = (maximum(vr) - minimum(vr)) * 1e3
  meas dc vref_t20_v find vr at=20
  let dvr = deriv(vr)
  meas dc tc20 find dvr at=20
  let tc20_uv_per_c = tc20 * 1e6
  echo MEAS vref_pp_mv $&vref_pp_mv
  echo MEAS vref_t20_v $&vref_t20_v
  echo MEAS tc20_uv_per_c $&tc20_uv_per_c""")

    d = Drawing()                       # PSRR -- supply to reference at 10 Hz
    d.source("Vsup", "vsource", "VDD", "0", "dc 'VDD_V' ac 1", at=(-400, 0))
    bgr(d, "", 0, vdd="VDD")
    write(d, "siso_ref_PSRR", """
  ac dec 20 1 100meg
  * supply rejection at 10 Hz [dB]
  let psr = -db(v(OUT))
  meas ac psrr_db find psr at=10
  echo MEAS psrr_db $&psrr_db""")

    d = Drawing()                       # START -- the supply ramps 0 -> VDD_V in 10 us
    d.source("Vsup", "vsource", "VDD", "0", "pwl(0 0 10u 'VDD_V')", at=(-400, 0))
    bgr(d, "", 0, vdd="VDD")
    write(d, "siso_ref_START", """
  tran 20n 200u
  meas tran vref_end_v find v(OUT) at=200u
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
