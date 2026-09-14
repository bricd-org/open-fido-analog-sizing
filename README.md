# LLM-Analog-Sizing

LLM-assisted analog circuit sizing optimization.

Python runs on the host in a conda environment (`gmid`); ngspice, Xschem and the
PDKs run inside the IIC-OSIC-TOOLS docker container. The `analog_sizing` package
connects the two, and the sizing loop itself runs entirely headless.

```
  draw in the GUI          automate (no GUI)              review in the GUI
  ---------------          ------------------             -----------------
  topologies/*.sch  --->  read devices, size,      --->   results/<design>/
                          netlist, simulate               <design>_sized.sch
```

The input schematic is never modified — the sized copy goes to its own run
directory alongside the netlist, log and a record of what changed.

The repository works from any location on any machine: where it is checked out,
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
asz devices example_ota_5t      # what can be sized in the example design
asz run example_ota_5t -s M1.W=16 -s M1.L=1   # size, netlist, simulate
asz open example_ota_5t         # look at the sized schematic in Xschem
```

```python
from analog_sizing import Design

d = Design("example_ota_5t")    # topologies/example_ota_5t.sch
d.set_sizes({"M1": {"W": 16, "L": 0.5}, "M2": {"W": 16, "L": 0.5}})
res = d.simulate()              # numpy arrays back on the host
sized = d.save()                # results/example_ota_5t/example_ota_5t_sized.sch
```

## Layout

| Directory | Role |
| --- | --- |
| `topologies/` | input schematics drawn in the Xschem GUI (`example_*` = demo) |
| `results/` | one run directory per design: sized `.sch`, netlist, log, `sizes.json` |
| `simulations/` | the worked example script, and output of raw-netlist runs |
| `src/analog_sizing/` | the framework |
| `lookup_tables/` | **read-only** curated sweep data; the framework never writes here |
| `docs/` | documentation |

See [docs/framework.md](docs/framework.md) for the workflow in full, how to draw
a schematic the framework can drive, portability and per-machine overrides, the
CLI reference, the Python API, and the sky130 netlist gotchas.
