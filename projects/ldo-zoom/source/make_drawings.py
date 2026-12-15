"""Draws this project -- run once; the drawings are then ordinary user content.

    python projects/ldo-zoom/source/make_drawings.py

Benchmark 3 of Park et al. (arXiv 2611.25908, Fig. 5c): a low-dropout
regulator, redrawn in SKY130 1.8 V devices from the paper's figure. The paper gives no
sizes, so the drawn ones below are placeholders for the baseline check only.

- error amplifier: the two-stage core of opamp2-zoom -- PMOS bias diode MB fed by IB (a design
  variable), PMOS tail MT, PMOS pair M1 (VREF, the mirror's diode side) / M2 (FB),
  NMOS mirror M3/M4, NMOS second stage M6 over its PMOS source M7;
- pass device: PMOS MP from VDD (the input) to VOUT, its gate driven by M6/M7;
- RZ + CC from the second stage's input N2 to VOUT;
- the divider R1 (VOUT to DIV) / R2 (DIV to ground), both design variables.

Loop polarity: VOUT up -> FB (M2) up -> N2 down -> M6 lets the gate rise -> MP's
current down -> VOUT down. The divider's tap DIV and the amplifier's input FB are two
ports, joined by every closed-loop testbench.

The error amplifier's output EAO and the pass gate GP are two more ports, joined by
every testbench; the loop-gain one joins them through a 0 V probe. CC gives the loop a
second path around M6 and MP (N2 -> EAO -> MP -> VOUT -> CC -> N2) that breaking the loop
at FB leaves closed, and that path is regenerative: the loop gain at FB then has
right-half-plane poles of its own and its phase margin says nothing about stability (of
the first run's 102 designs with a positive one, SPICE's transient settled for 3). Every
path goes through the pass gate, so the loop is measured there.
"""

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT.parents[1] / "src"))

from analog_sizing.drawing import Drawing, symbol  # noqa: E402

CELL = "ldo"
KIND = "ldo"
DEVICES = {
    "MB": ("pfet_01v8", "NB", "NB", "VDD", "VDD", 0.5, 4),
    "MT": ("pfet_01v8", "TAIL", "NB", "VDD", "VDD", 0.5, 8),
    "M7": ("pfet_01v8", "EAO", "NB", "VDD", "VDD", 0.5, 8),
    "M1": ("pfet_01v8", "N1", "VREF", "TAIL", "VDD", 0.5, 10),
    "M2": ("pfet_01v8", "N2", "FB", "TAIL", "VDD", 0.5, 10),
    "M3": ("nfet_01v8", "N1", "N1", "VSS", "VSS", 0.5, 4),
    "M4": ("nfet_01v8", "N2", "N1", "VSS", "VSS", 0.5, 4),
    "M6": ("nfet_01v8", "EAO", "N2", "VSS", "VSS", 0.5, 8),
    "MP": ("pfet_01v8", "VOUT", "GP", "VDD", "VDD", 0.15, 200),
}
TRIODE: set[str] = set()
LOADS = ("IL1_A", "IL2_A", "IL3_A")          # 0.5, 0.75, 1 mA


def topology() -> None:
    d = Drawing(columns=5)
    for name, (model, dn, gn, sn, bn, L, W) in DEVICES.items():
        d.mos(name, model, d=dn, g=gn, s=sn, b=bn, L=L, W=W)
    d.resistor("RZ", "res_xhigh_po_1p41", p="N2", m="NZ", b="VSS", L=2)
    d.mim("CC", c0="NZ", c1="VOUT", W=15, L=15)
    d.resistor("R1", "res_xhigh_po_1p41", p="VOUT", m="DIV", b="VSS", L=332)
    d.resistor("R2", "res_xhigh_po_1p41", p="DIV", m="VSS", b="VSS", L=70.5)
    d.source("IB", "isource", "NB", "VSS", "10u")
    for k, (kind, net) in enumerate((("ipin", "VREF"), ("ipin", "FB"), ("ipin", "GP"), ("opin", "VOUT"), ("opin", "DIV"), ("opin", "EAO"),
                                     ("iopin", "VDD"), ("iopin", "VSS"))):
        d.port(kind, net, at=(-80 + 140 * k, 900))
    d.save(PROJECT / "topology" / f"{CELL}.sch")
    sym, _ = symbol(["VREF", "FB", "GP"], ["VOUT", "DIV", "EAO"], ["VDD"], ["VSS"])
    (PROJECT / "topology" / f"{CELL}.sym").write_text(sym, newline="\n")


