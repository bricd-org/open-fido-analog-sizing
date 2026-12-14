# Source

| Path | What it is |
| --- | --- |
| [`analog_sizing/`](analog_sizing/) | the package, installed editable into the `gmid` conda env |
| [`analog_sizing/forward/`](analog_sizing/forward/README.md) | the forward flow: the gm/ID-domain model and its calibration against SPICE |
| [`analog_sizing/inverse/`](analog_sizing/inverse/README.md) | the inverse flow: specs in, sizes out, on the forward model, confirmed in SPICE |
| [`wrappers/`](wrappers/README.md) | shell wrappers for environment setup and the `asz` CLI |

Editing anything here needs no reinstall; changing `pyproject.toml` dependencies
means re-running [`wrappers/setup_env`](wrappers/README.md).

## `analog_sizing/` — the simulation framework

The bridge between Python on the host and ngspice / Xschem in the container. Both
flows use it to simulate; neither knows anything about docker.

| Module | Purpose |
| --- | --- |
| `config.py` | loads `config.toml` / `config.local.toml`; read-only path guard |
| `paths.py` | finds the repository root |
| `container.py` | docker lifecycle, host↔container path translation, `exec` |
| `schematic.py` | Xschem `.sch` reader/writer (surgical parameter edits) |
| `connector.py` | binds a topology to a testbench at netlist level; reads `project.yaml` |
| `workflow.py` | `Design`: a project's circuit in, sized copy and SPICE measurements out |
| `units.py` | the project's default units, and the registry behind them |
| `plotting.py` | annotated measurement plots, one plotter per analysis |
| `ngspice.py` | batch ngspice runs returning `SimResult` |
| `rawfile.py` | ngspice `.raw` reader (binary/ASCII, real/complex) |
| `xschem.py` | headless netlisting and GUI launch |
| `fsutil.py` | host-side writes that retry through the bind mount |
| `drawing.py` | writes Xschem schematics and symbols from code — for importing a netlist as a project (`projects/fdda-ina-zoom/source/make_drawings.py`) |
| `cli.py` | the `asz` command line tool |

How these fit together, and the full Python API:
[../docs/framework.md](../docs/framework.md).

## `analog_sizing/forward/` — the forward model

| Module | Level | Purpose |
| --- | --- | --- |
| `circuit.py` | deck | flattens a testbench deck; reads its `.control` measurements |
| `lut.py` | 0 · device | the gm/ID lookup tables; the PDK's flicker exponents |
| `characterize.py` | 0 · device | tier 1: each device type measured in SPICE at every W/L bin — VGS shift, gds and capacitance factors |
| `dc.py` | 1 · bias | the DC operating point, in design mode (gm/ID → widths) or analysis mode; Newton with a stamped Jacobian |
| `smallsignal.py` | 2 · small signal | MNA of the linearised network: AC and noise |
| `control.py` | 3 · metrics | runs an op/ac testbench's own `.control` code (`let`, `meas`, `echo MEAS`) on the model |
| `measure.py` | 3 · metrics | routes each testbench to `control.py`, or measures its noise analysis |
| `calibrate.py` | 4 · calibration | tier 2: per-metric residuals chosen by cross-validation; the `Surrogate` |
| `model.py` | | `ForwardModel` and `DesignSpace`: the levels in order |
| `spice.py` | | the reference: the same decks at a point's sizes, in parallel |
| `flow.py`, `report.py` | | the calibration loop and its report |

The method and its references: [analog_sizing/forward/README.md](analog_sizing/forward/README.md).

## `analog_sizing/inverse/` — sizing for specs

| Module | Purpose |
| --- | --- |
| `search.py` | the design vector, the score (objective + spec violations past their margins), the screen, differential evolution, distinct candidates |
| `flow.py` | specs and margins, the SPICE check, re-anchoring, the framework confirmation, `design.json` |
| `report.py` | the report and its figures |

The method: [analog_sizing/inverse/README.md](analog_sizing/inverse/README.md).
