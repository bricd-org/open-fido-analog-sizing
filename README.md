# LLM-Analog-Sizing

LLM-assisted analog circuit sizing optimization.

You draw a circuit in Xschem. The framework sizes it, connects it to standard
testbenches, simulates it, measures it, checks it against your specifications and
plots the result — headless, from the command line or from Python.

Python runs on the host in a conda environment (`gmid`); ngspice, Xschem and the
PDKs run inside the IIC-OSIC-TOOLS docker container. The `analog_sizing` package
connects the two.

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":300}}}%%
flowchart LR
    subgraph PAGE[" "]
    direction LR
        subgraph HOST["host — conda env (gmid)"]
        direction TB
            PY["`**analog_sizing**
Design · Ngspice · Xschem`"]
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

The repository works from any location on any machine — where it is checked out,
how the container shares it, and where the PDKs live are all discovered at
runtime, so a fresh clone needs no configuration. Run `asz status` to see what
was found.

## The flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":300}}}%%
flowchart TB
    subgraph PAGE[" "]
    direction TB
        subgraph DRAW["1 · draw in the Xschem GUI"]
            TOPO["`**topologies/&lt;name&gt;/**
&lt;name&gt;.sch · &lt;name&gt;.sym · config.yaml`"]
            TBS["`**testbenches/&lt;tb&gt;.sch**
standard, circuit-agnostic`"]
        end
        A0["`**2 · automate** — headless, no GUI`"]
        A1["`size · connect · netlist`"]
        A2["`simulate · measure`"]
        A3["`check against specs · plot`"]
        R0["`**3 · review in the Xschem GUI**
results/&lt;name&gt;/ — &lt;name&gt;_sized.sch
measurements.json · plots/*.png`"]
        TOPO --> A0
        TBS --> A0
        A0 --> A1 --> A2 --> A3 --> R0
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef input fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000
    classDef work fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef out fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    class TOPO,TBS input
    class A0,A1,A2,A3 work
    class R0 out
```

A **topology** is the circuit as you would hand it to a colleague: its devices,
its default sizes and its own biasing. Only signal I/O and supply rails come out
as ports. A **testbench** is a standard measurement setup that knows nothing
about any particular circuit — it supplies the stimulus, the rails and the load.
The framework binds the two at netlist time using the port map in `config.yaml`,
so one circuit can be measured by every applicable testbench and one testbench
serves every circuit.

Because biasing lives in the circuit, a bias source is tunable exactly like a
device size: a sizing config names `INSTANCE.PARAM` targets, so the loop searches
the operating point alongside the geometry and the value drawn in the `.sch` is
only a default.

Your drawings are never modified: sized copies go to their own run directory
alongside the decks, logs, measurements and a record of what changed.

## Quick start

```powershell
powershell -ExecutionPolicy Bypass -File src\wrappers\setup_env.ps1   # Windows
```
```bash
./src/wrappers/setup_env.sh                                           # Linux/macOS
```
```powershell
conda activate gmid
asz status                      # repo, mount and PDK as discovered here
asz doctor                      # nine end-to-end checks
asz designs                     # topologies waiting in topologies/
asz devices example_ota_5t      # interface, ports, devices, bias, specs
asz run example_ota_5t          # connect to its testbenches and simulate
asz plot example_ota_5t         # simulate and write annotated plots
asz open example_ota_5t         # look at the sized circuit in Xschem
```

```python
from analog_sizing import Design

d = Design("example_ota_5t")
d.set_sizes({"M1": {"W": 16, "L": 0.5}, "M2": {"W": 16, "L": 0.5}})
m = d.measure()                 # {'gain_db': 35.6, 'gbw_mhz': 49.5, ...}
if d.meets_specs():
    sized = d.save()            # results/example_ota_5t/example_ota_5t_sized.sch
    pngs = d.plot()             # results/example_ota_5t/plots/*.png
```

Two scripts are the whole search end to end. Both take a sizing config, so the
same code sizes any topology:

```powershell
python src/example_sizing_loop.py                         # example_ota_5t
python src/example_plot_best.py

python src/example_sizing_loop.py src/cs_amp_sizing.yaml  # cs_amp
python src/example_plot_best.py src/cs_amp_sizing.yaml
```

Stage 1 builds a hierarchy of small-signal models over a circuit and derives its
equations. It runs by fixed Python rules, or with Claude deciding the steps that
need judgment: finding the circuit's primitives (step 1) and grouping them into
amplifiers (step 3). Claude runs through the Claude Code CLI on its own login, so
no API key is needed; `unset ANTHROPIC_API_KEY` first, or Claude Code uses that
instead. Stage 1 also needs SymPy and
[SymMNA](https://github.com/Tiburonboy/SymMNA) in the `gmid` environment:

```bash
python src/stage1_hierarchy/stage1-run.py 5t-ota            # Python rules, all six steps
python src/stage1_hierarchy/stage1-run.py 5t-ota --agent    # an agent does steps 1 to 3
python src/stage1_hierarchy/hierarchy-agent.py 5t-ota       # the agent alone, steps 1 to 3
```

The agent's report, with how pure Python compares, is in
`results/<design>/agent/report.json`.
[src/stage1_hierarchy/README.md](src/stage1_hierarchy/README.md) has the steps,
the agent and its options.

**New here? Read [docs/workflow.md](docs/workflow.md)** — the same flow, step by
step, with pointers into the detail for each stage.

## Units

Every measurement carries its unit in its own name, and testbenches report the
number already in that unit — so the ngspice log, `measurements.json`, a
`config.yaml` spec and a plot axis all show the same number. Nothing is rescaled
anywhere.

| quantity | unit | example key |
| --- | --- | --- |
| gain, CMRR, PSRR | dB | `gain_db` |
| gain-bandwidth product | MHz | `gbw_mhz` |
| power | microwatt | `power_uw` |
| voltage noise density | nV/sqrt(Hz) | `vnoise_nv_rthz` |
| current noise density | pA/sqrt(Hz) | `inoise_pa_rthz` |

## Layout

| Directory | Role |
| --- | --- |
| `topologies/<name>/` | **user content** — one circuit: `.sch`, `.sym`, `config.yaml` |
| `testbenches/` | **user content** — standard measurement setups and DUT placeholder symbols |
| `results/<name>/` | generated: sized circuit, decks, logs, measurements, `plots/` |
| `src/analog_sizing/` | the framework package |
| `src/example_sizing_loop.py` | the sizing loop; `*_sizing.yaml` holds what to sweep |
| `src/run.py` | samples the gm/ID feasible region and checks the estimates against ngspice; `config.yaml` holds its parameters |
| `src/example_plot_best.py` | re-simulates the chosen design and plots the measurements |
| `src/wrappers/` | shell wrappers: one-time env setup, and `asz` without activating |
| `src/stage1_hierarchy/` | stage 1: a hierarchy of small-signal models over a circuit's primitives, its equations, the gain, GBW and PM equations of its amplifiers, and their check in ngspice |
| `primitives/` | the primitive library — each primitive's circuit and abstract model, filed by role — and the transistor and amplifier small-signal templates |
| `gmid_scripts/` | gm/ID screening: reads the lookup tables, narrows the search space before any simulation |
| `lookup_tables/` | **read-only** curated sweep data; the framework never writes here |
| `docs/` | documentation |

Files and folders named `example_*` are the shipped demonstration — a
5-transistor OTA, its testbenches and the scripts that size it. Copy one as the
starting point for a real design.

## Documentation

| Document | Covers |
| --- | --- |
| [docs/workflow.md](docs/workflow.md) | **start here** — setup, draw, configure, run, review, search |
| [docs/framework.md](docs/framework.md) | the host ↔ container bridge, the round trip, the Python package, the CLI, units, portability, sky130 netlist rules |
| [topologies/README.md](topologies/README.md) | drawing a circuit, its symbol, and every `config.yaml` key |
| [testbenches/README.md](testbenches/README.md) | drawing a measurement setup, the DUT placeholder, the `MEAS` contract |
| [results/README.md](results/README.md) | what a run produces and what git tracks |
| [src/README.md](src/README.md) | the package source, writing a sizing config, and checking the gm/ID estimates |
| [gmid_scripts/README.md](gmid_scripts/README.md) | gm/ID screening: the spec floors, reading the tables with PyGMID, and the feasible ranges it returns |
| [src/wrappers/README.md](src/wrappers/README.md) | the environment wrappers |
| [src/stage1_hierarchy/README.md](src/stage1_hierarchy/README.md) | stage 1: building the hierarchy, deriving each block's equations and each amplifier's gain, GBW and PM, and verifying them |

## License

See [LICENSE](LICENSE).
