# LLM-Analog-Sizing

LLM-assisted analog circuit sizing optimization.

Python runs on the host in a conda environment (`gmid`); ngspice, Xschem and the
PDKs run inside the IIC-OSIC-TOOLS docker container. The `analog_sizing` package
connects the two, and the sizing loop itself runs entirely headless.

## System overview

```mermaid
%%{init: {'theme':'base','themeVariables':{
  'background':'#ffffff','primaryColor':'#ffffff','primaryTextColor':'#000000',
  'primaryBorderColor':'#000000','lineColor':'#000000','textColor':'#000000',
  'clusterBkg':'#ffffff','clusterBorder':'#94a3b8','edgeLabelBackground':'#ffffff',
  'fontSize':'14px'}}}%%
flowchart TD
    subgraph BG[" "]
    direction TB
        TOP["<b>topologies/&lt;name&gt;/</b><br/>.sch · .sym · config.yaml"]
        CFG["<b>src/config.yaml</b><br/>which circuit · how hard to search"]
        LUT["<b>lookup_tables/*.mat</b><br/>PyGMID · read-only"]
        TBS["<b>testbenches/&lt;tb&gt;.sch</b><br/>standard · circuit-agnostic"]

        subgraph FLOW["THE FLOW — python src/run.py"]
            direction TB
            S1["<b>1 · READ</b><br/>which circuit, its specs,<br/>its design-variable map"]
            S2["<b>2 · SIZE</b><br/>derive a gm/ID sizing script,<br/>refine it against SPICE"]
            S3["<b>3 · SEARCH</b><br/>particle swarm over that script<br/><b>no simulation at all</b>"]
            S4["<b>4 · SIGN OFF</b><br/>every testbench, for real<br/>predicted beside measured"]
            S1 --> S2
            S2 -- "a script whose predictions<br/>agree with the simulator" --> S3
            S3 -- "the winning sizes" --> S4
        end

        SIM["<b>ngspice + Xschem</b><br/>IIC-OSIC-TOOLS docker container"]

        O2["<b>src/gmid_scripts/&lt;name&gt;_sizing.py</b><br/>flow/gmid_attempt_NN.md"]
        O3["<b>best_sizes.json</b><br/>flow/convergence.png<br/>flow/optimization_log.txt"]
        O4["<b>&lt;name&gt;_sized.sch</b> — open this<br/>plots/*.png<br/>flow/signoff_results.md"]

        TOP --> S1
        CFG --> S1
        LUT --> S2
        TBS -.-> SIM

        S2 <-. "sizes out, measurements back" .-> SIM
        S4 <-. "sizes out, measurements back" .-> SIM

        S2 --> O2
        S3 --> O3
        S4 --> O4
    end

    classDef input fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef stage fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    classDef nosim fill:#ccfbf1,stroke:#0f766e,stroke-width:2px,color:#000000
    classDef sim fill:#fee2e2,stroke:#b91c1c,stroke-width:1.5px,color:#000000
    classDef output fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000

    class TOP,CFG,LUT,TBS input
    class S1,S2,S4 stage
    class S3 nosim
    class SIM sim
    class O2,O3,O4 output
    style BG fill:#ffffff,stroke:#ffffff,color:#000000
    style FLOW fill:#fafafa,stroke:#94a3b8,stroke-width:1px,color:#000000
```

The colours carry meaning, and hold across all three diagrams:

| colour | means |
| --- | --- |
| **blue** | what you provide — drawn circuits, testbenches, configuration |
| **purple** | a stage of the flow |
| **teal** | the one stage that never simulates |
| **green** | what a run generates |
| **red** | the simulator, inside the docker container |
| **amber** | a guard rail on what the model is allowed to do |
| **pink** | Claude Code itself |

Stages 2 and 4 both talk to ngspice; stage 3 deliberately does not, and making
that safe is the entire job of stage 2 — which is why it gets its own colour.

Your drawings are never modified: sized copies go to their own run directory
alongside the decks, logs, measurements and a record of what changed.

### Where the LLM interacts

Claude Code is **in** the loop at two points, never beside it. Both go through
the same file protocol, so every decision is on disk afterwards.

