"""Draws this project -- run once; the drawings are then ordinary user content.

    python projects/foldcasc-zoom/source/make_drawings.py

Benchmark 2 of Park et al. (arXiv 2611.25908, Fig. 5b): a folded-cascode
amplifier, redrawn in SKY130 1.8 V devices from the paper's figure (20 transistors).
The paper gives no sizes, so the drawn ones below are placeholders for the baseline
check only; the flows size every device from the generic space.

- bias: PMOS diode MB0 fed by IB (a design variable); MB1 feeds the NMOS diode MN0,
  whose gate VBN biases the sinks; MN1 draws the PMOS self-cascode stack MPS1 (top,
  in triode) / MPS2 (diode), which makes the PMOS cascodes' gate VBPC; MB2 feeds the
  NMOS self-cascode stack MNS2 (diode) / MNS1 (bottom, in triode), which makes the
  NMOS cascodes' gate VBNC -- the paper's "two triode devices";
- PMOS tail MT and pair M1 (INP) / M2 (INN), folded into the NMOS sinks MSL/MSR at FL
  and FR, through the NMOS cascodes MCNL/MCNR to the wide-swing PMOS cascode mirror
  MPL/MPR (gates on the left branch's node NML) under MCPL/MCPR; the output is the
  right branch, loaded only by CL (no compensation capacitor).

Polarity: INP (M1) up -> less current into FL -> more through the left branch ->
mirrored to the right -> OUT up, so M1's gate is the non-inverting input (the paper's
v+).
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT.parents[1] / "src"))

from analog_sizing.drawing import Drawing, symbol  # noqa: E402

CELL = "foldcasc"
KIND = "opamp"
#: name -> model, d, g, s, b, placeholder L, W (um)
DEVICES = {
    "MB0": ("pfet_01v8", "NB", "NB", "VDD", "VDD", 0.5, 4),
    "MB1": ("pfet_01v8", "VBN", "NB", "VDD", "VDD", 0.5, 4),
    "MB2": ("pfet_01v8", "VBNC", "NB", "VDD", "VDD", 0.5, 4),
    "MT": ("pfet_01v8", "TAIL", "NB", "VDD", "VDD", 0.5, 40),
    "MN0": ("nfet_01v8", "VBN", "VBN", "VSS", "VSS", 0.5, 2),
    "MN1": ("nfet_01v8", "VBPC", "VBN", "VSS", "VSS", 0.5, 2),
    "MPS1": ("pfet_01v8", "PS1", "VBPC", "VDD", "VDD", 2, 1),
    "MPS2": ("pfet_01v8", "VBPC", "VBPC", "PS1", "VDD", 0.5, 4),
    "MNS2": ("nfet_01v8", "VBNC", "VBNC", "NS1", "VSS", 0.5, 2),
    "MNS1": ("nfet_01v8", "NS1", "VBNC", "VSS", "VSS", 2, 0.5),
    "M1": ("pfet_01v8", "FL", "INP", "TAIL", "VDD", 0.3, 40),
    "M2": ("pfet_01v8", "FR", "INN", "TAIL", "VDD", 0.3, 40),
    "MSL": ("nfet_01v8", "FL", "VBN", "VSS", "VSS", 0.5, 20),
    "MSR": ("nfet_01v8", "FR", "VBN", "VSS", "VSS", 0.5, 20),
    "MCNL": ("nfet_01v8", "NML", "VBNC", "FL", "VSS", 0.3, 10),
    "MCNR": ("nfet_01v8", "OUT", "VBNC", "FR", "VSS", 0.3, 10),
    "MCPL": ("pfet_01v8", "NML", "VBPC", "PL", "VDD", 0.3, 20),
    "MCPR": ("pfet_01v8", "OUT", "VBPC", "PR", "VDD", 0.3, 20),
    "MPL": ("pfet_01v8", "PL", "NML", "VDD", "VDD", 0.5, 20),
    "MPR": ("pfet_01v8", "PR", "NML", "VDD", "VDD", 0.5, 20),
}
TRIODE: set[str] = {"MPS1", "MNS1"}


def topology() -> None:
    d = Drawing(columns=6)
    for name, (model, dn, gn, sn, bn, L, W) in DEVICES.items():
        d.mos(name, model, d=dn, g=gn, s=sn, b=bn, L=L, W=W)
    d.source("IB", "isource", "NB", "VSS", "20u")
    for k, (kind, net) in enumerate((("ipin", "INP"), ("ipin", "INN"), ("opin", "OUT"),
                                     ("iopin", "VDD"), ("iopin", "VSS"))):
        d.port(kind, net, at=(-80 + 140 * k, 900))
    d.save(PROJECT / "topology" / f"{CELL}.sch")
    sym, _ = symbol(["INP", "INN"], ["OUT"], ["VDD"], ["VSS"])
    (PROJECT / "topology" / f"{CELL}.sym").write_text(sym, newline="\n")


# ----------------------------------------------------------------------
# testbenches
# ----------------------------------------------------------------------
SOCKET_SYM, SOCKET_PINS = symbol(["INP", "INN"], ["OUT"], ["VDD"], ["VSS"])
SOCKET = f"dut_{KIND}"


def dut(d: Drawing, inst: str, x: int, inp: str, inn: str, out: str, vdd: str = "VDD") -> None:
    d.instance(f"{SOCKET}.sym", f"name={inst}", SOCKET_PINS,
               {"INP": inp, "INN": inn, "OUT": out, "VDD": vdd, "VSS": "0"}, (x, 0))


def probe(inst: str, dev: str, q: str) -> str:
    """ngspice's name for an operating-point quantity of a DUT transistor."""
    model = DEVICES[dev][0]
    return f"@m.{inst}.xdut.x{dev.lower()}.msky130_fd_pr__{model}[{q}]"


