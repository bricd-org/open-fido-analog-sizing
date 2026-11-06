# LLM-Analog-Sizing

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

## Status

| Flow | State |
| --- | --- |
| Simulation framework (`asz run`, `asz plot`) | working; `asz run 5t-ota` is the regression anchor |
| Forward flow (`asz forward`) | converges on three projects — 5T OTA at pass 4 (gain 0.28 dB, GBW 2.5 %, PM 0.76°, current 0.8 %, Vout 2 mV, noise 2.4 % p90 on fresh points), the 23-transistor FDDA at pass 1 (gain 0.28 dB, GBW 1.0 %, PM 0.74°, power 0.4 %, noise 2.0 %); the LDO has 8 of 11 metrics inside tolerance (dropout, line regulation and PSRR not, after 5 passes); see each project's `results/forward/report.md` |
| Inverse flow (`asz inverse`) | working on all four projects: searches the surrogate, checks the best designs in SPICE, writes the sized schematic — see each project's `results/inverse/report.md` and [the method](src/analog_sizing/inverse/README.md). The FDDA meets every spec but noise (357 against ≤ 250 nV/√Hz; the study's design: 777) and misses PM by 1.1°; its search shows ~320 nV/√Hz is this design space's floor. The LDO meets every modelled spec at 5.4 µA quiescent current; its SPICE-only load-step undershoot misses (6.5 against ≤ 5 mV) |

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
src/
    analog_sizing/         the package: the simulation framework (host ↔ container)
        forward/           the forward flow — model, calibration, report
        inverse/           the inverse flow — search, SPICE check, report
    wrappers/              environment setup and asz wrappers
lookup_tables/             read-only gm/ID tables (sky130), generated by ngspice
docs/framework.md          the simulation framework in depth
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

## License

See [LICENSE](LICENSE).