```mermaid
%%{init: {'theme':'base','themeVariables':{
  'background':'#ffffff','primaryColor':'#ffffff','primaryTextColor':'#000000',
  'primaryBorderColor':'#000000','lineColor':'#000000','textColor':'#000000',
  'clusterBkg':'#ffffff','clusterBorder':'#94a3b8','edgeLabelBackground':'#ffffff',
  'fontSize':'14px'}}}%%
flowchart TD
    subgraph BG[" "]
    direction TB
        LLM["<b>CLAUDE CODE</b><br/>answers one brief at a time"]
        S2["<b>2 · SIZE</b><br/><b>requires</b> the model —<br/>no sizing script without one"]
        S3["<b>3 · SEARCH</b><br/>only <b>benefits</b> — a heuristic decides<br/>the same way if none answers"]
        GUARD["<b>pso.strategy guard rails</b><br/>clamp every coefficient step<br/>and every bound change"]
        A2["results/&lt;name&gt;/agent/gmid/"]
        A3["results/&lt;name&gt;/agent/strategy/"]
        J["<b>reasoning/log.md</b><br/>what was decided, on what evidence,<br/>why, and what it cost"]

        S2 -- "brief: the netlist, the specs, and<br/>how the last script disagreed" --> LLM
        LLM -- "reply: a sizing script, with its<br/>reasoning in its docstring" --> S2
        S3 -- "brief: 20 particles, none feasible,<br/>diversity 1.00, stagnation 9" --> LLM
        LLM -- "reply: coefficients, a scatter<br/>fraction, new windows — and WHY" --> GUARD
        GUARD --> S3

        S2 --> A2
        S3 --> A3
        A2 --> J
        A3 --> J
    end

    classDef llm fill:#fce7f3,stroke:#9d174d,stroke-width:2px,color:#000000
    classDef stage fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    classDef guard fill:#fef3c7,stroke:#b45309,stroke-width:1.5px,color:#000000
    classDef output fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000

    class LLM llm
    class S2,S3 stage
    class GUARD guard
    class A2,A3,J output
    style BG fill:#ffffff,stroke:#ffffff,color:#000000
```

Note the asymmetry the diagram shows: stage 2's reply goes straight back to the
stage, while stage 3's passes through the guard rails first.

**Stage 2** is the only stage that requires the model. It is given the circuit's
netlist and specifications and derives the gm/ID flow; the framework then
simulates what that flow produces and hands back the signed error on every
specification, so the next attempt corrects the *model* rather than guessing
again.

**Stage 3** only benefits from it. The swarm's telemetry goes out and steering
comes back with a reason — but `pso.strategy` clamps every coefficient step and
every bound change before it is applied, so a bad suggestion costs an iteration
rather than the run.

When a headless `claude -p` is not on PATH — the normal case when you are
already inside Claude Code — a stage writes its brief, stops, and names the file
to answer. Answer it, re-run the stage, and it resumes from persisted state.

### The two halves of the drawing

```mermaid
%%{init: {'theme':'base','themeVariables':{
  'background':'#ffffff','primaryColor':'#ffffff','primaryTextColor':'#000000',
  'primaryBorderColor':'#000000','lineColor':'#000000','textColor':'#000000',
  'clusterBkg':'#ffffff','clusterBorder':'#94a3b8','edgeLabelBackground':'#ffffff',
  'fontSize':'14px'}}}%%
flowchart LR
    subgraph BG[" "]
    direction LR
        subgraph DRAW["draw in the Xschem GUI"]
            direction TB
            T["<b>topologies/&lt;name&gt;/</b><br/>.sch · .sym · config.yaml<br/>one circuit, its biasing, its specs"]
            TB["<b>testbenches/&lt;tb&gt;.sch</b><br/>a standard measurement setup that<br/>knows nothing about any circuit"]
        end

        AUTO["<b>automate — headless</b><br/>size · connect · netlist<br/>simulate · measure<br/>check against specs · plot"]

        subgraph REVIEW["review in the Xschem GUI"]
            direction TB
            R["<b>results/&lt;name&gt;/</b><br/>&lt;name&gt;_sized.sch<br/>measurements.json · plots/*.png"]
        end

        T --> AUTO
        TB --> AUTO
        AUTO --> R
    end

    classDef user fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef auto fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    classDef output fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000

    class T,TB user
    class AUTO auto
    class R output

    style BG fill:#ffffff,stroke:#ffffff,color:#000000
    style DRAW fill:#fafafa,stroke:#94a3b8,stroke-width:1px,color:#000000
    style REVIEW fill:#fafafa,stroke:#94a3b8,stroke-width:1px,color:#000000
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

The repository works from any location on any machine — where it is checked out,
how the container shares it, and where the PDKs live are all discovered at
runtime, so a fresh clone needs no configuration. Run `asz status` to see what
was found.

## Quick start

```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup_env.ps1   # Windows
```
```bash
./scripts/setup_env.sh                                           # Linux/macOS
```
```powershell
conda activate gmid
asz status                      # repo, mount and PDK as discovered here
asz designs                     # topologies waiting in topologies/
asz devices example_ota_5t      # interface, ports, devices, specs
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

