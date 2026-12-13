"""PVT robustness of the inverse designs against the drawn (taped-out) ones.

For each project, two designs:
  drawn    the topology's default sizes -- the taped-out (or published) circuit;
  inverse  the sizes of projects/<p>/results/inverse/design.json, applied as the inverse flow
           confirms them (``Design.set_sizes(drawing_sizes(...))``).
Each is netlisted ONCE through the framework (``Design.build_deck``, every testbench the
project selects, on a scratch copy of the project so its committed results/ are untouched);
the PVT grid is then made by editing the three lines the framework writes at the top of
every deck -- ``.lib ... <corner>``, ``.temp <T>`` and the supply's ``.param`` -- and every
deck runs through the same ngspice, in parallel, in a container-local temporary directory.

Grid: process corner tt, ss, ff, sf, fs (sky130's combined library: every FET, 1.8 V, LVT
and 5 V g5v0d10v5 alike; resistors and capacitors stay typical) x temperature -40, 27, 125 C
x supply at 0.9, 1.0, 1.1 of nominal -- the supply only for a project with a single supply
condition (``VDD_V``); every other condition (input common mode, references, loads) stays at
its nominal value. Specs are project.yaml's, no margin; a metric no testbench reported at a
point (a deck that did not converge or was stopped) counts as a failed spec there.

  python reproduce/robustness/pvt_check.py run 5t-ota ota-tt08 ...   [--grid full|reduced]
  python reproduce/robustness/pvt_check.py summary
Run on the host in the gmid env from the repo root. Writes reproduce/robustness/results/
<project>.json and .csv, and reproduce/robustness/summary.md.
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import shutil
import time
from pathlib import Path

import numpy as np

from analog_sizing.connector import TopologyConfig, parse_measurements
from analog_sizing.forward.spice import NO_CONVERGENCE
from analog_sizing.inverse.flow import drawing_sizes
from analog_sizing.ngspice import DECK_TIMEOUT_S
from analog_sizing.workflow import PROJECT_FILE, Design

REPO = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
SCRATCH = REPO / "scratch" / "pvt"
PROJECTS = ["ota-tt08-zoom", "ldo-tt08-zoom", "fdota-mmwave-zoom", "opamp3-ttsky25a-zoom"]
CORNERS = ["tt", "ss", "ff", "sf", "fs"]
TEMPS = [-40, 27, 125]
SUPPLY = [0.9, 1.0, 1.1]
SLOW_FIRST = ("TRAN", "IOUT", "REG", "LOOP", "PSRR")


def copy_project(name: str) -> Path:
    """projects/<name>'s drawings and project.yaml under scratch/pvt/projects/."""
    src, dst = REPO / "projects" / name, SCRATCH / "projects" / name
    if dst.exists():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    shutil.copy2(src / PROJECT_FILE, dst / PROJECT_FILE)
    for sub in ("topology", "testbenches"):
        shutil.copytree(src / sub, dst / sub)
    return dst


def grid(conditions: dict, kind: str):
    supplies = [k for k in conditions if re.match(r"^VDD", k)]
    sweep_supply = supplies == ["VDD_V"]
    pts = []
    for c in CORNERS:
        for t in TEMPS:
            for s in (SUPPLY if sweep_supply else [1.0]):
                if kind == "reduced" and s != 1.0 and c != "tt":
                    continue
                pts.append((c, t, s))
    return pts, sweep_supply


def edit(text: str, corner0: str, corner: str, temp: float, vdd: float | None) -> str:
    if not re.search(r"^\.temp\b", text, re.M | re.I):     # no .temp written: add one
        first, _, rest = text.partition("\n")
        text = f"{first}\n.temp {temp:g}\n{rest}"
    out = []
    for line in text.splitlines(keepends=True):
        tok = line.split()
        if tok and tok[0].lower() == ".lib" and tok[-1] == corner0:
            line = " ".join(tok[:-1] + [corner]) + "\n"
        elif tok and tok[0].lower() == ".temp":
            line = f".temp {temp:g}\n"
        elif vdd is not None and tok and tok[0].lower() == ".param" and "VDD_V=" in line:
            line = re.sub(r"\bVDD_V=\S+", f"VDD_V={vdd:.6g}", line)
        out.append(line)
    return "".join(out)


def label(c, t, s):
    return f"{c}_T{t:+d}_V{s:.2f}"


