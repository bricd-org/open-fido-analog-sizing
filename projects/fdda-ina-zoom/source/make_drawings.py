"""Draws this project from the study's netlist -- run once; the drawings are then
ordinary user content.

    python projects/fdda-ina-zoom/source/make_drawings.py

Source: fdda_cmfb.spice, the final sized FDDA and CMFB of
https://github.com/SkillSurf/os-ina-pso-smacd_2026 (Complete Framework/FDDA_CMFB/
Final_Simulation). The two subcircuits become one cell, ``fdda_cmfb``:

- the FDDA's ports V_PP V_PN V_NP V_NN V_OP V_ON VDD VSS stay ports;
- V_CMFB, the CMFB's output to the load gates, becomes an internal net;
- the CMFB's own copy of V_B2 (the same 0.7133 V as the FDDA's) is merged with
  it, and its V_CM reference source is kept, named VCM;
- internal nets are prefixed (f_ FDDA, c_ CMFB) so the two never collide.

The testbenches reproduce the study's verify.py: the FDDA open-loop, its DC
operating point set by 4 GH inductors from V_PN to V_OP and V_NN to V_ON (open
at AC) with 4 GF capacitors to ground, 2 pF on each output.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT.parents[1] / "src"))

from analog_sizing.drawing import Drawing, symbol  # noqa: E402

PORTS = ["V_PP", "V_PN", "V_NP", "V_NN", "V_OP", "V_ON", "VDD", "VSS"]


def subckts(text: str) -> dict[str, tuple[list[str], list[str]]]:
    lines, out, cur = [], {}, None
    for raw in text.splitlines():
        if raw.startswith("+") and lines:
            lines[-1] += " " + raw[1:].strip()
        elif raw.strip() and not raw.startswith("*"):
            lines.append(raw.strip())
    for line in lines:
        tok = line.split()
        if tok[0].lower() == ".subckt":
            cur = tok[1]; out[cur] = (tok[2:], [])
        elif tok[0].lower() == ".ends":
            cur = None
        elif cur:
            out[cur][1].append(line)
    return out


def value(expr: str) -> float:
    return float(eval(expr.strip("'"), {"__builtins__": {}}))   # e.g. 46.48/2


#: where each device sits (origin, mirrored): the FDDA's two pairs under their
#: tails, its folded branches either side (left: V_ON, right: V_OP), the CMFB to
#: the right -- each half a diode load over a pair over a tail -- and the bias
#: sources below. Connectivity is by net name; the wires only show the stacks.
LAYOUT = {
    "MP11": (0, 0, False), "MP1": (-140, 140, False), "MP2": (180, 140, True),
    "MP12": (480, 0, False), "MP3": (340, 140, False), "MP4": (660, 140, True),
    "MP5": (-400, 0, False), "MP7": (-400, 140, False), "MN3": (-400, 280, False), "MN9": (-400, 420, False),
    "MP6": (920, 0, True), "MP8": (920, 140, True), "MN4": (920, 280, True), "MN10": (920, 420, True),
    "MP9": (1160, 0, False), "MN1": (1160, 140, False), "MP13": (1420, 0, True), "MN2": (1420, 140, True),
    "MN7": (1270, 280, False),
    "MN5": (1640, 140, False), "MP10": (1900, 0, True), "MN6": (1900, 140, True), "MN8": (1750, 280, False),
}
SOURCES = {"V1": (0, 600), "V2": (160, 600), "V3": (320, 600), "V4": (480, 600), "VCM": (1560, 600)}


def devices() -> tuple[dict, dict]:
    """The study's two subcircuits as one cell: transistors and sources, nets renamed."""
    src = subckts((HERE / "fdda_cmfb.spice").read_text())
    mos, sources = {}, {}
    for cell, prefix in (("FDDA", "f_"), ("CMFB", "c_")):
        ports, body = src[cell]
        nets = {p: p for p in ports}
        n = lambda x: nets.get(x, x if x.startswith("V_") or x in ("VDD", "VSS") else prefix + x)  # noqa: E731
        for line in body:
            tok = line.split()
            name = tok[0]
            if name[0].upper() == "X":
                d_, g, s, b, model = tok[1:6]
                kv = dict(re.findall(r"(\w+)=('[^']*'|\S+)", line))
                mos[name[1:]] = dict(model=model.removeprefix("sky130_fd_pr__"), d=n(d_), g=n(g), s=n(s),
                                     b=n(b), L=value(kv["L"]), W=value(kv["W"]))
            elif name[0].upper() == "V":
                p, m, val = tok[1], tok[2], tok[3]
                if cell == "CMFB" and p == "V_B2":
                    continue                             # merged with the FDDA's V_B2
                sources["VCM" if (cell == "CMFB" and p == "V_CM") else name] = (p, m, val)
    return mos, sources


