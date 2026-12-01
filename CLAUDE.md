# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

Analog circuit sizing through a calibrated analytical model. Two flows over one
project per circuit (`projects/<name>/`): the **forward** flow (`asz forward`)
builds a gm/ID-domain model of the drawn topology from lookup tables and
calibrates it against SPICE; the **inverse** flow (next step) sizes for specs on
that surrogate. Python runs on the **host** in a conda environment (`gmid`);
ngspice, Xschem and the PDKs run inside the **IIC-OSIC-TOOLS docker container**.
The `analog_sizing` package is the bridge. Everything is headless — the Xschem
GUI is used only by a human, to draw the inputs and to review the sized output.

## Commands

```bash
# One-time: install editable into the gmid env, then health-check
powershell -ExecutionPolicy Bypass -File src\wrappers\setup_env.ps1   # Windows
./src/wrappers/setup_env.sh                                            # Linux/macOS

conda activate gmid   # or prefix everything: conda run -n gmid --no-capture-output

asz status                 # repo / mount / PDK as discovered on THIS machine
asz doctor                 # 9 end-to-end checks; must print "all checks passed"
asz projects               # projects, flagging incomplete ones
asz devices <project>      # interface, ports, devices, bias, specs
asz run <project>          # connect to its testbenches and simulate
asz run <project> -t diso_amp_AC -s M1.W=16 -s V1.value=0.8   # one tb, with values
asz plot <project>         # simulate and write plots to results/sim/plots/
asz forward <project>      # build + calibrate the forward model (results/forward/)
asz inverse <project>      # size for project.yaml's specs on it, confirmed in SPICE (results/inverse/)
asz campaign <project>     # many spec sets (campaign: in project.yaml) on one surrogate, each SPICE-checked
asz readme <project>       # the project's README.md: drawings (rendered headless), baseline, testbenches, surrogate
asz open <project>         # the ONLY command that opens a GUI window
asz exec -- <cmd>          # run anything inside the container
```

Editing `src/` needs no reinstall (editable install); changing `pyproject.toml`
dependencies means re-running `setup_env`.

## Verifying a change

There is **no test suite**. Verify with:

1. `asz doctor` — "all checks passed".
2. `asz run 5t-ota` — at the drawn default sizes this is a stable regression
   anchor: **38.35 dB gain, 17.66 MHz GBW, 87.87° PM, Vout 0.596 V,
   859 nV/√Hz**. These numbers have survived every refactor so far; if they move,
   something broke.
3. `asz run cs-amp` and `asz plot <project>` for the second circuit and the
   plotting path.
4. For the forward model: `ForwardModel.load(Path("projects/5t-ota/results/forward/model")).analyze()`
   on the drawn 5T OTA (tables + width characterization) gives 38.33 dB,
   17.70 MHz, 88.06°, 13.04 µA, 0.596 V, 860.6 nV/√Hz — within 0.25 % of SPICE.
   With `use_devices(None)` (bare tables): 37.96 dB, 17.89 MHz, 88.11°, 13.21 µA,
   0.590 V, 858.8 nV/√Hz. If either drifts, a model level broke. (They moved by
   0.02 % when capacitances began to be interpolated per width, not per amp, and
   by up to 0.1 % on 30 Nov 2026, when the 5 Nov width characterization was
   measured afresh with the GM/junction factors.)
5. `characterize()` refuses to finish if the shift at the table's own width
   exceeds 3 mV — it must reproduce the table there.
6. Every ngspice run is wrapped in GNU `timeout` (`ngspice.DECK_TIMEOUT_S`,
   600 s): a stopped deck reports no measurements, so its specs read as
   unverified. A parallel batch (`SpiceBatch`) writes a local `.spiceinit` with
   `set num_threads=1` -- the image's spinit sets 8 OpenMP threads, which
   `OMP_NUM_THREADS` does not override, and `xargs -P` already runs one deck per core.
7. SPICE can fail silently: ngspice may run AC on an operating point that did
   not converge and print numbers. `SpiceBatch` flags such points
   (`spice_status`); never score or fit on them. Its "settled on a bias far from
   the circuit's" check compares only transistors that conduct
   (`SANE_ID_FLOOR`) — an off startup device once flagged 39 of 40 points.