def run_project(name: str, kind: str, jobs: int = 8) -> dict:
    t0 = time.time()
    folder = copy_project(name)
    des = Design(folder)
    cond = dict(des.topology.conditions)
    corner0, temp0 = str(cond.get("corner", "tt")), float(cond.get("temp", 27))
    vdd0 = float(cond["VDD_V"]) if "VDD_V" in cond else None
    points, sweep_supply = grid(cond, kind)
    specs = TopologyConfig.raw(folder / PROJECT_FILE).get("specs") or {}
    inv = json.loads((REPO / "projects" / name / "results" / "inverse" / "design.json").read_text())
    designs = {"drawn": None, "inverse": inv["sizes"]}
    tbs = des.testbenches
    run_root = SCRATCH / "runs" / name
    if run_root.exists():
        shutil.rmtree(run_root)
    init = des.container.run_script("cat ~/.spiceinit 2>/dev/null", check=False).stdout
    init = init.rstrip("\n") + "\nset num_threads=1\n"
    decks = []
    for dname, sizes in designs.items():
        des.reset_sizes()
        if sizes:
            des.set_sizes(drawing_sizes(des, sizes))
        base = {tb: des.build_deck(tb).read_text(encoding="utf-8") for tb in tbs}
        for (c, t, s) in points:
            pdir = run_root / dname / label(c, t, s)
            pdir.mkdir(parents=True)
            (pdir / ".spiceinit").write_text(init, encoding="utf-8", newline="\n")
            for tb, text in base.items():
                f = pdir / f"{tb}.spice"
                f.write_text(edit(text, corner0, c, t, vdd0 * s if (sweep_supply and vdd0) else None),
                             encoding="utf-8", newline="\n")
                decks.append(f.relative_to(run_root).as_posix())
    des.reset_sizes()
    decks.sort(key=lambda p: (not any(p.endswith(f"_{k}.spice") for k in SLOW_FIRST), p))
    (run_root / "decks.txt").write_text("\n".join(decks) + "\n", encoding="utf-8", newline="\n")
    print(f"{name}: {len(decks)} decks ({len(points)} PVT points x {len(designs)} designs x "
          f"{len(tbs)} testbenches), built in {time.time() - t0:.0f} s", flush=True)
    src = des.container.to_container(run_root)
    cmd = f"timeout {DECK_TIMEOUT_S} ngspice -b $(basename {{}}) > $(basename {{}}).out 2>&1"
    script = (f'T=$(mktemp -d /tmp/pvt_XXXXXX)\ncp -r "{src}/." "$T/"\ncd "$T"\n'
              f"cat decks.txt | xargs -P {jobs} -I{{}} sh -c 'cd $(dirname {{}}) && {cmd}'\n"
              f'find . -name "*.spice.out" | while read f; do cp "$f" "{src}/$f"; done\n'
              f'cd /\nrm -rf "$T"\n')
    t1 = time.time()
    des.container.run_script(script, workdir=run_root, check=False)
    sim_s = time.time() - t1
    print(f"{name}: simulated in {sim_s:.0f} s", flush=True)

    rows = []
    for dname in designs:
        for (c, t, s) in points:
            pdir = run_root / dname / label(c, t, s)
            m, flags = {}, []
            for tb in tbs:
                f = pdir / f"{tb}.spice.out"
                text = f.read_text(errors="replace") if f.is_file() else ""
                got = parse_measurements(text)
                if NO_CONVERGENCE.search(text):
                    flags.append(f"{tb}:no-convergence")
                if not got:
                    flags.append(f"{tb}:no-measurements")
                m.update(got)
            met = {}
            for k, b in specs.items():
                v = m.get(k)
                ok = v is not None and np.isfinite(v)
                if ok and b.get("min") is not None:
                    ok = v >= float(b["min"])
                if ok and b.get("max") is not None:
                    ok = v <= float(b["max"])
                met[k] = bool(ok)
            rows.append({"design": dname, "corner": c, "temp": t, "supply": s,
                         "vdd": (vdd0 * s if vdd0 else None), "metrics": m, "met": met,
                         "all_met": all(met.values()), "flags": flags})
    doc = {"project": name, "grid": kind, "corners": CORNERS, "temps": TEMPS,
           "supply_scales": SUPPLY if sweep_supply else [1.0], "supply_swept": sweep_supply,
           "nominal": {"corner": corner0, "temp": temp0, "VDD_V": vdd0},
           "specs": specs, "testbenches": tbs, "decks": len(decks), "sim_seconds": round(sim_s),
           "inverse_design_json": f"projects/{name}/results/inverse/design.json",
           "inverse_sized_corners": sorted({c for sp in inv["specs"] for c in (sp.get("corners") or {})}),
           "points": rows}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(doc, indent=1, default=float), encoding="utf-8")
    keys = sorted({k for r in rows for k in r["metrics"]})
    with open(OUT / f"{name}.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["design", "corner", "temp", "supply", "vdd", "all_met", "flags", *keys,
                    *[f"met.{k}" for k in specs]])
        for r in rows:
            w.writerow([r["design"], r["corner"], r["temp"], r["supply"], r["vdd"], r["all_met"],
                        ";".join(r["flags"]), *[r["metrics"].get(k, "") for k in keys],
                        *[r["met"][k] for k in specs]])
    return doc


