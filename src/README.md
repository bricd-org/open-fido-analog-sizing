# Source

`analog_sizing/` — the framework that connects the host (conda env `gmid`) to
the IIC-OSIC-TOOLS container:

| Module | Purpose |
| --- | --- |
| `config.py` | loads `config.toml` / `config.local.toml`; read-only path guard |
| `container.py` | docker lifecycle, host↔container path translation, `exec` |
| `schematic.py` | Xschem `.sch` reader/writer (surgical parameter edits) |
| `connector.py` | binds a topology to a standard testbench at netlist level |
| `workflow.py` | `Design`: drawn topology in, sized topology + measurements out |
| `units.py` | the project's default units, and the registry behind them |
| `plotting.py` | annotated measurement plots, one plotter per analysis |
| `ngspice.py` | batch ngspice runs returning `SimResult` |
| `rawfile.py` | ngspice `.raw` reader (binary/ASCII, real/complex) |
| `xschem.py` | headless netlisting and GUI launch |
| `cli.py` | the `asz` command line tool |

Sizing algorithms and LLM-facing code go here too, alongside the package.

## The worked example

Two scripts, run in order:

| Script | What it does |
| --- | --- |
| `example_sizing_loop.py` | searches the sweep in `example_sizing_loop.yaml`, keeps the candidate that meets every spec and maximises the objective, writes the sized circuit |
| `example_plot_best.py` | reads those sizes back from `sizes.json`, re-simulates every testbench once more, and writes annotated plots to `results/<design>/plots/` |

```powershell
conda run -n gmid --no-capture-output python src/example_sizing_loop.py
conda run -n gmid --no-capture-output python src/example_plot_best.py
```

`example_sizing_loop.yaml` holds the loop's tunables — which design, what to
sweep, what to maximise. The *design targets* are not there: they live with the
circuit, in `topologies/<design>/config.yaml`, and the loop asks the framework
whether a candidate meets them.

Docs: [../docs/framework.md](../docs/framework.md)
