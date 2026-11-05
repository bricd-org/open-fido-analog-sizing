# Inverse design — 5t-ota

Generated 2026-11-05 12:33 by `asz inverse 5t-ota`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 21.32 (surrogate 21.32). Sized schematic: [`ota_5t_sized.sch`](ota_5t_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 30 | ≥ 30.5 | 38.48 | 38.21 | 38.21 | ✓ |
| gbw_mhz | ≥ 20 | ≥ 20.6 | 20.63 | 20.34 | 20.34 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 86.47 | 86.96 | 86.96 | ✓ |
| power_uw | ≤ 1000 | ≤ 980 | 21.32 | 21.32 | 21.32 | ✓ |
| vnoise_nv_rthz | ≤ 400 | ≤ 388 | 350.9 | 357.9 | 357.9 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 21.97 |
| load.gm_id | 11.96 |
| tail.gm_id | 15.34 |
| pair.L | 0.7 |
| load.L | 0.5 |
| tail.L | 0.8 |
| I_tail | 11.85 µA |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M3 | 4.352 | 0.5 | 12 | 5.92 | 0.918 |
| M4 | 4.352 | 0.5 | 12 | 5.92 | 0.918 |
| M1 | 23.93 | 0.7 | 22 | 5.92 | 0.360 |
| M2 | 23.93 | 0.7 | 22 | 5.92 | 0.360 |
| M5 | 7.045 | 0.8 | 15.3 | 11.8 | 0.133 |

Bias source `V1` = 0.683591

## 3 · How it was found

1. **Screen** — 2000 designs from a Latin hypercube over the design space, on the surrogate: 4218 realisable over the whole search, 1381 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 3444 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, power_uw 0.02, vnoise_nv_rthz 0.03 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 88 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | power_uw | vnoise_nv_rthz |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 21.32 → 21.32 | 38.48 → 38.21 ✓ | 20.63 → 20.34 ✓ | 86.47 → 86.96 ✓ | 21.32 → 21.32 ✓ | 350.9 → 357.9 ✓ |
| 0 | 1 | 21.39 → 21.32 | 38.51 → 38.22 ✓ | 20.66 → 20.26 ✓ | 86.63 → 87.14 ✓ | 21.39 → 21.32 ✓ | 359.3 → 367.4 ✓ |
| 0 | 2 | 21.43 → 21.42 | 38.63 → 38.36 ✓ | 20.67 → 20.41 ✓ | 86.66 → 87.04 ✓ | 21.43 → 21.42 ✓ | 381.8 → 387.7 ✓ |
| 0 | 3 | 21.43 → 21.37 | 38.47 → 38.22 ✓ | 20.62 → 20.29 ✓ | 86.56 → 87.13 ✓ | 21.43 → 21.37 ✓ | 360.4 → 367.4 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 38.2094 |
| gbw_mhz | 20.3374 |
| pm_deg | 86.9613 |
| isup_ua | 11.8437 |
| power_uw | 21.3187 |
| vout_v | 0.715014 |
| vnoise_nv_rthz | 357.919 |
| vnoise_rms_uv_rms | 900.637 |

![diso_amp_AC.png](plots/diso_amp_AC.png)

![diso_amp_NOISE.png](plots/diso_amp_NOISE.png)

## Files

| file | holds |
| --- | --- |
| `ota_5t_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
