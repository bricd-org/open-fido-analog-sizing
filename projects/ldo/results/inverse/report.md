# Inverse design — ldo

Generated 2026-11-05 18:34 by `asz inverse ldo`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Not every spec met in SPICE**: undershoot_mv. The closest design is below; see [how it was found](#3--how-it-was-found) for whether the specs are within this design space's reach.

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

undershoot_mv, overshoot_mv: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| vout_v | ≥ 1.188 ≤ 1.212 | ≥ 1.191 ≤ 1.209 | 1.201 | 1.201 | 1.201 | ✓ |
| dropout_err_mv | ≤ 12 | ≤ 10 | 4.898 | 3.454 | 3.454 | ✓ |
| load_reg_mv_per_ma | ≤ 1 | ≤ 0.9 | 0.8991 | 0.8649 | 0.8649 | ✓ |
| line_reg_mv_per_v | ≤ 10 | ≤ 8 | 3.389 | 3.132 | 3.132 | ✓ |
| psrr_db | ≥ 40 | ≥ 41.5 | 65.46 | 65.07 | 65.07 | ✓ |
| pm_heavy_deg | ≥ 45 | ≥ 47 | 60.12 | 59.75 | 59.75 | ✓ |
| pm_light_deg | ≥ 45 | ≥ 47 | 89.74 | 89.74 | 89.74 | ✓ |
| iq_ua | ≤ 50 | ≤ 48.5 | 5.356 | 5.358 | 5.358 | ✓ |
| undershoot_mv | ≤ 5 | ≤ 5 | – | 6.515 | 6.515 | ✗ |
| overshoot_mv | ≤ 5 | ≤ 5 | – | -0.577 | -0.577 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 16.43  |
| load.gm_id | 13.22  |
| tail.gm_id | 13.37  |
| pass.gm_id | 6.89  |
| pair.L | 0.5  |
| load.L | 1  |
| tail.L | 0.4  |
| pass.L | 0.16  |
| I_tail | 5.33 µA |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M1 | 1.075 | 0.5 | 16.4 | 2.67 | 0.325 |
| M2 | 1.075 | 0.5 | 16.5 | 2.66 | 0.391 |
| M3 | 5.424 | 1 | 13.2 | 2.67 | 0.949 |
| M4 | 5.424 | 1 | 13.2 | 2.66 | 0.883 |
| M5 | 1.096 | 0.4 | 13.4 | 5.33 | 0.104 |
| MP | 804.4 | 0.16 | 6.89 | 1e+04 | 0.309 |

Bias source `V1` = 0.762616

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 5601 realisable over the whole search, 13 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 4428 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 0 | vout_v 0.003, dropout_err_mv 2, load_reg_mv_per_ma 0.1, line_reg_mv_per_v 2, psrr_db 1.5, pm_heavy_deg 2, pm_light_deg 2, iq_ua 0.03, undershoot_mv 0, overshoot_mv 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 667 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | iq_ua (surrogate → SPICE) | vout_v | dropout_err_mv | load_reg_mv_per_ma | line_reg_mv_per_v | psrr_db | pm_heavy_deg | pm_light_deg | iq_ua | undershoot_mv | overshoot_mv |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 3.042 → 3.029 | 1.202 → 1.202 ✓ | 8.554 → 8.255 ✓ | 0.8819 → 0.8887 ✓ | 7.091 → 4.996 ✓ | 63.29 → 62.5 ✓ | 50.68 → 50.06 ✓ | 89.57 → 89.57 ✓ | 3.042 → 3.029 ✓ | – → 9.572 ✗ | – → -0.265 ✓ |
| 0 | 1 | 3.333 → 3.333 | 1.201 → 1.201 ✓ | 6.571 → 5.703 ✓ | 0.8379 → 0.8591 ✓ | 5.575 → 3.692 ✓ | 66.16 → 65.75 ✓ | 48.76 → 48.3 ✓ | 89.4 → 89.42 ✓ | 3.333 → 3.333 ✓ | – → 10.41 ✗ | – → -0.078 ✓ |
| 0 | 2 | 3.614 → 3.6 | 1.201 → 1.202 ✓ | 1.223 → 0.2916 ✓ | 0.8792 → 0.9125 ✓ | 5.605 → 3.297 ✓ | 61.34 → 60.73 ✓ | 55.03 → 54.42 ✓ | 89.71 → 89.71 ✓ | 3.614 → 3.6 ✓ | – → 7.953 ✗ | – → -0.534 ✓ |
| 0 | 3 | 5.356 → 5.358 | 1.201 → 1.201 ✓ | 4.898 → 3.454 ✓ | 0.8991 → 0.8649 ✓ | 3.389 → 3.132 ✓ | 65.46 → 65.07 ✓ | 60.12 → 59.75 ✓ | 89.74 → 89.74 ✓ | 5.356 → 5.358 ✓ | – → 6.515 ✗ | – → -0.577 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| vout_v | 1.20116 |
| ignd_ua | 5.3466 |
| load_reg_mv_per_ma | 0.864859 |
| line_reg_mv_per_v | 3.13201 |
| dropout_err_mv | 3.4543 |
| iq_ua | 5.358 |
| lg_heavy_db | 54.9028 |
| ugf_heavy_khz | 268.434 |
| pm_heavy_deg | 59.7451 |
| lg_light_db | 52.3841 |
| ugf_light_khz | 1.1145 |
| pm_light_deg | 89.7387 |
| psrr_db | 65.0746 |
| undershoot_mv | 6.515 |
| overshoot_mv | -0.577 |

![siso_ldo_LOOP.png](plots/siso_ldo_LOOP.png)

![siso_ldo_PSRR.png](plots/siso_ldo_PSRR.png)

![siso_ldo_TRAN.png](plots/siso_ldo_TRAN.png)

## Files

| file | holds |
| --- | --- |
| `ldo_pmos_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
