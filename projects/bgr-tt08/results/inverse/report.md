# Inverse design — bgr-tt08

Generated 2026-11-27 08:40 by `asz inverse bgr-tt08`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising vref_pp_mv: 1.681 (surrogate 2.71). Sized schematic: [`bgr_tt08_sized.sch`](bgr_tt08_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

startup_us: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| vref_v | ≥ 1 ≤ 1.4 | ≥ 1.002 ≤ 1.398 | 1.207 | 1.208 | 1.208 | ✓ |
| vref_pp_mv | ≤ 250 | ≤ 212.5 | 2.71 | 1.681 | 1.687 | ✓ |
| tc20_uv_per_c | ≥ -1200 ≤ 1200 | ≥ -1180 ≤ 1180 | 1.418 | 4.657 | 4.754 | ✓ |
| line_mv_per_v | ≥ -20 ≤ 20 | ≥ -19.5 ≤ 19.5 | 3.643 | 3.331 | 3.331 | ✓ |
| isup_ua | ≥ 70 ≤ 85 | ≥ 72.1 ≤ 82.45 | 72.97 | 72.99 | 72.99 | ✓ |
| psrr_db | ≥ 40 | ≥ 41 | 49.46 | 49.7 | 49.7 | ✓ |
| startup_us | ≤ 50 | ≤ 50 | – | 4.505 | 4.505 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| src.gm_id | 9.297 S/A |
| pair.gm_id | 21.22 S/A |
| load.id_w | 1.29 µA/µm |
| stage2.id_w | 0.4793 µA/µm |
| bias.gm_id | 13.05 S/A |
| src.L | 1 µm |
| pair.L | 0.6 µm |
| load.L | 2.5 µm |
| stage2.L | 1.5 µm |
| bias.L | 0.8 µm |
| K_tail | 3.467  |
| K_2 | 0.6957  |
| R_ptat | 12.97 kΩ |
| R_out | 110.9 kΩ |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MSIT | 4.264 | 1 | 9.3 | 4.48 | 2.227 |
| MSIT1 | 4.264 | 1 | 9.3 | 4.48 | 2.223 |
| MSIT2 | 4.264 | 1 | 9.31 | 4.4 | 1.878 |
| MSIT3 | 100 | 1 | 1.46 | 5.14 | -1.358 |
| MSIT4 | 20 | 0.5 | 25.8 | 1.11e-12 | 2.060 |
| MAMIR1 | 19.46 | 0.8 | 13 | 10 | 0.939 |
| MAMIR2 | 67.48 | 0.8 | 12.8 | 37.3 | 1.202 |
| MAMIR3 | 13.54 | 0.8 | 13 | 7.16 | 1.009 |
| MADL | 424.5 | 0.6 | 21.2 | 18.7 | 0.809 |
| MADR | 424.5 | 0.6 | 21.2 | 18.6 | 0.961 |
| MAMIRL | 14.48 | 2.5 | 7.4 | 18.7 | 0.768 |
| MAMIRR | 14.48 | 2.5 | 7.4 | 18.6 | 0.616 |
| MAO | 14.93 | 1.5 | 13.7 | 7.16 | 1.991 |

Bias source `RREF2` = 12972.6

Bias source `RREF1` = 110919

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 8472 realisable over the whole search, 1605 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 6888 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 3 | vref_v 0.002, vref_pp_mv 37.5, tc20_uv_per_c 20, line_mv_per_v 0.5, isup_ua 0.03, psrr_db 1, startup_us 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 6675 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | vref_pp_mv (surrogate → SPICE) | vref_v | vref_pp_mv | tc20_uv_per_c | line_mv_per_v | isup_ua | psrr_db | startup_us |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 2.464 → nan | 1.213 → nan ✗ | 2.464 → nan ✗ | -30.12 → nan ✗ | 7.998 → nan ✗ | 76.8 → nan ✗ | 44.03 → nan ✗ | – → nan ✗ |
| 0 | 1 | 2.71 → 1.681 | 1.207 → 1.208 ✓ | 2.71 → 1.681 ✓ | 1.418 → 4.657 ✓ | 3.643 → 3.331 ✓ | 72.97 → 72.99 ✓ | 49.46 → 49.7 ✓ | – → 4.505 ✓ |
| 0 | 2 | 2.999 → 2.333 | 1.212 → 1.211 ✓ | 2.999 → 2.333 ✓ | -10.5 → 7.49 ✓ | 2.133 → 4.58 ✓ | 79.9 → 79.87 ✓ | 46.82 → 46.92 ✓ | – → 5.041 ✓ |
| 0 | 3 | 3.02 → 2.954 | 1.209 → 1.209 ✓ | 3.02 → 2.954 ✓ | 26.26 → 18.35 ✓ | 1.187 → 1.348 ✓ | 81.4 → 81.44 ✓ | 56.85 → 57.2 ✓ | – → 4.326 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| vref_v | 1.20763 |
| isup_ua | 72.9869 |
| line_mv_per_v | 3.33107 |
| vref_pp_mv | 1.68731 |
| vref_t20_v | 1.20761 |
| tc20_uv_per_c | 4.75419 |
| psrr_db | 49.6988 |
| vref_end_v | 1.20763 |
| startup_us | 4.50467 |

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