# ----------------------------------------------------------------------
# testbenches
# ----------------------------------------------------------------------
SOCKET_SYM, SOCKET_PINS = symbol(["REF", "FB", "GP"], ["OUT", "DIV", "EAO"], ["VIN"], ["VSS"])
SOCKET = f"dut_{KIND}"


def ldo(d: Drawing, s: str, x: int, *, vin: str, load: str | None, gate: str | None = None,
        meter: bool = False, cap: bool = True) -> None:
    """One regulator: ``s`` suffixes its nets; ``gate`` other than its own amplifier's
    output leaves the pass gate to a probe; ``load`` a load current (a value or a pulse), with a 0 V meter if asked."""
    out, div, ea = f"OUT{s}", f"DIV{s}", f"EA{s}"
    d.instance(f"{SOCKET}.sym", f"name=x{s.lower() or '1'}", SOCKET_PINS,
               {"REF": "REF", "FB": div, "GP": gate or ea, "OUT": out, "DIV": div, "EAO": ea, "VIN": vin, "VSS": "0"}, (x, 0))
    y = 260
    if load is not None:
        if meter:
            d.source(f"VM{s}", "vsource", out, f"LD{s}", "0", at=(x + 40, y))
            d.source(f"IL{s}", "isource", f"LD{s}", "0", load, at=(x + 40, y + 160))
        else:
            d.source(f"IL{s}", "isource", out, "0", load, at=(x + 40, y))
    if cap:
        d.source(f"CL{s}", "capa", out, "0", "'CL_F'", at=(x + 120, y))


def probe(inst: str, dev: str, q: str) -> str:
    model = DEVICES[dev][0]
    return f"@m.{inst}.xdut.x{dev.lower()}.msky130_fd_pr__{model}[{q}]"


def rules(insts: list[str]) -> list[str]:
    """Control lines: the smallest |VGS| - |Vth| (``vovm``) and |VDS| - |VDSAT|
    (``vdsm``), V, over every transistor of every copy in ``insts``."""
    out, first = [], True
    for inst in insts:
        for n in DEVICES:
            if n in TRIODE:
                continue
            vov = f"(abs({probe(inst, n, 'vgs')}) - abs({probe(inst, n, 'vth')}))"
            vds = f"(abs({probe(inst, n, 'vds')}) - abs({probe(inst, n, 'vdsat')}))"
            if first:
                out += [f"  let vovm = {vov}", f"  let vdsm = {vds}"]
                first = False
            else:
                out += [f"  let t = {vov}", "  let vovm = (vovm + t - abs(vovm - t)) / 2",
                        f"  let t = {vds}", "  let vdsm = (vdsm + t - abs(vdsm - t)) / 2"]
    return out


def saves(insts: list[str]) -> str:
    qs = [probe(i, n, q) for i in insts for n in DEVICES if n not in TRIODE
          for q in ("vgs", "vth", "vds", "vdsat")]
    return "  save all " + " ".join(qs)


def write(d: Drawing, analysis: str, control: str, at=(3000, -200), save: str = "  save all") -> None:
    d.code(".control\n" + save + "\n" + control.strip("\n") + "\n  write\n  quit 0\n.endc", at=at)
    d.save(PROJECT / "testbenches" / f"siso_{KIND}_{analysis}.sch")


def mx(a: str, b: str) -> str:
    return f"(({a}) + ({b}) + abs(({a}) - ({b}))) / 2"


def mn(a: str, b: str) -> str:
    return f"(({a}) + ({b}) - abs(({a}) - ({b}))) / 2"


