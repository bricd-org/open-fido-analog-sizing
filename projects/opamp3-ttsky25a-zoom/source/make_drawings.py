"""Draws this project from Rod Burt's schematic -- run once; the drawings are then
ordinary user content.

    python projects/opamp3-ttsky25a-zoom/source/make_drawings.py

Source: Rod Burt's three-stage PMOS op-amp on Tiny Tapeout SKY 25a,
``tt_um_rburt16_opamp_3stage`` (https://github.com/rburt16/tt09-analog-opamp-3stage,
``xschem/op_amp_3stage.sch`` and ``bias_generator.sch``, commit f28ddbe, Apache-2.0;
copies in ``source/burt/``, with his testbench and its netlist). Silicon proven: on
Tiny Tapeout's silicon-proven list; his results note (``source/burt/
opamp_3stage_silicon_results.pdf``) finds GBW, slew rate, input range and offset as
expected (offsets 0.95 and 1.15 mV), and a low buffer phase margin he puts down to
the analog pads' series resistance against the test board.

The cell ``opamp3_ttsky25a`` is Burt's op-amp with its bias generator flattened in,
every device at his size, fingers and multiplier: the 62 transistors and 4 MIM
capacitors are read from his netlist (``tb_op_amp_3stage.spice``, the deck his
Xschem wrote) and checked against both schematics when this runs.

- **input stage**: PMOS LVT pair M15 (in- -> INP2) / M16 (in+ -> INN2), 2 x 640/0.7
  (32 fingers); NMOS LVT loads M13/M14 off the diode M19 (40/8); a common-mode loop
  (M17/M18 sense INP2/INN2 into CMFB, M44, M20) sets the loads' gate;
- **second stage**: PMOS pair M11/M12 (20/0.7) with the 20 uA tail I4, NMOS LVT
  mirror load M10 (diode) / M9, out on NDRIVE;
- **output stage**: class AB, PMOS LVT M2 (2 x 110/0.35) and NMOS LVT M1
  (2 x 42.5/0.35), driven from PDRIVE/NDRIVE; the floating class-AB control M8/M5
  biased by M6/M7 and M3/M4;
- **compensation**: nested Miller -- C4 (6.6 pF) OUT to INN2, C3 (6.6 pF) INP2 to
  ground, C1/C2 (0.55 pF) OUT to NDRIVE/PDRIVE;
- **bias**: the bias generator (a 1 uA cascoded beta multiplier with startup,
  devices MB1..MB18) feeds IBIAS; M21-M24 mirror it 1:10 to the PMOS cascode diode
  M28/M26, whose gate BG9 sets the cascoded PMOS sources M25..M43: 10 uA (I2, I3),
  20 uA (I4), 40 uA (the tail CM, CMFB); M29-M34 return I2 and NDRIVE's bias.

Burt's net labels carry arrows (``I2_10uA<--``); they become I2, I3, I4. His
bias-generator nets get a ``BG_`` prefix, unnamed nets ``N<k>``.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT.parents[1] / "src"))

from analog_sizing.drawing import Drawing, symbol  # noqa: E402

SRC = HERE / "burt"
CELL = "opamp3_ttsky25a"

#: Burt's op-amp nets -> this project's
NETS = {"VDPWR": "VDD", "VGND": "VSS", "out": "OUT", "in-": "INN", "in+": "INP", "in-2": "INN2",
        "in+2": "INP2", "pdrive": "PDRIVE", "ndrive": "NDRIVE", "commonmode": "CM", "cmfb": "CMFB",
        "I2_10uA<--": "I2", "<--I3_10uA": "I3", "<--I4_20uA": "I4"}
#: the bias generator's ports, by its symbol's pin order (VDPWR i_out VGND)
BG_PORTS = {"VDPWR": "VDD", "VGND": "VSS"}
PORTS = [("ipin", "INP"), ("ipin", "INN"), ("opin", "OUT"), ("iopin", "VDD"), ("iopin", "VSS")]


def read_netlist() -> list[dict]:
    """Every device of Burt's op-amp and bias generator from his netlist, flattened."""
    text = re.sub(r"\n\+", " ", (SRC / "tb_op_amp_3stage.spice").read_text())
    sub, devices, bg_out = None, [], None
    for line in text.splitlines():
        if line.startswith(".subckt"):
            sub = line.split()[1]
            continue
        if line.startswith(".ends"):
            sub = None
            continue
        if sub == "op_amp_3stage" and line.startswith("x1 "):       # the bias generator instance
            bg_out = line.split()[2]
            continue
        if not sub or not re.match(r"^X[MC]\d", line):
            continue
        t = line.split()
        kv = dict(re.findall(r"(\w+)=('[^']*'|\S+)", line))
        devices.append(dict(sub=sub, name=t[0], nets=t[1:5] if t[0].startswith("XM") else t[1:3],
                            model=t[5].replace("sky130_fd_pr__", "") if t[0].startswith("XM") else "mim",
                            kv=kv))
    out = []
    for dev in devices:
        if dev["sub"] == "op_amp_3stage":
            rename = lambda n: NETS.get(n) or ("IBIAS" if n == bg_out else re.sub(r"^net(\d+)$", r"N\1", n))
            name = dev["name"][1:]                                   # XM15 -> M15, XC1 -> C1
        else:
            rename = lambda n: BG_PORTS.get(n) or ("IBIAS" if n == "i_out" else "BG_" + (
                re.sub(r"^net(\d+)$", r"N\1", n) if n.startswith("net") else n.upper()))
            name = "MB" + dev["name"][2:]                            # XM9 -> MB9
        out.append(dict(dev, name=name, nets=[rename(n) for n in dev["nets"]]))
    return out


