# Test campaign — ldo

Generated 2026-11-05 23:28 by `asz campaign ldo`: 23 spec sets sized on **one** calibrated surrogate, every answer checked in SPICE. Method: [the campaign](../../../../src/analog_sizing/inverse/README.md#test-campaign).

> **19 of 20 achievable cases met every spec in SPICE** (19 in the first round); 3 of 3 impossible cases were recognised as such. 89 designs simulated in all — 3.9 per case — in 63 min.

## 1 · The cases

*hand*: written for a purpose; *generated*: built from a design the surrogate can realise (achievable by construction — its own objective is an upper bound); *impossible*: asked for what the circuit cannot do.

| case | kind | specs | minimise | outcome | objective, surrogate → SPICE | rounds | SPICE designs |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| spec-sheet | hand | vout_v ≥ 1.188 and ≤ 1.212; dropout_err_mv ≤ 12; load_reg_mv_per_ma ≤ 1; line_reg_mv_per_v ≤ 10; psrr_db ≥ 40; pm_heavy_deg ≥ 45; pm_light_deg ≥ 45; iq_ua ≤ 50; undershoot_mv ≤ 5; overshoot_mv ≤ 5 | iq_ua | missed in SPICE | 22.32 → 22.35 | 1 | 4 |
| spec-sheet-ugf | hand | vout_v ≥ 1.188 and ≤ 1.212; dropout_err_mv ≤ 12; load_reg_mv_per_ma ≤ 1; line_reg_mv_per_v ≤ 10; psrr_db ≥ 40; pm_heavy_deg ≥ 45; pm_light_deg ≥ 45; iq_ua ≤ 50; ugf_heavy_khz ≥ 330; undershoot_mv ≤ 5; overshoot_mv ≤ 5 | iq_ua | met in SPICE | 16.98 → 16.97 | 1 | 1 |
| tight-load-reg | hand | load_reg_mv_per_ma ≤ 0.7; psrr_db ≥ 40; pm_heavy_deg ≥ 45; pm_light_deg ≥ 45; vout_v ≥ 1.188 and ≤ 1.212 | iq_ua | met in SPICE | 5.95 → 5.935 | 1 | 4 |
| high-psrr | hand | psrr_db ≥ 65; load_reg_mv_per_ma ≤ 1; pm_heavy_deg ≥ 45; pm_light_deg ≥ 45 | iq_ua | met in SPICE | 3.176 → 3.177 | 1 | 4 |
| fast-loop | hand | ugf_heavy_khz ≥ 600; pm_heavy_deg ≥ 45; pm_light_deg ≥ 45 | iq_ua | met in SPICE | 14.02 → 14.06 | 1 | 4 |
| robust-pm | hand | pm_heavy_deg ≥ 70; pm_light_deg ≥ 70; load_reg_mv_per_ma ≤ 1 | iq_ua | met in SPICE | 6.076 → 6.077 | 1 | 4 |
| low-dropout | hand | dropout_err_mv ≤ 5; line_reg_mv_per_v ≤ 5; pm_heavy_deg ≥ 45; pm_light_deg ≥ 45 | iq_ua | met in SPICE | 3.568 → 3.577 | 1 | 4 |
| min-area | hand | load_reg_mv_per_ma ≤ 1; psrr_db ≥ 40; pm_heavy_deg ≥ 45; pm_light_deg ≥ 45; iq_ua ≤ 20 | area | met in SPICE | 75.59 → 75.59 | 1 | 4 |
| too-tight-reg | impossible | load_reg_mv_per_ma ≤ 0.3 | iq_ua | out of reach (surrogate) | 9.118 → 9.108 | 1 | 4 |
| too-low-iq | impossible | iq_ua ≤ 1; pm_heavy_deg ≥ 45 | iq_ua | out of reach (surrogate) | 2.007 → 2.006 | 1 | 4 |
| too-much-psrr | impossible | psrr_db ≥ 130 | iq_ua | out of reach (surrogate) | 39.16 → 39.21 | 1 | 4 |
| gen-00 | generated | load_reg_mv_per_ma ≤ 2.33; psrr_db ≥ 47.7; pm_heavy_deg ≥ 15.5; pm_light_deg ≥ 85.2; dropout_err_mv ≤ 126 | iq_ua | met in SPICE | 2.013 → 2.005 (anchor 2.247) | 1 | 4 |
| gen-01 | generated | load_reg_mv_per_ma ≤ 1.47; psrr_db ≥ 55.1; pm_heavy_deg ≥ 28.4; pm_light_deg ≥ 86.1; dropout_err_mv ≤ 33 | iq_ua | met in SPICE | 2.024 → 2.026 (anchor 3.64) | 1 | 4 |
| gen-02 | generated | load_reg_mv_per_ma ≤ 0.974; psrr_db ≥ 37.9; pm_heavy_deg ≥ 37.9; pm_light_deg ≥ 85.1; dropout_err_mv ≤ 312 | iq_ua | met in SPICE | 2.1 → 2.095 (anchor 6.075) | 1 | 4 |
| gen-03 | generated | load_reg_mv_per_ma ≤ 1.1; psrr_db ≥ 41.6; pm_heavy_deg ≥ 37.1; pm_light_deg ≥ 85.8; dropout_err_mv ≤ 64.2 | iq_ua | met in SPICE | 2.029 → 2.031 (anchor 7.18) | 1 | 4 |
| gen-04 | generated | load_reg_mv_per_ma ≤ 1.13; psrr_db ≥ 38.5; pm_heavy_deg ≥ 53.5; pm_light_deg ≥ 86.8; dropout_err_mv ≤ 155 | iq_ua | met in SPICE | 2.428 → 2.438 (anchor 9.439) | 1 | 4 |
| gen-05 | generated | load_reg_mv_per_ma ≤ 4.29; psrr_db ≥ 39.4; pm_heavy_deg ≥ 100; pm_light_deg ≥ 87.6; dropout_err_mv ≤ 25.3 | iq_ua | met in SPICE | 10.09 → 10.12 (anchor 11.92) | 1 | 4 |
| gen-06 | generated | load_reg_mv_per_ma ≤ 1.54; psrr_db ≥ 55.8; pm_heavy_deg ≥ 74.1; pm_light_deg ≥ 87; dropout_err_mv ≤ 93.7 | iq_ua | met in SPICE | 5.335 → 5.334 (anchor 15.48) | 1 | 4 |
| gen-07 | generated | load_reg_mv_per_ma ≤ 1.08; psrr_db ≥ 38.8; pm_heavy_deg ≥ 37.5; pm_light_deg ≥ 85.9; dropout_err_mv ≤ 162 | iq_ua | met in SPICE | 2.165 → 2.156 (anchor 16.62) | 1 | 4 |
| gen-08 | generated | load_reg_mv_per_ma ≤ 0.974; psrr_db ≥ 69.8; pm_heavy_deg ≥ 41.3; pm_light_deg ≥ 85.9; dropout_err_mv ≤ 20.2 | iq_ua | met in SPICE | 4.901 → 4.904 (anchor 23.08) | 1 | 4 |
| gen-09 | generated | load_reg_mv_per_ma ≤ 0.973; psrr_db ≥ 44.6; pm_heavy_deg ≥ 72; pm_light_deg ≥ 86.8; dropout_err_mv ≤ 68.9 | iq_ua | met in SPICE | 8.057 → 8.05 (anchor 26.64) | 1 | 4 |
| gen-10 | generated | load_reg_mv_per_ma ≤ 1.24; psrr_db ≥ 47.2; pm_heavy_deg ≥ 72.3; pm_light_deg ≥ 87.1; dropout_err_mv ≤ 167 | iq_ua | met in SPICE | 4.904 → 4.907 (anchor 35.33) | 1 | 4 |
| gen-11 | generated | load_reg_mv_per_ma ≤ 1.34; psrr_db ≥ 46.9; pm_heavy_deg ≥ 55.7; pm_light_deg ≥ 86.7; dropout_err_mv ≤ 166 | iq_ua | met in SPICE | 2.051 → 2.049 (anchor 49.34) | 1 | 4 |

## 2 · Did SPICE agree?

For each case's chosen design, how far inside each spec SPICE measured it, in units of the metric's tolerance — the margin the search designs inside by. A point left of 0 is a miss.

![Slack per case and spec](plots/slack.png)

Missed cases:

- **spec-sheet** — undershoot_mv: SPICE 6.417 against ≤ 5 (SPICE only)

## 3 · How accurate is the surrogate where the search drives it?

The forward flow measures its error on *random* fresh points. The search, though, sends designs to the edges of the feasible region — where specs are active. Here is the error at every design the campaign checked in SPICE, against the forward flow's own figure:

| metric | tolerance | forward p90 (random points) | campaign p50 | campaign p90 | campaign max | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| vout_v | 0.003 | 0.00016 | 2.251e-05 | **7.687e-05** | 0.000144 | 89 |
| ignd_ua | 3% | 0.4281% | 0.1553% | **0.3787%** | 0.4783% | 89 |
| iq_ua | 3% | 0.4175% | 0.1467% | **0.3763%** | 0.4923% | 89 |
| dropout_err_mv | 1 | 1.347 | 0.9037 | **3.515** | 5.74 | 89 |
| load_reg_mv_per_ma | 0.1 | 0.03217 | 0.01541 | **0.03545** | 0.1138 | 89 |
| line_reg_mv_per_v | 1 | 4.349 | 1.873 | **6.023** | 12.3 | 89 |
| psrr_db | 1 | 1.254 | 0.3744 | **2.959** | 19.55 | 89 |
| lg_heavy_db | 1 | 0.183 | 0.05683 | **0.1664** | 0.3048 | 89 |
| ugf_heavy_khz | 5% | 1.493% | 0.652% | **1.669%** | 3.385% | 89 |
| pm_heavy_deg | 2 | 0.303 | 0.1803 | **0.4162** | 0.5712 | 89 |
| pm_light_deg | 2 | 0.1079 | 0.006942 | **0.04417** | 0.2808 | 89 |

![Error at the checked designs, in tolerances](plots/accuracy.png)

![Surrogate against SPICE at the checked designs](plots/parity.png)

## 4 · Is the answer good?

Each generated case was built from a realisable design, so that design's objective is an upper bound on the best answer. In 12 of 12 cases the search found a design at least as cheap, confirmed in SPICE:

![Objective found against the anchor](plots/optimality.png)

## 5 · What it cost

- one shared screen of 3000 surrogate designs, then per case 20 generations of differential evolution;
- 89 SPICE designs over 23 cases (3.9 each) — besides the forward flow's one-off calibration set, which every case reused;
- 63.4 min in all.

## Files

| file | holds |
| --- | --- |
| `campaign.json` | every case: specs asked, outcome, chosen design, per-spec surrogate and SPICE |
| `cases.csv` | one row per case |
| `checked.csv` | every design checked in SPICE, every metric surrogate against SPICE |
| `cases/<case>/log.txt` | the case's search and SPICE rounds, as the inverse flow logs them |
| `plots/` | the figures above |
