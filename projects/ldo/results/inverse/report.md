# Inverse design — ldo

Generated 2026-11-06 09:37 by `asz inverse ldo`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Not every spec met in SPICE**: undershoot_mv. The closest design is below; see [how it was found](#3--how-it-was-found) for whether the specs are within this design space's reach.

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

undershoot_mv, overshoot_mv: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| vout_v | ≥ 1.188 ≤ 1.212 | ≥ 1.191 ≤ 1.209 | 1.201 | 1.201 | 1.201 | ✓ |
| dropout_err_mv | ≤ 12 | ≤ 10 | 7.868 | 8.08 | 8.08 | ✓ |
| load_reg_mv_per_ma | ≤ 1 | ≤ 0.9 | 0.8416 | 0.8935 | 0.8935 | ✓ |
| line_reg_mv_per_v | ≤ 10 | ≤ 8 | 7.05 | 5.912 | 5.912 | ✓ |
| psrr_db | ≥ 40 | ≥ 41.5 | 65.75 | 65.54 | 65.54 | ✓ |
| pm_heavy_deg | ≥ 45 | ≥ 47 | 52.47 | 52.27 | 52.27 | ✓ |
| pm_light_deg | ≥ 45 | ≥ 47 | 89.62 | 89.59 | 89.59 | ✓ |
| iq_ua | ≤ 50 | ≤ 48.5 | 3.39 | 3.384 | 3.384 | ✓ |
| undershoot_mv | ≤ 5 | ≤ 5 | – | 8.696 | 8.696 | ✗ |
| overshoot_mv | ≤ 5 | ≤ 5 | – | -0.367 | -0.367 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 17.41  |
| load.gm_id | 11.15  |
| tail.gm_id | 11.84  |
| pass.gm_id | 6.617  |
| pair.L | 0.5  |
| load.L | 0.9  |
| tail.L | 0.7  |
| pass.L | 0.16  |
| I_tail | 3.376 µA |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M3 | 1.753 | 0.9 | 11.2 | 1.69 | 0.934 |
| M1 | 0.8521 | 0.5 | 17.4 | 1.69 | 0.305 |
| M4 | 1.753 | 0.9 | 11.2 | 1.69 | 0.868 |
| M2 | 0.8521 | 0.5 | 17.4 | 1.69 | 0.372 |
| M5 | 0.8507 | 0.7 | 11.8 | 3.38 | 0.098 |
| MP | 740.2 | 0.16 | 6.62 | 1e+04 | 0.297 |

Bias source `V1` = 0.76128

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 5794 realisable over the whole search, 48 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 4428 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 0 | vout_v 0.003, dropout_err_mv 2, load_reg_mv_per_ma 0.1, line_reg_mv_per_v 2, psrr_db 1.5, pm_heavy_deg 2, pm_light_deg 2, iq_ua 0.03, undershoot_mv 0, overshoot_mv 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 378 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | iq_ua (surrogate → SPICE) | vout_v | dropout_err_mv | load_reg_mv_per_ma | line_reg_mv_per_v | psrr_db | pm_heavy_deg | pm_light_deg | iq_ua | undershoot_mv | overshoot_mv |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 3.357 → 3.347 | 1.201 → 1.201 ✓ | 4.334 → 4.363 ✓ | 0.8673 → 0.9126 ✓ | 4.768 → 4.354 ✓ | 65.42 → 65.44 ✓ | 49.39 → 49.08 ✓ | 89.55 → 89.53 ✓ | 3.357 → 3.347 ✓ | – → 10.03 ✗ | – → -0.273 ✓ |
| 0 | 1 | 3.39 → 3.384 | 1.201 → 1.201 ✓ | 7.868 → 8.08 ✓ | 0.8416 → 0.8935 ✓ | 7.05 → 5.912 ✓ | 65.75 → 65.54 ✓ | 52.47 → 52.27 ✓ | 89.62 → 89.59 ✓ | 3.39 → 3.384 ✓ | – → 8.696 ✗ | – → -0.367 ✓ |
| 0 | 2 | 3.408 → 3.404 | 1.201 → 1.201 ✓ | 0.8563 → 0.7639 ✓ | 0.8605 → 0.9115 ✓ | 3.547 → 2.848 ✓ | 63.12 → 63.42 ✓ | 50.31 → 50.06 ✓ | 89.59 → 89.58 ✓ | 3.408 → 3.404 ✓ | – → 9.6 ✗ | – → -0.353 ✓ |
| 0 | 3 | 3.734 → 3.732 | 1.201 → 1.201 ✓ | 1.365 → 1.282 ✓ | 0.8805 → 0.8925 ✓ | 5.256 → 4.845 ✓ | 70.37 → 70.59 ✓ | 49.31 → 49.12 ✓ | 89.5 → 89.46 ✓ | 3.734 → 3.732 ✓ | – → 10.02 ✗ | – → -0.216 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| vout_v | 1.2012 |
| ignd_ua | 3.37829 |
| load_reg_mv_per_ma | 0.89352 |
| line_reg_mv_per_v | 5.9118 |
| dropout_err_mv | 8.07963 |
| iq_ua | 3.38422 |
| lg_heavy_db | 54.6423 |
| ugf_heavy_khz | 215.473 |
| pm_heavy_deg | 52.2696 |
| lg_light_db | 52.1468 |
| ugf_light_khz | 1.08456 |
| pm_light_deg | 89.5873 |
| psrr_db | 65.5393 |
| undershoot_mv | 8.696 |
| overshoot_mv | -0.367 |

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
