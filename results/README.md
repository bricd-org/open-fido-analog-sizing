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
    best_sizes.json         what the sizing search chose (only it writes this)
    plots/<testbench>.png   annotated measurement plots

    agent/gmid/*_request.md       every brief sent to Claude Code, and its reply
    agent/strategy/*.json
    flow/gmid_attempt_NN.md       predicted against simulated, per attempt
    flow/gmid_state.json          where the sizing loop got to, so it can resume
    flow/optimization_log.txt     every steering decision, with its reason
    flow/optimization_results.md  the search summary
    flow/signoff_results.md       simulated beside predicted
    flow/convergence.png          best and mean over the iterations
```

`sizes.json` and `measurements.json` describe **the last run**, and any
`asz run` or `asz plot` overwrites them. A search result has to survive that,
which is why it goes in `best_sizes.json` and why only the search writes there.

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
python src/run.py optimize     # search the gm/ID script -- no simulation
python src/run.py signoff      # apply the winner and simulate it for real
```

Every measured value is in the project's default unit for that quantity, which
the key name states outright (`gbw_mhz`, `power_uw`, `vnoise_nv_rthz`) — see
[../docs/framework.md](../docs/framework.md#units).

## The reasoning folder

`results/<design>/reasoning/journal.md` is the one artifact here written for a
person rather than for the flow. Every other file records *what happened*; the
journal records *why*, in prose, in the order it was decided — what the model
was asked, the reasoning it gave, the evidence that came back, and what it
concluded. Each entry names who decided, the agent or the built-in rules.

Nothing reads it back, so it can be deleted freely; it will be rewritten by the
next run. Start there when you want to judge a result rather than just read it.
