"""Draws this project from Nikhil Poole's taped-out schematic -- run once; the drawings
are then ordinary user content.

    python projects/fdota-mmwave-zoom/source/make_drawings.py

Source: the fully differential folded-cascode OTA of the analog front end of N. Poole
and A. Arbabian, "A 130-nm fusion-based deconvolution kernel generator IC for real-time
mmWave radar motion compensation," IEEE Access 11, 132223-132238, 2023 (Stanford
EE272B, Spring 2021; SKY130 on an Efabless MPW, measured). The taped-out (LVS)
schematic is ``xschem/diff_fold_casc_ota_lvs.sch`` of
https://github.com/nhpoole/mixed_signal_mmwave_accelerator_tapeout (commit a8d5cbf,
Apache-2.0); copies in ``source/poole/``, with its netlist as Xschem writes it
(``diff_fold_casc_ota_lvs.spice``), which this script reads. In the chip two of these
OTAs make the programmable-gain input amplifier (capacitive feedback,
``input_amplifier_lvs.sch``), whose differential output feeds a Gm-C biquad.

``diff_fold_casc_ota_lvs`` becomes the cell ``fdota_mmwave``, Poole's device names
(XM8 -> M8) and sizes checked against the schematic when this runs. 1.8 V devices,
every transistor drawn as W = 3 um (1 um, 2 um in the CMFB) units with a multiplier:

- **input pair** M8 (INP) / M9 (INN), NMOS LVT 3/1.2 x 18, into the fold nodes FOLDM /
  FOLDP; the tail split between M7 (fixed, VB4) and M5 (the common-mode loop's);
- **fold**: PMOS LVT sources M15 / M18 (VB1, x 12), PMOS cascodes M12 / M17 (VB2) into
  OUTN / OUTP, NMOS cascodes M11 / M16 (VB3) over NMOS sinks M10 / M14 (VB4);
- **common-mode feedback**: two NMOS LVT pairs comparing OUTN (M20) and OUTP (M22) with
  VOCM (M21, M23), tails M47 / M46, PMOS diode loads; M56 mirrors the error into the
  diode M19, which drives M5;
- **bias**: IBIASN (10 uA into the NMOS diode M50) mirrored into the CMFB tails and into
  a PMOS cascode branch (M26, the LVT level shifter M27, M1 / M4) that sets VB1 / VB2,
  and a Sooch-style NMOS cascode (M41-M44, fed by M2 / M3) that sets VB3 / VB4; M6 / M13
  / M45 are a replica branch;
- **compensation**: C1 / C2, 8 MIM units of 10 x 10 um on each output (about 1.6 pF).

The bias current and the output common-mode reference, inputs of the OTA in the chip
(from its bias distribution block, ``bias_current_distribution_lvs.sch``), live inside
the cell as the source ``IB`` (10 uA, Poole's testbench value) and ``VOCM`` (1.0 V, his
``vcmdes``) -- ports are signal I/O and rails only.

Left out: the 36 layout dummies (off, gate and source on a rail, or all terminals on one
node) and three MIM fill capacitors (both plates on VSS). The dummies add junction
capacitance at some nodes: on each output four shorted 3 um units against C1/C2.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
SRC = HERE / "poole"
sys.path.insert(0, str(PROJECT.parents[1] / "src"))

from analog_sizing.drawing import Drawing, symbol  # noqa: E402

CELL = "fdota_mmwave"
RAILS = {"VDD", "VSS"}
#: Poole's nets, renamed
NETS = {"vip": "INP", "vim": "INN", "vop": "OUTP", "vom": "OUTN", "vocm": "VOCM", "ibiasn": "IBIASN",
        "vfoldm": "FOLDM", "vfoldp": "FOLDP", "vtail_casc": "TAIL", "vcascnm": "CASCNM", "vcascnp": "CASCNP",
        "vcmc_casc": "CMC", "vcmcn_casc": "CMCN", "vcmcn1_casc": "CMCN1", "vcmcn2_casc": "CMCN2",
        "vcmn_casc_tail1": "CMT1", "vcmn_casc_tail2": "CMT2", "vbias1": "VB1", "vbias2": "VB2",
        "vbias3": "VB3", "vbias4": "VB4", "M1d": "M1D", "M2d": "M2D", "M3d": "M3D", "M6d": "M6D",
        "M13d": "M13D", "net1": "N1", "VDD": "VDD", "VSS": "VSS"}
PORTS = [("ipin", "INP"), ("ipin", "INN"), ("opin", "OUTP"), ("opin", "OUTN"), ("iopin", "VDD"),
         ("iopin", "VSS")]
N_ACTIVE, N_DUMMY = 37, 36


def read_netlist() -> tuple[list[dict], list[dict]]:
    """Every transistor and capacitor of the taped-out OTA: (kept, left out)."""
    text = re.sub(r"\n\+", " ", (SRC / "diff_fold_casc_ota_lvs.spice").read_text())
    kept, dropped = [], []
    for line in text.splitlines():
        if not re.match(r"^X[MC]\d", line):
            continue
        t = line.split()
        kv = dict(re.findall(r"(\w+)=('[^']*'|\S+)", line))
        if t[0].startswith("XM"):
            d, g, s, b = t[1:5]
            dev = dict(name=t[0][1:], model=t[5].replace("sky130_fd_pr__", ""), kv=kv,
                       nets=[NETS[n] for n in (d, g, s, b)])
            dummy = (d == g == s) or (g in RAILS and s == g)
        else:
            dev = dict(name=t[0][1:], model="mim", kv=kv, nets=[NETS[n] for n in t[1:3]])
            dummy = t[1] == t[2]
        (dropped if dummy else kept).append(dev)
    return kept, dropped


def check_against_source(kept: list[dict], dropped: list[dict]) -> None:
    """Each device's model, W, L, fingers and multiplier as the schematic draws it."""
    text = (SRC / "diff_fold_casc_ota_lvs.sch").read_text()
    sch = {}
    for m in re.finditer(r"^C \{sky130_fd_pr/(\w+)\.sym\} [^{]*\{(.*?)\}", text, re.M | re.S):
        kv = dict(re.findall(r"(\w+)=(\S+)", m.group(2)))
        sch[kv["name"][1:] if kv["name"].startswith("M") else kv["name"]] = (m.group(1), kv)
    for dev in kept + dropped:
        sym, kv = sch[dev["name"]] if dev["name"] in sch else sch[dev["name"][1:]]
        if dev["model"] == "mim":
            got = (float(kv["W"]), float(kv["L"]), int(kv.get("MF", 1)))
            want = (float(dev["kv"]["W"]), float(dev["kv"]["L"]), int(dev["kv"]["MF"]))
        else:
            got = (sym, float(kv["L"]), float(kv["W"]), int(kv.get("nf", 1)), int(kv.get("mult", 1)))
            want = (dev["model"], float(dev["kv"]["L"]), float(dev["kv"]["W"]), int(dev["kv"]["nf"]),
                    int(dev["kv"]["mult"]))
        assert got == want, (dev["name"], got, want)
    fets = [d for d in kept if d["model"] != "mim"]
    assert (len(fets), len([d for d in dropped if d["model"] != "mim"])) == (N_ACTIVE, N_DUMMY), \
        (len(fets), len(dropped))


