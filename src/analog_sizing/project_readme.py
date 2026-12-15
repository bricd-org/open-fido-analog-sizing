"""A project's README: the circuit, its baseline, its testbenches and its surrogate.

    asz readme 5t-ota-zoom

Written from the project's own sources, so it cannot drift from them:

* the drawings, rendered headless by Xschem (``results/drawings/``);
* the netlist the framework builds -- the topology subcircuit as drawn, every
  device's model, width, length and connections;
* ``project.yaml`` -- interface, conditions, design variables, specs;
* the forward flow's saved results -- the baseline (model and SPICE at the
  drawn sizes) and the surrogate's files;
* the inverse and campaign reports, when they exist.
"""

from __future__ import annotations

import json
import re
import time
from pathlib import Path

import numpy as np

from .connector import TopologyConfig
from .fsutil import write_text
from .units import unit_for
from .workflow import PROJECT_FILE, Design


# ----------------------------------------------------------------------
# reading the drawn circuit
# ----------------------------------------------------------------------
def _joined(text: str) -> list[str]:
    lines: list[str] = []
    for raw in text.splitlines():
        if raw.startswith("+") and lines:
            lines[-1] += " " + raw[1:].strip()
        else:
            lines.append(raw.strip())
    return lines


def topology_netlist(deck: Path, cell: str) -> dict:
    """The topology subcircuit of a framework-built deck: ports, transistors
    (model, W, L, multiplier, d/g/s/b) and sources, with the drawing's net names."""
    lines = _joined(deck.read_text(encoding="utf-8", errors="replace"))
    out = {"ports": [], "mos": [], "sources": [], "passives": []}
    inside = False
    for line in lines:
        tok = line.split()
        if not tok:
            continue
        low = tok[0].lower()
        if low == ".subckt" and tok[1].lower() == f"{cell}_sized".lower():
            inside, out["ports"] = True, tok[2:]
            continue
        if inside and low == ".ends":
            break
        if not inside or low.startswith("*"):
            continue
        kv = dict(re.findall(r"(\w+)=('[^']*'|\S+)", line))
        if low.startswith("x") and len(tok) > 5 and "sky130_fd_pr__" in tok[5]:
            mult = kv.get("mult", kv.get("m", "1"))
            out["mos"].append({"name": tok[0][1:] if tok[0][:2].upper() == "XM" else tok[0],
                               "model": tok[5].removeprefix("sky130_fd_pr__"),
                               "d": tok[1], "g": tok[2], "s": tok[3], "b": tok[4],
                               "L": float(kv["L"]), "W": float(kv["W"]), "mult": int(float(mult))})
        elif low[0] in "vi":
            out["sources"].append({"name": tok[0], "kind": "V" if low[0] == "v" else "I",
                                   "pos": tok[1], "neg": tok[2], "value": " ".join(tok[3:])})
        elif low[0] in "rcl":
            out["passives"].append({"name": tok[0], "pos": tok[1], "neg": tok[2], "value": tok[3]})
    return out


def testbench_setup(deck: Path) -> dict:
    """A testbench deck's own elements (outside every subcircuit) and its control block."""
    lines = _joined(deck.read_text(encoding="utf-8", errors="replace"))
    depth, elements, control, in_control = 0, [], [], False
    for line in lines:
        low = line.lower()
        if low.startswith(".control"):
            in_control = True
            continue
        if low.startswith(".endc"):
            in_control = False
            continue
        if in_control:
            if line and not line.startswith("*") and low not in ("write", "quit 0", "save all", "set appendwrite"):
                control.append(line)
            continue
        if low.startswith(".subckt"):
            depth += 1
        elif low.startswith(".ends"):
            depth -= 1
        elif depth == 0 and line and line[0].upper() in "VIRCLXA" and not low.startswith("x") or \
                (depth == 0 and low.startswith("x")):
            elements.append(line)
    return {"elements": elements, "control": control}


# ----------------------------------------------------------------------
def _fmt(v, nd=4) -> str:
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "–"
    return f"{v:.{nd}g}"


def _unit(key: str) -> str:
    u = unit_for(key)
    return u.symbol.replace("uW", "µW").replace("uA", "µA").replace("sqrt(Hz)", "√Hz").replace("um^2", "µm²") \
        if u else ""


