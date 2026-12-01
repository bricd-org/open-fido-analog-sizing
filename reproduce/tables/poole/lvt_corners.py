"""CS5 across corners: the LVT tables at ss and ff, swept on the reference (tt) tables' own grid
(their lengths -- 1.2 and 4.8 um included -- VGS, VDS, VSB) by techsweep.sweep_like. Outputs in
scratch/techsweep/poole/<corner>/; copy them into lookup_tables/sky130_lookup/<corner>/ by hand."""
import time
from pathlib import Path

from analog_sizing.forward import techsweep

OUT = Path(__file__).resolve().parents[3] / "scratch/techsweep/poole"   # git-ignored work area
OUT.mkdir(parents=True, exist_ok=True)
for corner in ("ss", "ff"):
    for dev in ("nfet_01v8_lvt", "pfet_01v8_lvt"):
        if (OUT / corner / f"{dev}.mat").is_file():     # done in an earlier run (ss/nfet: 29 Nov)
            print(f"{corner}/{dev}: have it", flush=True)
            continue
        t = time.time()
        p = techsweep.sweep_like(dev, OUT / corner / f"{dev}.mat", corner=corner,
                                 work=OUT / "work_lvt" / corner / dev)
        print(f"{corner}/{dev} -> {p} in {time.time() - t:.0f} s", flush=True)
