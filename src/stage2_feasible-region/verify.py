"""Stage 2, step 5: simulate a few feasible designs, and check them against the specs.

    python src/stage2_feasible-region/verify.py 5t-ota [--points 5]

Draws designs at random from feasible-designs.csv, sizes every transistor's width from
its gm/ID, L, drain current and bias with PyGMID, and simulates the sized circuit on
the standard testbenches its interface selects, its bias current inside it. Writes
results/<design>/feasible-region/verification.json and every deck and log in
verification/. Exits 1 if a design misses a spec. The method: README.md.
"""

from __future__ import annotations

import argparse
import csv
import re
import shutil
import sys

import numpy as np
from pygmid import Lookup

from analog_sizing import Container, Ngspice, Xschem
from analog_sizing.config import get_config
from analog_sizing.connector import build_deck, parse_measurements

from devices import LUTS, bias
from region import Ladder, inputs, out_dir, rounded, save, save_json, shown

CSV = "feasible-designs.csv"
FOLDER = "verification"     # in results/<design>/feasible-region/
COMPARED = ("gain_db", "gbw_mhz", "pm_deg", "power_uw", "vout_v")
WIDTH_STEP = 0.01           # um: widths are drawn to this
RATIO_ERROR = 0.01          # how far a group's fingers may put its width ratios off
MOST_FINGERS = 64           # on a group's narrowest transistor


def sized_width(lut: Lookup, gmid: float, length: float, vds: float, vsb: float, current: float) -> float:
    """The width that carries `current` at this gm/ID, L and bias: ID / (ID/W), PyGMID's."""
    density = float(np.squeeze(lut.lookup("ID_W", GM_ID=gmid, L=length, VDS=vds, VSB=vsb)))
    return current / density