## The flow

`src/run.py` sizes a circuit from its drawing, in four stages. `src/config.yaml`
says which circuit and how hard to search; everything about the circuit itself
stays beside the circuit.

```powershell
python src/run.py status      # 1. what this run is for, and where it has got to
python src/run.py sizing      # 2. write the gm/ID script, refine it against SPICE
python src/run.py optimize    # 3. search it with a particle swarm -- no simulation
python src/run.py signoff     # 4. simulate the winner for real
python src/run.py all         # 2, 3 and 4 in order
```

**2. Size.** Claude Code reads the circuit's netlist and its specifications and
derives a gm/ID sizing script for it. The framework runs the sizes that script
produces through the real testbenches and hands back the signed difference
between predicted and measured, so the next attempt can correct the model. It
repeats until they agree. Nothing here is translated from an existing script —
`src/gmid_scripts/` holds the brief, and the scripts beside it are the loop's
output.

**3. Search.** A mixed discrete/continuous particle swarm minimises active area
over that script. No simulation: a lookup-table verdict costs a millisecond
instead of a minute, which is exactly what stage 2 bought. Claude Code steers
it — explore or exploit, scatter the swarm, narrow the space — on the swarm's
own telemetry, and every decision lands in the log with its reason.

**4. Sign off.** The optimised sizes go back into the schematic and through
every testbench. Prediction and measurement sit side by side; the simulated
column is the one that counts.

Stages 2 and 3 need an agent. When a headless `claude -p` is not reachable —
which is the normal case when you are *inside* Claude Code already — each writes
its brief to `results/<design>/agent/` and stops, naming the file to answer.
Answer it and re-run the stage: it resumes from persisted state.

## Units

Every measurement carries its unit in its own name, and testbenches report the
number already in that unit — so the ngspice log, `measurements.json`, a
`config.yaml` spec and a plot axis all show the same number.

| quantity | unit | example key |
| --- | --- | --- |
| gain, CMRR, PSRR | dB | `gain_db` |
| gain-bandwidth product | MHz | `gbw_mhz` |
| power | microwatt | `power_uw` |
| voltage noise density | nV/sqrt(Hz) | `vnoise_nv_rthz` |
| current noise density | pA/sqrt(Hz) | `inoise_pa_rthz` |
| slew rate | V/us | `sr_v_per_us` |
| active area | square microns | `area_um2` |

## Layout

| Directory | Role |
| --- | --- |
| `topologies/<name>/` | **user content** — one circuit: `.sch`, `.sym`, `config.yaml` |
| `testbenches/` | **user content** — standard measurement setups and DUT placeholder symbols |
| `results/<name>/` | generated: sized circuit, decks, logs, measurements, `plots/`, and the flow's own reports |
| `src/analog_sizing/` | the framework |
| `src/run.py` | the four-stage flow; `src/config.yaml` says which circuit and how hard to search |
| `src/gmid_scripts/` | the generation brief, and whatever stage 2 last produced |
| `src/optimizer/` | the swarm, the evaluator and the search strategy |
| `scripts/` | convenience wrappers around the CLI |
| `lookup_tables/` | **read-only** curated sweep data; the framework never writes here |
| `docs/` | documentation |

## Documentation

* **[docs/optimizer-guide.md](docs/optimizer-guide.md)** — start here to run a
  sizing job: what has to be running first, how to configure `src/config.yaml`,
  how to point the flow at a different circuit, where the LLM fits, and what a
  run leaves behind.
* [docs/framework.md](docs/framework.md) — the framework underneath: drawing a
  topology and a testbench the framework can drive, portability and per-machine
  overrides, the CLI reference, the Python API, and the sky130 netlist gotchas.
* [topologies/README.md](topologies/README.md) — every key of a circuit's
  `config.yaml`, explained.
