# LLM-Analog-Sizing

LLM-assisted analog circuit sizing optimization.

Python runs on the host in a conda environment (`gmid`); ngspice, Xschem and the
PDKs run inside the IIC-OSIC-TOOLS docker container. The `analog_sizing` package
connects the two, and the sizing loop itself runs entirely headless.

## System overview

```
        INPUTS                      THE FLOW  (src/run.py)                    OUTPUTS
  ────────────────────      ─────────────────────────────────────    ─────────────────────────

  topologies/<name>/        ┌───────────────────────────────────┐
      <name>.sch            │  1. READ                          │
      <name>.sym      ────► │     which circuit, its specs,     │
      config.yaml           │     its design-variable map       │
                            └─────────────────┬─────────────────┘
  src/config.yaml     ────►                   │
      design: <name>                          ▼
      how hard to search    ┌───────────────────────────────────┐        src/gmid_scripts/
                            │  2. SIZE                          │ ─────►   <name>_sizing.py
  lookup_tables/*.mat ────► │     derive a gm/ID sizing script  │
      PyGMID, read-only     │     and refine it against SPICE   │ ─────►  results/<name>/flow/
                            └─────────────────┬─────────────────┘           gmid_attempt_NN.md
                                              │
                                              │  a script whose predictions
                                              │  agree with the simulator
                                              ▼
                            ┌───────────────────────────────────┐        results/<name>/
                            │  3. SEARCH                        │ ─────►   best_sizes.json
                            │     particle swarm over that      │          flow/convergence.png
                            │     script — NO SIMULATION        │          flow/optimization_log.txt
                            └─────────────────┬─────────────────┘
                                              │  the winning sizes
                                              ▼
                            ┌───────────────────────────────────┐        results/<name>/
                            │  4. SIGN OFF                      │ ─────►   <name>_sized.sch  ◄ open this
                            │     every testbench, for real,    │          plots/*.png
                            │     predicted beside measured     │          flow/signoff_results.md
                            └───────────────────────────────────┘


                            stages 2 and 4 simulate — stage 3 never does,
                            which is the whole point of stage 2
                            ┌───────────────────────────────────┐
  testbenches/<tb>.sch ───► │  ngspice + Xschem                 │
      standard,             │  (IIC-OSIC-TOOLS docker container)│
      circuit-agnostic      └───────────────────────────────────┘
```

Your drawings are never modified: sized copies go to their own run directory
alongside the decks, logs, measurements and a record of what changed.

### Where the LLM interacts

Claude Code is **in** the loop at two points, never beside it. Both go through
the same file protocol, so every decision is on disk afterwards.

```
   ╭───────────────────────────── CLAUDE CODE ─────────────────────────────╮
   │                                                                       │
   │  asked: "here is the netlist, the      asked: "20 particles, none of  │
   │          specifications, and how               them feasible yet,     │
   │          your last script disagreed            diversity 1.00,        │
   │          with SPICE"                           stagnation 9 — now?"   │
   │                                                                       │
   │  gives: a gm/ID sizing script,         gives: coefficients, a scatter │
   │         with its reasoning in                 fraction, new variable  │
   │         its own docstring                     windows — and WHY       │
   │                                                                       │
   ╰────▲──────────────────┬─────────────────────▲─────────────────┬───────╯
        │ brief            │ reply               │ brief           │ reply
        │                  ▼                     │                 ▼
   ┌────┴─────────────────────────────┐    ┌─────┴────────────────────────────┐
   │  2. SIZE                         │    │  3. SEARCH                       │
   │                                  │    │                                  │
   │  NEEDS the model — there is no   │    │  only BENEFITS from it — guard   │
   │  sizing script without one       │    │  rails clamp every suggestion,   │
   │                                  │    │  and a built-in heuristic makes  │
   │                                  │    │  the same call if none answers   │
   └────────────────┬─────────────────┘    └────────────────┬─────────────────┘
                    │                                       │
                    ▼                                       ▼
        results/<name>/agent/gmid/             results/<name>/agent/strategy/
                    ╰───────────────────┬───────────────────╯
                                        ▼
                        results/<name>/reasoning/journal.md
                        what was decided, on what evidence, and why
```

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

```
  draw in the GUI              automate (no GUI)            review in the GUI
  ---------------              -----------------            -----------------
  topologies/<name>/     +
      <name>.sch           --> size, connect, netlist,  --> results/<name>/
      <name>.sym               simulate, measure,           <name>_sized.sch
      config.yaml              check against specs,         measurements.json
  testbenches/<tb>.sch   +      plot                        plots/*.png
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
