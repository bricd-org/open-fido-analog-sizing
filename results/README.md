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
`primitives/` that it is built from; `netlist-gen.py` writes each one's
small-signal model into `primitive-models/`; STEP 2, `build-hierarchy.py`,
groups them into amplifiers and the amplifiers into multi-stage ones, then
writes the circuit's small-signal model -- in differential mode, the only
analysis so far, its inputs taken to be purely differential (Vinn = -Vinp);
and `mna-solve.py`, called once per block from the top level down, derives
each block's element values from the level below it. Each run rewrites these,
and removes a primitive model an earlier run wrote and this one does not:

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
                                           to each primitive's transistors
    <design>_differential_verification.json
                                           verify.py's check of those equations in
                                           ngspice: the values it used, and every
                                           comparison's errors over the sweep
    verification/                          every deck verify.py ran and its log,
                                           <block>_level-<n>.spice, and a plot of each
                                           comparison
    primitives.json                        the connectivity: each instance's name,
                                           subcircuit, primitive and category, the circuit
                                           transistor in each of its roles, and the
                                           circuit node behind each port
    hierarchy.json                         every level: each instance's type, what it
                                           groups, its nodes, inputs and outputs; which
                                           one is the root; the small-signal netlists;
                                           and what each block is made of
```

`<design>_primitives.spice` simulates: flattened, it is the original circuit. The
two small-signal netlists are `.subckt <design>_differential`, on the circuit's
ports with the rails merged into GND, and carry no values: every element stands
for the symbol of its own name, as in the models under `primitives/`. In
`<design>_differential.spice`, a comment above each amplifier gives the level-1
lines it stands for. Levels above 2 have no model yet.

In the equations, a symbol is `<element>_<path>`, the path being the instances
from the top level down to the block holding the element: `C1_X1` is C1 of X1
(`diso_amplifier`), `C1_X1_X2` is C1 of X2 within it (`nmos_differential_pair`).
At level 0 every element keeps its name after its transistor (`C2_XM3`). The tree
nests every block under its instance name, so a symbol's path is where to find
its block, and each block's values are expressions in the symbols of the blocks
it is made of: substituting them level by level ends at the transistors. An amplifier is matched under a purely differential drive, to
first order in s, and an open Ioutn as the node its gm core's other output
drives. A block also records what its model cannot match (`unmatched`, and the
terms it has `missing` an element for), which of its elements have nothing to
do (a `null` value), and which no condition fixes (`free`, taken as absent).

`python primitives/verify.py <design>`, run by hand after the flow since it needs
the container, checks the equations in ngspice, AC from 1 kHz to 100 GHz. The
transistor elements get dummy values, and the equations carry them up, so every
level stands for the same transistors. It simulates every primitive block at
level 0 against its abstract model at level 1 (step 1); every amplifier as level
1 builds it against its model at level 2 (step 2); and, if step 1 agrees, the
whole circuit at level 0 against its top level (step 3). Each block is driven as
`mna-solve.py` matched it, a voltage source on every port, and the current into
each port is compared per drive. An exact block must agree to numerical
precision. A first-order one must agree within the tolerance at 1 kHz, and the
report says up to what frequency it keeps to it. A circuit whose top level is a
single amplifier is that amplifier on the same nodes with the same values, so
step 3 reuses step 2's run of it rather than simulating it again.

Nothing from a primitive's folder is copied here, and nothing is written there:
its models stay in `primitives/<category>/<primitive>/`, which `primitives.json`
names.

## See also

* [../docs/workflow.md](../docs/workflow.md) — the whole flow, start to finish
* [../src/README.md](../src/README.md) — the sizing loop that writes
  `best_sizes.json`
