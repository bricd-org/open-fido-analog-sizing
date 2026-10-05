# Results

Generated output — one directory per design, created by the automation. Nothing
here is an input; everything is reproducible from `topologies/` and
`testbenches/`.

**Your drawings are never modified.** Sizes are applied to a copy that lands
here, so the files under `topologies/` stay exactly as you left them.

```
results/<design>/
    <design>_sized.sch      the circuit with the applied sizes  <- open this
    <design>_sized.sym      its symbol, copied so the file opens standalone
    <design>_sized.spice    the circuit netlisted on its own
    <testbench>.spice       the combined deck actually simulated
    <testbench>.log         ngspice log, including the MEAS lines
    <testbench>.raw         waveforms (not committed -- regenerate by re-running)
    sizes.json              sizes the LAST run used (any run overwrites this)
    measurements.json       what the LAST run measured, its units, spec verdict
    best_sizes.json         what the sizing loop chose (only the loop writes it)
    plots/<testbench>.png   annotated measurement plots
```

## Which files survive

| File | Written by | Lifetime |
| --- | --- | --- |
| `sizes.json`, `measurements.json` | **any** `asz run` / `asz plot` / `Design.run()` | describe the *last* run only — the next one overwrites them |
| `best_sizes.json` | only `example_sizing_loop.py` | a search result that must survive, so it gets its own file |

That split matters: a sizing search that took ten minutes would otherwise be
erased by a casual `asz run` afterwards.

## Reading a run

When something looks wrong, these two are the ones to open:

* **`<testbench>.spice`** — the deck that actually ran, with the DUT socket
  filled and the `.lib` / `.param` / `.temp` lines prepended.
* **`<testbench>.log`** — the ngspice output, including the `MEAS <key> <value>`
  lines the testbench echoed and any error it printed.

## What git tracks

These outputs **are** committed — sized circuits, decks, logs, `sizes.json`,
`measurements.json` and plots — so a sizing result can be reviewed, diffed and
shared. Only `.raw` waveform files are ignored, being large and regenerable by
re-running.

## Producing one

```powershell
asz run example_ota_5t          # simulate, check specs
asz plot example_ota_5t         # simulate and write plots/
asz open example_ota_5t         # look at the sized circuit in Xschem
```

or, for the design a sizing search settled on:

```powershell
python src/example_sizing_loop.py
python src/example_plot_best.py
```

Every measured value is in the project's default unit for that quantity, which
the key name states outright (`gbw_mhz`, `power_uw`, `vnoise_nv_rthz`) — see
[../docs/framework.md](../docs/framework.md#units).

## The primitives flow

`python primitives/run.py <topology>` runs the primitives flow on a topology's
`circuit.spice`: STEP 1, `extract-primitives.py`, finds the primitives under
`primitives/` that it is built from, and STEP 2, `build-hierarchy.py`, groups
them into amplifiers and the amplifiers into multi-stage ones. Each run rewrites
these, and removes the level files an earlier, deeper hierarchy left behind:

```
results/<design>/
    <design>_primitives.spice      the primitives it is built from: one subcircuit per
                                   instance, holding the circuit's own transistors, sizes
                                   and models included; every level includes it
    <design>_level-1.spice         the circuit rebuilt from its primitives, called as X1,
                                   X2, ... on its original nodes
    <design>_level-2.spice         its primitives grouped into amplifiers
    <design>_level-3.spice         its amplifiers grouped into multi-stage amplifiers, and
    ...                            so on up to the root: one subcircuit on exactly the
                                   circuit's ports
    primitives.json                the connectivity: each instance's name, subcircuit,
                                   primitive and category, the circuit transistor in each
                                   of its roles, and the circuit node behind each port
    hierarchy.json                 every level: each instance's type, what it groups, its
                                   nodes, inputs and outputs; and which one is the root
```

Every level is the whole circuit: it includes the primitives and holds every
subcircuit above them that it calls, and flattened, each one is the original
again. A level does not include the one below it, which defines the circuit's
`.subckt` too: ngspice keeps the first of two definitions and ignores the other,
so the level would simulate as the one below.

Nothing from a primitive's folder is copied here: its models stay in
`primitives/<category>/<primitive>/`, which `primitives.json` names.

## See also

* [../docs/workflow.md](../docs/workflow.md) — the whole flow, start to finish
* [../src/README.md](../src/README.md) — the sizing loop that writes
  `best_sizes.json`
