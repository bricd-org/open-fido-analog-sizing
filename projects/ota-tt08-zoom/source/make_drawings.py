"""Draws this project from devstdin's schematic -- run once; the drawings are then
ordinary user content.

    python projects/ota-tt08-zoom/source/make_drawings.py

Source: the OTA of the bandgap ``bmbg`` on devstdin's Tiny Tapeout 8 chip
``tt_um_devstdin_LDO_OSC`` (https://github.com/devstdin/tt08-ldo-bg-ref-osc,
``tt08/ip/bmbg/xschem/bmbgota.sch``, commit 092864a, Apache-2.0; copies in
``source/devstdin/``). Silicon proven inside the bandgap, whose reference the
chip's LDO (CS2) regulates from.

``bmbgota`` becomes the cell ``ota_tt08`` with devstdin's device names and
sizes -- checked against ``source/devstdin/bmbgota.sch`` when this runs. A
two-stage Miller OTA, all devices 5 V (g5v0d10v5):

- **first stage**: PMOS pair MDL (INN) / MDR (INP), 8 x 20/1 each; NMOS mirror
  load MMIRL (diode) / MMIRR; PMOS tail MMIR2;
- **second stage**: NMOS common source MO, its PMOS current source MMIR3;
- **bias**: IB (10 uA, drawn out of the IB pin by the chip's reference) through
  the PMOS diode MMIR1, mirrored 1:2 into the tail and 1:3 into MMIR3;
- **compensation**: R1 (7 um of xhigh_po, 10 kohm) in series with C1 (one
  16 x 30 um MIM unit, 0.96 pF) from the first stage's output VR to VOUT.

Left out: the four dummy transistors (all terminals on a rail).

In the bandgap the OTA holds the two PNP branches' emitters equal (INN = vl,
INP = vr, about one VEB, 0.7 V) and drives the PMOS current sources' gates --
hence the testbenches' 0.7 V common mode on a 3.3 V supply.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT.parents[1] / "src"))

from analog_sizing.drawing import Drawing, symbol  # noqa: E402

#: every transistor as devstdin drew it (mult = its unit count); internal nets
#: renamed: vl VL, vr VR, vt VT, net1 CZ
DEVICES = {
    "MMIR1": dict(model="pfet_g5v0d10v5", d="IB", g="IB", s="VDD", b="VDD", L=2, W=5, mult=1, at=(0, 0)),
    "MMIR2": dict(model="pfet_g5v0d10v5", d="VT", g="IB", s="VDD", b="VDD", L=2, W=5, mult=2, at=(330, 0)),
    "MMIR3": dict(model="pfet_g5v0d10v5", d="VOUT", g="IB", s="VDD", b="VDD", L=2, W=5, mult=3, at=(800, 0)),
    "MDL": dict(model="pfet_g5v0d10v5", d="VL", g="INN", s="VT", b="VDD", L=1, W=20, mult=8, at=(200, 160)),
    "MDR": dict(model="pfet_g5v0d10v5", d="VR", g="INP", s="VT", b="VDD", L=1, W=20, mult=8, at=(460, 160),
                flip=True),
    "MMIRL": dict(model="nfet_g5v0d10v5", d="VL", g="VL", s="VSS", b="VSS", L=2, W=5, mult=4, at=(200, 320)),
    "MMIRR": dict(model="nfet_g5v0d10v5", d="VR", g="VL", s="VSS", b="VSS", L=2, W=5, mult=4, at=(460, 320),
                  flip=True),
    "MO": dict(model="nfet_g5v0d10v5", d="VOUT", g="VR", s="VSS", b="VSS", L=2, W=5, mult=4, at=(800, 320)),
}
R1 = dict(p="CZ", m="VR", b="VSS", L=7, at=(620, 240))
C1 = dict(c0="CZ", c1="VOUT", W=16, L=30, mf=1, at=(700, 160))
PORTS = [("ipin", "INP"), ("ipin", "INN"), ("opin", "VOUT"), ("iopin", "IB"), ("iopin", "VDD"),
         ("iopin", "VSS")]


def check_against_source() -> None:
    text = (HERE / "devstdin" / "bmbgota.sch").read_text()
    attrs = {}
    for m in re.finditer(r"^C \{sky130_fd_pr/(\w+)\.sym\} [^{]*\{(.*?)\}", text, re.M | re.S):
        kv = dict(re.findall(r"(\w+)=(\S+)", m.group(2)))
        attrs[kv["name"]] = (m.group(1), kv)
    for name, dev in DEVICES.items():
        sym, kv = attrs[name]
        got = (sym, float(kv["L"]), float(kv["W"]), int(kv.get("mult", 1)))
        assert got == (dev["model"], dev["L"], dev["W"], dev["mult"]), (name, got)
    sym, kv = attrs["R1"]
    assert (sym, float(kv["L"])) == ("res_xhigh_po_1p41", R1["L"]), (sym, kv)
    sym, kv = attrs["C1"]
    assert (sym, float(kv["W"]), float(kv["L"]), int(kv["MF"])) == ("cap_mim_m3_1", C1["W"], C1["L"], C1["mf"])
    dummies = sorted(n for n, (s, kv) in attrs.items() if "fet" in s and n not in DEVICES)
    assert len(dummies) == 4, dummies


def topology() -> None:
    d = Drawing()
    for name, dev in DEVICES.items():
        kw = {k: v for k, v in dev.items() if k not in ("at", "flip")}
        d.mos(name, **kw, at=dev["at"], flip=dev.get("flip", False))
    d.resistor("R1", "res_xhigh_po_1p41", p=R1["p"], m=R1["m"], b=R1["b"], L=R1["L"], at=R1["at"])
    d.mim("C1", c0=C1["c0"], c1=C1["c1"], W=C1["W"], L=C1["L"], mf=C1["mf"], at=C1["at"])
    for k, (kind, net) in enumerate(PORTS):
        d.port(kind, net, at=(-80 + 160 * k, 500))
    d.save(PROJECT / "topology" / "ota_tt08.sch")
    sym, _ = symbol(["INP", "INN", "IB"], ["VOUT"], ["VDD"], ["VSS"])
    (PROJECT / "topology" / "ota_tt08.sym").write_text(sym, newline="\n")


# ----------------------------------------------------------------------
# testbenches: in the bandgap's conditions (3.3 V, 0.7 V common mode)
# ----------------------------------------------------------------------
SOCKET_SYM, SOCKET_PINS = symbol(["INP", "INN", "IB"], ["OUT"], ["VDD"], ["VSS"])


def ota(d: Drawing, s: str, at_x: int, *, vdd: str, inn: str, inp: str = "CM",
        cap: str = "'CL_F'") -> None:
    """One OTA with its bias current sink and load; ``s`` suffixes its nets."""
    out = f"OUT{s}"
    d.instance("dut_ota_tt08.sym", f"name=x{s.lower() or '1'}", SOCKET_PINS,
               {"INP": inp, "INN": inn, "IB": f"IB{s}", "OUT": out, "VDD": vdd, "VSS": "0"}, (at_x, 0))
    d.source(f"Ib{s}", "isource", f"IB{s}", "0", "'IB_A'", at=(at_x - 120, 260))   # 10 uA out of IB
    d.source(f"CL{s}", "capa", out, "0", cap, at=(at_x + 120, 260))


def shift(d: Drawing, s: str, at_x: int, frm: str, to: str) -> None:
    """The DC feedback's level shift: ``to`` = ``frm`` - (VOUT_V - VCM_V), so the
    loop settles the output at VOUT_V -- where the bandgap holds it -- not at VCM."""
    d.source(f"Vsh{s}", "vsource", frm, to, "'VOUT_V - VCM_V'", at=(at_x + 220, 420))


def open_loop(d: Drawing, s: str, at_x: int, *, vdd: str, ac: str) -> None:
    """The OTA open loop at AC, closed at DC: 4 GH and the level shift from OUT to
    INN, INN's AC through 4 GF from a source of ``ac``."""
    ota(d, s, at_x, vdd=vdd, inn=f"INN{s}")
    d.source(f"LFB{s}", "ind", f"OUT{s}", f"FB{s}", "4G", at=(at_x + 220, 260))
    shift(d, s, at_x, f"FB{s}", f"INN{s}")
    d.source(f"CIN{s}", "capa", f"INN{s}", f"AC{s}", "4G", at=(at_x + 300, 260))
    d.source(f"Vac{s}", "vsource", f"AC{s}", "0", ac, at=(at_x + 300, 420))


