"""Mosplot on the 5T-OTA of projects/5t-ota-zoom, with Mosplot's own design file
(examples/designs/VoltageAmplifiers/SingleEnded/5T/nmos/design.py at 6c4c5e1) and SKY130 tables
built by Mosplot's generator (gen_tables.py). Run inside the container with the venv.

  python mos5t.py sample N SEED   -> sample.json: N Latin-hypercube designs in SPACE below,
                                     each sized and predicted by Mosplot's model at tt
  python mos5t.py optimize        -> optimize.json: Mosplot's optimizer for the 5T-OTA specs
                                     (gain >= 30 dB, GBW >= 20 MHz, PM >= 60 deg, least current)
  python mos5t.py recorner [ss ff] -> sample_<corner>.json: the sample designs there (frozen)
  python mos5t.py optimize_corners -> optimize_corners.json: the optimizer over tt, ss and ff

Units: um for W and L (the SKY130 subcircuits' scale), A, Hz, dB, deg."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "gmid-src/examples/designs/VoltageAmplifiers/SingleEnded/5T/nmos"))
from design import Circuit  # noqa: E402  (Mosplot's 5T NMOS design, unchanged)
from mosplot.optimizer import Corner, Knob, Optimizer, Spec  # noqa: E402
from mosplot.optimizer.evaluate import size_reference  # noqa: E402

NMOS, PMOS = "sky130_fd_pr__nfet_01v8", "sky130_fd_pr__pfet_01v8"
# the 5T-OTA testbench conditions: VDD 1.8 V, input common mode 0.9 V, 1 pF load
COND = dict(vdd=1.8, vin_cm=0.9, vout_dc=0.9, cout=1e-12)
LENGTHS = [0.15, 0.16, 0.17, 0.18, 0.19, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]
# the ranges the 40 designs are drawn from, a designer's usual ones; the tail current as half of it per branch
SPACE = {"M1a_GMID": (10, 22), "M2a_GMID": (5, 12), "M3_GMID": (10, 20),
         "M1a_L": LENGTHS, "M2a_L": LENGTHS, "M3_L": LENGTHS, "M1a_ID": (2.5e-6, 50e-6)}


def corner(name="tt"):
    return Corner(name, str(HERE / f"luts/sky130_{name}.npz"), NMOS, PMOS, conditions=COND,
                  cache_dir=str(HERE / "cache"))


def first_order(op, cl):
    """Textbook first-order 5T-OTA equations on the same lookup-table parameters (the
    hand-analysis of script-based gm/ID design): gain gm1/(gds2+gds4); GBW gm1/(2 pi Cout);
    the mirror pole gm3/Cx with its zero at twice its frequency for the phase margin."""
    ss = op.ss
    gm1 = ss["M1a"]["gm"]
    gout = ss["M1b"]["gds"] + ss["M2b"]["gds"]
    cout = cl + abs(ss["M1b"]["cdd"]) + abs(ss["M2b"]["cdd"])
    cx = abs(ss["M2a"]["cgs"]) + abs(ss["M2b"]["cgs"]) + abs(ss["M2a"]["cdd"]) + abs(ss["M1a"]["cdd"])
    wu = gm1 / cout
    p2 = ss["M2a"]["gm"] / cx
    pm = 90.0 - np.degrees(np.arctan(wu / p2)) + np.degrees(np.arctan(wu / (2 * p2)))
    return {"gain_db": float(20 * np.log10(gm1 / gout)), "gbw_mhz": float(wu / (2 * np.pi) / 1e6),
            "pm_deg": float(pm)}


def record(knobs, res):
    op = res.op
    return {"knobs": knobs,
            "W": {k: float(v) for k, v in op.W.items()}, "L": {k: float(v) for k, v in op.L.items()},
            "ID": {k: float(v) for k, v in op.ID.items()}, "VBN": float(op.VBN),
            "specs": {k: float(v) for k, v in res.specs.items()}, "max_residual": float(res.max_residual),
            "first_order": first_order(op, COND["cout"]),
            "ss": {d: {k: float(v) for k, v in p.items()} for d, p in op.ss.items()}}


def sample(n, seed):
    rng = np.random.default_rng(seed)
    model = Circuit()
    model.KNOBS = [Knob(k.name, SPACE[k.name], k.role, k.sets_width_of) for k in model.KNOBS]
    c = corner()
    out, tries = [], 0
    while len(out) < n and tries < 20 * n:
        tries += 1
        kv = {}
        for name, b in SPACE.items():
            kv[name] = float(rng.choice(b)) if isinstance(b, list) else (
                float(np.exp(rng.uniform(np.log(b[0]), np.log(b[1])))) if name.endswith("_ID")
                else float(rng.uniform(*b)))
        try:
            res, _ = size_reference(model, kv, c)
        except Exception:
            continue
        if res.max_residual > 1e-3 or not res.specs:
            continue
        r = record(kv, res)
        if not all(np.isfinite(v) for v in r["W"].values()) or min(r["W"].values()) < 0.42:
            continue
        out.append(r)
    (HERE / "sample.json").write_text(json.dumps(out, indent=1))
    print(f"{len(out)} designs from {tries} draws")


def optimize():
    targets = {
        "GBW": Spec(20e6, "max", 10.0),
        "AC Gain (dB)": Spec(30.0, "max", 10.0),
        "PM": Spec(60.0, "max", 10.0),
        "Itotal": Spec(10e-6, "min", 1.0),
    }
    params = [Knob(k, b) for k, b in SPACE.items()]
    opt = Optimizer(Circuit(), params, targets, [corner()])
    opt.optimize(maxiter=300, seed=1, n_restarts=1, workers=1)
    res = opt.corner_results[0]
    r = record(opt.get_opt_params(), res)
    r["targets"] = {k: [s.target, s.mode, s.weight] for k, s in targets.items()}
    r["cost"] = float(opt.result.fun)
    (HERE / "optimize.json").write_text(json.dumps(r, indent=1))
    print(json.dumps(r["specs"], indent=1))


def recorner_samples(corners=("ss", "ff")):
    """Every design of sample.json at the other corners, as Mosplot evaluates a frozen design
    there: geometry held, the reference current into the tail mirror's diode held, the operating
    point re-solved (mosplot.optimizer.evaluate.recorner)."""
    from mosplot.optimizer.evaluate import recorner
    recs = json.loads((HERE / "sample.json").read_text())
    model = Circuit()
    model.KNOBS = [Knob(k.name, SPACE[k.name], k.role, k.sets_width_of) for k in model.KNOBS]
    tt = corner("tt")
    out = {c: [] for c in corners}
    for rec in recs:
        _, frozen = size_reference(model, rec["knobs"], tt)
        for c in corners:
            try:
                r = recorner(model, frozen, corner(c))
                ok = r.max_residual <= 1e-3 and bool(r.specs)
            except Exception:
                ok = False
            out[c].append(record(rec["knobs"], r) if ok else None)
    for c, v in out.items():
        (HERE / f"sample_{c}.json").write_text(json.dumps(v, indent=1))
    print({c: sum(r is not None for r in v) for c, v in out.items()}, "of", len(recs))


def optimize_corners():
    """Mosplot's optimizer over tt, ss and ff (worst corner per spec), the same targets."""
    targets = {
        "GBW": Spec(20e6, "max", 10.0),
        "AC Gain (dB)": Spec(30.0, "max", 10.0),
        "PM": Spec(60.0, "max", 10.0),
        "Itotal": Spec(10e-6, "min", 1.0),
    }
    params = [Knob(k, b) for k, b in SPACE.items()]
    opt = Optimizer(Circuit(), params, targets, [corner(c) for c in ("tt", "ss", "ff")])
    opt.optimize(maxiter=300, seed=1, n_restarts=1, workers=1)   # /dev/shm too small for 4
    knobs = opt.get_opt_params()
    r = {"knobs": knobs, "cost": float(opt.result.fun), "binding": opt.binding,
         "targets": {k: [s.target, s.mode, s.weight] for k, s in targets.items()},
         "corners": {res.name: record(knobs, res) for res in opt.corner_results if res is not None}}
    (HERE / "optimize_corners.json").write_text(json.dumps(r, indent=1))
    print(json.dumps({c: v["specs"] for c, v in r["corners"].items()}, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "sample":
        sample(int(sys.argv[2]), int(sys.argv[3]))
    elif sys.argv[1] == "recorner":
        recorner_samples(tuple(sys.argv[2:]) or ("ss", "ff"))
    elif sys.argv[1] == "optimize_corners":
        optimize_corners()
    else:
        optimize()
