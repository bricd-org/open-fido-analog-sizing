# Inverse design — 5t-ota

Generated 2026-11-30 11:44 by `asz inverse 5t-ota`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 21.29 (surrogate 21.22). Sized schematic: [`ota_5t_sized.sch`](ota_5t_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 30 | ≥ 30.5 | 41.29 | 41.21 | 41.21 | ✓ |
| gbw_mhz | ≥ 20 | ≥ 20.6 | 20.61 | 20.35 | 20.35 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 85.3 | 84.25 | 84.25 | ✓ |
| power_uw | ≤ 1000 | ≤ 980 | 21.22 | 21.29 | 21.29 | ✓ |
| vnoise_nv_rthz | ≤ 400 | ≤ 388 | 268.5 | 272.1 | 272.1 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 21.97 S/A |
| load.gm_id | 10.69 S/A |
| tail.gm_id | 15.3 S/A |
| pair.L | 1 µm |
| load.L | 0.8 µm |
| tail.L | 0.2 µm |
| I_tail | 11.79 µA |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M3 | 4.825 | 0.8 | 10.7 | 5.89 | 0.945 |
| M4 | 4.825 | 0.8 | 10.7 | 5.89 | 0.945 |
| M1 | 30.44 | 1 | 22 | 5.89 | 0.308 |
| M2 | 30.44 | 1 | 22 | 5.89 | 0.308 |
| M5 | 1.717 | 0.2 | 15.3 | 11.8 | 0.138 |

Bias source `V1` = 0.783972

## 3 · How it was found

1. **Screen** — 2000 designs from a Latin hypercube over the design space, on the surrogate: 4188 realisable over the whole search, 1313 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 3444 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, power_uw 0.02, vnoise_nv_rthz 0.03 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 69 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | power_uw | vnoise_nv_rthz |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 21.22 → 21.29 | 41.29 → 41.21 ✓ | 20.61 → 20.35 ✓ | 85.3 → 84.25 ✓ | 21.22 → 21.29 ✓ | 268.5 → 272.1 ✓ |
| 0 | 1 | 21.23 → 21.69 | 40.94 → 40.87 ✓ | 20.62 → 20.7 ✓ | 84.35 → 84.6 ✓ | 21.23 → 21.69 ✓ | 285.6 → 288.5 ✓ |
| 0 | 2 | 21.25 → 21.44 | 40.81 → 40.7 ✓ | 20.65 → 20.54 ✓ | 86.09 → 85.21 ✓ | 21.25 → 21.44 ✓ | 281.4 → 286.9 ✓ |
| 0 | 3 | 21.25 → 21.33 | 41.27 → 41.13 ✓ | 20.61 → 20.38 ✓ | 86.09 → 85 ✓ | 21.25 → 21.33 ✓ | 282.7 → 287.4 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 41.2111 |
| gbw_mhz | 20.3545 |
| pm_deg | 84.2479 |
| isup_ua | 11.826 |
| power_uw | 21.2867 |
| vout_v | 0.667553 |
| vnoise_nv_rthz | 272.128 |
| vnoise_rms_uv_rms | 863.984 |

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