def write(d: Drawing, name: str, control: str, at=(1100, -200), options: str = "") -> None:
    d.code(options + ".control\n  save all\n" + control.strip("\n") + "\n  write\n  quit 0\n.endc", at=at)
    d.save(PROJECT / "testbenches" / f"{name}.sch")


def testbenches() -> None:
    (PROJECT / "testbenches" / "dut_ota_tt08.sym").write_text(SOCKET_SYM, newline="\n")

    # OP -- the bias testbench: a follower (through the level shift) at the common mode
    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    d.source("Vcm", "vsource", "CM", "0", "'VCM_V'", at=(-400, 200))
    ota(d, "", 0, vdd="VDD", inn="INN")
    shift(d, "", 0, "OUT", "INN")
    write(d, "diso_ota_OP", """
  op
  * supply current [uA] and power [uW] (IB, from the bench, not counted)
  let isup_ua = abs(i(vsup)) * 1e6
  let power_uw = abs(i(vsup)) * v(VDD) * 1e6
  echo MEAS isup_ua $&isup_ua
  echo MEAS power_uw $&power_uw""")

    # AC -- open-loop gain (a: differential input) and supply gain (b), each OTA
    # closed at DC; devstdin's definitions: gain at 1 Hz, PSRR+ = Ad/Avdd at 10 Hz
    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    d.source("Vsupb", "vsource", "VDDb", "0", "dc 'VDD_V' ac 1", at=(-400, 400))
    d.source("Vcm", "vsource", "CM", "0", "'VCM_V'", at=(-400, 200))
    open_loop(d, "a", 0, vdd="VDD", ac="dc 0 ac 1")
    open_loop(d, "b", 900, vdd="VDDb", ac="0")
    write(d, "diso_ota_AC", """
  ac dec 20 0.1 10g
  * open-loop gain [dB] at 1 Hz, unity-gain frequency [MHz], phase margin [deg]
  * relative to the low-frequency phase (the input drives INN: inverting)
  let ad = v(OUTa)
  let gph = 180/pi * cph(ad)
  meas ac gain_db find vdb(OUTa) at=1
  meas ac gbw_hz when vdb(OUTa)=0
  meas ac ph_dc find gph at=1
  meas ac ph_u find gph when vdb(OUTa)=0
  let gbw_mhz = gbw_hz / 1e6
  let pm_deg = 180 + (ph_u - ph_dc)
  * positive-supply rejection at 10 Hz [dB]: differential gain over supply gain
  let psr = db(v(OUTa)) - db(v(OUTb))
  meas ac psrr_db find psr at=10
  echo MEAS gain_db $&gain_db
  echo MEAS gbw_mhz $&gbw_mhz
  echo MEAS pm_deg $&pm_deg
  echo MEAS psrr_db $&psrr_db""",
          options="* KLU solver: with the 4 G servo, SPARSE 1.3 mis-pivots on some sizings\n"
                  "* and returns a garbage AC response (gain 100 dB, unity gain at 1 kHz)\n"
                  ".options klu\n")

    # NOISE -- input-referred, open loop at AC as above; devstdin's 10 Hz
    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    d.source("Vcm", "vsource", "CM", "0", "'VCM_V'", at=(-400, 200))
    open_loop(d, "", 0, vdd="VDD", ac="dc 0 ac 1")
    write(d, "diso_ota_NOISE", """
  let npd = 20
  let fstart = 1
  let fspot = 10
  noise v(OUT) Vac dec 20 1 100meg
  * input-referred noise density at fspot [nV/sqrt(Hz)]
  setplot noise1
  let idx = npd * log10(fspot/fstart)
  let vnoise_nv_rthz = inoise_spectrum[$&idx] * 1e9
  echo MEAS vnoise_nv_rthz $&vnoise_nv_rthz
  write
  set appendwrite
  setplot noise2
  let vnoise_rms_uv_rms = inoise_total * 1e6
  echo MEAS vnoise_rms_uv_rms $&vnoise_rms_uv_rms""")

    # TRAN -- slew rate, follower (through the level shift) into devstdin's 0.5 pF:
    # a 0.6 V step up and back down around the common mode, 1 ns edges
    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    d.source("Vin", "vsource", "CM", "0", "pulse('VCM_V - 0.3' 'VCM_V + 0.3' 0.2u 1n 1n 1u 2u)",
             at=(-400, 200))
    ota(d, "", 0, vdd="VDD", inn="INN", cap="'CL_SLEW_F'")
    shift(d, "", 0, "OUT", "INN")
    write(d, "diso_ota_TRAN", """
  tran 1n 2.2u
  * slew rates [V/us]: the steepest edge of the output, up and down
  let dv = deriv(v(OUT))
  meas tran sr_up max dv from=0.2u to=1.2u
  meas tran sr_dn min dv from=1.2u to=2.2u
  let slew_up_vus = sr_up / 1e6
  let slew_dn_vus = -sr_dn / 1e6
  echo MEAS slew_up_vus $&slew_up_vus
  echo MEAS slew_dn_vus $&slew_dn_vus""")


if __name__ == "__main__":
    check_against_source()
    for sub in ("topology", "testbenches"):
        (PROJECT / sub).mkdir(parents=True, exist_ok=True)
    topology()
    testbenches()
    print("wrote", PROJECT / "topology", "and", PROJECT / "testbenches")
