# Inverse design — bgr-tt08

Generated 2026-11-29 07:36 by `asz inverse bgr-tt08`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising vref_pp_mv: 1.553 (surrogate 2.503). Sized schematic: [`bgr_tt08_sized.sch`](bgr_tt08_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

startup_us: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| vref_v | ≥ 1 ≤ 1.4 | ≥ 1.002 ≤ 1.398 | 1.211 | 1.211 | 1.211 | ✓ |
| vref_pp_mv | ≤ 250 | ≤ 212.5 | 2.503 | 1.553 | 1.559 | ✓ |
| tc20_uv_per_c | ≥ -1200 ≤ 1200 | ≥ -1180 ≤ 1180 | 23.24 | 2.697 | 2.792 | ✓ |
| line_mv_per_v | ≥ -20 ≤ 20 | ≥ -19.5 ≤ 19.5 | 0.5103 | 1.129 | 1.129 | ✓ |
| isup_ua | ≥ 70 ≤ 85 | ≥ 72.1 ≤ 82.45 | 78.1 | 78.13 | 78.13 | ✓ |
| psrr_db | ≥ 40 | ≥ 41 | 58.36 | 58.57 | 58.57 | ✓ |
| startup_us | ≤ 50 | ≤ 50 | – | 4.812 | 4.812 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| src.gm_id | 12.31 S/A |
| pair.gm_id | 17.62 S/A |
| load.id_w | 2.246 µA/µm |
| stage2.id_w | 0.3958 µA/µm |
| bias.gm_id | 7.997 S/A |
| src.L | 3 µm |
| pair.L | 1.2 µm |
| load.L | 0.8 µm |
| stage2.L | 0.7 µm |
| bias.L | 2.5 µm |
| K_tail | 3.789  |
| K_2 | 0.8481  |
| R_ptat | 10.77 kΩ |
| R_out | 94 kΩ |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MSIT | 43.14 | 3 | 12.3 | 5.25 | 2.251 |
| MSIT1 | 43.14 | 3 | 12.3 | 5.25 | 2.249 |
| MSIT2 | 43.14 | 3 | 12.3 | 5.19 | 1.927 |
| MSIT3 | 100 | 1 | 2.23 | 5.13 | -0.885 |
| MSIT4 | 20 | 0.5 | 25.7 | 1.4e-12 | 2.088 |
| MAMIR1 | 23.98 | 2.5 | 8 | 10 | 0.985 |
| MAMIR2 | 90.85 | 2.5 | 7.89 | 39 | 0.950 |
| MAMIR3 | 20.33 | 2.5 | 8.07 | 8.3 | 0.886 |
| MADL | 194 | 1.2 | 17.6 | 19.7 | 1.034 |
| MADR | 194 | 1.2 | 17.7 | 19.3 | 1.181 |
| MAMIRL | 8.768 | 0.8 | 11.2 | 19.7 | 0.771 |
| MAMIRR | 8.768 | 0.8 | 11.2 | 19.3 | 0.625 |
| MAO | 20.96 | 0.7 | 17.4 | 8.3 | 2.051 |

Bias source `RREF2` = 10774.5

Bias source `RREF1` = 94002.7

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 8990 realisable over the whole search, 2268 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 6888 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | vref_v 0.002, vref_pp_mv 37.5, tc20_uv_per_c 20, line_mv_per_v 0.5, isup_ua 0.03, psrr_db 1, startup_us 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 2081 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | vref_pp_mv (surrogate → SPICE) | vref_v | vref_pp_mv | tc20_uv_per_c | line_mv_per_v | isup_ua | psrr_db | startup_us |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 2.421 → 4.669 | 1.206 → 1.206 ✓ | 2.421 → 4.669 ✓ | -9.405 → 13.04 ✓ | -1.417 → 0.3072 ✓ | 73.77 → 73.77 ✓ | 68.59 → 69.02 ✓ | – → 4.859 ✓ |
| 0 | 1 | 2.458 → 2.538 | 1.221 → 1.221 ✓ | 2.458 → 2.538 ✓ | -21.88 → 13.33 ✓ | 3.01 → 2.077 ✓ | 77.94 → 77.97 ✓ | 53.59 → 53.44 ✓ | – → 4.633 ✓ |
| 0 | 2 | 2.468 → 5.18 | 1.211 → 1.21 ✓ | 2.468 → 5.18 ✓ | 63.59 → 3.703 ✓ | 2.785 → 1.168 ✓ | 75.82 → 75.81 ✓ | 58.52 → 58.73 ✓ | – → 4.961 ✓ |
| 0 | 3 | 2.503 → 1.553 | 1.211 → 1.211 ✓ | 2.503 → 1.553 ✓ | 23.24 → 2.697 ✓ | 0.5103 → 1.129 ✓ | 78.1 → 78.13 ✓ | 58.36 → 58.57 ✓ | – → 4.812 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| vref_v | 1.21075 |
| isup_ua | 78.1299 |
| line_mv_per_v | 1.1287 |
| vref_pp_mv | 1.55879 |
| vref_t20_v | 1.21074 |
| tc20_uv_per_c | 2.79192 |
| psrr_db | 58.5717 |
| vref_end_v | 1.21075 |
| startup_us | 4.8116 |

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
