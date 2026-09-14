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
| `fsutil.py` | host-side writes that retry through the bind mount |
| `cli.py` | the `asz` command line tool |

Sizing algorithms and LLM-facing code go here too, alongside the package.

## The sizing scripts

Two scripts, run in order. Both take the path of a sizing config; with none they
use `example_sizing_loop.yaml`.

| Script | What it does |
| --- | --- |
| `example_sizing_loop.py` | searches the sweep in the config, keeps the candidate that meets every spec and maximises the objective, writes the sized circuit and `best_sizes.json` |
| `example_plot_best.py` | reads those values back, re-simulates every testbench once more, and writes annotated plots to `results/<design>/plots/` |

```powershell
python src/example_sizing_loop.py                         # example_ota_5t
python src/example_plot_best.py

python src/example_sizing_loop.py src/cs_amp_sizing.yaml  # cs_amp
python src/example_plot_best.py src/cs_amp_sizing.yaml
```

## Writing a sizing config

A config names the design, what to maximise, what to sweep, and — in `apply` —
which instance parameters each swept variable drives:

```yaml
design: cs_amp
objective:
  maximize: gbw_mhz
sweep:
  device_w: [1, 2, 4, 8]
  bias_i:   [10u, 20u, 30u, 50u]
apply:
  device_w: [M1.W]
  bias_i:   [I0.value]     # a bias source is reached like any other instance
```

Targets are `INSTANCE.PARAM`. One variable can drive several instances, which is
how a matched pair stays matched (`input_pair_w: [M1.W, M2.W]`).

**Biasing belongs to the circuit, so bias sources are searched like geometry.**
Whatever value the `.sch` carries is only a default — the loop overrides it, so
a poor default costs nothing. `asz devices <design>` lists the bias instances
available to sweep.

The *design targets* are not in this file: they live with the circuit, in
`topologies/<design>/config.yaml`, and the loop asks the framework whether a
candidate meets them.

Docs: [../docs/framework.md](../docs/framework.md)
