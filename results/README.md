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

## See also

* [../docs/workflow.md](../docs/workflow.md) — the whole flow, start to finish
* [../src/README.md](../src/README.md) — the sizing loop that writes
  `best_sizes.json`
