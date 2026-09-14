# Results

One directory per design, created by the automation:

```
results/<design>/
    <design>_sized.sch      the schematic with the applied sizes  <- open this
    <design>_sized.spice    netlist generated from it
    <design>_sized.log      ngspice log
    <design>_sized.raw      waveforms (not committed -- regenerate by re-running)
    sizes.json              sizes applied, and the ones they replaced
```

These outputs are **tracked in git** so a sizing result can be reviewed, diffed
and shared. Only `.raw` waveform files are ignored, being large and
regenerable.

Produce one with:

```powershell
asz run example_ota_5t
asz open example_ota_5t
```

Nothing here is an input — everything is regenerated from `topologies/`.