8. The finger plan (`forward/fingers.py`, `design: fingers:`) is part of every
   evaluation: a model is looked up at each transistor's *finger* width and its
   decks carry nf and m. A `model.json` saved before the plan has no `fingers`
   key and loads as `single` (one finger); a new build defaults to `auto` (the
   5T OTA's since 30 Nov 2026, which leaves its drawn devices at one finger). `ForwardModel.analyze()` with no
   sizes uses the drawn nf and m.

`asz forward` is slow (~100 SPICE points × 3 testbenches, ~10 min) and its
output buffers badly through `conda run` when redirected — run it with
`python -u -m analog_sizing forward ...` in a terminal, not as a captured
subprocess.

## Architecture

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":200}}}%%
flowchart TB
    subgraph PAGE[" "]
    direction TB
        D["`**Design** — workflow.py
topology folder in → sized circuit + measurements out`"]
        subgraph MODS["the modules it drives"]
        direction TB
            G1["`**circuit**
schematic.py — reads/writes .sch
connector.py — binds a testbench`"]
            G2["`**simulate**
xschem.py — netlists headless
ngspice.py · rawfile.py — runs it`"]
            G3["`**report**
units.py — the unit registry
plotting.py — annotated plots`"]
        end
        FS["`**fsutil.py** — host-side writes that retry`"]
        CT["`**container.py** — docker exec + host ↔ container paths`"]
        CF["`**config.py / paths.py** — settings and runtime discovery`"]
        D --> MODS --> FS --> CT --> CF
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef top fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000
    classDef circ fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef sim fill:#fef3c7,stroke:#b45309,stroke-width:1.5px,color:#000000
    classDef rep fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    classDef base fill:#f1f5f9,stroke:#475569,stroke-width:1.5px,color:#000000
    class D top
    class G1 circ
    class G2 sim
    class G3 rep
    class FS,CT,CF base
```

## Contracts that are easy to break

### A project is one folder; its topology and testbenches never reference each other

- `projects/<name>/` holds `project.yaml`, `topology/<cell>.sch` + `.sym`,
  `testbenches/*.sch` + `dut_amp.sym`, and `results/` (`sim/`, `forward/`, ...).
  The project name may be anything (`5t-ota`); the **cell** (`ota_5t`) is the
  `.sch` stem and names the netlist subcircuit `<cell>_sized`, so it must be a
  valid SPICE name.
- The topology carries its devices, default sizes **and its own biasing**.
  Testbenches are **circuit-agnostic** measurement setups that instantiate the
  placeholder `dut_amp.sym` and supply the stimulus, the rails and the load.
- Do not fix a connection problem by making a testbench mention a circuit, or
  vice versa. The binding is `project.yaml`'s `interface:`.
- `project.yaml` sections: `interface`/`analyses`/`conditions` (every flow),
  `design`/`forward` (the forward model), `specs` (the inverse step).
  `TopologyConfig.load` reads only the first group; `TopologyConfig.raw` the rest.

### Ports are signal I/O and supply rails only

A bias voltage or current is part of the circuit and lives inside it as a
`vsource`/`isource` instance — never a port for a testbench to drive.

Bias instances are tunable exactly like device sizes, because they are just
instances with a `value` parameter: `set_sizes({"V1": {"value": 0.75}})`,
`asz run cs-amp -s I0.value=30u`. `Design.bias` lists them; `asz devices` shows
them under *bias*. A search should sweep them alongside geometry — the value
drawn in the `.sch` is only a default.

### How the connector works

Netlisting a testbench alone leaves an **empty** `.subckt dut_amp <ports>`.
`connector.build_deck()` fills it with a call to the topology, ordering nets by
the **topology `.sym`'s pin order** (that is what `@pinlist` expands to) and
mapping names via `interface.ports`. It then appends the topology subcircuit and
prepends `.lib` / `.param` / `.temp`.

- The `.lib` line comes from the framework, never from a testbench.
- Conditions reach testbenches as `.param` names: `'VDD_V'`, `'CL_F'`, never
  literals. Constants describing *the measurement* (a noise spot frequency)
  belong in the testbench's own `.control` block.
- Testbench names are derived: `<si|di><so|do>_<kind>_<analysis>`.
- A socket carries the widest interface of its kind, so a circuit maps the ports
  it lacks to **`NC`** (`Interface.connected` / `.unconnected`). `NC` ports stay
  wrapper ports — the testbench ties them off with `noconn` — but are not passed
  to the circuit. Every port the circuit's symbol *has* must still be mapped.

### Measurements and units

A testbench echoes `MEAS <key> <value>` lines; `parse_measurements()` harvests
them and `TopologyConfig.check_specs()` compares them to `specs:`. Adding a
measurement needs no framework change.

**The value must already be in the project's default unit, and the key must name
that unit.** Nothing rescales it afterwards.

| quantity | unit | key suffix |
| --- | --- | --- |
| gain, CMRR, PSRR | dB | `_db` |
| gain-bandwidth product | MHz | `_mhz` |
| power | microwatt | `_uw` |
| voltage noise density | nV/√Hz | `_nv_rthz` |
| current noise density | pA/√Hz | `_pa_rthz` |

`units.py` maps a key to its symbol, factor to SI, and plot-axis label; unknown
keys fall back to a suffix table. Use `format_value(key, value)` when printing.

A spec that can pass for the wrong reason is worse than one that fails — an
operating point outside the rails passed everything until `vout_v` bounds were
added to `cs_amp`. Bound the operating point when a circuit can run away.

### The forward model reads the decks SPICE runs

- The model parses the testbench decks `Design.build_deck` writes (kept in
  `results/forward/model/`) — never a hand-written netlist. An op/ac
  testbench's `.control` code is *executed* on the model by `forward/control.py`
  (`let`, `meas ac find/when`, `echo MEAS`), so a new measurement needs no code;
  a noise testbench is measured in `forward/measure.py`. A new element kind
  needs a stamp in `dc.py` and `smallsignal.py`; a new analysis kind (`tran`,
  `dc` sweeps) a solver.
- Design variables are gm/ID-domain (`design:` in `project.yaml`): per group a
  gm/ID and L, bias currents (`device` + `solve`), voltages (`source`, or a
  `node` such as `MN9.d` held by `solve`). Widths and bias sources are
  **solved**; nothing circuit-specific belongs in the code.
- `dc.py`'s Jacobian is stamped per transistor (finite differences at its own
  terminals, the bulk by invariance, all devices of one type in one table read).
  Keep the residual and Jacobian in step: a new equation or unknown needs both.
  `5t-ota`'s analyze() numbers below must not move when the solver changes.
- Lengths are always the lookup table's own; never interpolate across L.
- A build reuses the previous build's width characterization (`devices*.json`) when
  its sweep matches **and** its `format` is `characterize.FORMAT`. Bump `FORMAT`
  whenever `characterize.py` would measure the same sweep differently: a stale
  characterization is reused silently (the 5T-OTA and the FDDA's nfet ran on the
  5 Nov one, without the GM/junction factors, until 30 Nov 2026).
- The tables hold flicker noise at 1 Hz only; the exponent `ef` comes from the
  PDK model card (`lut.flicker_exponents`). sky130 nfet_01v8 is 0.84, not 1.
- sky130 models are binned by W and L (W edges 0.42, 0.55, 1, 3, 5, 7 µm); the
  tables are at W = 5 µm. `characterize.py` measures every device type at every
  bin when the model is built (a VGS shift, gds and capacitance factors);
  interpolate within a bin, never across an edge. A smooth fit in W cannot do it.
- The table's capacitances are compositions of BSIM4 op values
  (`Cgs = -cgs + cgso`, `Cdd = cdd + cgdo + capbd`, ... — `COMPOSITION` in
  `characterize.py`). A bare `@m[cgd]` is the intrinsic part only (~0 in saturation).
- BSIM's capacitance matrix is **not reciprocal**: in saturation dQd/dVg is
  ~0.4 of the channel's charge while dQg/dVd is the overlap alone. A table swept
  by `techsweep.py` also holds `CDG`, `CSG`, `CDS`, `CSD` (`Table.transcap`), and
  `smallsignal.py` then stamps the full matrix; the 1.8 V tables predate them and
  get the reciprocal network. It matters once a device runs near its fT — a wide
  pair at low current puts a right-half-plane zero at ~gm/Cdg (CS2: 30° of PM).
- Ratios are interpolated in the form that is smooth in voltage
  (`lut.DENSITY_POWER`): a capacitance per width, not per amp — C/ID moves a
  decade per ~0.1 V of VSB in weak inversion.
- ngspice gets quadratically slow with many `let @m...[]` probes in one deck;
  keep characterization decks to a few hundred devices and run them in parallel.
- The calibration loop scores each pass on fresh points **before** fitting on
  them. Keep it that way — it is the only honest error estimate.

### Nothing about one machine may be hardcoded

`config.toml` is committed and must stay machine-neutral. Three things are
**discovered at runtime**: the repo root (`paths.find_repo_root`), the bind
mount (`Container.mount` — the mount *containing the repo* wins, whatever its
destination is called), and the PDK root (the container's `$PDK_ROOT`).
Overrides go in `config.local.toml` (git-ignored) or `ANALOG_SIZING_*` env vars.
A new machine-dependent setting gets an empty default and is discovered.

Netlists reference models as `$PDK_ROOT/sky130A/...` — ngspice expands it and
Xschem passes it through verbatim.

### Other invariants

- **Paths**: everything accepts repo-relative or absolute *host* paths;
  `Container.to_container()` maps them across the mount (case-insensitive on
  Windows, normalizing Docker Desktop's `/run/desktop/mnt/host/c/...`).
- **Container commands use `bash -c`, not `bash -l`** — the image's login
  profile prints `[INFO]` banners that corrupt captured stdout.
- **`Schematic` edits are surgical** and folded in lazily by `_sync()`. Any read
  must go through the properties that call it (`text`, `instances`,
  `__getitem__`), or writes read back as their old values. `Instance` objects
  are invalidated by an edit. A device is "sizable" if it has both `W` and `L`.
- **`Xschem.netlist()` deletes its output first** and requires it afterwards.
  Do not reintroduce a timestamp comparison: two runs in a tight loop can land
  inside one filesystem timestamp tick.
- **All host-side writes go through `fsutil.write_text`**, which retries. A file
  the container just wrote can be briefly locked, and Windows then reports
  `OSError: [Errno 22]` on a valid path — enough to kill a long search.
- **`lookup_tables/` is read-only.** Every write goes through
  `Config.check_writable()`. New write sites must be routed through it too.
- **`projects/*/results/` is committed** — sized circuits, decks, logs, JSON,
  plots, the forward surrogate and report; `*.raw` and
  `results/forward/spice/` (one deck and log per SPICE point) are ignored.
  `results/sim/` describes *the last* `asz run`/`asz plot`; `results/forward/`
  is rewritten by every `asz forward`.
- **The PDK lives only in the container.** There is no host-side copy in the
  repo; everything resolves through the container's `$PDK_ROOT`.

## Conventions

- `projects/5t-ota/` is the worked example and the regression anchor;
  `projects/cs-amp/` shows a single-ended stage biased by a testbench servo loop;
  `projects/fdda-ina/` (a drawn circuit of the paper with the 5T-OTA; published,
  not silicon proven) is a
  23-transistor fully differential FDDA + CMFB imported from a netlist by
  `source/make_drawings.py` (via `analog_sizing.drawing`) — differential
  testbenches, node-voltage design variables, SPICE-only CMRR/PSRR;
  `projects/ldo/` is a textbook PMOS LDO, also drawn by script — multi-copy
  testbenches (regulation), a loop broken at FB, a SPICE-only transient;
  `projects/bgr/` is a proposal only (a Banba bandgap: topology and DESIGN.md);
  `projects/ota-tt08/`, `ldo-tt08/` and `bgr-tt08/` are devstdin's silicon-proven
  Tiny Tapeout 8 OTA, LDO and bandgap (case studies CS1, CS2, CS4a —
  `docs/case-studies.md`), imported by `source/make_drawings.py` from the
  Xschem sources kept in `source/devstdin/`: 5 V devices, width-ratio and
  current-density design variables, PDK resistors as variables, substrate PNPs
  and a `dc temp` testbench. `projects/bgr-ihp/` (CS4b) is IHP's all-CMOS
  bandgap from the IHP-AnalogAcademy on **SG13G2** (`pdk: ihp-sg13g2`), drawn by
  `source/make_drawings.py` with IHP's symbols from copies in `source/ihp/`.
  `projects/vthref-tt08/` (CS3) is devstdin's threshold-referenced 10 µA
  current source, drawn from its published schematic PDF (no Xschem source is
  published) and checked against its LVS device list; it runs with
  `pdk_fixes: [xhigh_po_tc, pd2nw_rs0]`, its flatness being VGS(MVTH)'s and RREF1's
  drifts cancelling, and its startup diode without the 600 Ω series resistance
  whose femtosecond node stalled ngspice's startup transient for hours. (The old CS5, a PLL, was dropped on 27 Nov 2026; that work is on the
  branch `archive/cs5-pll`, in `archive/cs5_pll_dropped/`.) `projects/opamp3-ttsky25a/` (CS6) is
  Rod Burt's silicon-proven three-stage op-amp from Tiny Tapeout SKY 25a, read by
  `source/make_drawings.py` from his netlist (copies in `source/burt/`) with its
  1 µA beta-multiplier bias generator flattened in: 62 transistors, LVT devices,
  a class-AB output, nested Miller; its build records SPICE's drawn operating
  point (`nodeset` in `model.json`), because the model's own DC walk lands in the
  reference's other state. It replaced the FDDA as CS3 on 28 Nov 2026 and became
  CS5 on 29 Nov, when the cases were renumbered to run from small to complex, and
  CS6 on 30 Nov, swapping with Poole's smaller OTA.
  `projects/fdota-mmwave/` (CS5) is Nikhil Poole's fully differential
  folded-cascode OTA from his measured mmWave motion-compensation IC (IEEE Access
  2023; Stanford EE272B), drawn by `source/make_drawings.py` from the tapeout
  repository's LVS schematic (copies in `source/poole/`): 37 transistors kept, the
  layout dummies left out; IB and VOCM inside the cell; differential injection
  testbenches.
- **Two PDKs.** `src/analog_sizing/pdk.py` holds what differs: transistor
  model names (a model's PDK follows from its name), instance units (sky130 um,
  IHP metres), the finger parameter (`nf` / `ng`), model-library lines, IHP's
  `.spiceinit` (OSDI models, written into every run directory — ngspice reads a
  local one in place of the home one), probe names (`@n.<x>.n<model>[...]` for
  PSP) and the tables' composition from op parameters (PSP's matrix is
  intrinsic: overlaps and junctions are added). IHP's tables
  (`lookup_tables/sg13g2_lookup/`) come from `techsweep.sweep_dc` — DC sweeps
  only, PSP reports `sid`/`sfl` in the operating point.
- **MOS temperature tables.** `<device>_temp.npz` beside a table holds its ID
  and ISUB at -55..165 C (`asz tables <device> --temperatures`); `table_at`
  interpolates them, the network reads them in `dc temp` sweeps, and the width
  characterization of a project that sweeps temperature adds each finger
  width's drift. Resistors carry `tc1`/`tc2` (IHP's rppd: 170 ppm/C; sky130's
  xhigh_po none — ngspice applies none to its behavioural body, unless a
  project sets `pdk_fixes: [xhigh_po_tc]`: its decks then load a fixed copy of
  the PDK's library (`pdk.fixed_library`, kept in `src/analog_sizing/models/`)
  where body and heads carry their cards' TC through `temper`, and the model
  applies the same, about tnom = 25 C — CS3's vthref). A later `.subckt` of the
  same name cannot replace a PDK's: ngspice keeps the first and spills the
  second's body into the netlist.
- `.gitattributes` pins `*.sch`, `*.sym`, `*.spice`, `*.cir`, `*.log`, `*.sh` to
  LF — they are consumed inside the Linux container. Write with `newline="\n"`.
- Do not edit a project's `topology/` or `testbenches/` without being asked:
  they are user-drawn content. Report circuit problems rather than "fixing" them.

### Block diagrams in `.md` files are Mermaid

Every block diagram in a `.md` file is a ```` ```mermaid ```` `flowchart`, never
ASCII art. An annotated **directory listing** (the run directory, the repo
layout) is a file tree, not a block diagram — those stay plain fenced text.

Copy the `%%{init: ...}%%` header off an existing diagram rather than writing a
new one. It fixes what the diagrams must all look like:

- **labels are SVG text, never HTML** — `"htmlLabels": false`, both at the top
  level and inside `flowchart`. This is not cosmetic; see *labels clip* below.
  A label is therefore a **markdown string**: backtick-quoted inside the
  brackets, `**bold**` rather than `<b>`, and a real newline rather than
  `<br/>`. Continuation lines start at **column 0** — leading whitespace inside
  a label is rendered. Angle brackets still need `&lt;` / `&gt;`; a raw
  `<name>` is silently eaten.
- **opaque white background.** A rendered Mermaid SVG is *transparent*, so in
  dark mode black text lands on a dark page. The whole graph therefore sits in a
  `subgraph PAGE[" "]` styled `fill:#ffffff,stroke:#ffffff` — that white box is
  the background. Nothing may sit outside it.
- **bordered boxes, black text, black arrows** — `theme: base`, with
  `primaryColor`/`clusterBkg` white and `lineColor`/`textColor`/
  `primaryBorderColor` black.
- **straight arrows, 90-degree bends only** — `"curve":"stepAfter"`. It routes
  every edge as pure horizontal and vertical runs and drops the arrowhead into
  the *top* of the target box. `linear`, `basis` and the default all draw
  diagonals on any fan-in.
- **aspect ratio: never wider than ~830 px.** Mermaid scales a diagram *down* to
  the column but never up, so a narrow diagram renders 1:1 and its 14 px labels
  read one step below body text; a wide one shrinks and the text goes with it.
  Prefer portrait — stack the stages, keep peers side by side.
- **colour-code for grouping**: a light fill with a darker border of the same
  hue, always `color:#000000`. Green `#dcfce7`/`#15803d` user-drawn input, blue
  `#dbeafe`/`#1d4ed8` host/Python work, amber `#fef3c7`/`#b45309` the container
  and its tools, purple `#ede9fe`/`#6d28d9` generated output, grey
  `#f1f5f9`/`#475569` plumbing.

### Why HTML labels clip

With Mermaid's default HTML labels each label lives in a `foreignObject` whose
width is the text width **as measured when the diagram was laid out**, and the
box padding sits *outside* that container. Any renderer that resolves the font
to something wider — a different platform, a substituted family, a forced
font-size — overflows the `foreignObject` and the text is **cut off mid-word**.
Padding cannot help, because padding is not inside the clipping box.

SVG text has no clipping container at all: a wider font makes a label spill
slightly past its box instead of losing characters. That is why the font stack
is plain `Arial, Helvetica, sans-serif` too — metric-stable and substituted by
Liberation Sans on Linux — rather than `-apple-system` / `Segoe UI`, which
resolve to a different face on every platform.

Layout rules worth knowing before fighting the renderer:

- **An arrow entering a titled subgraph crosses its title text.** A subgraph
  title is only safe on a group nothing points into. Where a stage does receive
  an arrow, give it a box of its own carrying the stage name instead.
- An edge drawn to a *subgraph* stops neatly at its border but stacks its
  members vertically; edges drawn to the members keep the members side by side.
- Nodes with no edge between them share a rank and sit side by side — that, not
  `direction`, is what puts peers in a row. Still write `direction TB` on every
  subgraph explicitly: omitting it flips the layout to horizontal.
- `wrappingWidth` caps how wide a box may grow before its label wraps, so it
  sets the diagram's width as much as the text does. The one diagram that puts
  three boxes in a row wraps at 200; the stacked ones can afford 300.

Two figures are not Mermaid. The workflow overview in `README.md` is the
manuscript's Fig. 3, `docs/figures/fig2_sizing_flow.tex` (standalone TikZ, built
to `.pdf` and `.png` by `docs/figures/build.sh`; host TeX: pdflatex and
Ghostscript); its Fig. 2, the framework overview, is
`docs/figures/fig1_framework.tex`, built the same way. `docs/figures/forward-workflow.png` (and `.svg`), the forward flow
at a glance for the READMEs, is drawn by `python docs/figures/forward_workflow.py`
in the same colour roles. The manuscript's Fig. 4, the two drawn circuits' schematics
(5T-OTA, FDDA, its symbol and CMFB), is `docs/figures/fig_drawn_circuits.tex`
(circuitikz, drawn by hand; signal I/O in bold italic text, since mathptmx has no
bold math); Fig. 5, the 5T-OTA's model, is generated by
`python docs/figures/ota_model_figure.py`; Fig. 6, the per-design errors behind
Table IV's p90, by `lut_error_figure.py` from `docs/figures/data/lut_errors_tt.csv`
(written by `reproduce/mosplot/score_tt.py` from the committed Mosplot comparison
run); and Figs. 7–8 by `si_case_studies.py`.
Change the source, not the image. In every manuscript figure a point, star or dot
showing a **forward-model** result is blue (`#2A78D6`) and one showing a **design**
(inverse) result is orange (`#D4600A`); the inverse stage of Figs. 2–3 is the same
orange.

