# Inverse design — bgr-tt08-zoom

Generated 2026-12-08 02:38 by `asz inverse bgr-tt08-zoom`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising vref_pp_mv: 2.74 (surrogate 1.362). Sized schematic: [`bgr_tt08_sized.sch`](bgr_tt08_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

startup_us: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| vref_v | ≥ 1 ≤ 1.4 | ≥ 1.002 ≤ 1.398 | 1.203 | 1.203 | 1.203 | ✓ |
| vref_pp_mv | ≤ 250 | ≤ 212.5 | 1.362 | 2.74 | 2.786 | ✓ |
| tc20_uv_per_c | ≥ -1200 ≤ 1200 | ≥ -1180 ≤ 1180 | 13.36 | -3.62 | -3.377 | ✓ |
| line_mv_per_v | ≥ -20 ≤ 20 | ≥ -19.5 ≤ 19.5 | -0.2772 | 0.8 | 0.8002 | ✓ |
| isup_ua | ≥ 70 ≤ 85 | ≥ 72.1 ≤ 82.45 | 73.96 | 74.01 | 74.01 | ✓ |
| psrr_db | ≥ 40 | ≥ 41 | 61.57 | 62.04 | 62.03 | ✓ |
| startup_us | ≤ 50 | ≤ 50 | – | 5.433 | 5.434 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| src.gm_id | 3.147 S/A |
| pair.gm_id | 13.48 S/A |
| load.id_w | 9.033 µA/µm |
| stage2.id_w | 1.671 µA/µm |
| bias.gm_id | 5.061 S/A |
| src.L | 2.5 µm |
| pair.L | 1 µm |
| load.L | 0.8 µm |
| stage2.L | 2 µm |
| bias.L | 1.2 µm |
| K_tail | 0.9206  |
| K_2 | 0.778  |
| R_ptat | 4.1 kΩ |
| R_out | 33.02 kΩ |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MSIT | 5.628 | 2.5 | 3.15 | 13.8 | 1.488 |
| MSIT1 | 5.628 | 2.5 | 3.15 | 13.8 | 1.487 |
| MSIT2 | 5.628 | 2.5 | 3.15 | 13.7 | 1.461 |
| MSIT3 | 100 | 1 | 0.0719 | 5.15 | -27.808 |
| MSIT4 | 20 | 0.5 | 26.6 | 4.56e-14 | 1.634 |
| MAMIR1 | 4.198 | 1.2 | 5.06 | 10 | 0.939 |
| MAMIR2 | 3.865 | 1.2 | 5.02 | 9.24 | 0.756 |
| MAMIR3 | 3.266 | 1.2 | 4.91 | 8.3 | 1.184 |
| MADL | 11.56 | 1 | 13.5 | 4.64 | 0.866 |
| MADR | 11.56 | 1 | 13.6 | 4.6 | 0.954 |
| MAMIRL | 0.5135 | 0.8 | 5.6 | 4.64 | 0.775 |
| MAMIRR | 0.5135 | 0.8 | 5.6 | 4.6 | 0.687 |
| MAO | 4.969 | 2 | 7.28 | 8.3 | 1.434 |

Bias source `RREF2` = 4099.52

Bias source `RREF1` = 33025

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 9888 realisable over the whole search, 6652 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 6888 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | vref_v 0.002, vref_pp_mv 37.5, tc20_uv_per_c 20, line_mv_per_v 0.5, isup_ua 0.03, psrr_db 1, startup_us 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 1453 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | vref_pp_mv (surrogate → SPICE) | vref_v | vref_pp_mv | tc20_uv_per_c | line_mv_per_v | isup_ua | psrr_db | startup_us |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 1.362 → 2.74 | 1.203 → 1.203 ✓ | 1.362 → 2.74 ✓ | 13.36 → -3.62 ✓ | -0.2772 → 0.8 ✓ | 73.96 → 74.01 ✓ | 61.57 → 62.04 ✓ | – → 5.433 ✓ |
| 0 | 1 | 1.373 → 2.788 | 1.205 → 1.205 ✓ | 1.373 → 2.788 ✓ | 18.12 → -1.781 ✓ | 0.2598 → 1.016 ✓ | 74.58 → 74.62 ✓ | 59.79 → 60.06 ✓ | – → 5.082 ✓ |
| 0 | 2 | 1.436 → 3.465 | 1.204 → 1.203 ✓ | 1.436 → 3.465 ✓ | 17.23 → -0.5486 ✓ | -1.2 → 0.1184 ✓ | 77.09 → 77.13 ✓ | 75.32 → 77.72 ✓ | – → 5.201 ✓ |
| 0 | 3 | 1.475 → 3.387 | 1.205 → 1.205 ✓ | 1.475 → 3.387 ✓ | 15.4 → 0.2662 ✓ | 0.2107 → 0.8876 ✓ | 75.71 → 75.76 ✓ | 60.34 → 61.15 ✓ | – → 5.148 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| vref_v | 1.20316 |
| isup_ua | 74.014 |
| line_mv_per_v | 0.800212 |
| vref_pp_mv | 2.78629 |
| vref_t20_v | 1.20318 |
| tc20_uv_per_c | -3.37735 |
| psrr_db | 62.0346 |
| vref_end_v | 1.20316 |
| startup_us | 5.43351 |

![siso_ref_PSRR.png](plots/siso_ref_PSRR.png)

## Files

| file | holds |
| --- | --- |
| `bgr_tt08_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
