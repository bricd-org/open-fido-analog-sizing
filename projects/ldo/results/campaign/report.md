# Test campaign — ldo

Generated 2026-11-06 08:22 by `asz campaign ldo`: 23 spec sets sized on **one** calibrated surrogate, every answer checked in SPICE. Method: [the campaign](../../../../src/analog_sizing/inverse/README.md#test-campaign).

> **19 of 20 achievable cases met every spec in SPICE** (19 in the first round); 3 of 3 impossible cases were recognised as such. 92 designs simulated in all — 4.0 per case — in 48 min.

## 1 · The cases

*hand*: written for a purpose; *generated*: built from a design the surrogate can realise (achievable by construction — its own objective is an upper bound); *impossible*: asked for what the circuit cannot do.

| case | kind | specs | minimise | outcome | objective, surrogate → SPICE | rounds | SPICE designs |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| spec-sheet | hand | vout_v ≥ 1.188 and ≤ 1.212; dropout_err_mv ≤ 12; load_reg_mv_per_ma ≤ 1; line_reg_mv_per_v ≤ 10; psrr_db ≥ 40; pm_heavy_deg ≥ 45; pm_light_deg ≥ 45; iq_ua ≤ 50; undershoot_mv ≤ 5; overshoot_mv ≤ 5 | iq_ua | missed in SPICE | 12.46 → 12.46 | 1 | 4 |
| spec-sheet-ugf | hand | vout_v ≥ 1.188 and ≤ 1.212; dropout_err_mv ≤ 12; load_reg_mv_per_ma ≤ 1; line_reg_mv_per_v ≤ 10; psrr_db ≥ 40; pm_heavy_deg ≥ 45; pm_light_deg ≥ 45; iq_ua ≤ 50; ugf_heavy_khz ≥ 330; undershoot_mv ≤ 5; overshoot_mv ≤ 5 | iq_ua | met in SPICE | 13.28 → 13.25 | 1 | 4 |
| tight-load-reg | hand | load_reg_mv_per_ma ≤ 0.7; psrr_db ≥ 40; pm_heavy_deg ≥ 45; pm_light_deg ≥ 45; vout_v ≥ 1.188 and ≤ 1.212 | iq_ua | met in SPICE | 6.698 → 6.704 | 1 | 4 |
| high-psrr | hand | psrr_db ≥ 65; load_reg_mv_per_ma ≤ 1; pm_heavy_deg ≥ 45; pm_light_deg ≥ 45 | iq_ua | met in SPICE | 3.314 → 3.299 | 1 | 4 |
| fast-loop | hand | ugf_heavy_khz ≥ 600; pm_heavy_deg ≥ 45; pm_light_deg ≥ 45 | iq_ua | met in SPICE | 14.34 → 14.34 | 1 | 4 |
| robust-pm | hand | pm_heavy_deg ≥ 70; pm_light_deg ≥ 70; load_reg_mv_per_ma ≤ 1 | iq_ua | met in SPICE | 5.385 → 5.385 | 1 | 4 |
| low-dropout | hand | dropout_err_mv ≤ 5; line_reg_mv_per_v ≤ 5; pm_heavy_deg ≥ 45; pm_light_deg ≥ 45 | iq_ua | met in SPICE | 3.383 → 3.376 | 1 | 4 |
| min-area | hand | load_reg_mv_per_ma ≤ 1; psrr_db ≥ 40; pm_heavy_deg ≥ 45; pm_light_deg ≥ 45; iq_ua ≤ 20 | area | met in SPICE | 77.01 → 77.01 | 1 | 4 |
| too-tight-reg | impossible | load_reg_mv_per_ma ≤ 0.3 | iq_ua | out of reach (surrogate) | 4.091 → 4.095 | 1 | 4 |
| too-low-iq | impossible | iq_ua ≤ 1; pm_heavy_deg ≥ 45 | iq_ua | out of reach (surrogate) | 2.006 → 2.002 | 1 | 4 |
| too-much-psrr | impossible | psrr_db ≥ 130 | iq_ua | out of reach (surrogate) | 39.23 → 39.33 | 1 | 4 |
| gen-00 | generated | load_reg_mv_per_ma ≤ 2.35; psrr_db ≥ 47.6; pm_heavy_deg ≥ 15.7; pm_light_deg ≥ 85.3; dropout_err_mv ≤ 127 | iq_ua | met in SPICE | 2.01 → 2.005 (anchor 2.243) | 1 | 4 |
| gen-01 | generated | load_reg_mv_per_ma ≤ 1.46; psrr_db ≥ 55.5; pm_heavy_deg ≥ 28.4; pm_light_deg ≥ 86.1; dropout_err_mv ≤ 34.1 | iq_ua | met in SPICE | 2.004 → 2.003 (anchor 3.633) | 1 | 4 |
| gen-02 | generated | load_reg_mv_per_ma ≤ 1.16; psrr_db ≥ 49.1; pm_heavy_deg ≥ 21.1; pm_light_deg ≥ 83.9; dropout_err_mv ≤ 131 | iq_ua | met in SPICE | 2.008 → 2.017 (anchor 6.067) | 1 | 4 |
| gen-03 | generated | load_reg_mv_per_ma ≤ 1.66; psrr_db ≥ 54.2; pm_heavy_deg ≥ 29.3; pm_light_deg ≥ 86; dropout_err_mv ≤ 13.5 | iq_ua | met in SPICE | 2.348 → 2.348 (anchor 7.189) | 1 | 4 |
| gen-04 | generated | load_reg_mv_per_ma ≤ 2.29; psrr_db ≥ 31; pm_heavy_deg ≥ 67.1; pm_light_deg ≥ 86.8; dropout_err_mv ≤ 275 | iq_ua | met in SPICE | 2.429 → 2.437 (anchor 9.503) | 1 | 4 |
| gen-05 | generated | load_reg_mv_per_ma ≤ 1.04; psrr_db ≥ 30.2; pm_heavy_deg ≥ 55.1; pm_light_deg ≥ 86.6; dropout_err_mv ≤ 161 | iq_ua | met in SPICE | 3.211 → 3.203 (anchor 11.97) | 1 | 4 |
| gen-06 | generated | load_reg_mv_per_ma ≤ 1.53; psrr_db ≥ 55.6; pm_heavy_deg ≥ 74.1; pm_light_deg ≥ 86.9; dropout_err_mv ≤ 93.6 | iq_ua | met in SPICE | 5.438 → 5.458 (anchor 15.48) | 1 | 4 |
| gen-07 | generated | load_reg_mv_per_ma ≤ 1.41; psrr_db ≥ 47.9; pm_heavy_deg ≥ 53.3; pm_light_deg ≥ 86.6; dropout_err_mv ≤ 115 | iq_ua | met in SPICE | 2.146 → 2.143 (anchor 16.61) | 1 | 4 |
| gen-08 | generated | load_reg_mv_per_ma ≤ 1.68; psrr_db ≥ 65.3; pm_heavy_deg ≥ 39.8; pm_light_deg ≥ 86.6; dropout_err_mv ≤ 5.25 | iq_ua | met in SPICE | 4.005 → 4.027 (anchor 23.07) | 1 | 4 |
| gen-09 | generated | load_reg_mv_per_ma ≤ 1.02; psrr_db ≥ 49.3; pm_heavy_deg ≥ 51.3; pm_light_deg ≥ 86.4; dropout_err_mv ≤ 136 | iq_ua | met in SPICE | 3.372 → 3.366 (anchor 26.54) | 1 | 4 |
| gen-10 | generated | load_reg_mv_per_ma ≤ 2.54; psrr_db ≥ 42.3; pm_heavy_deg ≥ 109; pm_light_deg ≥ 86.9; dropout_err_mv ≤ 215 | iq_ua | met in SPICE | 11.12 → 11.11 (anchor 35.26) | 1 | 4 |
| gen-11 | generated | load_reg_mv_per_ma ≤ 1.28; psrr_db ≥ 48.5; pm_heavy_deg ≥ 81.1; pm_light_deg ≥ 86.8; dropout_err_mv ≤ 267 | iq_ua | met in SPICE | 6.433 → 6.451 (anchor 49.25) | 1 | 4 |

## 2 · Did SPICE agree?

For each case's chosen design, how far inside each spec SPICE measured it, in units of the metric's tolerance — the margin the search designs inside by. A point left of 0 is a miss.

![Slack per case and spec](plots/slack.png)

Missed cases:

- **spec-sheet** — undershoot_mv: SPICE 10.47 against ≤ 5 (SPICE only)

## 3 · How accurate is the surrogate where the search drives it?

The forward flow measures its error on *random* fresh points. The search, though, sends designs to the edges of the feasible region — where specs are active. Here is the error at every design the campaign checked in SPICE, against the forward flow's own figure:

| metric | tolerance | forward p90 (random points) | campaign p50 | campaign p90 | campaign max | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| vout_v | 0.003 | 0.0002156 | 2.812e-05 | **9.388e-05** | 0.0002142 | 92 |
| ignd_ua | 3% | 0.3398% | 0.1203% | **0.4377%** | 0.5878% | 92 |
| iq_ua | 3% | 0.3181% | 0.1265% | **0.4421%** | 0.581% | 92 |
| dropout_err_mv | 5% | 2.164% | 1.123% | **6.464%** | 14.31% | 92 |
| load_reg_mv_per_ma | 0.1 | 0.04132 | 0.02097 | **0.0337** | 0.08693 | 92 |
| line_reg_mv_per_v | 5% | 6.755% | 2.475% | **6.293%** | 14.63% | 92 |
| psrr_db | 2% | 0.8661% | 0.349% | **2.167%** | 21.01% | 92 |
| lg_heavy_db | 1 | 0.1972 | 0.04789 | **0.1159** | 0.382 | 92 |
| ugf_heavy_khz | 5% | 1.704% | 0.4237% | **1.209%** | 2.817% | 92 |
| pm_heavy_deg | 2 | 0.2491 | 0.1395 | **0.3324** | 0.7277 | 92 |
| pm_light_deg | 2 | 0.06442 | 0.0311 | **0.09551** | 0.1566 | 92 |

![Error at the checked designs, in tolerances](plots/accuracy.png)

![Surrogate against SPICE at the checked designs](plots/parity.png)

## 4 · Is the answer good?

Each generated case was built from a realisable design, so that design's objective is an upper bound on the best answer. In 12 of 12 cases the search found a design at least as cheap, confirmed in SPICE:

![Objective found against the anchor](plots/optimality.png)

## 5 · What it cost

- one shared screen of 3000 surrogate designs, then per case 20 generations of differential evolution;
- 92 SPICE designs over 23 cases (4.0 each) — besides the forward flow's one-off calibration set, which every case reused;
- 47.7 min in all.

## Files

| file | holds |
| --- | --- |
| `campaign.json` | every case: specs asked, outcome, chosen design, per-spec surrogate and SPICE |
| `cases.csv` | one row per case |
| `checked.csv` | every design checked in SPICE, every metric surrogate against SPICE |
| `cases/<case>/log.txt` | the case's search and SPICE rounds, as the inverse flow logs them |
| `plots/` | the figures above |
