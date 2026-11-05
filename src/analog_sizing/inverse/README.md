# The inverse flow — next step

Specs in, transistor sizes out: the right half of the design flow.

Nothing here yet. The contract it will build on is already in place:

- **its model** — the calibrated surrogate the forward flow saves
  (`projects/<name>/results/forward/`), loaded with
  `analog_sizing.forward.load_surrogate(name)`. It maps a gm/ID-domain design
  point to sizes and calibrated metrics, vectorised and in milliseconds, so the
  search can be anything from a dense sweep over the main knobs (Murmann's
  "knowledge-based" plan) to an optimiser or an LLM proposing points;
- **its inputs** — `project.yaml`'s `specs:` (`min` / `max` per metric) and the
  `design:` ranges the surrogate is calibrated over;
- **its check** — the chosen sizes, simulated in SPICE through the project's
  own testbenches (`asz run <project> -s M1.W=...`), with the forward flow's
  tolerances as the margin to design inside.

Its results will go to `projects/<name>/results/inverse/`.
