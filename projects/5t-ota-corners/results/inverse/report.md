# Inverse design — 5t-ota-corners

Generated 2026-11-30 04:06 by `asz inverse 5t-ota-corners`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 26.91 (surrogate 26.79). Sized schematic: [`ota_5t_sized.sch`](ota_5t_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 30 | ≥ 30.5 | 39.6 | 39.64 | 39.64 | ✓ |
| gbw_mhz | ≥ 20 | ≥ 20.6 | 25.17 | 25.47 | 25.47 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 85.07 | 85.13 | 85.13 | ✓ |
| power_uw | ≤ 1000 | ≤ 980 | 26.79 | 26.91 | 26.91 | ✓ |
| vnoise_nv_rthz | ≤ 400 | ≤ 388 | 294.1 | 289.6 | 289.6 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 21.96 S/A |
| load.gm_id | 11.74 S/A |
| tail.gm_id | 10.68 S/A |
| pair.L | 0.8 µm |
| load.L | 0.6 µm |
| tail.L | 0.8 µm |
| I_tail | 14.88 µA |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M3 | 6.097 | 0.6 | 11.7 | 7.44 | 0.927 |
| M4 | 6.097 | 0.6 | 11.7 | 7.44 | 0.927 |
| M1 | 32.58 | 0.8 | 22 | 7.44 | 0.348 |
| M2 | 32.58 | 0.8 | 22 | 7.44 | 0.348 |
| M5 | 3.354 | 0.8 | 10.7 | 14.9 | 0.076 |

Bias source `V1` = 0.770446

## 3 · How it was found

1. **Screen** — 2000 designs from a Latin hypercube over the design space, on the surrogate: 3851 realisable over the whole search, 1239 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 3444 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, power_uw 0.02, vnoise_nv_rthz 0.03 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 126 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | power_uw | vnoise_nv_rthz |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 26.79 → 26.91 | 39.6 → 39.64 ✓ | 25.17 → 25.47 ✓ | 85.07 → 85.13 ✓ | 26.79 → 26.91 ✓ | 294.1 → 289.6 ✓ |
| 0 | 1 | 26.91 → 27.07 | 39.42 → 39.54 ✓ | 25.13 → 25.64 ✓ | 85.08 → 84.57 ✓ | 26.91 → 27.07 ✓ | 283.7 → 278.8 ✓ |
| 0 | 2 | 26.91 → 27.07 | 39.05 → 39.05 ✓ | 25.06 → 25.35 ✓ | 86.18 → 86.2 ✓ | 26.91 → 27.07 ✓ | 321.5 → 319.9 ✓ |
| 0 | 3 | 26.91 → 27 | 37.53 → 37.48 ✓ | 25.38 → 25.51 ✓ | 86.49 → 86.59 ✓ | 26.91 → 27 ✓ | 323.8 → 320.3 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 39.6351 |
| gbw_mhz | 25.4667 |
| pm_deg | 85.1275 |
| isup_ua | 14.9483 |
| power_uw | 26.907 |
| vout_v | 0.701967 |
| vnoise_nv_rthz | 289.616 |
| vnoise_rms_uv_rms | 777.584 |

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
| gain_db | ≥ 30 | 39.64 | 39.67 | 39.57 | yes |
| gbw_mhz | ≥ 20 | 25.47 | 20.77 | 30.79 | yes |
| pm_deg | ≥ 60 | 85.13 | 85.28 | 84.99 | yes |
| power_uw | ≤ 1000 | 26.91 | 21.62 | 33.03 | yes |
| vnoise_nv_rthz | ≤ 400 | 289.6 | 293.4 | 286.2 | yes |
