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

## Why this workflow — its advantages

What the approach buys, each with the evidence in this repository — written to
be lifted into a paper. *Hierarchical* below means flows that build a model from
a library of primitives with symbolic equations and propagate ranges top-down;
*SPICE-in-the-loop* means optimisers (PSO, GA, Bayesian) that simulate every
candidate; *black-box surrogates* means neural networks or Gaussian processes
fitted to SPICE samples.

1. **Topology-agnostic: the model is built from the netlist.** No primitive
   library, no symbolic templates, no per-circuit equations. The forward model
   reads the testbench decks SPICE runs and solves them as they are — a 5-transistor
   OTA, a 23-transistor fully differential FDDA with common-mode feedback, an LDO
   whose benches hold four copies of the circuit at once — with *no
   circuit-specific code*: a new circuit needs its drawing and a `design:` section.
2. **Exact network, calibrated devices.** The only approximation is the device:
   the gm/ID lookup tables in place of BSIM. Everything above it — KCL, the
   small-signal network, every pole and zero, the noise transfer of every
   source — is solved exactly (MNA), not reduced to dominant-pole or symbolic
   forms. So errors arise where they can be measured and corrected: at the
   transistor (tier 1: SPICE's own W/L bins) and at the metric (tier 2).
3. **Measured like SPICE measures.** Each testbench's `.control` code — its
   `let`, `meas` and `echo` lines — is executed on the model. Phase margin
   relative to the low-frequency phase, a differential gain `v(OP) - v(ON)`,
   a regulation figure across four circuit copies: model and SPICE cannot
   disagree about what a metric *means*.
4. **Sizing in the gm/ID domain, realisable by construction.** A design point is
   a gm/ID and an L per matched group plus the bias currents (or node voltages);
   the solver returns every width, every bias-source value and every node voltage
   at once, with exact VDS and body effect — Jespers and Murmann's iteration,
   done to convergence for any topology. Saturation and width limits are checked
   on the solved point, not assumed through propagated ranges.
5. **Accuracy you can quote, measured honestly.** Calibration scores every pass
   on *fresh* SPICE points before fitting on them, and stops at a per-metric
   tolerance. 5T OTA after 88 SPICE points: gain 0.15 dB, GBW 0.8 %, phase
   margin 0.90°, current 0.6 %, noise 1.7 % (p90). FDDA after 150: 0.31 dB,
   1.2 %, 0.58°, 0.4 % power, 2.9 % noise — where the bare tables missed
   the operating point of most designs (70 dB off in gain).
6. **Known error becomes design margin — first-time-right in SPICE.** The
   inverse search designs each spec inside by the surrogate's measured error,
   then checks a handful of distinct candidates in SPICE and re-anchors on a
   miss (output space mapping). Over three test campaigns — 80 spec sets on the
   [5T OTA](projects/5t-ota/results/campaign/report.md),
   [FDDA](projects/fdda-ina/results/campaign/report.md) and
   [LDO](projects/ldo/results/campaign/report.md), from low power to high speed,
   low noise, tight regulation, minimum area and output windows — **69 of the 70
   achievable sets were met in SPICE in the first round, with about 4 SPICE
   simulations each**. The one miss was a spec the model cannot see (an LDO
   load-step undershoot); adding a loop bandwidth the search can see met it.
7. **The surrogate stays accurate where the search drives it.** Optimal designs
   sit on active constraints, the edges of the feasible region where a fitted
   model is usually weakest. At the 132 designs the 5T OTA campaign sent to SPICE
   the surrogate's p90 error was *at or below* its error on random points for
   every metric (gain 0.22 dB, GBW 1.8 %, phase margin 0.51°, noise 2.2 %); on the
   FDDA it stayed inside every tolerance — because it is physics, not
   interpolation. Where the forward flow had *not* converged (three LDO metrics)
   the campaign showed it — their error grew at the edges, so the calibration's
   own verdict predicts where the surrogate can be trusted — and showed the fix
   working: rebuilt with tolerances that match how their error behaves, their
   error at the checked designs fell by up to 2.5× (line regulation).
8. **Simulate once, size many times.** The calibration set is paid once per
   topology; every spec set after that costs a surrogate search (~150 designs a
   second for the 5T OTA, ~20 for the 23-transistor FDDA, on one CPU core) and a
   few SPICE runs. 80 spec sets over three circuits took 317 SPICE simulations
   in all, against thousands per spec set for SPICE-in-the-loop optimisation,
   and against the thousands of samples a black-box surrogate needs before its
   first answer.
9. **It says when a spec is out of reach — and why.** All ten impossible
   campaign cases were flagged by the surrogate before any SPICE run said so.
   On the FDDA the search mapped the whole design space and showed that
   ~320 nV/√Hz is its noise floor at any power (the study's spec: 250): a
   longer input pair would raise its VSG past the tail's headroom at a 0.9 V
   common mode — a design insight, not a failed optimisation.
10. **Close to optimal.** Each generated campaign case was built from a
    realisable design, whose objective bounds the best answer: the search beat or
    matched that bound in all 44 generated cases, confirmed in SPICE.
11. **Transparent at every level.** Every design comes with every transistor's
    gm/ID, current and terminal voltages; every pass with a report of what each
    calibration tier bought; every project with a generated README showing its
    circuit, baseline and what its surrogate is made of. Nothing is a black box
    to the designer.
12. **Reproducible and portable.** One folder per circuit; headless from drawing
    to sized schematic; the PDK and simulators in a pinned container; every
    figure and report regenerated from saved results.

**Limits, stated as plainly.** The tables hold one temperature and one corner,
so temperature coefficients and corner sign-off are out of reach until tables
are generated for them. Specs that only mismatch makes finite (CMRR, PSRR of a
symmetric circuit, offset) and transient ones (slew rate, load-step response)
are checked in SPICE only — the search cannot steer them, as the LDO's
undershoot showed — until mismatch and transient analyses join the model.
Lengths are restricted to the tables' own.

## Status

| Flow | State |
| --- | --- |
| Simulation framework (`asz run`, `asz plot`) | working; `asz run 5t-ota` is the regression anchor |
| Forward flow (`asz forward`) | converges on three projects — 5T OTA at pass 2 (gain 0.15 dB, GBW 0.8 %, PM 0.90°, current 0.6 %, Vout 1 mV, noise 1.7 % p90 on fresh points), the 23-transistor FDDA at pass 3 (gain 0.31 dB, GBW 1.2 %, PM 0.58°, power 0.4 %, noise 2.9 %); the LDO has 10 of 11 metrics inside tolerance (line regulation not: ~7 % against 5 %); see each project's `results/forward/report.md` |
| Inverse flow (`asz inverse`) | working on all four projects: searches the surrogate, checks the best designs in SPICE, writes the sized schematic — see each project's `results/inverse/report.md` and [the method](src/analog_sizing/inverse/README.md). The FDDA meets every spec but noise (357 against ≤ 250 nV/√Hz; the study's design: 777) and misses PM by 1.1°; its search shows ~320 nV/√Hz is this design space's floor. The LDO meets every modelled spec at 3.4 µA quiescent current; its SPICE-only load-step undershoot misses (8.7 against ≤ 5 mV) — met at 13.2 µA once a loop bandwidth stands in for it |
| Test campaign (`asz campaign`) | 80 spec sets over three circuits, each on its one surrogate: 66 of 70 achievable met in SPICE in the first round (~4 SPICE runs each), all 10 impossible flagged — [5T OTA](projects/5t-ota/results/campaign/report.md) 27/30 (the misses: phase margin at 40–134 MHz GBW, where the surrogate over-predicts it), [FDDA](projects/fdda-ina/results/campaign/report.md) 20/20, [LDO](projects/ldo/results/campaign/report.md) 19/20 (the miss: a SPICE-only load-step spec) |

## Quick start

```bash
./src/wrappers/setup_env.sh          # one-time: install into the gmid conda env, run asz doctor
```
```bash
conda activate gmid
asz doctor                           # nine end-to-end checks
asz projects                         # the projects, and which have a forward model
asz run 5t-ota                       # simulate the drawn circuit on its testbenches
asz forward 5t-ota                   # build and calibrate its forward model (~30 min)
asz inverse 5t-ota                   # size it for its specs, confirmed in SPICE (~3 min)
```

```python
from analog_sizing.forward import load_surrogate

s = load_surrogate("5t-ota")
ev = s.predict({"pair.gm_id": [16], "load.gm_id": [9], "tail.gm_id": [14],
                "pair.L": [0.5], "load.L": [0.5], "tail.L": [0.5], "I_tail": [20e-6]})
ev.metrics, ev.sizes                 # calibrated metrics, and the W/L/V1 that realise them
```

## Layout

```
projects/                  one folder per circuit — start here
    README.md              a project's files, drawing rules, every project.yaml key
    5t-ota/                5-transistor OTA
        project.yaml       interface, conditions, design variables, tolerances, specs
        topology/          ota_5t.sch, ota_5t.sym — the circuit
        testbenches/       diso_amp_AC/OP/NOISE.sch, dut_amp.sym — its measurements
        results/sim/       asz run / plot output
        results/forward/   asz forward output: surrogate.json, report.md, plots/
        results/inverse/   asz inverse output: the sized schematic, design.json, report.md
    cs-amp/                common-source stage, same structure
    fdda-ina/              FDDA + CMFB of an instrumentation amplifier (23 transistors),
        source/            imported from a published study: its netlist, and the script that drew it
    ldo/                   PMOS low-dropout regulator, 1.8 V -> 1.2 V at 0-10 mA (drawn by source/)
    bgr/                   proposal: a low-voltage bandgap reference -- topology and DESIGN.md, not simulated
src/
    analog_sizing/         the package: the simulation framework (host ↔ container)
        forward/           the forward flow — model, calibration, report
        inverse/           the inverse flow — search, SPICE check, report
    wrappers/              environment setup and asz wrappers
lookup_tables/             read-only gm/ID tables (sky130), generated by ngspice
docs/framework.md          the simulation framework in depth
reproduce/                 the paper's results: the re-run script, the Mosplot comparison, scalability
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
| [docs/case-studies.md](docs/case-studies.md) | the six target case studies — silicon-proven TinyTapeout and IHP designs on two PDKs — and where each stands |
| [src/README.md](src/README.md) | the source tree, module by module |
| [src/wrappers/README.md](src/wrappers/README.md) | the environment wrappers |
| [reproduce/README.md](reproduce/README.md) | reproducing the paper: which command makes each number, figure and table |

## License

See [LICENSE](LICENSE).