def _size(path: Path) -> str:
    if not path.exists():
        return "–"
    n = sum(p.stat().st_size for p in path.rglob("*")) if path.is_dir() else path.stat().st_size
    return f"{n / 1e6:.1f} MB" if n > 1e6 else f"{n / 1e3:.0f} kB"


def render_drawings(d: Design, log=print) -> dict:
    """Topology, symbol and every testbench as PNG (and SVG) in results/drawings/."""
    out = d.results_dir / "drawings"
    out.mkdir(parents=True, exist_ok=True)
    imgs = {}
    sources = [("topology", d.topology_dir / f"{d.cell}.sch", f"{d.cell}.svg"),
               ("symbol", d.topology_dir / f"{d.cell}.sym", f"{d.cell}_symbol.svg")]
    sources += [(tb, d.testbench_dir / f"{tb}.sch", f"{tb}.svg") for tb in d.testbenches]
    for key, src, name in sources:
        try:
            files = d.xschem.render(src, out / name)
            imgs[key] = next((f for f in files if f.suffix == ".png"), files[0])
        except Exception as exc:  # noqa: BLE001 - an image is a convenience
            log(f"  {src.name}: not rendered ({exc})")
    return imgs


# ----------------------------------------------------------------------
def write_readme(project: str, *, render: bool = True, log=print) -> Path:
    d = Design(project)
    raw = TopologyConfig.raw(d.folder / PROJECT_FILE)
    rel = lambda p: Path(p).relative_to(d.folder).as_posix()          # noqa: E731
    imgs = render_drawings(d, log) if render else {}
    fwd_dir = d.results_dir / "forward"
    model_dir = fwd_dir / "model"
    sur = json.loads((fwd_dir / "surrogate.json").read_text()) if (fwd_dir / "surrogate.json").is_file() else None
    minfo = json.loads((model_dir / "model.json").read_text()) if (model_dir / "model.json").is_file() else None
    bias_tb = (minfo or {}).get("bias_testbench") or d.testbenches[0]
    deck = model_dir / f"{bias_tb}.spice"
    if not deck.is_file():
        d.reset_sizes()
        deck = d.build_deck(bias_tb)
    net = topology_netlist(deck, d.cell)
    design = raw.get("design") or {}
    groups = design.get("groups") or {}
    group_of = {dev: g for g, spec in groups.items() for dev in spec["devices"]}
    iface = raw.get("interface") or {}

    L: list[str] = []
    w = L.append
    desc = " ".join(str(raw.get("description", "")).split())
    w(f"# {d.name}\n")
    w(f"{desc}\n")
    w(f"> Generated by `asz readme {d.name}` from `project.yaml`, the drawings and the saved "
      "results — edit those, not this file.\n")
    if (d.folder / "DESIGN.md").is_file():
        w("The design notes behind this circuit: [DESIGN.md](DESIGN.md).\n")
    w("**Contents** — [1 · The circuit](#1--the-circuit) · [2 · The baseline](#2--the-baseline--the-circuit-as-drawn)"
      " · [3 · Testbenches](#3--testbenches) · [4 · The surrogate model](#4--the-surrogate-model)"
      " · [5 · Results](#5--results)\n")

    # ------------------------------------------------------------------ 1
    w("## 1 · The circuit\n")
    w(f"Topology `{d.cell}` — [`topology/{d.cell}.sch`](topology/{d.cell}.sch), as drawn:\n")
    if "topology" in imgs:
        w(f"![{d.cell}]({rel(imgs['topology'])})\n")
    w("### Ports\n")
    ports = iface.get("ports") or {}
    pin_of = {v: k for k, v in ports.items() if v and v != "NC"}
    w(f"The symbol's pins, in subcircuit order (`{' '.join(net['ports'])}`). A testbench reaches them "
      f"through the socket `{iface.get('dut_symbol', 'dut_amp')}.sym`:\n")
    if "symbol" in imgs:
        w(f"<img src=\"{rel(imgs['symbol'])}\" alt=\"symbol\" width=\"360\">\n")
    w("| port | socket pin |\n| --- | --- |")
    for p in net["ports"]:
        w(f"| `{p}` | `{pin_of.get(p, '—')}` |")
    w("")
    w("### Devices — the baseline sizes\n")
    w("Every transistor as drawn. W is per instance; ×m parallel instances. *Group*: the matched "
      "set the design space gives one gm/ID and one L ([§4](#4--the-surrogate-model)).\n")
    w("| device | model | W [µm] | L [µm] | ×m | drain | gate | source | bulk | group |")
    w("| --- | --- | ---: | ---: | ---: | --- | --- | --- | --- | --- |")
    for m in net["mos"]:
        w(f"| {m['name']} | `{m['model']}` | {m['W']:g} | {m['L']:g} | {m['mult']} | {m['d']} | {m['g']} | "
          f"{m['s']} | {m['b']} | {group_of.get(m['name'], '— (fixed)')} |")
    area = sum(m["W"] * m["L"] * m["mult"] for m in net["mos"])
    w(f"\nGate area Σ W·L = {area:.4g} µm².\n")
    if net["sources"] or net["passives"]:
        w("### Bias\n")
        w("The circuit's own bias sources — part of the topology, never a port:\n")
        roles = {}
        for name, c in (design.get("currents") or {}).items():
            if c.get("solve"):
                roles[c["solve"]] = f"solved so that {c['device']} carries `{name}`"
            if c.get("source"):
                roles[c["source"]] = f"set to `{name}`"
        for name, v in (design.get("voltages") or {}).items():
            if v.get("node"):
                roles[v["solve"]] = f"solved to hold {v['node']} at `{name}`"
            if v.get("source"):
                roles[v["source"]] = f"set to `{name}`"
        w("| source | between | drawn value | in the design space |\n| --- | --- | --- | --- |")
        for s in net["sources"]:
            w(f"| {s['name']} | {s['pos']} → {s['neg']} | {s['value']} | {roles.get(s['name'], 'fixed')} |")
        for p in net["passives"]:
            w(f"| {p['name']} | {p['pos']} — {p['neg']} | {p['value']} | fixed |")
        w("")
    w("### Conditions\n")
    w("What every testbench sees, as `.param`s (`project.yaml` → `conditions`):\n")
    w("| condition | value |\n| --- | --- |")
    for k, v in (raw.get("conditions") or {}).items():
        w(f"| `{k}` | {v} |")
    w("")

    # ------------------------------------------------------------------ 2
    w("## 2 · The baseline — the circuit as drawn\n")
    if sur and sur.get("baseline"):
        b = sur["baseline"]
        w("SPICE on the project's testbenches at the drawn sizes, beside the analytical model before "
          "any metric calibration (tables + width characterization) — from the last `asz forward`:\n")
        w("| metric | SPICE | model | error |\n| --- | ---: | ---: | ---: |")
        tol = sur.get("tolerance") or {}
        for k, v in b["metrics"].items():
            unit = "%" if (tol.get(k) or {}).get("kind") in ("rel", "mix") else _unit(k)
            w(f"| {k} | {_fmt(v['spice'])} {_unit(k)} | {_fmt(v['model'])} | {v['error']:+.3g} {unit} |")
        if b.get("devices"):
            w("\nEvery transistor's operating point in SPICE:\n")
            w("| device | \\|ID\\| [µA] | gm/ID [S/A] | \\|VGS\\| [V] | \\|VDS\\| [V] |\n| --- | ---: | ---: | ---: | ---: |")
            for c, v in b["devices"].items():
                w(f"| {c} | {_fmt(v['spice_id'] * 1e6)} | {_fmt(v['spice_gm_id'])} | {_fmt(v['spice_vgs'])} | "
                  f"{_fmt(v['spice_vds'])} |")
        if not b.get("valid", True):
            w(f"\nThe drawn point sits outside the model's valid region: {b.get('reason')}.")
        w("")
    else:
        w("No forward model yet — run `asz forward " + d.name + "`.\n")
    specs = raw.get("specs") or {}
    if specs:
        w("What it is sized for (`specs:`):\n")
        w("| metric | spec |\n| --- | --- |")
        for k, v in specs.items():
            bound = " and ".join(([f"≥ {v['min']}"] if "min" in v else []) + ([f"≤ {v['max']}"] if "max" in v else []))
            w(f"| {k} | {bound} {_unit(k)} |")
        w("")

    # ------------------------------------------------------------------ 3
    w("## 3 · Testbenches\n")
    w("Circuit-agnostic measurement setups: each instantiates the socket, supplies stimulus, rails and "
      "load, and defines its measurements in its own `.control` code — which the forward model runs "
      "on the model too, so model and SPICE measure the same way.\n")
    w("| testbench | analysis | reports |\n| --- | --- | --- |")
    setups = {}
    for tb in d.testbenches:
        tbdeck = model_dir / f"{tb}.spice"
        if not tbdeck.is_file():
            d.reset_sizes()
            tbdeck = d.build_deck(tb)
        setups[tb] = testbench_setup(tbdeck)
        ana = next((c.split()[0] for c in setups[tb]["control"] if c.split()[0].lower() in
                    ("op", "ac", "noise", "tran", "dc")), "")
        keys = re.findall(r"echo\s+MEAS\s+(\w+)", "\n".join(setups[tb]["control"]), re.I)
        role = " (the bias testbench)" if tb == bias_tb else ""
        w(f"| [{tb}](#{tb.lower()}) | `{ana}`{role} | {', '.join(f'`{k}`' for k in keys)} |")
    w("")
    for tb in d.testbenches:
        w(f"### {tb}\n")
        if tb in imgs:
            w(f"![{tb}]({rel(imgs[tb])})\n")
        dut = [e for e in setups[tb]["elements"] if e.lower().startswith("x")]
        if len(dut) > 1:
            w(f"Holds {len(dut)} copies of the circuit ({', '.join(e.split()[0] for e in dut)}), "
              "each at its own operating condition.\n")
        w("Its measurement code:\n\n```spice")
        w("\n".join(setups[tb]["control"]))
        w("```\n")

    # ------------------------------------------------------------------ 4
    w("## 4 · The surrogate model\n")
    if not (sur and minfo):
        w("Not built yet — `asz forward " + d.name + "`.\n")
    else:
        w(_surrogate_section(d, raw, sur, minfo, model_dir, fwd_dir, rel))

    # ------------------------------------------------------------------ 5
    w("## 5 · Results\n")
    w("| flow | report | what it holds |\n| --- | --- | --- |")
    for name, path, what in (
            ("forward", fwd_dir / "report.md", "the surrogate built and calibrated, pass by pass"),
            ("inverse", d.results_dir / "inverse" / "report.md", "the project's `specs:` sized, confirmed in SPICE"),
            ("campaign", d.results_dir / "campaign" / "report.md", "many spec sets sized on the one surrogate"),
            ("simulation", d.results_dir / "sim", "the last `asz run` / `asz plot`")):
        if path.exists():
            w(f"| {name} | [{rel(path)}]({rel(path)}) | {what} |")
    w("\nRegenerate: `asz forward " + d.name + "` · `asz inverse " + d.name + "` · `asz campaign "
      + d.name + "` · `asz readme " + d.name + "` (this file).")
    target = d.folder / "README.md"
    write_text(target, "\n".join(L) + "\n")
    return target