There is no renderer in this repo. Check a changed diagram by rendering it —
mermaid from a CDN in a scratch HTML page is enough. Assert, rather than
eyeball: no `foreignObject` in the output, every source label line present in
the rendered `textContent` with whitespace squashed **and again with a wider
font forced over the SVG**, no edge path segment with both dx and dy non-zero,
and a viewBox width under 830.

## Xschem file-format facts

- Symbol attributes (`type=subcircuit`, `format=`, `template=`) go in the
  **`K {}`** block, not `G {}`. In `G {}` the symbol silently netlists to
  nothing.
- A symbol's `B 5 ... {name=X dir=...}` lines, **in file order**, are the
  subcircuit port order (`@pinlist`).
- Escaped double quotes inside a `code_shown` value get mangled. Use unquoted
  `echo MEAS key $&vec`.
- Connectivity is geometric: a wire endpoint must land exactly on a pin. Split
  wires at T-junctions so every endpoint coincides.

## sky130 / ngspice gotchas

- Use `libs.tech/combined/sky130.lib.spice`, **not** `libs.tech/ngspice/...` —
  the latter fails in ngspice 47 with `Undefined parameter [l]`.
- **One instance is at most 1.01 mm wide** (`wmax` of every sky130 fet bin);
  wider and ngspice finds no model. Sizes are totals everywhere in the model;
  `spice.split_width` turns one into `W/m` × `m` parallel instances when a deck
  or schematic is written (`MAX_INSTANCE_W`).
