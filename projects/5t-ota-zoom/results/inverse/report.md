# Inverse design — 5t-ota-zoom

Generated 2026-12-07 18:38 by `asz inverse 5t-ota-zoom`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 20.08 (surrogate 19.85). Sized schematic: [`ota_5t_sized.sch`](ota_5t_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 30 | ≥ 30.5 | 33.36 | 33.34 | 33.34 | ✓ |
| gbw_mhz | ≥ 20 | ≥ 20.6 | 20.6 | 20.59 | 20.59 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 86.41 | 86.15 | 86.15 | ✓ |
| power_uw | ≤ 1000 | ≤ 980 | 19.85 | 20.08 | 20.07 | ✓ |
| vnoise_nv_rthz | ≤ 400 | ≤ 388 | 298.8 | 297.7 | 297.7 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 24.53 S/A |
| load.gm_id | 13.16 S/A |
| tail.gm_id | 20.52 S/A |
| pair.L | 0.3 µm |
| load.L | 0.4 µm |
| tail.L | 0.18 µm |
| I_tail | 11.03 µA |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M3 | 4.698 | 0.4 | 13.2 | 5.51 | 0.875 |
| M4 | 4.698 | 0.4 | 13.2 | 5.51 | 0.875 |
| M1 | 72.22 | 0.3 | 24.5 | 5.51 | 0.391 |
| M2 | 72.22 | 0.3 | 24.5 | 5.51 | 0.391 |
| M5 | 8.825 | 0.18 | 20.5 | 11 | 0.203 |

Bias source `V1` = 0.681204

## 3 · How it was found

1. **Screen** — 2000 designs from a Latin hypercube over the design space, on the surrogate: 5444 realisable over the whole search, 1987 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 3444 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, power_uw 0.02, vnoise_nv_rthz 0.03 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 50 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | power_uw | vnoise_nv_rthz |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 19.85 → 20.13 | 33.32 → 33.31 ✓ | 20.6 → 20.64 ✓ | 86.42 → 86.16 ✓ | 19.85 → 20.13 ✓ | 297.5 → 296.7 ✓ |
| 0 | 1 | 19.85 → 20.08 | 33.36 → 33.34 ✓ | 20.6 → 20.59 ✓ | 86.41 → 86.15 ✓ | 19.85 → 20.08 ✓ | 298.8 → 297.7 ✓ |
| 0 | 2 | 19.85 → 20.31 | 33.36 → 33.35 ✓ | 20.6 → 20.81 ✓ | 86.41 → 86.14 ✓ | 19.85 → 20.31 ✓ | 299.1 → 297.8 ✓ |
| 0 | 3 | 19.86 → 20.18 | 33.04 → 33.04 ✓ | 20.6 → 20.68 ✓ | 86.67 → 86.41 ✓ | 19.86 → 20.18 ✓ | 306.8 → 303.1 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 33.345 |
| gbw_mhz | 20.5852 |
| pm_deg | 86.1487 |
| isup_ua | 11.1527 |
| power_uw | 20.0749 |
| vout_v | 0.772342 |
| vnoise_nv_rthz | 297.712 |
| vnoise_rms_uv_rms | 955.806 |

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
