# Inverse design — bgr-ihp

Generated 2026-11-30 00:49 by `asz inverse bgr-ihp`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising isup_ua: 129.3 (surrogate 128.3). Sized schematic: [`bgr_ihp_sized.sch`](bgr_ihp_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| vref_v | ≥ 0.57 ≤ 0.63 | ≥ 0.572 ≤ 0.628 | 0.5981 | 0.5982 | 0.5982 | ✓ |
| vref_pp_mv | ≤ 4 | ≤ 3.4 | 3.382 | 2.672 | 2.672 | ✓ |
| tc20_uv_per_c | ≥ -50 ≤ 50 | ≥ -45 ≤ 45 | -6.133 | 22.98 | 22.98 | ✓ |
| line_mv_per_v | ≥ -10 ≤ 10 | ≥ -9.5 ≤ 9.5 | 9.019 | 9.166 | 9.166 | ✓ |
| isup_ua | ≤ 190 | ≤ 184.3 | 128.3 | 129.3 | 129.3 | ✓ |
| psrr_db | ≥ 40 | ≥ 41 | 41.16 | 41.04 | 41.04 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| core.gm_id | 23.99 S/A |
| src.gm_id | 8.269 S/A |
| pair.gm_id | 13.2 S/A |
| load.gm_id | 5.424 S/A |
| stage2.gm_id | 6.63 S/A |
| bias.gm_id | 9.072 S/A |
| core.L | 3 µm |
| src.L | 2.08 µm |
| pair.L | 2 µm |
| load.L | 7 µm |
| stage2.L | 9.75 µm |
| bias.L | 2.08 µm |
| K_out | 0.4147  |
| K_tail | 0.05293  |
| R_ptat | 87.91 kΩ |
| R_ctat | 103.6 kΩ |
| R_out | 120.3 kΩ |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M1 | 4.554 | 3 | 12.6 | 4.7 | 0.172 |
| M2 | 13.39 | 3 | 24 | 1.48 | 0.120 |
| M3 | 4.568 | 2.08 | 8.27 | 4.7 | 0.627 |
| M4 | 4.568 | 2.08 | 8.27 | 4.7 | 0.625 |
| M5 | 4.872 | 2.08 | 8.29 | 4.95 | 0.363 |
| M6 | 1 | 1 | 25.2 | 0.0684 | 0.253 |
| M7 | 1 | 1 | 8.82e-07 | 1.57e-09 | -2000.000 |
| M8 | 0.15 | 10 | 11 | 0.0684 | 0.686 |
| M9 | 0.2 | 4 | 30.3 | 1.86e-07 | 0.803 |
| MA1 | 6.69 | 2 | 13.1 | 2.23 | 0.129 |
| MA2 | 6.69 | 2 | 13.2 | 2.2 | 0.255 |
| MA3 | 0.6732 | 7 | 5.41 | 2.23 | 0.198 |
| MA4 | 0.6732 | 7 | 5.42 | 2.2 | 0.074 |
| MA5 | 5.119 | 2.08 | 8.83 | 4.43 | 0.124 |
| MA6 | 18.87 | 9.75 | 6.63 | 29.2 | 0.332 |
| MA7 | 40.1 | 2.08 | 9.59 | 29.2 | 0.357 |
| MA9 | 96.71 | 2.08 | 9.07 | 80 | 0.329 |

Bias source `R1` = 103623

Bias source `R2` = 120267

Bias source `R3` = 87913.1

## 3 · How it was found

1. **Screen** — 1500 designs from a Latin hypercube over the design space, on the surrogate: 3861 realisable over the whole search, 145 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 4284 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | vref_v 0.002, vref_pp_mv 0.6, tc20_uv_per_c 5, line_mv_per_v 0.5, isup_ua 0.03, psrr_db 1 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 2012 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | isup_ua (surrogate → SPICE) | vref_v | vref_pp_mv | tc20_uv_per_c | line_mv_per_v | isup_ua | psrr_db |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 128.3 → 129.3 | 0.5981 → 0.5982 ✓ | 3.382 → 2.672 ✓ | -6.133 → 22.98 ✓ | 9.019 → 9.166 ✓ | 128.3 → 129.3 ✓ | 41.16 → 41.04 ✓ |
| 0 | 1 | 130.4 → 130.5 | 0.6 → 0.5993 ✓ | 3.174 → 3.632 ✓ | 38.12 → 35.04 ✓ | 6.541 → 6.48 ✓ | 130.4 → 130.5 ✓ | 44.19 → 44.12 ✓ |
| 0 | 2 | 130.7 → 130.7 | 0.6247 → 0.6248 ✓ | 2.961 → 2.405 ✓ | -25.28 → 24.86 ✓ | 7.224 → 7.14 ✓ | 130.7 → 130.7 ✓ | 43.39 → 43.29 ✓ |
| 0 | 3 | 130.9 → 131.1 | 0.6113 → 0.6096 ✓ | 2.633 → 2.508 ✓ | 36.25 → 24.13 ✓ | 4.453 → 3.894 ✓ | 130.9 → 131.1 ✓ | 48.61 → 48.68 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| vref_v | 0.598209 |
| isup_ua | 129.321 |
| line_mv_per_v | 9.16613 |
| vref_pp_mv | 2.67245 |
| vref_t20_v | 0.597949 |
| tc20_uv_per_c | 22.9755 |
| psrr_db | 41.0446 |
| vref_end_v | 0.619759 |
| startup_us | 29.895 |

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