def topology() -> None:
    mos, sources = devices()
    assert set(mos) == set(LAYOUT), set(mos) ^ set(LAYOUT)
    d = Drawing()
    pins = {}
    for name, (x, y, flip) in LAYOUT.items():
        pins[name] = d.mos(name, **mos[name], at=(x, y), flip=flip)

    def route(net, *points):
        xy = []
        for pt in points:
            if isinstance(pt[0], str):
                assert mos[pt[0]][pt[1].lower()] == net, (pt, net)
                xy.append(pins[pt[0]][pt[1]])
            else:
                xy.append(pt)
        d.wire(*xy, net=net)

    # each input pair hangs from its tail
    for tail, a, b, net in (("MP11", "MP1", "MP2", "f_net1"), ("MP12", "MP3", "MP4", "f_net2")):
        tx, ty = pins[tail]["D"]
        j = (tx, ty + 40)
        route(net, (tail, "D"), j)
        route(net, j, (pins[a]["S"][0], j[1]), (a, "S"))
        route(net, j, (pins[b]["S"][0], j[1]), (b, "S"))
    # the folded branches: load, cascode, cascode, sink, wired top to bottom
    for column in (("MP5", "MP7", "MN3", "MN9"), ("MP6", "MP8", "MN4", "MN10")):
        for up, down in zip(column, column[1:]):
            net = mos[up]["d"] if mos[up]["model"].startswith("pfet") else mos[up]["s"]
            route(net, (up, "D" if mos[up]["model"].startswith("pfet") else "S"),
                  (down, "S" if mos[down]["model"].startswith("pfet") else "D"))
    # the CMFB: each half a diode load over its pair transistor, the pairs over their tails
    route("c_net1", ("MP9", "D"), ("MN1", "D"))
    route("V_CMFB", ("MP13", "D"), ("MN2", "D"))
    route("c_net4", ("MP10", "D"), ("MN6", "D"))
    for a, b, tail, net in (("MN1", "MN2", "MN7", "c_net2"), ("MN5", "MN6", "MN8", "c_net3")):
        tx, ty = pins[tail]["D"]
        j = (tx, ty - 40)
        route(net, (a, "S"), (pins[a]["S"][0], j[1]), j)
        route(net, (b, "S"), (pins[b]["S"][0], j[1]), j)
        route(net, j, (tail, "D"))
    for name, (p, m, val) in sources.items():
        d.source(name, "vsource", p, m, val, at=SOURCES[name])
    for k, (kind, net) in enumerate([("ipin", p) for p in ("V_PP", "V_PN", "V_NP", "V_NN")]
                                    + [("opin", "V_OP"), ("opin", "V_ON"), ("iopin", "VDD"), ("iopin", "VSS")]):
        d.port(kind, net, at=(-380 + 260 * k, 760))
    d.save(PROJECT / "topology" / "fdda_cmfb.sch")
    sym, _ = symbol(["V_PP", "V_PN", "V_NP", "V_NN"], ["V_OP", "V_ON"], ["VDD"], ["VSS"])
    (PROJECT / "topology" / "fdda_cmfb.sym").write_text(sym, newline="\n")