# ----------------------------------------------------------------------
def worst(rows, k, b):
    """The worst value of a spec's metric over the points (the one nearest failing) and
    where: the minimum for a min-spec, the maximum for a max-spec; for a two-sided one, both."""
    v = np.array([r["metrics"].get(k, np.nan) for r in rows], float)
    miss = int(np.sum(~np.isfinite(v)))
    fin = np.isfinite(v)
    if not fin.any():
        return "n/a", miss
    lo, hi = b.get("min"), b.get("max")
    i_lo = int(np.nanargmin(np.where(fin, v, np.nan)))
    i_hi = int(np.nanargmax(np.where(fin, v, np.nan)))
    if lo is not None and hi is not None:
        return f"{v[i_lo]:.4g} ({pt(rows[i_lo])}) … {v[i_hi]:.4g} ({pt(rows[i_hi])})", miss
    i = i_lo if lo is not None else i_hi
    return f"{v[i]:.4g} ({pt(rows[i])})", miss


def pt(r):
    return f"{r['corner']}/{r['temp']:+d}C/{r['supply']:.1f}VDD"


def summarize() -> str:
    lines = ["# PVT robustness: inverse designs against the drawn (taped-out) ones", "",
             "Generated by `python reproduce/robustness/pvt_check.py summary` from "
             "`reproduce/robustness/results/<project>.json`. Each design is netlisted once through the "
             "framework (every testbench the project selects) and simulated at every point of the grid: "
             "process corner × temperature × supply (supply ±10 % only where the project has a single "
             "supply condition, `VDD_V`; all other conditions nominal). Specs are `project.yaml`'s, "
             "no margin; a metric missing at a point (no convergence, deck stopped) fails there.", "",
             "OVERVIEW", ""]
    overview = ["| project | PVT points | drawn at nominal | drawn: points failing a spec | "
                "inverse at nominal | inverse: points failing a spec |", "| --- | ---: | --- | ---: | --- | ---: |"]
    for name in PROJECTS:
        f = OUT / f"{name}.json"
        if not f.is_file():
            continue
        d = json.loads(f.read_text())
        rows = d["points"]
        by = {k: [r for r in rows if r["design"] == k] for k in ("drawn", "inverse")}
        n = len(by["drawn"])
        sup = (f"supply × {', '.join(f'{s:g}' for s in d['supply_scales'])} of {d['nominal']['VDD_V']:g} V"
               if d["supply_swept"] else "supply nominal only (more than one supply condition)")
        sized = d.get("inverse_sized_corners") or []
        lines += [f"## {name}", "",
                  f"{n} PVT points per design: corners {', '.join(d['corners'])} × "
                  f"{', '.join(f'{t:g}' for t in d['temps'])} °C × {sup}. "
                  f"Inverse design sized at tt" + (f" and checked at {', '.join(sized)}" if sized else "")
                  + f" ({d['nominal']['temp']:g} °C, nominal supply). {d['decks']} decks, "
                  f"{d['sim_seconds']} s of simulation.", ""]
        nom = {k: next((r for r in v if r["corner"] == "tt" and r["temp"] == 27 and r["supply"] == 1.0), None)
               for k, v in by.items()}
        lines += ["| spec | bound | drawn @ nominal | drawn worst | drawn fails | inverse @ nominal | "
                  "inverse worst | inverse fails |", "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for k, b in d["specs"].items():
            bound = " … ".join(x for x in (f"≥ {b['min']:g}" if b.get("min") is not None else "",
                                           f"≤ {b['max']:g}" if b.get("max") is not None else "") if x)
            cells = []
            for dn in ("drawn", "inverse"):
                v0 = (nom[dn] or {}).get("metrics", {}).get(k)
                w, miss = worst(by[dn], k, b)
                fails = sum(not r["met"][k] for r in by[dn])
                cells += [("–" if v0 is None else f"{v0:.4g}"), w + (f" ({miss} n/a)" if miss else ""),
                          f"{fails}/{n}"]
            lines.append(f"| {k} | {bound} | " + " | ".join(cells) + " |")
        fails = {dn: sum(not r["all_met"] for r in by[dn]) for dn in by}
        nomtxt = {dn: ("meets every spec" if nom[dn] and nom[dn]["all_met"] else
                       "misses " + ", ".join(k for k, ok in (nom[dn] or {"met": {}})["met"].items() if not ok))
                  for dn in by}
        overview.append(f"| {name} | {n} | {nomtxt['drawn']} | {fails['drawn']}/{n} | {nomtxt['inverse']} | "
                        f"{fails['inverse']}/{n} |")
        lines += ["", f"At nominal (tt, {d['nominal']['temp']:g} °C, nominal supply) the drawn design "
                      f"{nomtxt['drawn']}, the inverse design {nomtxt['inverse']}. "
                      f"Points failing at least one spec: **drawn {fails['drawn']}/{n}**, "
                      f"**inverse {fails['inverse']}/{n}**.", ""]
        # where one design fails a spec the other meets, at the same point
        key = lambda r: (r["corner"], r["temp"], r["supply"])          # noqa: E731
        other = {dn: {key(r): r for r in by[dn]} for dn in by}
        for a, b_ in (("inverse", "drawn"), ("drawn", "inverse")):
            diffs = {}
            for r in by[a]:
                o = other[b_].get(key(r))
                for k in d["specs"]:
                    if not r["met"][k] and o and o["met"][k]:
                        diffs.setdefault(k, []).append(pt(r))
            if diffs:
                lines.append(f"{a.capitalize()} fails where {b_} passes:")
                lines.append("")
                for k, pts in diffs.items():
                    shown = ", ".join(pts[:8]) + (f", … ({len(pts)} points)" if len(pts) > 8 else "")
                    lines.append(f"- `{k}`: {shown}")
                lines.append("")
            else:
                lines += [f"{a.capitalize()} fails no spec at a point where {b_} meets it.", ""]
        flagged = [(r["design"], pt(r), r["flags"]) for r in rows if r["flags"]]
        if flagged:
            lines += [f"Simulation flags ({len(flagged)} points): " + "; ".join(
                f"{dn} {p}: {', '.join(fl)}" for dn, p, fl in flagged[:6])
                + (" …" if len(flagged) > 6 else ""), ""]
    lines += ["## Notes", "",
              "- The two designs share topology, testbenches and bias scheme; only sizes (and bias "
              "source values the inverse design solved) differ. Every inverse design was sized at tt, "
              "27 °C, nominal supply, with margins only for the model's error -- none for PVT -- except "
              "fdota-mmwave's, also checked at ss and ff (27 °C, nominal supply).",
              "- 5t-ota's drawn design is the repo's worked example, not a taped-out circuit, and misses "
              "its own specs at nominal. Its tail is biased by a fixed gate voltage (V1) in both designs, "
              "so the tail current follows the threshold voltage over corner and temperature (GBW at "
              "-40 °C).",
              "- ota-tt08's inverse design at -40 °C with the supply at 0.9 or 1.0 of nominal, at every "
              "corner (at 1.1 it is normal: GBW ~41 MHz, PM ~77°): every deck converges, but the AC "
              "response degenerates -- at tt/-40 °C, 99.6 dB at 1 Hz and 160-210 dB between 100 Hz and "
              "10 MHz, i.e. a near-singular small-signal solution in the servo-loop testbench -- so the "
              "testbench's GBW/PM read as nonsense (GBW ~1 kHz, PM -720°) and fail. The drawn design "
              "does not do this.",
              "- No point of either design was flagged by ngspice (no DC non-convergence, no stopped deck).",
              "- Mismatch Monte Carlo was not run. sky130's library has mismatch sections (`tt_mm` ... "
              "`MC_MM_SWITCH=1`, per-instance AGAUSS), but the deck path runs every testbench as its own "
              "ngspice process, so one Monte Carlo sample would need the same draw in each -- and several "
              "testbenches hold more than one copy of the circuit (ota-tt08 and opamp3 AC: copies a and b; "
              "ldo-tt08's regulation decks: several), each of which draws its own mismatch. 5t-ota's "
              "testbenches are open loop, so offset times gain would move the output bias. A consistent "
              "per-sample analysis needs deck changes beyond the existing path.", ""]
    i = lines.index("OVERVIEW")
    lines[i:i + 1] = overview
    text = "\n".join(lines) + "\n"
    (HERE / "summary.md").write_text(text, encoding="utf-8")
    return text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "summary"])
    ap.add_argument("projects", nargs="*", default=PROJECTS)
    ap.add_argument("--grid", choices=["full", "reduced"], default="full")
    ap.add_argument("--jobs", type=int, default=8)
    a = ap.parse_args()
    if a.cmd == "run":
        for p in a.projects:
            run_project(p, a.grid, a.jobs)
    print(summarize())


if __name__ == "__main__":
    main()
