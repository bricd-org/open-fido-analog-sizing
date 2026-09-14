# Simulations

* `example_sizing_loop.py` — the single worked example: read the schematic the
  user drew, try sizing candidates headlessly, write the best one back as a
  schematic to open. Run it with

  ```powershell
  conda run -n gmid --no-capture-output python simulations/example_sizing_loop.py
  asz open example_ota_5t
  ```

* `results/` — output of raw-netlist runs (`asz ngspice ...`,
  `Ngspice.run_source(...)`). Schematic-driven runs write to `results/<design>/`
  at the repo root instead.

Outputs are tracked in git apart from `.raw` waveform files, which are large and
regenerable.

Which sky130 model library to include, and the netlist gotchas worth knowing,
are in [../docs/framework.md](../docs/framework.md).
