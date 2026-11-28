# Inverse design — bgr-ihp

Generated 2026-11-27 10:02 by `asz inverse bgr-ihp`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising isup_ua: 128.3 (surrogate 127.4). Sized schematic: [`bgr_ihp_sized.sch`](bgr_ihp_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| vref_v | ≥ 0.57 ≤ 0.63 | ≥ 0.572 ≤ 0.628 | 0.6172 | 0.6181 | 0.6181 | ✓ |
| vref_pp_mv | ≤ 4 | ≤ 3.4 | 2.843 | 3.285 | 3.285 | ✓ |
| tc20_uv_per_c | ≥ -50 ≤ 50 | ≥ -45 ≤ 45 | -6.728 | 33.7 | 33.7 | ✓ |
| line_mv_per_v | ≥ -10 ≤ 10 | ≥ -9.5 ≤ 9.5 | 4.814 | 4.346 | 4.346 | ✓ |
| isup_ua | ≤ 190 | ≤ 184.3 | 127.4 | 128.3 | 128.3 | ✓ |
| psrr_db | ≥ 40 | ≥ 41 | 47.96 | 47.83 | 47.83 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| core.gm_id | 23.72 S/A |
| src.gm_id | 6.628 S/A |
| pair.gm_id | 9.343 S/A |
| load.gm_id | 7.343 S/A |
| stage2.gm_id | 4.998 S/A |
| bias.gm_id | 10.01 S/A |
| core.L | 3 µm |
| src.L | 10 µm |
| pair.L | 2.08 µm |
| load.L | 7 µm |
| stage2.L | 9.75 µm |
| bias.L | 1.5 µm |
| K_out | 0.4136  |
| K_tail | 0.04034  |
| R_ptat | 123.3 kΩ |
| R_ctat | 111.5 kΩ |
| R_out | 132.8 kΩ |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M1 | 3.401 | 3 | 11.6 | 4.36 | 0.185 |
| M2 | 10 | 3 | 23.7 | 1.17 | 0.127 |
| M3 | 12.7 | 10 | 6.63 | 4.36 | 0.540 |
| M4 | 12.7 | 10 | 6.63 | 4.36 | 0.542 |
| M5 | 13.55 | 10 | 6.64 | 4.63 | 0.284 |
| M6 | 1 | 1 | 24 | 0.089 | 0.259 |
| M7 | 1 | 1 | 8.22e-07 | 1.96e-09 | -2000.000 |
| M8 | 0.15 | 10 | 9.88 | 0.089 | 0.655 |
| M9 | 0.2 | 4 | 30.4 | 1.87e-07 | 0.776 |
| MA1 | 2.301 | 2.08 | 9.42 | 1.68 | 0.253 |
| MA2 | 2.301 | 2.08 | 9.34 | 1.7 | 0.153 |
| MA3 | 0.9989 | 7 | 7.37 | 1.68 | 0.194 |
| MA4 | 0.9989 | 7 | 7.34 | 1.7 | 0.292 |
| MA5 | 3.559 | 1.5 | 9.67 | 3.38 | 0.062 |
| MA6 | 10.74 | 9.75 | 5 | 30.3 | 0.166 |
| MA7 | 36.49 | 1.5 | 10.4 | 30.3 | 0.442 |
| MA9 | 88.22 | 1.5 | 10 | 80 | 0.326 |

Bias source `R1` = 111493

Bias source `R2` = 132830

Bias source `R3` = 123311

## 3 · How it was found

1. **Screen** — 1500 designs from a Latin hypercube over the design space, on the surrogate: 3927 realisable over the whole search, 186 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 4284 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | vref_v 0.002, vref_pp_mv 0.6, tc20_uv_per_c 5, line_mv_per_v 0.5, isup_ua 0.03, psrr_db 1 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 2337 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | isup_ua (surrogate → SPICE) | vref_v | vref_pp_mv | tc20_uv_per_c | line_mv_per_v | isup_ua | psrr_db |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 127.4 → 128.3 | 0.6172 → 0.6181 ✓ | 2.843 → 3.285 ✓ | -6.728 → 33.7 ✓ | 4.814 → 4.346 ✓ | 127.4 → 128.3 ✓ | 47.96 → 47.83 ✓ |
| 0 | 1 | 128.2 → 129.3 | 0.601 → 0.6016 ✓ | 2.865 → 3.352 ✓ | 22.82 → 34.09 ✓ | 4.203 → 3.827 ✓ | 128.2 → 129.3 ✓ | 49.05 → 48.91 ✓ |
| 0 | 2 | 129.2 → 130 | 0.5893 → 0.5898 ✓ | 3.379 → 3.827 ✓ | 42.89 → 37.81 ✓ | 7.917 → 8.645 ✓ | 129.2 → 130 ✓ | 41.85 → 41.66 ✓ |
| 0 | 3 | 130.9 → 131.6 | 0.6015 → 0.6003 ✓ | 2.29 → 2.47 ✓ | -9.888 → 25.79 ✓ | 6.947 → 6.938 ✓ | 130.9 → 131.6 ✓ | 43.53 → 43.48 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| vref_v | 0.618097 |
| isup_ua | 128.268 |
| line_mv_per_v | 4.3456 |
| vref_pp_mv | 3.28458 |
| vref_t20_v | 0.617778 |
| tc20_uv_per_c | 33.6997 |
| psrr_db | 47.8328 |
| vref_end_v | 0.775952 |
| startup_us | 10.0174 |

![siso_ref_PSRR.png](plots/siso_ref_PSRR.png)

## Files

| file | holds |
| --- | --- |
| `bgr_ihp_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
