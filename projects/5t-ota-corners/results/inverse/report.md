# Inverse design — 5t-ota-corners

Generated 2026-11-28 05:02 by `asz inverse 5t-ota-corners`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 26.93 (surrogate 26.86). Sized schematic: [`ota_5t_sized.sch`](ota_5t_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 30 | ≥ 30.5 | 39.16 | 39.19 | 39.19 | ✓ |
| gbw_mhz | ≥ 20 | ≥ 20.6 | 24.62 | 24.81 | 24.81 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 86.89 | 86.93 | 86.93 | ✓ |
| power_uw | ≤ 1000 | ≤ 980 | 26.86 | 26.93 | 26.93 | ✓ |
| vnoise_nv_rthz | ≤ 400 | ≤ 388 | 375 | 372.6 | 372.6 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 21.38 S/A |
| load.gm_id | 7.16 S/A |
| tail.gm_id | 10.01 S/A |
| pair.L | 0.7 µm |
| load.L | 0.6 µm |
| tail.L | 0.5 µm |
| I_tail | 14.92 µA |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M3 | 1.789 | 0.6 | 7.16 | 7.46 | 0.941 |
| M4 | 1.789 | 0.6 | 7.16 | 7.46 | 0.941 |
| M1 | 22.16 | 0.7 | 21.4 | 7.46 | 0.236 |
| M2 | 22.16 | 0.7 | 21.4 | 7.46 | 0.236 |
| M5 | 1.923 | 0.5 | 10 | 14.9 | 0.049 |

Bias source `V1` = 0.810473

## 3 · How it was found

1. **Screen** — 2000 designs from a Latin hypercube over the design space, on the surrogate: 3910 realisable over the whole search, 1231 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 3444 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, power_uw 0.02, vnoise_nv_rthz 0.03 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 259 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | power_uw | vnoise_nv_rthz |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 26.85 → 26.94 | 40.55 → 40.7 ✓ | 24.71 → 25.13 ✓ | 85.4 → 85.29 ✓ | 26.85 → 26.94 ✓ | 307.2 → 300.3 ✓ |
| 0 | 1 | 26.86 → 26.93 | 39.16 → 39.19 ✓ | 24.62 → 24.81 ✓ | 86.89 → 86.93 ✓ | 26.86 → 26.93 ✓ | 375 → 372.6 ✓ |
| 0 | 2 | 26.97 → 27.09 | 39.62 → 39.66 ✓ | 25.36 → 25.66 ✓ | 85.08 → 85.11 ✓ | 26.97 → 27.09 ✓ | 293.2 → 288.6 ✓ |
| 0 | 3 | 26.97 → 27.08 | 39.89 → 40.04 ✓ | 25.24 → 25.74 ✓ | 84.2 → 83.79 ✓ | 26.97 → 27.08 ✓ | 258.8 → 251.5 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 39.1886 |
| gbw_mhz | 24.8134 |
| pm_deg | 86.9317 |
| isup_ua | 14.9631 |
| power_uw | 26.9336 |
| vout_v | 0.578928 |
| vnoise_nv_rthz | 372.612 |
| vnoise_rms_uv_rms | 763.117 |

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

## Process corners

Sized at **tt** (design mode) for every spec at its **worst** corner: each spec's margin applies at every corner, and a candidate passes only if SPICE meets every spec at tt, ss, ff.

| spec | bound | tt SPICE | ss SPICE | ff SPICE | every corner |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 30 | 39.19 | 39.51 | 38.78 | yes |
| gbw_mhz | ≥ 20 | 24.81 | 20.23 | 29.93 | yes |
| pm_deg | ≥ 60 | 86.93 | 87.03 | 86.87 | yes |
| power_uw | ≤ 1000 | 26.93 | 21.53 | 33.18 | yes |
| vnoise_nv_rthz | ≤ 400 | 372.6 | 379.4 | 366.6 | yes |
