"""Lengths Nikhil Poole's folded-cascode OTA (CS6) draws that the sky130 tables lack, added by
techsweep.extend (old lengths bit-identical). Outputs go to scratch/techsweep/poole/<device>.mat;
copy them into lookup_tables/sky130_lookup/ by hand. Run on the host in the gmid env."""
import time
from pathlib import Path

from analog_sizing.forward import techsweep

OUT = Path(__file__).resolve().parents[3] / "scratch/techsweep/poole"   # git-ignored work area
OUT.mkdir(parents=True, exist_ok=True)
NEED = {"nfet_01v8": [4.8], "nfet_01v8_lvt": [1.2, 4.8], "pfet_01v8": [4.8], "pfet_01v8_lvt": [4.8]}
for dev, Ls in NEED.items():
    t = time.time()
    p = techsweep.extend(dev, Ls, OUT / f"{dev}.mat", work=OUT / "work" / dev)
    print(f"{dev}: {Ls} -> {p} in {time.time() - t:.0f} s", flush=True)
