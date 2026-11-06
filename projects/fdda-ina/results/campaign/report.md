# Test campaign — fdda-ina

Generated 2026-11-05 23:29 by `asz campaign fdda-ina`: 24 spec sets sized on **one** calibrated surrogate, every answer checked in SPICE. Method: [the campaign](../../../../src/analog_sizing/inverse/README.md#test-campaign).

> **20 of 20 achievable cases met every spec in SPICE** (20 in the first round); 4 of 4 impossible cases were recognised as such. 96 designs simulated in all — 4.0 per case — in 64 min.

## 1 · The cases

*hand*: written for a purpose; *generated*: built from a design the surrogate can realise (achievable by construction — its own objective is an upper bound); *impossible*: asked for what the circuit cannot do.

| case | kind | specs | minimise | outcome | objective, surrogate → SPICE | rounds | SPICE designs |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| study-specs | impossible | gain_db ≥ 72; gbw_mhz ≥ 1; pm_deg ≥ 60; cmrr_db ≥ 120; psrr_db ≥ 60; vnoise_nv_rthz ≤ 250; power_uw ≤ 40; area_um2 ≤ 5000 | power_uw | out of reach (surrogate) | 40.2 → 40.21 | 1 | 4 |
| study-noise-400 | hand | gain_db ≥ 72; gbw_mhz ≥ 1; pm_deg ≥ 60; cmrr_db ≥ 120; psrr_db ≥ 60; vnoise_nv_rthz ≤ 400; area_um2 ≤ 5000 | power_uw | met in SPICE | 44.78 → 44.86 | 1 | 4 |
| low-power | hand | gain_db ≥ 65; gbw_mhz ≥ 1; pm_deg ≥ 60 | power_uw | met in SPICE | 18.39 → 18.47 | 1 | 4 |
| high-gain | hand | gain_db ≥ 78; gbw_mhz ≥ 1; pm_deg ≥ 60 | power_uw | met in SPICE | 20.01 → 20.02 | 1 | 4 |
| fast | hand | gain_db ≥ 65; gbw_mhz ≥ 4; pm_deg ≥ 60 | power_uw | met in SPICE | 53.26 → 53.25 | 1 | 4 |
| low-noise | hand | gain_db ≥ 65; gbw_mhz ≥ 1; pm_deg ≥ 60; vnoise_nv_rthz ≤ 500 | power_uw | met in SPICE | 29.19 → 29.26 | 1 | 4 |
| robust-pm | hand | gain_db ≥ 70; gbw_mhz ≥ 1.5; pm_deg ≥ 80 | power_uw | met in SPICE | 20.87 → 20.79 | 1 | 4 |
| cm-window | hand | gain_db ≥ 70; gbw_mhz ≥ 1; pm_deg ≥ 60; vocm_v ≥ 0.89 and ≤ 0.91 | power_uw | met in SPICE | 31.6 → 31.7 | 1 | 4 |
| min-area | hand | gain_db ≥ 70; gbw_mhz ≥ 1; pm_deg ≥ 60; power_uw ≤ 50 | area | met in SPICE | 170 → 170 | 1 | 4 |
| too-quiet | impossible | gain_db ≥ 65; vnoise_nv_rthz ≤ 200 | power_uw | out of reach (surrogate) | 77.91 → 78.03 | 1 | 4 |
| too-much-gain | impossible | gain_db ≥ 90; gbw_mhz ≥ 1 | power_uw | out of reach (surrogate) | 42.85 → 42.89 | 1 | 4 |
| too-fast | impossible | gbw_mhz ≥ 10 | power_uw | out of reach (surrogate) | 96.62 → 96.91 | 1 | 4 |
| gen-00 | generated | gain_db ≥ 70.4; gbw_mhz ≥ 1.22; pm_deg ≥ 79.2; vnoise_nv_rthz ≤ 1250 | power_uw | met in SPICE | 19.26 → 19.24 (anchor 20.63) | 1 | 4 |
| gen-01 | generated | gain_db ≥ 66; gbw_mhz ≥ 1.38; pm_deg ≥ 87; vnoise_nv_rthz ≤ 2900 | power_uw | met in SPICE | 22.2 → 22.14 (anchor 26.4) | 1 | 4 |
| gen-02 | generated | gain_db ≥ 71.9; gbw_mhz ≥ 2.44; pm_deg ≥ 63.8; vnoise_nv_rthz ≤ 1660 | power_uw | met in SPICE | 31.84 → 31.89 (anchor 32.5) | 1 | 4 |
| gen-03 | generated | gain_db ≥ 72.3; gbw_mhz ≥ 2.26; pm_deg ≥ 80.1; vnoise_nv_rthz ≤ 2300 | power_uw | met in SPICE | 34.79 → 34.85 (anchor 35) | 1 | 4 |
| gen-04 | generated | gain_db ≥ 65.9; gbw_mhz ≥ 1.86; pm_deg ≥ 81.3; vnoise_nv_rthz ≤ 1090 | power_uw | met in SPICE | 26.21 → 26.21 (anchor 38.57) | 1 | 4 |
| gen-05 | generated | gain_db ≥ 71.4; gbw_mhz ≥ 3.04; pm_deg ≥ 69.1; vnoise_nv_rthz ≤ 745 | power_uw | met in SPICE | 41.41 → 41.51 (anchor 42.07) | 1 | 4 |
| gen-06 | generated | gain_db ≥ 69.4; gbw_mhz ≥ 2.5; pm_deg ≥ 81.8; vnoise_nv_rthz ≤ 1030 | power_uw | met in SPICE | 38.29 → 38.14 (anchor 46.03) | 1 | 4 |
| gen-07 | generated | gain_db ≥ 76.9; gbw_mhz ≥ 3.07; pm_deg ≥ 49; vnoise_nv_rthz ≤ 1950 | power_uw | met in SPICE | 41.52 → 41.45 (anchor 47.03) | 1 | 4 |
| gen-08 | generated | gain_db ≥ 64.2; gbw_mhz ≥ 2.86; pm_deg ≥ 80.6; vnoise_nv_rthz ≤ 2130 | power_uw | met in SPICE | 40.85 → 40.89 (anchor 53.77) | 1 | 4 |
| gen-09 | generated | gain_db ≥ 60.9; gbw_mhz ≥ 2.47; pm_deg ≥ 85.7; vnoise_nv_rthz ≤ 1770 | power_uw | met in SPICE | 39.92 → 39.87 (anchor 57.19) | 1 | 4 |
| gen-10 | generated | gain_db ≥ 74.8; gbw_mhz ≥ 4.45; pm_deg ≥ 65.2; vnoise_nv_rthz ≤ 622 | power_uw | met in SPICE | 61.47 → 61.5 (anchor 65.59) | 1 | 4 |
| gen-11 | generated | gain_db ≥ 67.3; gbw_mhz ≥ 4.31; pm_deg ≥ 81; vnoise_nv_rthz ≤ 648 | power_uw | met in SPICE | 68.6 → 68.5 (anchor 91.58) | 1 | 4 |

## 2 · Did SPICE agree?

For each case's chosen design, how far inside each spec SPICE measured it, in units of the metric's tolerance — the margin the search designs inside by. A point left of 0 is a miss.

![Slack per case and spec](plots/slack.png)

## 3 · How accurate is the surrogate where the search drives it?

The forward flow measures its error on *random* fresh points. The search, though, sends designs to the edges of the feasible region — where specs are active. Here is the error at every design the campaign checked in SPICE, against the forward flow's own figure:

| metric | tolerance | forward p90 (random points) | campaign p50 | campaign p90 | campaign max | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| gain_db | 0.5 | 0.2751 | 0.08567 | **0.3018** | 0.5509 | 96 |
| gbw_mhz | 3% | 1.005% | 0.4609% | **1.364%** | 3.253% | 96 |
| pm_deg | 1 | 0.7345 | 0.2602 | **0.8071** | 2.441 | 96 |
| power_uw | 3% | 0.4057% | 0.1727% | **0.3637%** | 0.5133% | 96 |
| vocm_v | 0.015 | 0.002076 | 0.001078 | **0.002469** | 0.007079 | 96 |
| vnoise_nv_rthz | 3% | 1.977% | 0.987% | **2.336%** | 3.665% | 96 |

![Error at the checked designs, in tolerances](plots/accuracy.png)

![Surrogate against SPICE at the checked designs](plots/parity.png)

## 4 · Is the answer good?

Each generated case was built from a realisable design, so that design's objective is an upper bound on the best answer. In 12 of 12 cases the search found a design at least as cheap, confirmed in SPICE:

![Objective found against the anchor](plots/optimality.png)

## 5 · What it cost

- one shared screen of 3000 surrogate designs, then per case 12 generations of differential evolution;
- 96 SPICE designs over 24 cases (4.0 each) — besides the forward flow's one-off calibration set, which every case reused;
- 64.3 min in all.

## Files

| file | holds |
| --- | --- |
| `campaign.json` | every case: specs asked, outcome, chosen design, per-spec surrogate and SPICE |
| `cases.csv` | one row per case |
| `checked.csv` | every design checked in SPICE, every metric surrogate against SPICE |
| `cases/<case>/log.txt` | the case's search and SPICE rounds, as the inverse flow logs them |
| `plots/` | the figures above |
