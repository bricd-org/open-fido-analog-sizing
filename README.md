# LLM-Analog-Sizing

LLM-assisted analog circuit sizing optimization.

Python runs on the host in a conda environment (`gmid`); ngspice, Xschem and the
PDKs run inside the IIC-OSIC-TOOLS docker container. The `analog_sizing` package
connects the two, and the sizing loop itself runs entirely headless.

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

Your drawings are never modified: sized copies go to their own run directory
alongside the decks, logs, measurements and a record of what changed.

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

See [docs/framework.md](docs/framework.md) for the workflow in full, how to draw
a topology and a testbench the framework can drive, portability and per-machine
overrides, the CLI reference, the Python API, and the sky130 netlist gotchas.