def testbenches() -> None:
    (PROJECT / "testbenches" / f"{SOCKET}.sym").write_text(SOCKET_SYM, newline="\n")

    # OP -- the bias testbench: nominal input, full load (1 mA)
    d = Drawing()
    d.source("Vsup", "vsource", "VIN", "0", "'VIN_V'", at=(-400, 0))
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    ldo(d, "", 0, vin="VIN", load="'IL3_A'", meter=True)
    write(d, "OP", """
  op
  * output voltage [V]; quiescent current [uA]: input current minus load current
  let vout_v = v(OUT)
  let iq_ua = (abs(i(vsup)) - abs(i(vm))) * 1e6
  echo MEAS vout_v $&vout_v
  echo MEAS iq_ua $&iq_ua""", at=(1200, -200))

    # REG -- nine copies: each load (1, 2, 3) at a low, nominal and high input (l, n, h)
    d = Drawing()
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    k = 0
    for i, load in enumerate(LOADS, 1):
        for j, vin in (("l", "'VIN_LO_V'"), ("n", "'VIN_V'"), ("h", "'VIN_HI_V'")):
            s = f"{i}{j}"
            d.source(f"V{s}", "vsource", f"IN{s}", "0", vin, at=(-400, 400 + 200 * k))
            ldo(d, s, 600 * k, vin=f"IN{s}", load=f"'{load}'", cap=False, meter=s == "1n")
            k += 1
    vn = [f"v(OUT{i}n)" for i in (1, 2, 3)]
    line = [f"abs(v(OUT{i}h) - v(OUT{i}l)) / v(OUT{i}n) * 100" for i in (1, 2, 3)]
    write(d, "REG", f"""
  op
  * load regulation [%]: the output's spread over the three loads, nominal input
  let load_reg_pct = ({mx(mx(vn[0], vn[1]), vn[2])} - {mn(mn(vn[0], vn[1]), vn[2])}) / v(OUT2n) * 100
  * line regulation [%]: the output's change from VIN_LO_V to VIN_HI_V, worst load
  let line_reg_pct = {mx(mx(line[0], line[1]), line[2])}
  * efficiency [%] at the lightest load (the worst), nominal input
  let eff_pct = v(OUT1n) * abs(i(vm1n)) / (v(IN1n) * abs(i(v1n))) * 100
  echo MEAS load_reg_pct $&load_reg_pct
  echo MEAS line_reg_pct $&line_reg_pct
  echo MEAS eff_pct $&eff_pct""", at=(6000, -200))

    # LOOP -- the loop gain at each load, at the pass gate, where every path meets
    # (Middlebrook's two injections, so the gate keeps its loading): two closed-loop copies
    # per load, a 0 V source between EAO and the gate in each. Copy v injects a voltage
    # there, copy i a current into the gate.
    d = Drawing()
    d.source("Vsup", "vsource", "VIN", "0", "'VIN_V'", at=(-400, 0))
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    lines = ["  ac dec 20 1 1g",
             "  * loop gain T from the voltage (tv) and current (ti) injections: its phase margin",
             "  * [deg] at the unity-gain frequency, relative to the low-frequency phase, at each",
             "  * load (a phase that rises instead counts against it)"]
    for i, load in enumerate(LOADS, 1):
        for j, c in enumerate("vi"):
            s, x = f"{c}{i}", 900 * (2 * (i - 1) + j)
            ldo(d, s, x, vin="VIN", load=f"'{load}'", gate=f"GP{s}")
            d.source(f"VP{s}", "vsource", f"GP{s}", f"EA{s}", "dc 0 ac 1" if c == "v" else "0", at=(x + 200, 260))
        # the current injection, into the gate
        d.source(f"IPi{i}", "isource", "0", f"GPi{i}", "dc 0 ac 1", at=(x + 200, 420))
        lines += [f"  let tv{i} = -v(EAv{i}) / v(GPv{i})",
                  f"  let ti{i} = i(vpi{i}) / (1 - i(vpi{i}))",
                  f"  let lg{i} = (tv{i} * ti{i} - 1) / (tv{i} + ti{i} + 2)",
                  f"  let lg{i}_db = db(lg{i})", f"  let ph{i} = 180/pi * cph(lg{i})",
                  f"  meas ac ph{i}_dc find ph{i} at=1", f"  meas ac ph{i}_u find ph{i} when lg{i}_db=0",
                  f"  let d{i} = ph{i}_u - ph{i}_dc",
                  f"  let pm_l{i}_deg = 180 - abs(d{i}) - (d{i} + abs(d{i}))",
                  f"  echo MEAS pm_l{i}_deg $&pm_l{i}_deg"]
    write(d, "LOOP", "\n".join(lines), at=(5600, -200))

    # PSRR -- input to output at 1 kHz, closed loop, at each load
    d = Drawing()
    d.source("Vsup", "vsource", "VIN", "0", "dc 'VIN_V' ac 1", at=(-400, 0))
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    lines = ["  ac dec 20 1 100meg", "  * power-supply rejection at 1 kHz [dB], at each load"]
    for i, load in enumerate(LOADS, 1):
        ldo(d, f"{i}", 700 * (i - 1), vin="VIN", load=f"'{load}'")
        lines += [f"  let psr{i} = -db(v(OUT{i}))", f"  meas ac psrr_l{i}_db find psr{i} at=1e3",
                  f"  echo MEAS psrr_l{i}_db $&psrr_l{i}_db"]
    write(d, "PSRR", "\n".join(lines), at=(2200, -200))

    # DROPOUT -- full load (1 mA), the input swept up: the smallest VIN - VOUT at which
    # VOUT is still within 1 % of its value at the nominal input
    d = Drawing()
    d.source("Vin", "vsource", "VIN", "0", "'VIN_V'", at=(-400, 0))
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    ldo(d, "", 0, vin="VIN", load="'IL3_A'")
    write(d, "DROPOUT", """
  dc vin 1.2 1.8 0.5m
  * from the nominal input down, while the output stays within 1 %
  let vo = v(OUT)
  let vi = v(VIN)
  let n = length(vo)
  let lvl = 0.99 * vo[n - 1]
  let k = n - 1
  let go = 1
  while go > 0
    let go = 0
    if k > 0
      if vo[k - 1] >= lvl
        let k = k - 1
        let go = 1
      end
    end
  end
  let dropout_mv = (vi[k] - vo[k]) * 1e3
  echo MEAS dropout_mv $&dropout_mv""", at=(1200, -200))

    # TRAN -- a load step 0.5 -> 1 mA and back (1 us edges), nominal input: the largest
    # excursion past the level the output settles to after each step [mV], and how far
    # it still moves over the last fifth of each level [mV] (stability)
    d = Drawing()
    d.source("Vsup", "vsource", "VIN", "0", "'VIN_V'", at=(-400, 0))
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    ldo(d, "", 0, vin="VIN", load="pulse('IL1_A' 'IL3_A' 20u 1u 1u 200u 420u)")
    write(d, "TRAN", """
  tran 20n 440u
  meas tran v1 find v(OUT) at=19u
  meas tran vmin min v(OUT) from=20u to=220u
  meas tran v2 find v(OUT) at=220u
  meas tran vmax max v(OUT) from=222u to=440u
  meas tran v3 find v(OUT) at=440u
  let dvout_mv = 1e3 * ((v2 - vmin) + (vmax - v3) + abs((v2 - vmin) - (vmax - v3))) / 2
  meas tran a1 max v(OUT) from=180u to=220u
  meas tran b1 min v(OUT) from=180u to=220u
  meas tran a2 max v(OUT) from=400u to=440u
  meas tran b2 min v(OUT) from=400u to=440u
  let ring_mv = 1e3 * ((a1 - b1) + (a2 - b2) + abs((a1 - b1) - (a2 - b2))) / 2
  echo MEAS dvout_mv $&dvout_mv
  echo MEAS ring_mv $&ring_mv""", at=(1200, -200))

    # RULES -- the device rules at the operating point, at each load: the smallest
    # |VGS| - |Vth| [mV] and |VDS| - |VDSAT| [mV] over every transistor of every copy
    d = Drawing()
    d.source("Vsup", "vsource", "VIN", "0", "'VIN_V'", at=(-400, 0))
    d.source("Vref", "vsource", "REF", "0", "'VREF_V'", at=(-400, 200))
    insts = []
    for i, load in enumerate(LOADS, 1):
        ldo(d, f"{i}", 700 * (i - 1), vin="VIN", load=f"'{load}'")
        insts.append(f"x{i}")
    write(d, "RULES", "\n".join(["  op"] + rules(insts) + [
        "  let min_vov_mv = vovm * 1e3", "  let min_vdsm_mv = vdsm * 1e3",
        "  echo MEAS min_vov_mv $&min_vov_mv", "  echo MEAS min_vdsm_mv $&min_vdsm_mv"]),
        at=(2200, -200), save=saves(insts))


if __name__ == "__main__":
    for sub in ("topology", "testbenches"):
        (PROJECT / sub).mkdir(parents=True, exist_ok=True)
    topology()
    testbenches()
    print("wrote", PROJECT / "topology", "and", PROJECT / "testbenches")