# ----------------------------------------------------------------------
# testbenches: the socket, and the study's measurements
# ----------------------------------------------------------------------
SOCKET_SYM, SOCKET_PINS = symbol(["PP", "PN", "NP", "NN"], ["OUTP", "OUTN"], ["VDD"], ["VSS"])


def dut(d: Drawing, name: str, nets: dict[str, str], at) -> None:
    d.instance("dut_fdda.sym", f"name={name}", SOCKET_PINS, nets, at)


def open_loop(d: Drawing, suffix: str, at_x: int, *, pp: str, np_: str, vdd: str = "VDD") -> None:
    """One FDDA open-loop: DC feedback through 4 GH, AC ground through 4 GF, 2 pF loads."""
    s = suffix
    dut(d, f"x{s or '1'}", {"PP": f"PP{s}", "PN": f"PN{s}", "NP": f"NP{s}", "NN": f"NN{s}",
                           "OUTP": f"OP{s}", "OUTN": f"ON{s}", "VDD": vdd, "VSS": "0"}, (at_x, 0))
    y = 260
    d.source(f"LFB1{s}", "ind", f"PN{s}", f"OP{s}", "4G", at=(at_x - 120, y))
    d.source(f"LFB2{s}", "ind", f"NN{s}", f"ON{s}", "4G", at=(at_x - 40, y))
    d.source(f"CFB1{s}", "capa", f"PN{s}", "0", "4G", at=(at_x + 40, y))
    d.source(f"CFB2{s}", "capa", f"NN{s}", "0", "4G", at=(at_x + 120, y))
    d.source(f"CLP{s}", "capa", f"OP{s}", "0", "'CL_F'", at=(at_x + 200, y))
    d.source(f"CLN{s}", "capa", f"ON{s}", "0", "'CL_F'", at=(at_x + 280, y))
    d.source(f"VPP{s}", "vsource", f"PP{s}", "0", pp, at=(at_x - 120, y + 160))
    d.source(f"VNP{s}", "vsource", f"NP{s}", "0", np_, at=(at_x, y + 160))


AC_GAIN = """
  let vod = v(OP) - v(ON)
  let vod_db = db(vod)
  let gph_deg = 180/pi * cph(vod)
  meas ac gain_db find vod_db at=1
  meas ac gbw_hz when vod_db=0
  meas ac ph_dc find gph_deg at=1
  meas ac ph_ugb find gph_deg when vod_db=0
  let gbw_mhz = gbw_hz / 1e6
  let pm_deg = 180 + (ph_ugb - ph_dc)
  echo MEAS gain_db $&gain_db
  echo MEAS gbw_mhz $&gbw_mhz
  echo MEAS pm_deg $&pm_deg"""