- **Never name a top-level `.param` `LN`** — it collides with the model cards
  and the deck dies with `Undefined parameter [swx_nrds]`.
- A bare `write` saves only the *current* plot; `set appendwrite` between
  analyses keeps both.
- `.option savecurrents` makes `save all` request device currents that do not
  exist in AC; `write` then aborts with "no writable vector found".
- Per-instance operating point: `save @m.xm1.msky130_fd_pr__nfet_01v8[gm]` —
  inner name is `m<model>` for `XM1`.
- **`meas` does not work on noise plots.** Index the vector instead:
  `index = points_per_decade * log10(fspot/fstart)`, then
  `inoise_spectrum[$&idx]`.
- ngspice noise vectors are **amplitude** densities (V/√Hz), not V²/Hz.
- **Phase margin is measured relative to the low-frequency phase**:
  `pm_deg = 180 + (ph_ugb - ph_dc)`, with `cph()` (unwrapped), not `ph()`. An
  inverting stage starts at 180°, so the naive form reported 272° for a
  common-source amp that actually had 92° — and it *passed* a `min: 60` spec.
- The container's `~/.spiceinit` already sets `ngbehavior=hsa` and
  `ng_nomodcheck`, which sky130 requires.

## Reference

Documentation is split by the question it answers, and **detail lives beside the
content it describes**. Put a change where it belongs rather than growing
`framework.md` again:

| File | Owns |
| --- | --- |
| `README.md` | the problem, the two flows, the approach, status, quick start, layout, doc index |
| `projects/README.md` | a project's files, drawing a circuit and its testbenches, the `MEAS` contract and its gotchas, every `project.yaml` key |
| `src/analog_sizing/forward/README.md` | the forward model level by level, the two calibration tiers, the loop, its outputs and API, results, limits, references |
| `src/analog_sizing/inverse/README.md` | the inverse flow: margins, search, SPICE check, re-anchoring, outputs |
| `projects/<name>/results/inverse/report.md` | generated: one run of the inverse flow — the specs, the design, how it was found, every SPICE candidate |
| `docs/framework.md` | the host ↔ container bridge, the round trip, the `analog_sizing` package and API, `asz` CLI, units, plots, portability, config, sky130 netlist rules |
| `docs/case-studies.md` | the six target case studies (silicon-proven gold standards, SKY130 and IHP SG13G2), their sources, and each one's status here |
| `src/README.md` | the source tree, module by module |
| `reproduce/README.md` | which command makes each of the paper's numbers, figures and tables; the environment it ran in; the Mosplot comparison, scalability and table-extension scripts |
| `src/wrappers/README.md` | the shell wrappers for env setup and the CLI |
| `projects/<name>/results/forward/report.md` | generated: one run of the forward flow — baseline, errors pass by pass, what calibration learned |

The previous hierarchical pipeline (stage 1 / stage 2, `gmid_scripts/`,
`primitives/`) lives on the `hierarchical-optimization-test` branch.

`src/wrappers/` was `scripts/` at the repo root. Both `setup_env` variants
resolve the repo root **two levels up** from their own location, so moving that
folder again means fixing those two lines.