def rules(inst: str, vov_min: float, vdsm_min: float) -> list[str]:
    """Control lines: the smallest margin over the DUT's transistors (triode ones
    excepted) of |VGS| - |Vth| - vov_min and |VDS| - |VDSAT| - vdsm_min, as vectors
    (an OP gives one point, a DC sweep one per step). Returns lines defining
    ``vovm`` and ``vdsm`` (V) and ``mrg``, the smaller of the two margins."""
    out = []
    devs = [n for n in DEVICES if n not in TRIODE]
    for k, n in enumerate(devs):
        vov = f"(abs({probe(inst, n, 'vgs')}) - abs({probe(inst, n, 'vth')}))"
        vds = f"(abs({probe(inst, n, 'vds')}) - abs({probe(inst, n, 'vdsat')}))"
        if k == 0:
            out += [f"  let vovm = {vov}", f"  let vdsm = {vds}"]
        else:
            out += [f"  let t = {vov}", "  let vovm = (vovm + t - abs(vovm - t)) / 2",
                    f"  let t = {vds}", "  let vdsm = (vdsm + t - abs(vdsm - t)) / 2"]
    out += [f"  let a = vovm - {vov_min}", f"  let b = vdsm - {vdsm_min}",
            "  let mrg = (a + b - abs(a - b)) / 2"]
    return out


def saves(inst: str) -> str:
    qs = [probe(inst, n, q) for n in DEVICES if n not in TRIODE for q in ("vgs", "vth", "vds", "vdsat")]
    return "  save all " + " ".join(qs)


def write(d: Drawing, analysis: str, control: str, at=(1400, -200), save: str = "  save all") -> None:
    d.code(".control\n" + save + "\n" + control.strip("\n") + "\n  write\n  quit 0\n.endc", at=at)
    d.save(PROJECT / "testbenches" / f"diso_{KIND}_{analysis}.sch")


def rails(d: Drawing) -> None:
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    d.source("Vcm", "vsource", "CM", "0", "'VCM_V'", at=(-400, 200))


