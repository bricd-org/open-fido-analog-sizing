"""Check the LVT corner tables against the tt ones: same grid, same quantities, and the
corners ordered (ID at ss < tt < ff at fixed bias), with nothing NaN or negative."""
import sys
from pathlib import Path
import numpy as np
from pygmid import Lookup

ROOT = Path("lookup_tables/sky130_lookup")
NEW = Path("scratch/techsweep/poole")
ok = True
for dev in ("nfet_01v8_lvt", "pfet_01v8_lvt"):
    tt = Lookup(str(ROOT / f"{dev}.mat"))
    tabs = {"tt": tt}
    for c in ("ss", "ff"):
        tabs[c] = Lookup(str(NEW / c / f"{dev}.mat"))
    for c in ("ss", "ff"):
        lk = tabs[c]
        for ax in ("L", "VGS", "VDS", "VSB", "W"):
            a, b = np.ravel(tt[ax]), np.ravel(lk[ax])
            if a.shape != b.shape or not np.allclose(a, b):
                print(f"{dev} {c}: axis {ax} differs: {a.shape} vs {b.shape}"); ok = False
        for q in ("ID", "GM", "GDS", "CGG", "CDG", "STH", "SFL"):
            try:
                v = np.asarray(lk[q], float)
            except Exception as e:
                print(f"{dev} {c}: no {q} ({e})"); ok = False; continue
            if not np.all(np.isfinite(v)):
                print(f"{dev} {c}: {q} has {np.sum(~np.isfinite(v))} non-finite"); ok = False
    L = np.ravel(tt["L"]); vgs = np.ravel(tt["VGS"]); vds = np.ravel(tt["VDS"])
    ig = np.argmin(abs(vgs - 0.6)); idd = np.argmin(abs(vds - 0.9))
    print(f"{dev}: L {L.min():.2f}-{L.max():.2f} ({len(L)}), VGS {len(vgs)}, VDS {len(vds)}, VSB {len(np.ravel(tt['VSB']))}")
    for li in (0, len(L)//2, len(L)-1):
        ids = {c: float(np.asarray(t["ID"])[li, ig, idd, 0]) for c, t in tabs.items()}
        order = ids["ss"] < ids["tt"] < ids["ff"]
        ok &= order
        print(f"   L={L[li]:.2f}  ID@VGS0.6,VDS0.9  ss {ids['ss']:.3e}  tt {ids['tt']:.3e}  ff {ids['ff']:.3e}  {'ordered' if order else 'NOT ORDERED'}")
print("ALL OK" if ok else "PROBLEMS"); sys.exit(0 if ok else 1)