def topology(kept: list[dict]) -> None:
    d = Drawing()
    for k, dev in enumerate(kept):
        at = (220 * (k % 10), 260 * (k // 10))
        kv = dev["kv"]
        if dev["model"] == "mim":
            c0, c1 = dev["nets"]
            d.mim(dev["name"], c0=c0, c1=c1, W=float(kv["W"]), L=float(kv["L"]), mf=int(kv["MF"]), at=at)
            continue
        dd, g, s, b = dev["nets"]
        d.mos(dev["name"], dev["model"], d=dd, g=g, s=s, b=b, L=float(kv["L"]), W=float(kv["W"]),
              nf=int(kv["nf"]), mult=int(kv["mult"]), at=at)
    y = 260 * (len(kept) // 10 + 1)
    d.source("IB", "isource", "VDD", "IBIASN", "10u", at=(0, y))          # 10 uA into M50
    d.source("VOCM", "vsource", "VOCM", "VSS", "1.0", at=(220, y))
    for k, (kind, net) in enumerate(PORTS):
        d.port(kind, net, at=(-80 + 160 * k, y + 260))
    d.save(PROJECT / "topology" / f"{CELL}.sch")
    sym, _ = symbol(["INP", "INN"], ["OUTP", "OUTN"], ["VDD"], ["VSS"])
    (PROJECT / "topology" / f"{CELL}.sym").write_text(sym, newline="\n")


# ----------------------------------------------------------------------
# testbenches: Poole's conditions -- 1.8 V, inputs and outputs at 1.0 V -- in unity
# differential feedback (OUTP -> INN, OUTN -> INP), the loop broken for AC by two
# series sources (CS6's injection: the open-loop gain is v(OUTP,OUTN)/v(INP,INN)
# exactly), each output loaded by the second gain stage's feedback capacitance
# ----------------------------------------------------------------------
SOCKET_SYM, SOCKET_PINS = symbol(["INP", "INN"], ["OUTP", "OUTN"], ["VDD"], ["VSS"])


def amp(d: Drawing, s: str, at_x: int, *, inj_p: str = "0", inj_n: str = "0", vdd: str = "VDD") -> None:
    """One OTA in unity differential feedback: INP = OUTN + inj_p, INN = OUTP + inj_n."""
    d.instance("dut_fdota.sym", f"name=x{s.lower() or '1'}", SOCKET_PINS,
               {"INP": f"INP{s}", "INN": f"INN{s}", "OUTP": f"OUTP{s}", "OUTN": f"OUTN{s}", "VDD": vdd,
                "VSS": "0"}, (at_x, 0))
    d.source(f"Vfp{s}", "vsource", f"INP{s}", f"OUTN{s}", inj_p, at=(at_x - 120, 260))
    d.source(f"Vfn{s}", "vsource", f"INN{s}", f"OUTP{s}", inj_n, at=(at_x, 260))
    d.source(f"CLP{s}", "capa", f"OUTP{s}", "0", "'CL_F'", at=(at_x + 120, 260))
    d.source(f"CLN{s}", "capa", f"OUTN{s}", "0", "'CL_F'", at=(at_x + 240, 260))


def rails(d: Drawing) -> None:
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))


def write(d: Drawing, name: str, control: str, at=(900, -200)) -> None:
    d.code(".control\n  save all\n" + control.strip("\n") + "\n  write\n  quit 0\n.endc", at=at)
    d.save(PROJECT / "testbenches" / f"{name}.sch")


AC_GAIN = """
  * open-loop differential gain A = v(OUTP,OUTN)/v(INP,INN); the margin from its
  * low-frequency phase, folded into (-180, 180]
  let ad = (v(OUTP) - v(OUTN)) / (v(INP) - v(INN))
  let ad_db = db(ad)
  let gph = 180/pi * cph(ad)
  meas ac gain_db find ad_db at=1
  meas ac gbw_hz when ad_db=0
  meas ac ph_dc find gph at=1
  meas ac ph_u find gph when ad_db=0
  let gbw_mhz = gbw_hz / 1e6
  let pm = 180 + (ph_u - ph_dc)
  let pm_deg = pm - 360 * floor((pm + 180) / 360)
  echo MEAS gain_db $&gain_db
  echo MEAS gbw_mhz $&gbw_mhz
  echo MEAS pm_deg $&pm_deg"""


def testbenches() -> None:
    (PROJECT / "testbenches" / "dut_fdota.sym").write_text(SOCKET_SYM, newline="\n")

    # OP -- the bias testbench: unity feedback, both common modes at 1.0 V
    d = Drawing()
    rails(d)
    amp(d, "", 0)
    write(d, "dido_fdota_OP", """
  op
  * supply current [uA] and power [uW], the bias current IB included; output common mode [V]
  let isup_ua = abs(i(vsup)) * 1e6
  let power_uw = abs(i(vsup)) * v(VDD) * 1e6
  let vocm_v = (v(OUTP) + v(OUTN)) / 2
  echo MEAS isup_ua $&isup_ua
  echo MEAS power_uw $&power_uw
  echo MEAS vocm_v $&vocm_v""")

    # AC -- open-loop gain, unity-gain frequency, phase margin by differential injection
    d = Drawing()
    rails(d)
    amp(d, "", 0, inj_p="dc 0 ac 0.5", inj_n="dc 0 ac -0.5")
    write(d, "dido_fdota_AC", "  ac dec 50 0.1 1g" + AC_GAIN)

    # NOISE -- input-referred differential noise in the unity-feedback loop driven by one
    # injection source: for the OTA's own sources the same input noise as open loop
    d = Drawing()
    rails(d)
    amp(d, "", 0, inj_p="dc 0 ac 1")
    write(d, "dido_fdota_NOISE", """
  let npd = 20
  let fstart = 1
  let fspot = 1e3
  noise v(OUTP,OUTN) Vfp dec 20 1 1e9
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


if __name__ == "__main__":
    kept, dropped = read_netlist()
    check_against_source(kept, dropped)
    for sub in ("topology", "testbenches"):
        (PROJECT / sub).mkdir(parents=True, exist_ok=True)
    topology(kept)
    testbenches()
    print(f"{len(kept)} devices kept, {len(dropped)} left out; wrote", PROJECT / "topology", "and",
          PROJECT / "testbenches")
