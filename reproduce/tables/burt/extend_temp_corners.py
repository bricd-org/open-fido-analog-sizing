"""After extend_tables.py: (1) nfet_01v8_temp.npz on the extended table's L grid -- the
new lengths swept at its temperatures and merged, old lengths bit-identical, the table's
own temperature taken from the table as sweep_temperatures does; (2) the ss/ff corner
tables of nfet_01v8 and pfet_01v8 with the same new lengths (sweep_like on the reference
grid, merged). Outputs in scratch/techsweep/burt/; copy them in by hand."""
import numpy as np
from pathlib import Path
from scipy.io import loadmat, savemat

from analog_sizing.forward import techsweep
from analog_sizing.forward.lut import TABLE_TEMP, table, table_dir, resolve

OUT = Path(__file__).resolve().parents[3] / "scratch/techsweep/burt"   # git-ignored work area
OUT.mkdir(parents=True, exist_ok=True)
NEW = {"nfet_01v8": [8.0, 13.1], "pfet_01v8": [0.35, 8.0]}

# (1) temperature table of nfet_01v8
dev = "nfet_01v8"
pdk, _ = resolve(dev)
old = dict(np.load(table_dir(pdk) / f"{dev}_temp.npz"))
part = techsweep.sweep_temperatures(dev, OUT / f"{dev}_temp_new.npz", temps=old["TEMP"], work=OUT / "work_temp",
                                    lengths=NEW[dev])
new = dict(np.load(part))
base = table(dev)
own = np.flatnonzero(np.abs(old["TEMP"] - TABLE_TEMP) < 1e-9)
for j, L in enumerate(new["L"]):
    k = int(np.argmin(np.abs(base.lengths - L)))
    for a in own:
        new["LOGJ"][a, j] = base._logj[k]
        new["LOGISUB"][a, j] = base._logisub[k] if base.has_isub else np.log(1e-30)
L = np.concatenate([old["L"], new["L"]]); order = np.argsort(L)
merged = dict(old, L=L[order],
              LOGJ=np.concatenate([old["LOGJ"], new["LOGJ"]], axis=1)[:, order],
              LOGISUB=np.concatenate([old["LOGISUB"], new["LOGISUB"]], axis=1)[:, order])
assert np.allclose(merged["L"], base.lengths), (merged["L"], base.lengths)
np.savez_compressed(OUT / f"{dev}_temp.npz", **merged)
print("temp table:", merged["L"].tolist(), flush=True)

# (2) corner tables
for corner in ("ss", "ff"):
    for dev, Ls in NEW.items():
        part = techsweep.sweep_like(dev, OUT / corner / f"{dev}_new.mat", corner=corner,
                                    work=OUT / "work_corner" / corner / dev, lengths=Ls)
        a = loadmat(table_dir(pdk, corner) / f"{dev}.mat", squeeze_me=True, struct_as_record=False)[dev]
        b = loadmat(part, squeeze_me=True, struct_as_record=False)[dev]
        La, Lb = np.atleast_1d(np.asarray(a.L, float)), np.atleast_1d(np.asarray(b.L, float))
        allL = np.concatenate([La, Lb]); order = np.argsort(allL)
        struct = {k: getattr(a, k) for k in ("INFO", "CORNER", "TEMP", "W", "NFING", "VGS", "VDS", "VSB")}
        struct["L"] = allL[order]
        for q in a._fieldnames:
            if q in struct or q == "L":
                continue
            x, y = np.asarray(getattr(a, q)), np.asarray(getattr(b, q)).astype(np.asarray(getattr(a, q)).dtype)
            x = x[None] if x.ndim == 3 else x
            y = y[None] if y.ndim == 3 else y
            struct[q] = np.concatenate([x, y])[order]
        (OUT / corner).mkdir(exist_ok=True)
        savemat(OUT / corner / f"{dev}.mat", {dev: struct}, do_compression=True)
        assert np.allclose(struct["L"], table(dev).lengths), (corner, dev)
        print(f"{corner}/{dev}:", struct["L"].tolist(), flush=True)