def fingers(widths: dict[str, float], narrowest: float) -> dict[str, tuple[float, int]]:
    """A group's widths as copies of one finger, (finger width, copies) per transistor. The
    sky130 models are binned by width, so two widths can carry different currents per um;
    copies of one finger share one, and a mirror then copies at the ratio it was sized for.
    The finger is the widest, no narrower than `narrowest`, that keeps every ratio within
    RATIO_ERROR."""
    smallest = min(widths.values())
    best = None
    for k in range(1, MOST_FINGERS + 1):
        finger = round(smallest / k / WIDTH_STEP) * WIDTH_STEP
        if finger < narrowest:
            break
        copies = {t: max(1, round(w / finger)) for t, w in widths.items()}
        error = max(abs(copies[t] * finger / w - 1) for t, w in widths.items())
        if best is None or error < best[0]:
            best = (error, finger, copies)
        if error <= RATIO_ERROR:
            break
    _, finger, copies = best
    return {t: (finger, copies[t]) for t in widths}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("design", help="a design gmid-ranges.py has run on: 5t-ota")
    parser.add_argument("--points", type=int, help="designs to simulate, overriding the yaml's")
    args = parser.parse_args(argv[1:])

    run = inputs(args.design)
    dc = bias(args.design, run, Ladder(args.design))
    folder = out_dir(args.design)
    path = folder / CSV
    if not path.is_file():
        raise SystemExit(f"{shown(path)}: not found; run gmid-ranges.py first")
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    rng = np.random.default_rng(run.verify_seed)
    picked = sorted(rng.choice(len(rows), min(args.points or run.points, len(rows)), replace=False))

    cfg = get_config()
    container = Container(cfg)
    xschem, ngspice = Xschem(container, cfg), Ngspice(container, cfg)
    out = folder / FOLDER
    interface = run.topology.interface
    ports = [p for p in dc.ports if p not in dc.bias_ports]   # the sized circuit's own
    name = f"{dc.subckt}_sized"
    conditions = run.conditions
    temperature, corner = conditions.pop("temp", None), str(conditions.pop("corner", "tt"))
    lib = f".lib $PDK_ROOT/{cfg.pdk.name}/libs.tech/{cfg.pdk.model_library} {corner}"
    benches = {}
    for analysis in run.topology.analyses:
        tb = interface.testbench_name(analysis)
        sch = cfg.testbench_dir / f"{tb}.sch"
        if not sch.is_file():
            raise SystemExit(f"no testbench {tb} in {shown(cfg.testbench_dir)}")
        produced = xschem.netlist(sch, outdir=out / "testbenches")
        benches[tb] = produced.read_text(encoding="utf-8", errors="replace")
    luts = {t.table: Lookup(str(LUTS / f"{t.table}.mat")) for t in dc.transistors.values()}

    for old in out.glob("point-*"):  # an earlier run's, past this run's count
        number = re.fullmatch(r"point-(\d+)", old.name)
        if old.is_dir() and number and int(number.group(1)) > len(picked):
            shutil.rmtree(get_config().check_writable(old))
    points, missed = [], 0
    for k, i in enumerate(picked, 1):
        row = rows[i]
        sizes, lines, widths = {}, [], {}
        for t, x in dc.transistors.items():
            value = {c: float(row[f"{t}.{c}"]) for c in
                     ("L_um", "gmid", "ID_A", "W_um", "VGS_V", "VDS_V", "VSB_V")}
            widths[t] = sized_width(luts[x.table], value["gmid"], value["L_um"], value["VDS_V"],
                                    value["VSB_V"], value["ID_A"])
            sizes[t] = {"L_um": value["L_um"], "W_um": rounded(widths[t]), "gmid": value["gmid"],
                        "ID_A": value["ID_A"], "W_um_from_the_sample": value["W_um"]}
        for members in dc.groups.values():
            for t, (finger, copies) in fingers({t: widths[t] for t in members},
                                               run.width_um[0]).items():
                sizes[t].update({"finger_W_um": rounded(finger), "fingers": copies,
                                 "drawn_W_um": rounded(finger * copies)})
        for t, x in dc.transistors.items():
            lines.append(x.line(sizes[t]["L_um"], sizes[t]["finger_W_um"], sizes[t]["fingers"]))
        sources = {}
        for p, rail in dc.bias_ports.items():
            current = float(row[f"I_{p}_A"])
            sources[p] = current
            lines.append(f"I{p} {rail} {p} DC {current:.6g}")
        topology = "\n".join([f"**.subckt {name} {' '.join(ports)}", *lines, "**.ends"]) + "\n"
        here = out / f"point-{k}"
        save(here / f"{name}.spice", "\n".join([f".subckt {name} {' '.join(ports)}", *lines,
                                                f".ends {name}"]) + "\n")
        measured = {}
        for tb, netlist in benches.items():
            deck = save(here / f"{tb}.spice", build_deck(
                testbench_netlist=netlist, topology_netlist=topology, topology_pins=ports,
                interface=interface, params=conditions, lib_line=lib, temperature=temperature,
                title=f"{args.design}, feasible design {row['design']}, on {tb}"))
            result = ngspice.run(deck, rawfile=here / f"{tb}.raw", workdir=here, check=False)
            got = parse_measurements(result.stdout + "\n" + result.stderr)
            if not got:
                raise SystemExit(f"{shown(deck)}: no measurements came back "
                                 f"(exit {result.returncode})\n{result.log_tail()}")
            measured.update(got)
        predicted = {key: float(row[key]) for key in COMPARED if row.get(key)}
        verdict = run.topology.check_specs(measured)
        missed += not all(verdict.values())
        points.append({"point": k, "design": int(row["design"]), "folder": shown(here),
                       "sizes": sizes, "bias_currents_A": sources,
                       "predicted": predicted, "simulated": {key: measured.get(key) for key in measured},
                       "specs_met": verdict, "meets_specs": all(verdict.values())})

    summary = {key: {"predicted": [p["predicted"].get(key) for p in points],
                     "simulated": [p["simulated"].get(key) for p in points]} for key in COMPARED}
    record = save_json(folder / "verification.json", {
        "design": args.design,
        "specs": run.specs,
        "note": "Feasible designs drawn from feasible-designs.csv, sized with PyGMID (W_um = ID "
                "/ (ID/W) at the design's gm/ID, L, VDS and VSB), every group drawn as copies "
                "of one finger (fingers of finger_W_um, drawn_W_um in all), and simulated on "
                "the standard testbenches, the bias current inside the circuit. predicted: "
                "stage 1's equations at the design's lookup-table values, and the DC model's "
                "output voltage; simulated: what the testbenches measured.",
        "points": points,
        "met": f"{len(points) - missed} of {len(points)}",
        "summary": summary,
    })

    print(f"{args.design}: {len(points)} feasible designs, simulated on "
          f"{', '.join(benches)} (specs: " + ", ".join(
              f"{k} {' '.join(f'{b} {v:g}' for b, v in bound.items())}"
              for k, bound in run.specs.items()) + ")")
    for p in points:
        lengths = " ".join(f"{t} {s['fingers']}x{s['finger_W_um']:g}/{s['L_um']:g}"
                           for t, s in p["sizes"].items())
        print(f"point {p['point']} (design {p['design']}): W/L {lengths} um, "
              + ", ".join(f"I{q} {v * 1e6:.3g} uA" for q, v in p["bias_currents_A"].items()))
        for key in COMPARED:
            est, sim = p["predicted"].get(key), p["simulated"].get(key)
            if est is None or sim is None:
                continue
            ok = p["specs_met"].get(key)
            mark = "" if ok is None else ("  meets the spec" if ok else "  MISSES the spec")
            print(f"  {key:<9} predicted {est:9.4g}   simulated {sim:9.4g}{mark}")
    print(f"{len(points) - missed} of {len(points)} meet every spec in simulation")
    print(f"wrote {shown(record)}, decks and logs in {shown(out)}")
    return 1 if missed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
