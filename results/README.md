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
    sizes.json              sizes applied, and the ones they replaced
    measurements.json       what each testbench reported, and the spec verdict
```

These outputs are **tracked in git** so a sizing result can be reviewed, diffed
and shared. Only `.raw` waveform files are ignored, being large and regenerable.

Produce one with:

```powershell
asz run example_ota_5t
asz open example_ota_5t
```
