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
      config.yaml              check against specs          measurements.json
  testbenches/<tb>.sch   +
```

A **topology** is the circuit alone — ports, devices, default sizes. A
**testbench** is a standard measurement setup that knows nothing about any
particular circuit. The framework binds the two at netlist time using the port
map in `config.yaml`, so one circuit can be measured by every applicable
testbench and one testbench serves every circuit.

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
asz open example_ota_5t         # look at the sized circuit in Xschem
```

```python
from analog_sizing import Design

d = Design("example_ota_5t")
d.set_sizes({"M1": {"W": 16, "L": 0.5}, "M2": {"W": 16, "L": 0.5}})
m = d.measure()                 # {'gain_db': 35.6, 'gbw_hz': 4.9e7, ...}
if d.meets_specs():
    sized = d.save()            # results/example_ota_5t/example_ota_5t_sized.sch
```

`src/example_sizing_loop.py` is the whole flow end to end.

## Layout

| Directory | Role |
| --- | --- |
| `topologies/<name>/` | **user content** — one circuit: `.sch`, `.sym`, `config.yaml` |
| `testbenches/` | **user content** — standard measurement setups and DUT placeholder symbols |
| `results/<name>/` | generated: sized circuit, decks, logs, measurements |
| `src/analog_sizing/` | the framework |
| `src/example_sizing_loop.py` | the worked example sizing script (`.yaml` holds its tunables) |
| `scripts/` | convenience wrappers around the CLI |
| `lookup_tables/` | **read-only** curated sweep data; the framework never writes here |
| `docs/` | documentation |

See [docs/framework.md](docs/framework.md) for the workflow in full, how to draw
a topology and a testbench the framework can drive, portability and per-machine
overrides, the CLI reference, the Python API, and the sky130 netlist gotchas.
