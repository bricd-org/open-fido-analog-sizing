"""CS5: the taped-out VCO (tl_vco_v3, extracted from the chip's GDS with its wiring
capacitance: tl_vco_v3_c.spice) in SPICE -- frequency and supply power against VCON
at four discrete-tuning codes. Writes the decks to ../results/vco/; run them in the
container (ngspice -b), then ``python make_vco_decks.py --collect``.

The tuning code n switches n of the 16 capacitor cells of each stage in (the chip's
4-bit CON_D through bin2thermo)."""
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "results" / "vco"
NET = "../../source/tl_vco_v3_c.spice"
CODES = [0, 6, 8, 15]
VCON = [round(0.2 * k, 2) for k in range(0, 10)]


def decks() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for code in CODES:
        for v in VCON:
            bits = [("VDD" if k < code else "0") for k in range(16)]
            lines = [f"* tl_vco_v3 (extracted, with wiring C), code {code}, VCON {v} V",
                     ".lib $PDK_ROOT/sky130A/libs.tech/combined/sky130.lib.spice tt",
                     f".include {NET}",
                     "Vdd VDD 0 1.8", f"Vcon VCON 0 {v}",
                     "X1 " + " ".join(bits[15 - k] for k in range(16)) + " VDD 0 VCON VOUT tl_vco_v3",
                     ".ic v(x1.x2/x)=0 v(x1.x3/x)=1.8",     # a kick, so the ring starts at once
                     ".control", "tran 1p 12n 0 2p",
                     "meas tran t1 when v(VOUT)=0.9 rise=10", "meas tran t2 when v(VOUT)=0.9 rise=20",
                     "let f_ghz = 10 / (t2 - t1) / 1e9",
                     "meas tran iavg avg i(vdd) from=4n to=12n",
                     "let p_mw = -iavg * 1.8 * 1e3",
                     "echo MEAS f_ghz $&f_ghz", "echo MEAS p_mw $&p_mw", "quit 0", ".endc", ".end"]
            (OUT / f"c{code:02d}_v{int(round(v * 100)):03d}.spice").write_text("\n".join(lines) + "\n")


def collect() -> None:
    rows = []
    for f in sorted(OUT.glob("c*_v*.spice.out")):
        m = re.search(r"c(\d+)_v(\d+)", f.name)
        t = f.read_text(errors="replace")
        g, p = re.search(r"MEAS f_ghz ([-0-9.eE+]+)", t), re.search(r"MEAS p_mw ([-0-9.eE+]+)", t)
        rows.append((int(m.group(1)), int(m.group(2)) / 100, float(g.group(1)), float(p.group(1))))
    with open(HERE.parent / "results" / "vco_tuning.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["code", "vcon_v", "f_ghz", "p_mw"])
        w.writerows(sorted(rows))


if __name__ == "__main__":
    collect() if "--collect" in sys.argv else decks()
