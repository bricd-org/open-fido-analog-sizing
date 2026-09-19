# Source

| Path | What it is |
| --- | --- |
| `analog_sizing/` | the framework package — installed editable into the `gmid` conda env |
| `example_sizing_loop.py` | the sizing search |
| `example_plot_best.py` | re-simulates what the search chose and plots it |
| `*_sizing.yaml` | sizing configs: what to sweep, and what to maximise |
| `wrappers/` | shell wrappers for environment setup and the `asz` CLI |

Sizing algorithms and LLM-facing code go here too, alongside the package.
Editing anything here needs no reinstall; changing `pyproject.toml` dependencies
means re-running [`wrappers/setup_env`](wrappers/README.md).

## `analog_sizing/` — the framework

| Module | Purpose |
| --- | --- |
| `config.py` | loads `config.toml` / `config.local.toml`; read-only path guard |
| `paths.py` | finds the repository root |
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

How these fit together, and the full Python API:
[../docs/framework.md](../docs/framework.md#the-python-package).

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

> A full search is slow — tens of candidates × three testbenches, ~10 min — and
> its output buffers badly through `conda run` when redirected. Run it with
> `python -u` in a terminal rather than as a captured subprocess.

## Checking the gm/ID estimates against ngspice

`run.py` answers the question the screen cannot answer about itself: **over the
whole feasible region, how close are the estimates?** It draws designs out of
that region, sizes each one with the forward pass, simulates it, and plots
estimate against measurement.

```powershell
python src/run.py                  # src/config.yaml
python src/run.py other.yaml
```

Its parameters live in `src/config.yaml` — how many points, the seed, the bias
slice, the testbench, where the outputs go. The design targets are *not* there;
they stay with the circuit, and [`gmid_scripts/`](../gmid_scripts/README.md)
reads them from `topologies/<design>/config.yaml` as always.

### Sampling the region

A row from the screener gives a length, a gm/ID span and a current span, but
[those two spans are not independently selectable](../gmid_scripts/README.md#the-two-spans-are-not-independently-selectable)
— the feasible set is a curve with a flat ceiling over it, and the row is its
bounding box. Sampling the box directly would put roughly half the draws
outside the region.

So `sample()` draws from the region itself. It re-runs `feasible_range` on a
finer gm/ID grid (`grid:`, default 400 points per length), which returns the
surviving points *and the current each one implies*; a draw is then one of
those points plus a current chosen uniformly between that implied floor and
`power_uw / VDD`. Every draw is feasible by construction, so 100 points means
100 usable simulations rather than 100 attempts.

### What comes back

`apply` maps the forward pass's answer onto the drawing — `M1.W` from `w_um`,
`I0.value` from `current_a` — the same `INSTANCE.PARAM` idea the sizing configs
use, except the source is a field of the estimate rather than a swept value.

Only `gain_db` and `gbw_mhz` are compared, because those are the keys the
estimate and the AC testbench share. `power_uw` is not a comparison at all: the
load is an ideal current source, so `VDD × ID` is true by construction on both
sides.

The plot is three panels — a parity panel per compared spec, with the
`estimate = measurement` diagonal and the spec floor shaded, and a third
showing the error against gm/ID. Points are coloured by channel length.
Anything that lands on the diagonal is a point where the table and the
simulator agree.

Simulating is what costs: about 8 s per point, so 100 points is ~13 minutes.
`Design.run()` takes the one testbench `config.yaml` names, rather than
`measure()`'s every testbench in `analyses` — which for `cs_amp` is the same
bench, but the setting is what makes it explicit.

**A run leaves `results/<design>/` holding its last candidate.** Every
iteration goes through `build_deck()`, which calls `save()`, which rewrites the
sized circuit, the deck and `sizes.json` / `measurements.json` — the same files
any `asz run` overwrites, now describing whichever design happened to be drawn
last. Nothing is lost, since `record:` keeps all hundred, but the working tree
will show those files as changed; `git checkout results/<design>` puts them
back.

## Writing a sizing config

A config names the design, what to maximise, what to sweep, and — in `apply` —
which instance parameters each swept variable drives:

```yaml
design: cs_amp
objective:
  maximize: gbw_mhz
sweep:
  device_w: [1, 2, 4, 8]
  device_l: [0.15, 0.5]
  bias_i:   [10u, 20u, 30u, 50u]
apply:
  device_w: [M1.W]
  device_l: [M1.L]
  bias_i:   [I0.value]     # a bias source is reached like any other instance
```

| Key | Meaning |
| --- | --- |
| `design` | the topology folder to size |
| `objective.maximize` | the measurement key to maximise among candidates that pass |
| `sweep` | the search space: one named variable per axis |
| `apply` | `variable → [INSTANCE.PARAM, ...]` — what each variable actually sets |

Targets are `INSTANCE.PARAM`. Two things follow from naming them this way:

* **One variable can drive several instances**, which is how a matched pair stays
  matched — `input_pair_w: [M1.W, M2.W]`.
* **A bias source is reached exactly like a device dimension**, because it is
  just another instance with a parameter. `bias_i: [I0.value]` searches the
  operating current; `tail_bias_v: [V1.value]` searches a gate reference.
  Whatever value the `.sch` carries is only a default the loop overrides, so a
  poor default costs nothing.

The two maps must agree exactly. A sweep variable with no `apply` entry, an
`apply` entry naming a variable that is not swept, or a target that is not
`INSTANCE.PARAM` all raise `DesignError` rather than being silently ignored.

Nothing circuit-specific belongs in the loop script — that is the point of the
`apply` map. `asz devices <design>` lists the instances available to sweep, under
*devices* and *bias*.

The **design targets are not in this file**: they live with the circuit, in
`topologies/<design>/config.yaml`, and the loop asks the framework whether a
candidate meets them.

## See also

* [../docs/workflow.md](../docs/workflow.md) — the whole flow, start to finish
* [../docs/framework.md](../docs/framework.md) — the framework and its API
* [../topologies/README.md](../topologies/README.md) — the circuits being sized
