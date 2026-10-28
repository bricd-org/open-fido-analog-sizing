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

## Stage 1: the hierarchy

`python src/stage1_hierarchy/stage1-run.py <topology>` builds a hierarchy of
small-signal models over a topology's `circuit.spice`, derives each block's
element values from the level below it, derives each amplifier's and the
circuit's transfer function with its gain, GBW and PM, and checks them all in
ngspice; [../src/stage1_hierarchy/README.md](../src/stage1_hierarchy/README.md)
says how.
Each run rewrites these, and removes a primitive model an earlier run wrote and
this one does not:

```
results/<design>/
    <design>_primitives.spice              the circuit rebuilt from its primitives: one
                                           subcircuit per instance, holding the circuit's
                                           own transistors, and .subckt <design> calling
                                           them as X1, X2, ... on its original nodes
    primitive-models/
        <primitive>_DM.spice               the small-signal model of each primitive the
                                           circuit uses, in differential mode (DM), from
                                           its circuit_model.spice
    <design>_differential_primitives.spice level 0: every primitive block built out of
                                           its primitive's model in primitive-models/,
                                           its transistors renamed to the circuit's; the
                                           rails and a differential pair's tail on GND
    <design>_differential.spice            every level above it, as subcircuits: level
                                           1, every primitive's abstract model; level 2,
                                           every amplifier (diso_amplifier, ...) as
                                           transconductance-amplifier-ssm.spice: a single
                                           input on Vinn with Vinp on GND, a single
                                           output on Ioutp with Ioutn open; and the
                                           circuit built from its top level
    <design>_differential_equations.json   every block's element values in the symbols
                                           of the level below, as a tree: the circuit,
                                           its blocks, the blocks each is made of, down
                                           to each primitive's transistors; and each
                                           amplifier's and the circuit's performance:
                                           its transfer function, and its gain_db,
                                           gbw_mhz and pm_deg equations
    verification/                          every deck verify.py ran and its log,
                                           <block>_level-<n>.spice
    primitives.json                        the connectivity: each instance's name,
                                           subcircuit, primitive and category, the circuit
                                           transistor in each of its roles, and the
                                           circuit node behind each port; written by
                                           hierarchy-agent.py, also the rails it found
    agent/                                 hierarchy-agent.py only: report.json, the
                                           agent's verdicts and what the runner checked,
                                           and transcript.jsonl, every step of the run
    hierarchy.json                         every level: each instance's type, what it
                                           groups, its nodes, inputs and outputs; which
                                           one is the root; the small-signal netlists;
                                           and what each block is made of
```

`<design>_primitives.spice` simulates: flattened, it is the original circuit. The
two small-signal netlists carry no values: every element stands for the symbol
of its own name, and `<design>_differential_equations.json` gives each one in the
symbols of the level below. Nothing from a primitive's folder is copied here, and
nothing is written there: its models stay in `primitives/<category>/<primitive>/`,
which `primitives.json` names.

## See also

* [../docs/workflow.md](../docs/workflow.md) — the whole flow, start to finish
* [../src/stage1_hierarchy/README.md](../src/stage1_hierarchy/README.md) — how
  stage 1 builds the hierarchy, derives the equations, the gain, GBW and PM
  among them, and checks them
* [../src/README.md](../src/README.md) — the sizing loop that writes
  `best_sizes.json`