def check_against_source(devices: list[dict]) -> None:
    """Each device's model, W, L, fingers, multiplier and body as both schematics draw it."""
    by = {(d["sub"], d["name"]): d for d in devices}
    n = 0
    for sch, sub, prefix in (("op_amp_3stage.sch", "op_amp_3stage", "M"), ("bias_generator.sch", "bias_generator", "MB")):
        text = (SRC / sch).read_text()
        for m in re.finditer(r"^C \{sky130_fd_pr/(\w+)\.sym\} [^{]*\{(.*?)\}", text, re.M | re.S):
            kv = dict(re.findall(r"(\w+)=(\S+)", m.group(2)))
            name = kv["name"] if kv["name"].startswith("C") else prefix + kv["name"][1:]
            d = by[(sub, name)]
            if "fet" in m.group(1):
                got = (kv["model"], float(kv["L"]), float(kv["W"]), int(kv.get("nf", 1)), int(kv.get("mult", 1)))
                want = (d["model"], float(d["kv"]["L"]), float(d["kv"]["W"]), int(d["kv"]["nf"]), int(d["kv"]["mult"]))
            else:
                got = (float(kv["W"]), float(kv["L"]), int(kv.get("MF", 1)))
                want = (float(d["kv"]["W"]), float(d["kv"]["L"]), int(d["kv"]["MF"]))
            assert got == want, (sch, name, got, want)
            n += 1
    assert n == len(devices) == 66, (n, len(devices))


