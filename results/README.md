# Results

Generated output — one directory per design, created by the automation. Nothing
here is an input; everything is reproducible from `topologies/` and
`testbenches/`.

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

These outputs are **tracked in git** so a sizing result can be reviewed, diffed
and shared. Only `.raw` waveform files are ignored, being large and regenerable.

Produce one with:

```powershell
asz run example_ota_5t          # simulate, check specs
asz plot example_ota_5t         # simulate and write plots/
asz open example_ota_5t         # look at the sized circuit in Xschem
```

or, for the design a sizing search settled on:

```powershell
conda run -n gmid --no-capture-output python src/example_sizing_loop.py
conda run -n gmid --no-capture-output python src/example_plot_best.py
```

Every measured value is in the project's default unit for that quantity, which
the key name states outright (`gbw_mhz`, `power_uw`, `vnoise_nv_rthz`) — see
[../docs/framework.md](../docs/framework.md#units).
