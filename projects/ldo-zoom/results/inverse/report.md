# Inverse design — ldo-zoom

Generated 2026-12-15 05:19 by `asz inverse ldo-zoom`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising iq_ua: 22.75 (surrogate 22.65). Sized schematic: [`ldo_sized.sch`](ldo_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

dropout_mv, dvout_mv, ring_mv, min_vov_mv, min_vdsm_mv: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| vout_v | ≥ 1.584 ≤ 1.616 | ≥ 1.587 ≤ 1.613 | 1.593 | 1.593 | 1.593 | ✓ |
| iq_ua | ≤ 70 | ≤ 67.9 | 22.65 | 22.75 | 22.75 | ✓ |
| pm_l1_deg | ≥ 60 | ≥ 63 | 63.88 | 63.64 | 63.64 | ✓ |
| pm_l2_deg | ≥ 60 | ≥ 63.35 | 64.01 | 64.3 | 64.3 | ✓ |
| pm_l3_deg | ≥ 60 | ≥ 63.46 | 63.77 | 64.33 | 64.34 | ✓ |
| eff_pct | ≥ 67.5 | ≥ 68 | 84.83 | 84.8 | 84.8 | ✓ |
| dropout_mv | ≤ 80 | ≤ 80 | – | 18.89 | 18.89 | ✓ |
| load_reg_pct | ≤ 0.4 | ≤ 0.38 | 0.05086 | 0.05336 | 0.05336 | ✓ |
| line_reg_pct | ≤ 0.25 | ≤ 0.23 | 0.1834 | 0.2011 | 0.2011 | ✓ |
| psrr_l1_db | ≥ 30 | ≥ 31 | 36.78 | 36.75 | 36.75 | ✓ |
| psrr_l2_db | ≥ 30 | ≥ 31 | 36.66 | 36.62 | 36.62 | ✓ |
| psrr_l3_db | ≥ 30 | ≥ 31 | 36.51 | 36.48 | 36.48 | ✓ |
| dvout_mv | ≤ 20 | ≤ 20 | – | 16.8 | 16.8 | ✓ |
| ring_mv | ≤ 0.5 | ≤ 0.5 | – | 0 | 0 | ✓ |
| min_vov_mv | ≥ 10 | ≥ 10 | – | 37.96 | 37.96 | ✓ |
| min_vdsm_mv | ≥ 50 | ≥ 50 | – | 52.48 | 52.46 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| bias.gm_id | 13.14 S/A |
| pair.gm_id | 15.31 S/A |
| load.gm_id | 13.98 S/A |
| stage2.gm_id | 13.66 S/A |
| pass.gm_id | 10.26 S/A |
| bias.L | 0.15 µm |
| pair.L | 0.5 µm |
| load.L | 0.6 µm |
| stage2.L | 0.17 µm |
| pass.L | 0.15 µm |
| I_B | 1.88 µA |
| K_tail | 3.897  |
| K_2 | 3.719  |
| R_z | 193.6 kΩ |
| R_2 | 39.19 kΩ |
| C_c | 8.584 pF |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MB | 0.9942 | 0.15 | 13.1 | 1.88 | 0.575 |
| MT | 3.874 | 0.15 | 14.2 | 4.55 | 0.280 |
| M7 | 3.698 | 0.15 | 12.4 | 9.02 | 0.746 |
| M1 | 4.205 | 0.5 | 15.3 | 2.27 | 0.518 |
| M2 | 4.205 | 0.5 | 15.3 | 2.29 | 0.447 |
| M3 | 0.7286 | 0.6 | 14 | 2.27 | 0.588 |
| M4 | 0.7286 | 0.6 | 14 | 2.29 | 0.658 |
| M6 | 0.7263 | 0.17 | 13.7 | 9.02 | 0.747 |
| MP | 256.2 | 0.15 | 10.3 | 1.01e+03 | 0.011 |

Bias source `IB` = 1.88048e-06

Bias source `RZ` = 193578

Bias source `R1` = 184731

Bias source `R2` = 39185.2

Bias source `CC` = 8.58426e-12

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 8055 realisable over the whole search, 14 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 7872 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | vout_v 0.003, iq_ua 0.03, pm_l1_deg 3, pm_l2_deg 3.35, pm_l3_deg 3.46, eff_pct 0.5, dropout_mv 0, load_reg_pct 0.02, line_reg_pct 0.02, psrr_l1_db 1, psrr_l2_db 1, psrr_l3_db 1, dvout_mv 0, ring_mv 0, min_vov_mv 0, min_vdsm_mv 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall, or by the surrogate's error at the candidates where that was larger, and searched again, skipping the designs SPICE had checked.
   Total: 989 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | iq_ua (surrogate → SPICE) | vout_v | iq_ua | pm_l1_deg | pm_l2_deg | pm_l3_deg | eff_pct | dropout_mv | load_reg_pct | line_reg_pct | psrr_l1_db | psrr_l2_db | psrr_l3_db | dvout_mv | ring_mv | min_vov_mv | min_vdsm_mv |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 22.65 → 22.75 | 1.593 → 1.593 ✓ | 22.65 → 22.75 ✓ | 63.88 → 63.64 ✓ | 64.01 → 64.3 ✓ | 63.77 → 64.33 ✓ | 84.83 → 84.8 ✓ | – → 18.89 ✓ | 0.05086 → 0.05336 ✓ | 0.1834 → 0.2011 ✓ | 36.78 → 36.75 ✓ | 36.66 → 36.62 ✓ | 36.51 → 36.48 ✓ | – → 16.8 ✓ | – → 0 ✓ | – → 37.96 ✓ | – → 52.48 ✓ |
| 0 | 1 | 22.99 → 23.04 | 1.59 → 1.591 ✓ | 22.99 → 23.04 ✓ | 64.53 → 64.15 ✓ | 64.34 → 64.13 ✓ | 63.81 → 63.66 ✓ | 84.64 → 84.65 ✓ | – → 18.68 ✓ | 0.07794 → 0.07493 ✓ | 0.2071 → 0.2014 ✓ | 36.26 → 36.44 ✓ | 36.36 → 36.54 ✓ | 36.38 → 36.56 ✓ | – → 16.54 ✓ | – → 0 ✓ | – → 43.22 ✓ | – → 57.2 ✓ |
| 0 | 2 | 23.1 → 23.21 | 1.593 → 1.593 ✓ | 23.1 → 23.21 ✓ | 63.73 → 63.73 ✓ | 63.98 → 64.17 ✓ | 63.87 → 64.06 ✓ | 84.76 → 84.72 ✓ | – → 19.26 ✓ | 0.05499 → 0.05648 ✓ | 0.2048 → 0.2105 ✓ | 36.31 → 36.37 ✓ | 36.19 → 36.24 ✓ | 36 → 36.08 ✓ | – → 16.63 ✓ | – → 0 ✓ | – → 41.71 ✓ | – → 52.48 ✓ |
| 0 | 3 | 23.18 → 23.26 | 1.593 → 1.592 ✓ | 23.18 → 23.26 ✓ | 64.56 → 64.48 ✓ | 65.6 → 65.73 ✓ | 65.91 → 66.16 ✓ | 84.73 → 84.71 ✓ | – → 18.97 ✓ | 0.06273 → 0.06019 ✓ | 0.2074 → 0.2147 ✓ | 36.17 → 36.2 ✓ | 35.99 → 36.07 ✓ | 35.79 → 35.91 ✓ | – → 17.48 ✓ | – → 0 ✓ | – → 37.16 ✓ | – → 55.15 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| vout_v | 1.59287 |
| iq_ua | 22.7495 |
| load_reg_pct | 0.0533581 |
| line_reg_pct | 0.201115 |
| eff_pct | 84.8036 |
| pm_l1_deg | 63.6403 |
| pm_l2_deg | 64.2971 |
| pm_l3_deg | 64.3356 |
| psrr_l1_db | 36.7502 |
| psrr_l2_db | 36.6232 |
| psrr_l3_db | 36.4755 |
| dropout_mv | 18.8878 |
| dvout_mv | 16.805 |
| ring_mv | 0 |
| min_vov_mv | 37.9563 |
| min_vdsm_mv | 52.4628 |

![siso_ldo_LOOP.png](plots/siso_ldo_LOOP.png)

![siso_ldo_TRAN.png](plots/siso_ldo_TRAN.png)

## Files

| file | holds |
| --- | --- |
| `ldo_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