def testbenches() -> None:
    (PROJECT / "testbenches" / f"{SOCKET}.sym").write_text(SOCKET_SYM, newline="\n")

    # OP -- the bias testbench: a unity-gain buffer at VCM, loaded by CL
    d = Drawing()
    rails(d)
    dut(d, "x1", 0, "CM", "OUT", "OUT")
    d.source("CL", "capa", "OUT", "0", "'CL_F'", at=(160, 260))
    write(d, "OP", """
  op
  * supply current [uA] and power [uW] of the whole amplifier, its bias branch included
  let isup_ua = abs(i(vsup)) * 1e6
  let power_uw = abs(i(vsup)) * v(VDD) * 1e6
  * systematic offset of the unity-gain buffer [mV]: output minus input
  let vos_mv = (v(OUT) - v(CM)) * 1e3
  echo MEAS isup_ua $&isup_ua
  echo MEAS power_uw $&power_uw
  echo MEAS vos_mv $&vos_mv""")

    # AC -- (a) the loop gain of the unity-gain buffer, opened at the inverting input
    # (DC closes through 4 GH, AC enters through 4 GF); (b) the common-mode gain, both
    # inputs moved together, for the CMRR
    d = Drawing()
    rails(d)
    dut(d, "xa", 0, "CM", "INNa", "OUTa")
    d.source("CLa", "capa", "OUTa", "0", "'CL_F'", at=(160, 260))
    d.source("LFBa", "ind", "OUTa", "INNa", "4G", at=(260, 260))
    d.source("CINa", "capa", "INNa", "ACa", "4G", at=(340, 260))
    d.source("Vaca", "vsource", "ACa", "0", "dc 0 ac 1", at=(340, 420))
    d.source("Vcmb", "vsource", "CMb", "0", "dc 'VCM_V' ac 1", at=(-400, 400))
    dut(d, "xb", 700, "CMb", "INNb", "OUTb")
    d.source("CLb", "capa", "OUTb", "0", "'CL_F'", at=(860, 260))
    d.source("LFBb", "ind", "OUTb", "INNb", "4G", at=(960, 260))
    d.source("CINb", "capa", "INNb", "CMb", "4G", at=(1040, 260))
    # (c) the supply rejection: a unity-gain buffer on its own supply, which carries the AC
    d.source("Vsupc", "vsource", "VDDc", "0", "dc 'VDD_V' ac 1", at=(-400, 600))
    dut(d, "xc", 1400, "CM", "OUTc", "OUTc", vdd="VDDc")
    d.source("CLc", "capa", "OUTc", "0", "'CL_F'", at=(1560, 260))
    write(d, "AC", """
  ac dec 20 0.1 10g
  * loop gain: DC gain at 1 Hz [dB], unity-gain frequency [MHz], phase margin [deg]
  * relative to the low-frequency phase
  let gph = 180/pi * cph(v(OUTa))
  meas ac gain_db find vdb(OUTa) at=1
  meas ac gbw_hz when vdb(OUTa)=0
  meas ac ph_dc find gph at=1
  meas ac ph_u find gph when vdb(OUTa)=0
  let gbw_mhz = gbw_hz / 1e6
  * (a phase that rises instead, as from a right-half-plane pole, counts against it)
  let dph = ph_u - ph_dc
  let pm_deg = 180 - abs(dph) - (dph + abs(dph))
  * CMRR at 1 Hz [dB]: differential gain over common-mode gain
  meas ac acm_db find vdb(OUTb) at=1
  let cmrr_db = gain_db - acm_db
  * PSRR at 1 Hz [dB]: supply to output of the closed-loop buffer
  meas ac asup_db find vdb(OUTc) at=1
  let psrr_db = -asup_db
  echo MEAS gain_db $&gain_db
  echo MEAS gbw_mhz $&gbw_mhz
  echo MEAS pm_deg $&pm_deg
  echo MEAS cmrr_db $&cmrr_db
  echo MEAS psrr_db $&psrr_db""", at=(2200, -200))

    # TRAN -- unity-gain buffer steps: (a) a large one, VCM -/+ half the swing spec,
    # for the slew rates (20-80 % of the step); (b) a 10 mV one (no slewing) for the
    # settling time (to within 1 % of the step), the 10-90 % rise time, and stability:
    # its error over the last fifth of each level must be under 1 %
    d = Drawing()
    d.source("Vsup", "vsource", "VDD", "0", "'VDD_V'", at=(-400, 0))
    d.source("Vina", "vsource", "INa", "0",
             "pulse('VCM_V - SR_STEP_V/2' 'VCM_V + SR_STEP_V/2' 5n 10p 10p 50n 100n)", at=(-400, 200))
    d.source("Vinb", "vsource", "INb", "0",
             "pulse('VCM_V - 0.005' 'VCM_V + 0.005' 5n 10p 10p 50n 100n)", at=(-400, 400))
    dut(d, "xa", 0, "INa", "OUTa", "OUTa")
    d.source("CLa", "capa", "OUTa", "0", "'CL_F'", at=(160, 260))
    dut(d, "xb", 700, "INb", "OUTb", "OUTb")
    d.source("CLb", "capa", "OUTb", "0", "'CL_F'", at=(860, 260))
    write(d, "TRAN", """
  tran 2p 105n
  * (a) slew rates [V/us]: 20 to 80 % of the output's own step, up then down
  meas tran va0 find v(OUTa) at=4.5n
  meas tran va1 find v(OUTa) at=54.5n
  let lo = va0 + 0.2 * (va1 - va0)
  let hi = va0 + 0.8 * (va1 - va0)
  meas tran tu1 when v(OUTa)=lo rise=1
  meas tran tu2 when v(OUTa)=hi rise=1
  meas tran td1 when v(OUTa)=hi fall=1
  meas tran td2 when v(OUTa)=lo fall=1
  let slew_up_vus = (hi - lo) / (tu2 - tu1) / 1e6
  let slew_dn_vus = (hi - lo) / (td2 - td1) / 1e6
  * (b) settling of a 10 mV step: the largest error over the last fifth of the high
  * and the low level, in % of the step (an unstable loop never settles)
  meas tran vb0 find v(OUTb) at=4.5n
  meas tran vb1 find v(OUTb) at=54.5n
  let eu = abs(v(OUTb) - vb1) / abs(vb1 - vb0) * 100
  let ed = abs(v(OUTb) - vb0) / abs(vb1 - vb0) * 100
  meas tran ru max eu from=45n to=55n
  meas tran rd max ed from=95n to=105n
  let ring_pct = (ru + rd + abs(ru - rd)) / 2
  * settling time [ns]: from the step until the error stays within 1 % of the step
  meas tran tsx when eu=1 cross=last from=5n to=54n
  let ts_ns = (tsx - 5e-9) * 1e9
  * rise time [ns]: 10 to 90 % of the step
  let l10 = vb0 + 0.1 * (vb1 - vb0)
  let l90 = vb0 + 0.9 * (vb1 - vb0)
  meas tran tr10 when v(OUTb)=l10 rise=1
  meas tran tr90 when v(OUTb)=l90 rise=1
  let tr_ns = (tr90 - tr10) * 1e9
  echo MEAS slew_up_vus $&slew_up_vus
  echo MEAS slew_dn_vus $&slew_dn_vus
  echo MEAS ring_pct $&ring_pct
  echo MEAS ts_ns $&ts_ns
  echo MEAS tr_ns $&tr_ns""", at=(1600, -200))

    # SWING -- the output range over which every transistor keeps |VGS| - |Vth| >= 0
    # and |VDS| - |VDSAT| >= 10 mV: an inverting amplifier of gain -1 around VCM (its
    # inputs stay at VCM), swept from one rail to the other
    d = Drawing()
    rails(d)
    d.source("Vin", "vsource", "IN", "0", "'VCM_V'", at=(-400, 400))
    d.source("RIN", "res", "IN", "INN", "1Meg", at=(-200, 260))
    d.source("RFB", "res", "OUT", "INN", "1Meg", at=(260, 260))
    dut(d, "x1", 0, "CM", "INN", "OUT")
    d.source("CL", "capa", "OUT", "0", "'CL_F'", at=(160, 260))
    lines = ["  dc vin 0 1.8 2m"] + rules("x1", 0.0, 0.010) + [
        "  * the sweep point whose output is nearest VCM, then outward while every rule holds",
        "  let dv = abs(v(OUT) - v(CM))",
        "  let n = length(dv)",
        "  let ic = 0",
        "  let k = 1",
        "  while k < n",
        "    if dv[k] < dv[ic]",
        "      let ic = k",
        "    end",
        "    let k = k + 1",
        "  end",
        "  let lo = ic",
        "  let hi = ic",
        "  if mrg[ic] >= 0",
        "    let go = 1",
        "    while go > 0",
        "      let go = 0",
        "      if lo > 0",
        "        if mrg[lo - 1] >= 0",
        "          let lo = lo - 1",
        "          let go = 1",
        "        end",
        "      end",
        "    end",
        "    let go = 1",
        "    while go > 0",
        "      let go = 0",
        "      if hi < n - 1",
        "        if mrg[hi + 1] >= 0",
        "          let hi = hi + 1",
        "          let go = 1",
        "        end",
        "      end",
        "    end",
        "    let vo = v(OUT)",
        "    let swing_vpp = abs(vo[hi] - vo[lo])",
        "  else",
        "    let swing_vpp = 0",
        "  end",
        "  echo MEAS swing_vpp $&swing_vpp"]
    write(d, "SWING", "\n".join(lines), at=(1600, -200), save=saves("x1"))

    # RULES -- the device rules at the operating point (the unity-gain buffer at VCM):
    # every transistor's |VGS| - |Vth| [mV] and |VDS| - |VDSAT| [mV], the smallest
    d = Drawing()
    rails(d)
    dut(d, "x1", 0, "CM", "OUT", "OUT")
    d.source("CL", "capa", "OUT", "0", "'CL_F'", at=(160, 260))
    write(d, "RULES", "\n".join(["  op"] + rules("x1", 0.0, 0.0) + [
        "  let min_vov_mv = vovm * 1e3",
        "  let min_vdsm_mv = vdsm * 1e3",
        "  echo MEAS min_vov_mv $&min_vov_mv",
        "  echo MEAS min_vdsm_mv $&min_vdsm_mv"]), at=(1600, -200), save=saves("x1"))


if __name__ == "__main__":
    for sub in ("topology", "testbenches"):
        (PROJECT / sub).mkdir(parents=True, exist_ok=True)
    topology()
    testbenches()
    print("wrote", PROJECT / "topology", "and", PROJECT / "testbenches")
