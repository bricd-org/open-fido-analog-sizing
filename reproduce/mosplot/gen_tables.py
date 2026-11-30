"""Mosplot lookup tables for SKY130 nfet_01v8 / pfet_01v8, built with Mosplot's own generator
(ngspice in the IIC-OSIC-TOOLS container). One table per corner, both devices in it.
Run inside the container with the venv:  python gen_tables.py [check|tt|ss|ff ...]

Units follow the SKY130 subcircuits: W and L in um (the table width is 5 um, as ours).
The two devices are swept separately (Mosplot takes one probe name per simulator) and merged."""
import sys
from pathlib import Path

import numpy as np
from mosplot.lookup_table_generator import LookupTableGenerator, TransistorSweep
from mosplot.lookup_table_generator.simulators import NgspiceSimulator

LIB = "/foss/pdks/sky130A/libs.tech/combined/sky130.lib.spice"
NG = "/foss/tools/bin/ngspice"
OUT = Path(__file__).resolve().parent / "luts"
LENGTHS = [0.15, 0.16, 0.17, 0.18, 0.19, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
STEP = 0.025

DEVICES = {
    "sky130_fd_pr__nfet_01v8": TransistorSweep(
        mos_type="nmos", vgs=(0, 1.8, STEP), vds=(STEP, 1.8, STEP), vbs=(0, -0.8, -0.2), length=LENGTHS),
    "sky130_fd_pr__pfet_01v8": TransistorSweep(
        mos_type="pmos", vgs=(0, -1.8, -STEP), vds=(-STEP, -1.8, -STEP), vbs=(0, 0.8, 0.2), length=LENGTHS),
}


def simulator(model, corner):
    return NgspiceSimulator(
        simulator_path=NG,
        temperature=27,
        lib_mappings=[(LIB, corner)],
        mos_spice_symbols=("xm1", f"m.xm1.m{model}"),
        device_parameters={"w": 5, "nf": 1},
    )


def build(corner):
    parts = []
    for model, sweep in DEVICES.items():
        gen = LookupTableGenerator(description=f"sky130 {corner} 27C", simulator=simulator(model, corner),
                                   model_sweeps={model: sweep}, n_process=8)
        stem = OUT / f"sky130_{corner}_{model.split('__')[1]}"
        gen.build(str(stem))
        parts.append(np.load(f"{stem}.npz", allow_pickle=True)["lookup_table"].item())
    merged = dict(parts[0])
    for p in parts[1:]:
        for k, v in p.items():
            if k not in merged:
                merged[k] = v
    np.savez_compressed(OUT / f"sky130_{corner}.npz", lookup_table=np.array(merged, dtype=object))
    print("merged", OUT / f"sky130_{corner}.npz", [k for k in merged if k.startswith("sky130")])


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    args = sys.argv[1:] or ["tt", "ss", "ff"]
    if args == ["check"]:
        for model, sweep in DEVICES.items():
            LookupTableGenerator(simulator=simulator(model, "tt"), model_sweeps={model: sweep}).op_simulation()
    else:
        for c in args:
            build(c)
