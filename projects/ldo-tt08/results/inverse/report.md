# Inverse design — ldo-tt08

Generated 2026-11-29 23:20 by `asz inverse ldo-tt08`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising area_um2: 67.44 (surrogate 67.44). Sized schematic: [`ldo_tt08_sized.sch`](ldo_tt08_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

load_tran_mv, line_tran_mv: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| vout_v | ≥ 1.7 ≤ 1.9 | ≥ 1.703 ≤ 1.897 | 1.766 | 1.766 | 1.766 | ✓ |
| load_reg_mv_per_ma | ≤ 10 | ≤ 9.5 | 8.749 | 8.446 | 8.446 | ✓ |
| line_reg_mv_per_v | ≤ 20 | ≤ 19 | 6.2 | 6.14 | 6.14 | ✓ |
| psrr_db | ≥ 40 | ≥ 41 | 44.72 | 44.82 | 44.82 | ✓ |
| pm_deg | ≥ 45 | ≥ 47 | 66.5 | 66.25 | 66.25 | ✓ |
| pm_max_deg | ≥ 45 | ≥ 47 | 85.37 | 85.05 | 85.05 | ✓ |
| load_tran_mv | ≤ 50 | ≤ 50 | – | 6.361 | 6.361 | ✓ |
| line_tran_mv | ≤ 50 | ≤ 50 | – | 31.72 | 31.72 | ✓ |
| ugf_khz | ≥ 2000 | ≥ 2100 | 2100 | 2108 | 2108 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.id_w | 0.3179 µA/µm |
| pload.gm_id | 5.089 S/A |
| nmir.id_w | 2.622 µA/µm |
| bias.id_w | 1.943 µA/µm |
| pass.gm_id | 9.804 S/A |
| pair.L | 0.7 µm |
| pload.L | 1.2 µm |
| nmir.L | 1.5 µm |
| bias.L | 0.5 µm |
| pass.L | 0.5 µm |
| B | 6.787  |
| K_tail | 0.7343  |
| K_out | 1.595  |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MMIRL1 | 1.116 | 1.2 | 5.06 | 2.76 | 1.831 |
| MMIRL | 1.116 | 1.2 | 5.09 | 2.63 | 0.908 |
| MMIRR | 1.116 | 1.2 | 5.06 | 2.66 | 0.908 |
| MO | 7.571 | 1.2 | 4.8 | 19.4 | 0.667 |
| MOT | 43.79 | 0.5 | 9.8 | 82.1 | 1.330 |
| MDL | 8.263 | 0.7 | 17.7 | 2.63 | 1.582 |
| MDR | 8.263 | 0.7 | 17.7 | 2.66 | 1.579 |
| MMIR1 | 5.148 | 0.5 | 14.2 | 10 | 0.736 |
| MMIR2 | 3.78 | 0.5 | 15 | 5.28 | 0.171 |
| MOB | 8.208 | 0.5 | 13 | 22.6 | 1.612 |
| MMIRL2 | 1.054 | 1.5 | 6.79 | 2.76 | 0.779 |
| MMIR3 | 7.151 | 1.5 | 6.7 | 19.4 | 1.917 |

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 8146 realisable over the whole search, 3557 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 6396 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | vout_v 0.003, load_reg_mv_per_ma 0.5, line_reg_mv_per_v 1, psrr_db 1, pm_deg 2, pm_max_deg 2, load_tran_mv 0, line_tran_mv 0, ugf_khz 0.05 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 598 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | area_um2 (surrogate → SPICE) | vout_v | load_reg_mv_per_ma | line_reg_mv_per_v | psrr_db | pm_deg | pm_max_deg | load_tran_mv | line_tran_mv | ugf_khz |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 67.44 → 67.44 | 1.766 → 1.766 ✓ | 8.749 → 8.446 ✓ | 6.2 → 6.14 ✓ | 44.72 → 44.82 ✓ | 66.5 → 66.25 ✓ | 85.37 → 85.05 ✓ | – → 6.361 ✓ | – → 31.72 ✓ | 2100 → 2108 ✓ |
| 0 | 1 | 67.8 → 67.8 | 1.79 → 1.789 ✓ | 9.058 → 8.733 ✓ | 8.548 → 9.284 ✓ | 42.04 → 40.25 ✓ | 78.46 → 78.33 ✓ | 94.98 → 95.15 ✓ | – → 5.28 ✓ | – → 50 ✓ | 2135 → 2145 ✓ |
| 0 | 2 | 68.45 → 68.45 | 1.768 → 1.768 ✓ | 8.661 → 8.757 ✓ | 6.361 → 6.273 ✓ | 44.57 → 44.62 ✓ | 67.88 → 67.72 ✓ | 86.42 → 86.16 ✓ | – → 5.849 ✓ | – → 29.96 ✓ | 2264 → 2257 ✓ |
| 0 | 3 | 72.13 → 72.13 | 1.774 → 1.774 ✓ | 9.166 → 8.885 ✓ | 7.238 → 6.832 ✓ | 43.69 → 43.85 ✓ | 68.78 → 68.49 ✓ | 88.11 → 87.87 ✓ | – → 5.479 ✓ | – → 29.54 ✓ | 2343 → 2368 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| vout_v | 1.76589 |
| isup_ua | 109.624 |
| load_reg_mv_per_ma | 8.44627 |
| line_reg_mv_per_v | 6.1398 |
| iq_ua | 59.5753 |
| lg_db | 68.7802 |
| ugf_khz | 2107.97 |
| pm_deg | 66.2478 |
| lg_max_db | 69.0969 |
| ugf_max_khz | 2536.05 |
| pm_max_deg | 85.0475 |
| psrr_db | 44.8158 |
| vnoise_nv_rthz | 288.613 |
| vnoise_rms_uv_rms | 517.876 |
| load_tran_mv | 6.361 |
| line_tran_mv | 31.72 |

![siso_ldo_LOOP.png](plots/siso_ldo_LOOP.png)

![siso_ldo_PSRR.png](plots/siso_ldo_PSRR.png)

![siso_ldo_NOISE.png](plots/siso_ldo_NOISE.png)

## Files

| file | holds |
| --- | --- |
| `ldo_tt08_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