def testbenches() -> None:
    tb = PROJECT / "testbenches"
    (tb / "dut_fdda.sym").write_text(SOCKET_SYM, newline="\n")
    dm_p, dm_n = "dc 'VCM_V' ac 0.5", "dc 'VCM_V' ac -0.5"     # 1 V differential

    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    open_loop(d, "", 0, pp=dm_p, np_=dm_n)
    d.code(".control\n  save all\n  ac dec 40 1 1G\n  * open-loop differential gain [dB], GBW [MHz], "
           "phase margin [deg] (relative to the low-frequency phase)" + AC_GAIN + "\n  write\n  quit 0\n.endc",
           at=(600, -200))
    d.save(tb / "dido_fdda_AC.sch")

    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    open_loop(d, "", 0, pp="'VCM_V'", np_="'VCM_V'")
    d.code(".control\n  save all\n  op\n  * supply current [uA], power [uW], output common mode [V]\n"
           "  let isup = abs(i(vsup))\n  let isup_ua = isup * 1e6\n  let power_uw = isup * v(VDD) * 1e6\n"
           "  let vocm_v = (v(OP) + v(ON)) / 2\n  echo MEAS isup_ua $&isup_ua\n  echo MEAS power_uw $&power_uw\n"
           "  echo MEAS vocm_v $&vocm_v\n  write\n  quit 0\n.endc", at=(600, -200))
    d.save(tb / "dido_fdda_OP.sch")

    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    open_loop(d, "", 0, pp=dm_p, np_=dm_n)
    open_loop(d, "C", 800, pp="dc 'VCM_V' ac 1", np_="dc 'VCM_V' ac 1")
    d.code(".control\n  save all\n  ac dec 40 1 1G\n  * CMRR at 1 kHz [dB]: differential gain (x1) over common-mode "
           "gain (xC), both from a 1 V input\n  let cmrr = db(v(OP) - v(ON)) - db(v(OPC) - v(ONC))\n"
           "  meas ac cmrr_db find cmrr at=1e3\n  echo MEAS cmrr_db $&cmrr_db\n  write\n  quit 0\n.endc",
           at=(1500, -200))
    d.save(tb / "dido_fdda_CMRR.sch")

    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    d.source("VsupS", "vsource", "VDDS", "0", "dc 'VDD_V' ac 1", at=(-400, 300))
    open_loop(d, "", 0, pp=dm_p, np_=dm_n)
    open_loop(d, "S", 800, pp="'VCM_V'", np_="'VCM_V'", vdd="VDDS")
    d.code(".control\n  save all\n  ac dec 40 1 1G\n  * PSRR at 1 kHz [dB]: differential gain (x1) over the gain "
           "from the supply (xS)\n  let psrr = db(v(OP) - v(ON)) - db(v(OPS) - v(ONS))\n"
           "  meas ac psrr_db find psrr at=1e3\n  echo MEAS psrr_db $&psrr_db\n  write\n  quit 0\n.endc",
           at=(1500, -200))
    d.save(tb / "dido_fdda_PSRR.sch")

    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    dut(d, "x1", {"PP": "PP", "PN": "PN", "NP": "NP", "NN": "NN", "OUTP": "OP", "OUTN": "ON",
                  "VDD": "VDD", "VSS": "0"}, (0, 0))
    for k, (name, kind, p, m, v) in enumerate((
            ("LFB1", "ind", "PN", "OP", "4G"), ("LFB2", "ind", "NN", "ON", "4G"),
            ("CFB1", "capa", "PN", "0", "4G"), ("CFB2", "capa", "NN", "0", "4G"),
            ("CLP", "capa", "OP", "0", "'CL_F'"), ("CLN", "capa", "ON", "0", "'CL_F'"),
            ("Vid", "vsource", "PP", "NP", "dc 0 ac 1"), ("VNP", "vsource", "NP", "0", "'VCM_V'"))):
        d.source(name, kind, p, m, v, at=(-120 + 80 * k, 260))
    d.code(".control\n  save all\n  let npd = 20\n  let fstart = 1\n  let fspot = 1e3\n"
           "  noise v(OP,ON) Vid dec 20 1 1e9\n  * input-referred noise density at fspot [nV/sqrt(Hz)]\n"
           "  setplot noise1\n  let idx = npd * log10(fspot/fstart)\n"
           "  let vnoise_nv_rthz = inoise_spectrum[$&idx] * 1e9\n  echo MEAS vnoise_nv_rthz $&vnoise_nv_rthz\n"
           "  write\n  set appendwrite\n  setplot noise2\n  let vnoise_rms_uv_rms = inoise_total * 1e6\n"
           "  echo MEAS vnoise_rms_uv_rms $&vnoise_rms_uv_rms\n  write\n  quit 0\n.endc", at=(700, -200))
    d.save(tb / "dido_fdda_NOISE.sch")


if __name__ == "__main__":
    topology()
    testbenches()
    print("wrote", PROJECT / "topology", "and", PROJECT / "testbenches")
