# Open-FIDO-Analog-Sizing

From a drawn analog circuit to transistor sizes that meet a specification —
through a calibrated analytical model rather than SPICE in the loop.

## The problem

Sizing an analog circuit means choosing every transistor's width and length, and
every bias, so that the circuit meets its specs — gain, bandwidth, phase margin,
noise, power. SPICE answers the *forward* question (these sizes give this
performance) accurately but slowly. Design needs the *inverse* (this performance
needs these sizes), and searching for it with SPICE in the loop costs thousands of
simulations per design.

Hand analysis is fast but unreliable: textbook equations routinely miss SPICE by
degrees of phase margin and dB of gain in modern processes. The method this
repository follows (Murmann, *ISSCC 2026 Circuit Insights*; [ISCAS 2024](https://doi.org/10.1109/ISCAS58744.2024.10558027))
splits the work in two:

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":300}}}%%
flowchart TB
    subgraph PAGE[" "]
    direction TB
        T["`**the topology** — drawn in Xschem, not sized for specs
projects/&lt;name&gt;/topology · testbenches · project.yaml`"]
        F["`**1 · forward flow — baselining** (asz forward)
an analytical model of the circuit from gm/ID lookup tables,
calibrated against SPICE pass by pass until it agrees`"]
        M["`**the calibrated surrogate**
gm/ID-domain design point → sizes + metrics, in milliseconds`"]
        I["`**2 · inverse flow — sizing for specs** (asz inverse)
specs in, sizes out: search the surrogate, not SPICE`"]
        V["`**SPICE** — confirms the sized circuit`"]
        T --> F --> M --> I --> V
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef input fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000
    classDef work fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef cont fill:#fef3c7,stroke:#b45309,stroke-width:1.5px,color:#000000
    classDef out fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    class T input
    class F,I work
    class M out
    class V cont
```

1. **Forward — baselining.** Find a model that describes the circuit's key
   metrics with reasonable accuracy, and *calibrate* it: compare it with SPICE,
   correct it, repeat until the error is inside a tolerance. No specs are needed
   yet — the result is a surrogate of the topology.
2. **Inverse — sizing for specs.** Given the specs, search the surrogate for the
   sizes that meet them, and confirm only the answer in SPICE.

## The approach

![The workflow: the analytical model and its calibration (forward), search on the surrogate (inverse), sign-off in ngspice](docs/figures/fig2_sizing_flow.png)

*Fig. 3 of the manuscript, from [`docs/figures/fig2_sizing_flow.tex`](docs/figures/fig2_sizing_flow.tex)
([PDF](docs/figures/fig2_sizing_flow.pdf); `docs/figures/build.sh`); its Fig. 2, the overview, is
[`docs/figures/fig1_framework.tex`](docs/figures/fig1_framework.tex). The sized netlists (W, L, nf, m) are
what a layout generator takes, e.g. [bricd-org/llm-automated-layout](https://github.com/bricd-org/llm-automated-layout);
layout is not part of this flow. The forward flow in more detail:*

![The forward flow at a glance: end to end, inside the model, inside one pass](docs/figures/forward-workflow.png)

**The forward model is built from the netlist, not written by hand.** It reads the
same testbench decks SPICE simulates, replaces each transistor with the gm/ID
lookup tables (Jespers & Murmann), and solves the circuit level by level:

| Level | What it is |
| --- | --- |
| 0 · device | the lookup tables: every transistor quantity as a ratio to its drain current — shifted to each transistor's own width by a one-time SPICE characterization of the PDK's W/L bins |
| 1 · bias | the DC operating point, solved in the gm/ID domain: one gm/ID and L per matched group and the bias currents in; widths, bias voltages and node voltages out |
| 2 · small signal | every transistor's gm, gds, capacitances and noise at that point; the network's AC and noise response |
| 3 · metrics | each testbench's own measurements, reproduced exactly |
| 4 · calibration | space mapping against SPICE: tier 1 is the width characterization above (measured once); tier 2 a per-metric residual, refitted after every pass |

Calibration stops once every metric's error **on fresh points the surrogate has
never seen** is inside its tolerance. Because nothing is topology-specific, a new
circuit needs only its drawing and a `design:` section in its `project.yaml`.

Method, references and results: [src/analog_sizing/forward/README.md](src/analog_sizing/forward/README.md).

## Why this workflow

What the approach buys, each with the evidence in this repository.

1. **The model is built from the netlist.** No primitive library, no symbolic
   templates, no per-circuit equations. The forward model reads the testbench decks
   SPICE runs and solves them as they are: a 5-transistor OTA, a 23-transistor fully
   differential FDDA with common-mode feedback, a 62-transistor op-amp with its bias
   generator, all with no circuit-specific code. A new circuit needs its drawing and a
   `design:` section.
2. **Exact network, calibrated devices.** The only approximation is the device: the
   gm/ID lookup tables in place of BSIM. Everything above it (KCL, the small-signal
   network, every pole and zero, the noise transfer of every source) is solved exactly
   (MNA). So errors arise where they can be measured and corrected: at the transistor
   (tier 1: SPICE's own W/L bins) and at the metric (tier 2).
3. **Measured like SPICE measures.** Each testbench's `.control` code (its `let`,
   `meas` and `echo` lines) is executed on the model. Phase margin relative to the
   low-frequency phase, a differential gain `v(OP) - v(ON)`, a regulation figure
   across four circuit copies: model and SPICE cannot disagree about what a metric
   *means*.
4. **Sizing in the gm/ID domain, realisable by construction.** A design point is a
   gm/ID and an L per matched group plus the bias currents (or node voltages). The
   solver returns every width, every bias-source value and every node voltage at once,
   with exact VDS and body effect. Saturation and width limits are checked on the
   solved point, not assumed through propagated ranges.
5. **A generic start.** The design variables are ranged by the PDK's limits, not around a
   known good design. After each calibration pass the flow searches the
   specs on the model so far, and the next pass samples only the region around the best
   design (*zoom*), so the SPICE points go where the answer is.
6. **Accuracy measured on points the model has not seen.** Calibration scores every pass
   on fresh SPICE points before fitting on them. In its last region, the 5T OTA's model
   (112 SPICE points) has p90 errors of 0.05 dB in gain, 2.0 % in GBW, 0.86° in phase
   margin and 1.6 % in noise. The larger circuits do not reach every tolerance, and
   [their reports](src/analog_sizing/forward/README.md#measured) say which metrics are
   left outside.
7. **Known error becomes design margin.** The inverse search designs each spec inside by
   the model's measured error, checks a few distinct candidates in SPICE, and widens the
   margin of any spec they miss.
8. **Simulate once, size many times.** The calibration is paid once per topology. Two
   campaigns put 61 spec sets on two models, the
   [5T OTA's](projects/5t-ota-zoom/results/campaign/report.md) and the
   [FDDA's](projects/fdda-ina-zoom/results/campaign/report.md): 46 of the 55 achievable
   sets were met in SPICE, 42 of them in the first round, with 264 SPICE designs in all.
   The nine misses are 5T OTA sets that ask for low noise or high gain, far from the
   region its calibration zoomed into; there the model over-predicts the phase margin,
   and such a set needs a zoom of its own.
9. **It says when a spec is out of reach.** All six impossible sets of the campaigns were
   flagged on the model.
10. **Transparent at every level.** Every design comes with every transistor's gm/ID,
    current and terminal voltages, and every pass with a report of what each calibration
    tier bought.
11. **Reproducible.** One folder per circuit, headless from drawing to sized schematic;
    the PDK and simulators in a pinned container; a seeded search; every figure
    regenerated from saved results.

**Limits.** Temperature enters through DC sweeps only, and the small-signal ratios stay
at 27 °C. Process corners (tt, ss, ff) are covered where a project lists them. The model
is symmetric, like a nominal SPICE run, so specs that only mismatch makes finite (CMRR,
offset) are checked in SPICE only, and transient ones (slew rate, load steps) are
learned from SPICE or checked there. A single spec set on a small circuit can cost fewer
simulations with an optimizer that runs SPICE directly
([the comparison](reproduce/baselines/summary.md)).

## Results

The circuits of the paper. Every inverse design meets all its specs in SPICE at the
nominal corner (B1 and B5 also at tt, ss and ff, in their `-corners` projects; CS5 at all
three). Layout is not included.

| Paper | Project | Circuit | MOS | SPICE points | Minimised | This work | Taped out |
| --- | --- | --- | ---: | ---: | --- | ---: | ---: |
| B1 | [5t-ota-zoom](projects/5t-ota-zoom/results/inverse/report.md) | 5T OTA | 5 | 112 | power (µW) | 20.1 | |
| | [5t-ota-corners-zoom](projects/5t-ota-corners-zoom/results/inverse/report.md) | the same, tt/ss/ff | 5 | 208 | power at tt (µW) | 23.6 | |
| B2 | [opamp2-zoom](projects/opamp2-zoom/results/inverse/report.md) | two-stage op-amp | 8 | 270 | power (µW) | 38.3 | |
| B3 | [ldo-zoom](projects/ldo-zoom/results/inverse/report.md) | LDO | 9 | 270 | quiescent current (µA) | 22.7 | |
| B4 | [foldcasc-zoom](projects/foldcasc-zoom/results/inverse/report.md) | folded-cascode amplifier | 20 | 270 | power (µW) | 543.2 | |
| B5 | [fdda-ina-zoom](projects/fdda-ina-zoom/results/inverse/report.md) | FDDA with CMFB | 23 | 270 | power (µW) | 14.4 | |
| | [fdda-ina-corners-zoom](projects/fdda-ina-corners-zoom/results/inverse/report.md) | the same, tt/ss/ff | 23 | 270 | power at tt (µW) | 15.3 | |
| CS1 | [ota-tt08-zoom](projects/ota-tt08-zoom/results/inverse/report.md) | two-stage OTA | 8 | 270 | power (µW) | 55.1 | 197.0 |
| CS2 | [ldo-tt08-zoom](projects/ldo-tt08-zoom/results/inverse/report.md) | LDO | 12 | 270 | gate area (µm²) | 61.9 | 1400 |
| CS3 | [vthref-tt08-zoom](projects/vthref-tt08-zoom/results/inverse/report.md) | Vth current reference | 14 | 60 | gate area (µm²) | 339 | 3050 |
| CS4 | [bgr-tt08-zoom](projects/bgr-tt08-zoom/results/inverse/report.md) | bandgap | 13 | 180 | curvature (mV) | 2.79 | 7.41 |
| CS5 | [fdota-mmwave-zoom](projects/fdota-mmwave-zoom/results/inverse/report.md) | folded-cascode OTA | 37 | 270 | power (µW) | 104.2 | 209.9 |
| CS6 | [opamp3-ttsky25a-zoom](projects/opamp3-ttsky25a-zoom/results/inverse/report.md) | three-stage op-amp | 62 | 270 | power (µW) | 924.9 | 1000.5 |

B2–B4 adapt three benchmark circuits of Park et al. (arXiv 2611.25908) to SKY130.

## Quick start

```bash
./src/wrappers/setup_env.sh          # one-time: install into the gmid conda env, run asz doctor
```
```bash
conda activate gmid
asz doctor                           # nine end-to-end checks
asz projects                         # the projects, and which have a forward model
asz run 5t-ota-zoom                  # simulate the drawn circuit on its testbenches
asz forward 5t-ota-zoom              # build and calibrate its forward model (~12 min)
asz inverse 5t-ota-zoom              # size it for its specs, confirmed in SPICE (~1 min)
```

```python
from analog_sizing.forward import load_surrogate

s = load_surrogate("5t-ota-zoom")
ev = s.predict({"pair.gm_id": [23], "load.gm_id": [11], "tail.gm_id": [20],
                "pair.L": [0.4], "load.L": [0.5], "tail.L": [0.18], "I_tail": [12e-6]})
ev.metrics, ev.sizes                 # calibrated metrics, and the W/L/V1 that realise them
```

## Layout

```
projects/                  one folder per circuit — start here
    README.md              a project's files, drawing rules, every project.yaml key
    5t-ota-zoom/           5-transistor OTA
        project.yaml       interface, conditions, design variables, tolerances, specs
        topology/          ota_5t.sch, ota_5t.sym — the circuit
        testbenches/       diso_amp_AC/OP/NOISE.sch, dut_amp.sym — its measurements
        results/sim/       asz run / plot output
        results/forward/   asz forward output: surrogate.json, report.md, plots/
        results/inverse/   asz inverse output: the sized schematic, design.json, report.md
        results/campaign/  asz campaign output: many spec sets on the one model
    ...                    one per circuit of the table above; source/ holds an imported
                           circuit's original drawings and licence, and the script that drew it
src/
    analog_sizing/         the package: the simulation framework (host ↔ container)
        forward/           the forward flow — model, calibration, report
        inverse/           the inverse flow — search, SPICE check, report
    wrappers/              environment setup and asz wrappers
lookup_tables/             read-only gm/ID tables (sky130), generated by ngspice
docs/framework.md          the simulation framework in depth
docs/figures/              the paper's figures and the scripts that draw them
reproduce/                 the paper's results: the re-run script, the comparisons, PVT, the seeds
config.toml                machine-neutral settings; overrides in config.local.toml
```

## How it runs

Python runs on the host in a conda environment (`gmid`); ngspice, Xschem and the
PDK run inside the IIC-OSIC-TOOLS docker container. Where the repository is, how
the container shares it and where the PDK lives are discovered at runtime, so a
fresh clone needs no configuration (`asz status` shows what was found).

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":300}}}%%
flowchart LR
    subgraph PAGE[" "]
    direction LR
        subgraph HOST["host — conda env (gmid)"]
        direction TB
            PY["`**analog_sizing**
forward model · Design · Ngspice · Xschem`"]
            REPO["`**the repository**
wherever it is checked out`"]
        end
        subgraph CONT["IIC-OSIC-TOOLS container"]
        direction TB
            TOOLS["`**ngspice · xschem**
$PDK_ROOT/sky130A`"]
            MNT["`**the same files**
wherever they are mounted`"]
        end
        PY -->|"docker exec"| TOOLS
        REPO -->|"bind mount"| MNT
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef host fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef cont fill:#fef3c7,stroke:#b45309,stroke-width:1.5px,color:#000000
    class PY,REPO host
    class TOOLS,MNT cont
```

The forward model itself runs entirely on the host — the container is needed only
to build it (netlisting) and for the SPICE runs that calibrate it.

## Documentation

| Document | Covers |
| --- | --- |
| [projects/README.md](projects/README.md) | a project's files, drawing a circuit and its testbenches, every `project.yaml` key |
| [src/analog_sizing/forward/README.md](src/analog_sizing/forward/README.md) | the forward model level by level, calibration, the loop, results, references |
| [src/analog_sizing/inverse/README.md](src/analog_sizing/inverse/README.md) | the inverse flow: margins, the search, the SPICE check and re-anchoring, outputs |
| [docs/framework.md](docs/framework.md) | the host ↔ container bridge, the `analog_sizing` API, the `asz` CLI, units, sky130 netlist rules |
| [src/README.md](src/README.md) | the source tree, module by module |
| [src/wrappers/README.md](src/wrappers/README.md) | the environment wrappers |
| [reproduce/README.md](reproduce/README.md) | reproducing the paper: which command makes each number, figure and table |

## License

See [LICENSE](LICENSE).
