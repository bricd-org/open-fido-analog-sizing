"""The forward model's size and speed per circuit, and the paper's seeds check (Reproducibility).
Part 1: per project, its size and the forward model's evaluation time per design, one core.
Part 2: the 5T-OTA's inverse search: the same seed twice (identical?), and seeds 1..10,
each seed's best design checked in SPICE once. Writes scal.json and seeds.json beside this
script (seeds/ holds the SPICE checks' scratch, git-ignored).

    conda run -n gmid --no-capture-output python reproduce/scalability/scal_repro.py [all|scal|seeds]"""
import json, os, sys, time, warnings
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[v] = "1"
from pathlib import Path
import numpy as np
warnings.simplefilter("ignore")
REPO = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / "src"))
from analog_sizing.forward.flow import load_surrogate
from analog_sizing.inverse.flow import InverseFlow
from analog_sizing.inverse.search import distinct_best

PROJECTS = ["5t-ota-zoom", "opamp2-zoom", "ldo-zoom", "foldcasc-zoom", "fdda-ina-zoom", "ota-tt08-zoom",
            "ldo-tt08-zoom", "vthref-tt08-zoom", "bgr-tt08-zoom", "fdota-mmwave-zoom", "opamp3-ttsky25a-zoom"]
SEEDS_PROJECT = "5t-ota-zoom"                                 # the paper's B1
res = {"scalability": {}, "seeds": {}}
part = sys.argv[1] if len(sys.argv) > 1 else "all"

if part in ("all", "scal"):
    for p in PROJECTS:
        try:
            s = load_surrogate(p)
            m = s.model
            net = m.nets[m.bias_tb]
            info = {"mos": len(net.mos), "testbenches": len(m.decks),
                    "unknowns": {tb: int(m.nets[tb].n + len(m.nets[tb].vsrc)) for tb in m.decks},
                    "groups": len(m.space.groups), "currents": len(m.space.currents),
                    "vars": 2 * len(m.space.groups) + len(m.space.currents)}
            m.evaluate(m.space.sample(16, 5, m.models))          # warm-up (table loads, caches)
            n = 256
            pts = m.space.sample(n, 11, m.models)
            t = time.perf_counter(); ev = m.evaluate(pts); dt = time.perf_counter() - t
            info.update(ms_per_design=1e3 * dt / n, designs_per_s=n / dt, valid=float(np.mean(ev.valid)))
            sj = json.loads((REPO / "projects" / p / "results/forward/surrogate.json").read_text())
            info["forward_points"] = int(sum(h.get("points", h.get("n", 0)) or 0 for h in sj["passes"])) or None
            info["passes"] = len(sj["passes"]); info["corners"] = sj.get("corners", ["tt"])
            dj = REPO / "projects" / p / "results/inverse/design.json"
            if dj.is_file():
                d = json.loads(dj.read_text()); info["inverse_search"] = d.get("search")
            res["scalability"][p] = info
            print(p, {k: v for k, v in info.items() if k not in ("inverse_search",)}, flush=True)
        except Exception as e:                                   # report, keep going
            res["scalability"][p] = {"error": repr(e)}
            print(p, "ERROR", repr(e), flush=True)
    (OUT / "scal.json").write_text(json.dumps(res["scalability"], indent=1, default=float))

if part in ("all", "seeds"):
    quiet = lambda *a, **k: None                                 # noqa: E731
    base = InverseFlow(SEEDS_PROJECT, log=quiet, out=OUT / "seeds" / "x")
    st = base.settings()
    runs = {}
    for tag, seed in [("1a", 1), ("1b", 1)] + [(str(k), k) for k in range(2, 11)]:
        f = InverseFlow(SEEDS_PROJECT, log=quiet, surrogate=base.surrogate, out=OUT / "seeds" / tag)
        f.out.mkdir(parents=True, exist_ok=True)
        t = time.perf_counter()
        prob = f.search(st["screen_n"], st["generations"], seed)
        ts = time.perf_counter() - t
        idx, feas = distinct_best(prob, 1)
        X = prob.history.arrays()[0][idx]
        ev = base.surrogate.predict(prob.decode(X))
        pt = {k: float(np.asarray(v)[0]) for k, v in prob.decode(X).items()}
        r = {"seed": seed, "search_s": ts, "X": X[0].tolist(), "point": pt, "feasible": bool(feas),
             "surrogate": {m: float(np.asarray(v)[0]) for m, v in ev.metrics.items()}}
        if tag != "1b":                                          # one SPICE check of the best design
            t = time.perf_counter()
            chk = f.check(prob, 1, 1, st["generations"], seed)
            r["spice_s"] = time.perf_counter() - t
            r["spice"] = chk["checked"][0] if chk.get("checked") else None
        runs[tag] = r
        print(tag, f"{ts:.1f}s", r["surrogate"].get("power_uw"), flush=True)
    runs["identical_1a_1b"] = bool(np.array_equal(np.asarray(runs["1a"]["X"]), np.asarray(runs["1b"]["X"])))
    res["seeds"] = runs
    (OUT / "seeds.json").write_text(json.dumps(runs, indent=1, default=float))
    print("identical:", runs["identical_1a_1b"])