def _surrogate_section(d, raw, sur, minfo, model_dir, fwd_dir, rel) -> str:
    from .forward.flow import load_surrogate
    L: list[str] = []
    w = L.append
    design = minfo["design"]
    s = load_surrogate(d.name)
    model = s.model
    net = model.nets[model.bias_tb]
    ng = len(design.get("groups") or {})
    currents = design.get("currents") or {}
    volts = design.get("voltages") or {}
    ratios = design.get("ratios") or {}
    resistors = design.get("resistors") or {}
    capacitors = design.get("capacitors") or {}
    solved = sum(1 for c in currents.values() if c.get("solve")) + sum(1 for v in volts.values() if v.get("node"))
    dim = 2 * ng + len(currents) + len(volts) + len(ratios) + len(resistors) + len(capacitors)

    w("The surrogate is **not a black box fitted to SPICE**. It is this circuit's own netlist, "
      "solved with the gm/ID lookup tables in place of BSIM, measured by the testbenches' own code, "
      "and corrected by a small calibration fitted to SPICE. Concretely, it is four files and a "
      "solver:\n")
    w("| file | size | what it holds |\n| --- | ---: | --- |")
    decks = sorted(model_dir.glob("*.spice"))
    w(f"| [`model/model.json`]({rel(model_dir / 'model.json')}) | {_size(model_dir / 'model.json')} | "
      f"the design space, the metrics and which testbench measures each, flicker exponents, validity limits |")
    w(f"| `model/*.spice` ({len(decks)}) | {_size(model_dir) if False else sum(p.stat().st_size for p in decks) // 1000} kB | "
      "the testbench decks as SPICE runs them, the circuit inside — parsed into the model's networks |")
    w(f"| `model/devices.json` | {_size(model_dir / 'devices.json')} | tier 1: every device type measured "
      "in SPICE at every width bin and length — the VGS shift and gds/capacitance factors |")
    w(f"| [`surrogate.json`]({rel(fwd_dir / 'surrogate.json')}) | {_size(fwd_dir / 'surrogate.json')} | "
      "tier 2: one residual correction per metric, plus the calibration history |")
    w("| `lookup_tables/sky130_lookup/*.mat` | shared | level 0: the gm/ID tables (W = 5 µm), shared by every project |")
    w("")
    w("### What goes in\n")
    w(f"A design point is {dim} numbers — per group of matched transistors a gm/ID and an L, plus the "
      "bias variables:\n")
    w("| variable | range | searched |\n| --- | --- | --- |")
    for g, spec in (design.get("groups") or {}).items():
        if "id_w" in spec:
            from .forward.circuit import spice_number
            lo, hi = (spice_number(str(x)) * 1e6 for x in spec["id_w"])
            w(f"| `{g}.id_w` | {lo:g} – {hi:g} µA/µm | log; the current density of {spec['devices'][0]} "
              f"({', '.join(spec['devices'])}) |")
        else:
            w(f"| `{g}.gm_id` | {spec['gm_id'][0]:g} – {spec['gm_id'][1]:g} S/A | continuous ({', '.join(spec['devices'])}) |")
    for g, spec in (design.get("groups") or {}).items():
        grid = model.space.lengths(next(x for x in model.space.groups if x.name == g),
                                   model.models[spec["devices"][0]])
        w(f"| `{g}.L` | {', '.join(f'{x:g}' for x in grid)} µm | the table's own lengths |")
    for name, c in currents.items():
        how = f"{c['device']}'s drain current, by solving {c['solve']}" if c.get("solve") else f"{c['source']}'s value"
        w(f"| `{name}` | {c['range'][0] * 1e6:g} – {c['range'][1] * 1e6:g} µA | log; {how} |")
    for name, v in volts.items():
        how = f"{v['node']}, held by solving {v['solve']}" if v.get("node") else f"{v['source']}'s value"
        w(f"| `{name}` | {v['range'][0]:g} – {v['range'][1]:g} V | linear; {how} |")
    for name, r in ratios.items():
        w(f"| `{name}` | {r['range'][0]:g} – {r['range'][1]:g} | log; the width ratio "
          f"{r['of'][0]} / {r['of'][1]} (a mirror's gain) |")
    for name, r in resistors.items():
        from .forward.circuit import spice_number
        lo, hi = (spice_number(str(x)) / 1e3 for x in r["range"])
        w(f"| `{name}` | {lo:g} – {hi:g} kΩ | log; {r['device']}'s resistance (its length in SPICE) |")
    w("")
    w("### What it computes\n")
    w(f"1. **Bias (design mode)** — Newton on the bias testbench `{model.bias_tb}`: {net.n} node voltages, "
      f"{net.nb} branch currents, {ng} group widths and {solved} solved bias source{'s' if solved != 1 else ''} "
      "as unknowns, against KCL, every group's gm/ID and every bias target. Out come every width and "
      "bias value.")
    others = [tb for tb in model.decks if tb != model.bias_tb and tb in set(model.testbench_of.values())]
    w(f"2. **Every other bench** ({', '.join(f'`{t}`' for t in others) or '—'}) at those sizes — analysis mode, "
      "each copy of the circuit it holds.")
    w("3. **Small signal** — each transistor's gm, gmb, gds, five capacitances and noise from the tables "
      "at its operating point; MNA for AC, an adjoint solve for noise.")
    w("4. **Measurement** — each testbench's own `.control` code, run on the model.")
    w("5. **Tier 2** — each metric corrected by its residual model (below).")
    sm = float(minfo.get("saturation_margin_v", 0) or 0)
    rule = "VDS ≥ 2/(gm/ID)" + (f" − {-sm:g} V" if sm < 0 else f" + {sm:g} V" if sm > 0 else "")
    w(f"6. **Validity** — DC converged, every transistor saturated ({rule}), widths within "
      f"{minfo['width_limits_um'][0]:g}–{minfo['width_limits_um'][1]:g} µm.\n")
    pts = model.space.sample(1000, 3, model.models)
    t = time.time()
    s.predict(pts)
    rate = 1000 / (time.time() - t)
    w(f"Speed: about **{rate:.0f} designs a second** on one CPU core (vectorised), against seconds a "
      "design for SPICE.\n")
    w("### Tier 1 — the device, at every width\n")
    dev = json.loads((model_dir / "devices.json").read_text()) if (model_dir / "devices.json").is_file() else {}
    if dev:
        w("| device type | lengths | width points (bins) | VGS × VDS × VSB per point | measured |\n"
          "| --- | --- | --- | --- | --- |")
        for name, v in dev.items():
            widths = sum(len(b) for b in v["bins"])
            w(f"| `{name.removeprefix('sky130_fd_pr__')}` | {len(v['lengths'])} ({v['lengths'][0]:g}–{v['lengths'][-1]:g} µm) | "
              f"{widths} ({len(v['bins'])} bins) | {len(v['gm_id_levels'])} × {len(v['vds'])} × {len(v['vsb'])} | "
              f"VGS shift; {', '.join(v.get('factors', {}))} factors |")
        w("")
    w("### Tier 2 — the metric corrections\n")
    nz = model.features(s.predict({k: v[:2] for k, v in pts.items()})).shape[1]
    w("Each metric m is the model's value, corrected:\n")
    w("```\nabsolute metrics (dB, deg, V):   y_m(x) = y_model,m(x) + r_m(z)\n"
      "relative metrics (MHz, µA, ...): y_m(x) = y_model,m(x) · exp(r_m(z))\n"
      "r_m(z) = cᵀ φ(z),  φ ∈ {none, offset, linear, quadratic},  ridge-regularised\n```\n")
    w(f"where z holds {nz} standardised features of the solved design — every group's gm/ID, log L "
      "and log W, and each bias variable — and the form and ridge weight are chosen by 5-fold "
      "cross-validation on every SPICE point of the forward flow:\n")
    w("| metric | kind | form | terms | CV rms | fitted on |\n| --- | --- | --- | ---: | ---: | ---: |")
    for k, m in sur["calibration"]["metrics"].items():
        terms = len(m.get("coef") or []) if m["form"] != "none" else 0
        cv = m.get("cv_rmse")
        w(f"| {k} | {m['kind']} | {m['form']} | {terms} | {_fmt(cv, 3)}{' (ln)' if m['kind'] == 'rel' else ''} | "
          f"{m.get('n', 0)} SPICE points |")
    w("")
    w("### How good it is\n")
    last = (sur.get("passes") or [{}])[-1]
    conv = sur.get("converged_at_pass")
    w(("Converged at pass " + str(conv) if conv is not None else
       f"**Not converged** after {len(sur.get('passes') or [])} passes") +
      " — the 90th percentile of |error| on fresh points, before they were used for fitting:\n")
    w("| metric | bare tables | + tier 1 | + tier 2 (the surrogate) | tolerance |\n| --- | ---: | ---: | ---: | ---: |")
    for k, tol in (sur.get("tolerance") or {}).items():
        st = (last.get("metrics") or {}).get(k, {})
        unit = "%" if tol["kind"] in ("rel", "mix") else f" {_unit(k)}"
        ok = (st.get("surrogate") or {}).get("p90")
        mark = "" if ok is None or ok <= tol["value"] else " ✗"
        tol_text = (f"{tol['value']:g}% or {tol['floor']:g} {_unit(k)}" if tol["kind"] == "mix"
                    else f"{tol['value']:g}{unit}")
        w(f"| {k} | {_fmt((st.get('tables') or {}).get('p90'), 3)}{unit} | {_fmt((st.get('devices') or {}).get('p90'), 3)}{unit} | "
          f"**{_fmt(ok, 3)}{unit}**{mark} | {tol_text} |")
    w("")
    w("### Using it\n")
    first = {k: (v[0] if isinstance(v, np.ndarray) else v) for k, v in model.space.sample(1, 0, model.models).items()}
    args = ", ".join(f'"{k}": [{v:.3g}]' for k, v in first.items())
    w("```python\nfrom analog_sizing.forward import load_surrogate\n\n"
      f"s = load_surrogate(\"{d.name}\")\nev = s.predict({{{args}}})\n"
      "ev.metrics      # calibrated metrics\nev.sizes        # every W, L and bias value that realises them\n"
      "ev.devices      # every transistor's operating point\nev.valid        # realisable?\n```\n")
    return "\n".join(L)