def topology(devices: list[dict]) -> None:
    d = Drawing()
    for k, dev in enumerate(devices):
        at = (200 * (k % 11), 260 * (k // 11))
        if dev["model"] == "mim":
            c0, c1 = dev["nets"]
            d.mim(dev["name"], c0=c0, c1=c1, W=float(dev["kv"]["W"]), L=float(dev["kv"]["L"]),
                  mf=int(dev["kv"]["MF"]), at=at)
            continue
        dd, g, s, b = dev["nets"]
        kv = dev["kv"]
        d.mos(dev["name"], dev["model"], d=dd, g=g, s=s, b=b, L=float(kv["L"]), W=float(kv["W"]),
              nf=int(kv["nf"]), mult=int(kv["mult"]), at=at)
    for k, (kind, net) in enumerate(PORTS):
        d.port(kind, net, at=(-80 + 160 * k, 260 * (len(devices) // 11 + 1) + 80))
    d.save(PROJECT / "topology" / f"{CELL}.sch")
    sym, _ = symbol(["INP", "INN"], ["OUT"], ["VDD"], ["VSS"])
    (PROJECT / "topology" / f"{CELL}.sym").write_text(sym, newline="\n")


# ----------------------------------------------------------------------
# testbenches: Burt's conditions -- 1.8 V, inputs at mid supply, 10 kohm to mid
# supply, and his heavier load (50 pF) for the phase margin he also quotes
# ----------------------------------------------------------------------
SOCKET_SYM, SOCKET_PINS = symbol(["INP", "INN"], ["OUT"], ["VDD"], ["VSS"])


def amp(d: Drawing, s: str, at_x: int, *, inn: str, cap: str | None = None) -> None:
    """One op-amp, INP at the common mode, with its load: RL_OHM to mid supply and
    ``cap`` (a parameter name) from OUT to ground; ``s`` suffixes its nets."""
    out = f"OUT{s}"
    d.instance("dut_opamp3.sym", f"name=x{s.lower() or '1'}", SOCKET_PINS,
               {"INP": "CM", "INN": inn, "OUT": out, "VDD": "VDD", "VSS": "0"}, (at_x, 0))
    d.source(f"RL{s}", "res", out, "MID", "'RL_OHM'", at=(at_x + 120, 260))
    if cap:
        d.source(f"CL{s}", "capa", out, "0", cap, at=(at_x + 200, 260))


def injected(d: Drawing, s: str, at_x: int, *, cap: str | None = None) -> None:
    """A follower with a 1 V AC source in series between OUT and INN (Burt's own
    measurement): the open-loop gain is -v(OUT)/v(INN) exactly, the injection being at
    the amplifier's low-impedance output into a gate. No giant loop-breaking parts --
    4 GH / 4 GF (or 100 kH / 100 F) beside the circuit's uS left ngspice's AC solution
    noise for some sizes: crossings at a fifth of the GBW with 0 deg of margin."""
    amp(d, s, at_x, inn=f"INN{s}", cap=cap)
    d.source(f"Vinj{s}", "vsource", f"INN{s}", f"OUT{s}", "dc 0 ac 1", at=(at_x + 280, 260))


def rails(d: Drawing) -> None:
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    d.source("Vcm", "vsource", "CM", "0", "'VCM_V'", at=(-400, 200))
    d.source("Vmid", "vsource", "MID", "0", "'VDD_V/2'", at=(-400, 400))


def write(d: Drawing, name: str, control: str, at=(1100, -200)) -> None:
    d.code(".control\n  save all\n" + control.strip("\n") + "\n  write\n  quit 0\n.endc", at=at)
    d.save(PROJECT / "testbenches" / f"{name}.sch")


def testbenches() -> None:
    (PROJECT / "testbenches" / "dut_opamp3.sym").write_text(SOCKET_SYM, newline="\n")

    # OP -- the bias testbench: a follower at the common mode
    d = Drawing()
    rails(d)
    amp(d, "", 0, inn="OUT")
    write(d, "diso_opamp_OP", """
  op
  * supply current [uA] and power [uW], the bias generator's included
  let isup_ua = abs(i(vsup)) * 1e6
  let power_uw = abs(i(vsup)) * v(VDD) * 1e6
  let vout_v = v(OUT)
  echo MEAS isup_ua $&isup_ua
  echo MEAS power_uw $&power_uw
  echo MEAS vout_v $&vout_v""")

    # AC -- open-loop gain, unity-gain frequency and phase margin into 10 kohm (a), and the
    # phase margin with 50 pF added (b), each by injection in a follower
    d = Drawing()
    rails(d)
    injected(d, "a", 0)
    injected(d, "b", 900, cap="'CL_F'")
    write(d, "diso_opamp_AC", """
  ac dec 50 0.1 1g
  * open-loop gain A = -v(OUT)/v(INN); the margin from its low-frequency phase, folded
  * into (-180, 180] -- every margin lies there, and an unwrapped phase can be a turn off
  let ada = -v(OUTa)/v(INNa)
  let ada_db = db(ada)
  let gpha = 180/pi * cph(ada)
  meas ac gain_db find ada_db at=1
  meas ac gbw_hz when ada_db=0
  meas ac pha_dc find gpha at=1
  meas ac pha_u find gpha when ada_db=0
  let gbw_mhz = gbw_hz / 1e6
  let pma = 180 + (pha_u - pha_dc)
  let pm_deg = pma - 360 * floor((pma + 180) / 360)
  let adb = -v(OUTb)/v(INNb)
  let adb_db = db(adb)
  let gphb = 180/pi * cph(adb)
  meas ac phb_dc find gphb at=1
  meas ac phb_u find gphb when adb_db=0
  let pmb = 180 + (phb_u - phb_dc)
  let pm_cl_deg = pmb - 360 * floor((pmb + 180) / 360)
  echo MEAS gain_db $&gain_db
  echo MEAS gbw_mhz $&gbw_mhz
  echo MEAS pm_deg $&pm_deg
  echo MEAS pm_cl_deg $&pm_cl_deg""")

    # NOISE -- input-referred at Burt's 1 MHz and 1 Hz, in a follower driven at INP
    # (as his testbench): for the amplifier's own sources the same input noise as open
    # loop, and well conditioned -- open loop through 4 GH/4 GF, ngspice's noise gain
    # scattered by orders of magnitude from one point to the next
    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    d.source("Vin", "vsource", "CM", "0", "dc 'VCM_V' ac 1", at=(-400, 200))
    d.source("Vmid", "vsource", "MID", "0", "'VDD_V/2'", at=(-400, 400))
    amp(d, "", 0, inn="OUT")
    write(d, "diso_opamp_NOISE", """
  let npd = 20
  let fstart = 0.1
  noise v(OUT) Vin dec 20 0.1 100meg
  * input-referred noise density [nV/sqrt(Hz)] at 1 MHz and at 1 Hz
  setplot noise1
  let fspot = 1e6
  let idx = npd * log10(fspot/fstart)
  let vnoise_nv_rthz = inoise_spectrum[$&idx] * 1e9
  let fspot1 = 1
  let idx1 = npd * log10(fspot1/fstart)
  let vnoise_1hz_nv_rthz = inoise_spectrum[$&idx1] * 1e9
  echo MEAS vnoise_nv_rthz $&vnoise_nv_rthz
  echo MEAS vnoise_1hz_nv_rthz $&vnoise_1hz_nv_rthz""")

    # IOUT -- Burt's Iout > 1 mA: two followers, one sourcing and one sinking 1 mA into
    # RLD_OHM at mid supply (inputs VIO_V above and below it); the follower's error says
    # whether the class-AB stage delivers it -- SPICE only, so a design cannot buy power
    # by giving up drive
    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    d.source("Vmid", "vsource", "MID", "0", "'VDD_V/2'", at=(-400, 400))
    for s, sign, x in (("a", "+", 0), ("b", "-", 900)):
        d.source(f"Vin{s}", "vsource", f"IN{s}", "0", f"'VDD_V/2 {sign} VIO_V'", at=(x - 200, 200))
        d.instance("dut_opamp3.sym", f"name=x{s}", SOCKET_PINS,
                   {"INP": f"IN{s}", "INN": f"OUT{s}", "OUT": f"OUT{s}", "VDD": "VDD", "VSS": "0"}, (x, 0))
        d.source(f"RLD{s}", "res", f"OUT{s}", "MID", "'RLD_OHM'", at=(x + 120, 260))
    write(d, "diso_opamp_IOUT", """
  op
  * follower error [mV] sourcing (a) and sinking (b) VIO_V/RLD_OHM, 1 mA
  let verr_src_mv = abs(v(OUTa) - v(INa)) * 1e3
  let verr_snk_mv = abs(v(OUTb) - v(INb)) * 1e3
  echo MEAS verr_src_mv $&verr_src_mv
  echo MEAS verr_snk_mv $&verr_snk_mv""")

    # TRAN -- slew rate as Burt measures it: a follower into 10 kohm || 50 pF, a 0.1 V
    # to 1.2 V step and back, 10 ns edges
    d = Drawing()
    rails(d)
    d.source("Vin", "vsource", "CMT", "0", "pulse(0.1 1.2 0.2u 10n 10n 1u 2u)", at=(-400, 600))
    d.instance("dut_opamp3.sym", "name=x1", SOCKET_PINS,
               {"INP": "CMT", "INN": "OUT", "OUT": "OUT", "VDD": "VDD", "VSS": "0"}, (0, 0))
    d.source("RL", "res", "OUT", "MID", "'RL_OHM'", at=(120, 260))
    d.source("CL", "capa", "OUT", "0", "'CL_F'", at=(200, 260))
    write(d, "diso_opamp_TRAN", """
  tran 2n 2.2u
  * slew rates [V/us]: the steepest edge of the output, up and down
  let dv = deriv(v(OUT))
  meas tran sr_up max dv from=0.2u to=1.2u
  meas tran sr_dn min dv from=1.2u to=2.2u
  let slew_up_vus = sr_up / 1e6
  let slew_dn_vus = -sr_dn / 1e6
  echo MEAS slew_up_vus $&slew_up_vus
  echo MEAS slew_dn_vus $&slew_dn_vus""")


if __name__ == "__main__":
    devices = read_netlist()
    check_against_source(devices)
    for sub in ("topology", "testbenches"):
        (PROJECT / sub).mkdir(parents=True, exist_ok=True)
    topology(devices)
    testbenches()
    print(len(devices), "devices; wrote", PROJECT / "topology", "and", PROJECT / "testbenches")
