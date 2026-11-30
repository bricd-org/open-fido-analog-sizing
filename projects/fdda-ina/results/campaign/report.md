# Test campaign — fdda-ina

Generated 2026-11-29 22:53 by `asz campaign fdda-ina`: 24 spec sets sized on **one** calibrated surrogate, every answer checked in SPICE. Method: [the campaign](../../../../src/analog_sizing/inverse/README.md#test-campaign).

> **20 of 20 achievable cases met every spec in SPICE** (20 in the first round); 4 of 4 impossible cases were recognised as such. 96 designs simulated in all — 4.0 per case — in 48 min.

## 1 · The cases

*hand*: written for a purpose; *generated*: built from a design the surrogate can realise (achievable by construction — its own objective is an upper bound); *impossible*: asked for what the circuit cannot do.

| case | kind | specs | minimise | outcome | objective, surrogate → SPICE | rounds | SPICE designs |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| study-specs | impossible | gain_db ≥ 72; gbw_mhz ≥ 1; pm_deg ≥ 60; cmrr_db ≥ 120; psrr_db ≥ 60; vnoise_nv_rthz ≤ 250; power_uw ≤ 40; area_um2 ≤ 5000 | power_uw | out of reach (surrogate) | 41.54 → 41.66 | 1 | 4 |
| study-noise-400 | hand | gain_db ≥ 72; gbw_mhz ≥ 1; pm_deg ≥ 60; cmrr_db ≥ 120; psrr_db ≥ 60; vnoise_nv_rthz ≤ 400; area_um2 ≤ 5000 | power_uw | met in SPICE | 40.99 → 40.98 | 1 | 4 |
| low-power | hand | gain_db ≥ 65; gbw_mhz ≥ 1; pm_deg ≥ 60 | power_uw | met in SPICE | 18.56 → 18.63 | 1 | 4 |
| high-gain | hand | gain_db ≥ 78; gbw_mhz ≥ 1; pm_deg ≥ 60 | power_uw | met in SPICE | 20.13 → 20.13 | 1 | 4 |
| fast | hand | gain_db ≥ 65; gbw_mhz ≥ 4; pm_deg ≥ 60 | power_uw | met in SPICE | 50.72 → 50.57 | 1 | 4 |
| low-noise | hand | gain_db ≥ 65; gbw_mhz ≥ 1; pm_deg ≥ 60; vnoise_nv_rthz ≤ 500 | power_uw | met in SPICE | 31.19 → 31.23 | 1 | 4 |
| robust-pm | hand | gain_db ≥ 70; gbw_mhz ≥ 1.5; pm_deg ≥ 80 | power_uw | met in SPICE | 20.41 → 20.43 | 1 | 4 |
| cm-window | hand | gain_db ≥ 70; gbw_mhz ≥ 1; pm_deg ≥ 60; vocm_v ≥ 0.89 and ≤ 0.91 | power_uw | met in SPICE | 33.36 → 33.28 | 1 | 4 |
| min-area | hand | gain_db ≥ 70; gbw_mhz ≥ 1; pm_deg ≥ 60; power_uw ≤ 50 | area | met in SPICE | 137.1 → 137.1 | 1 | 4 |
| too-quiet | impossible | gain_db ≥ 65; vnoise_nv_rthz ≤ 200 | power_uw | out of reach (surrogate) | 77.59 → 77.55 | 1 | 4 |
| too-much-gain | impossible | gain_db ≥ 90; gbw_mhz ≥ 1 | power_uw | out of reach (surrogate) | 33.77 → 33.84 | 1 | 4 |
| too-fast | impossible | gbw_mhz ≥ 10 | power_uw | out of reach (surrogate) | 97.8 → 97.92 | 1 | 4 |
| gen-00 | generated | gain_db ≥ 69.4; gbw_mhz ≥ 1.19; pm_deg ≥ 82.1; vnoise_nv_rthz ≤ 1250 | power_uw | met in SPICE | 19.09 → 19 (anchor 20.61) | 1 | 4 |
| gen-01 | generated | gain_db ≥ 71.7; gbw_mhz ≥ 1.72; pm_deg ≥ 82.4; vnoise_nv_rthz ≤ 4060 | power_uw | met in SPICE | 26.59 → 26.45 (anchor 26.54) | 1 | 4 |
| gen-02 | generated | gain_db ≥ 73.4; gbw_mhz ≥ 1.9; pm_deg ≥ 80.3; vnoise_nv_rthz ≤ 2260 | power_uw | met in SPICE | 28.51 → 28.51 (anchor 32.86) | 1 | 4 |
| gen-03 | generated | gain_db ≥ 71.2; gbw_mhz ≥ 2.15; pm_deg ≥ 83.4; vnoise_nv_rthz ≤ 1130 | power_uw | met in SPICE | 32.77 → 32.85 (anchor 35.22) | 1 | 4 |
| gen-04 | generated | gain_db ≥ 68; gbw_mhz ≥ 2.03; pm_deg ≥ 76; vnoise_nv_rthz ≤ 2090 | power_uw | met in SPICE | 24.97 → 24.95 (anchor 39.29) | 1 | 4 |
| gen-05 | generated | gain_db ≥ 66.2; gbw_mhz ≥ 1.46; pm_deg ≥ 86.3; vnoise_nv_rthz ≤ 1210 | power_uw | met in SPICE | 23.81 → 23.81 (anchor 42.63) | 1 | 4 |
| gen-06 | generated | gain_db ≥ 68.4; gbw_mhz ≥ 3.3; pm_deg ≥ 77.7; vnoise_nv_rthz ≤ 714 | power_uw | met in SPICE | 45.28 → 45.25 (anchor 46.48) | 1 | 4 |
| gen-07 | generated | gain_db ≥ 63.6; gbw_mhz ≥ 1.98; pm_deg ≥ 83.1; vnoise_nv_rthz ≤ 1110 | power_uw | met in SPICE | 27.96 → 27.93 (anchor 47.74) | 1 | 4 |
| gen-08 | generated | gain_db ≥ 68; gbw_mhz ≥ 2.78; pm_deg ≥ 85.6; vnoise_nv_rthz ≤ 2520 | power_uw | met in SPICE | 46.1 → 46.18 (anchor 54.84) | 1 | 4 |
| gen-09 | generated | gain_db ≥ 69.8; gbw_mhz ≥ 3.72; pm_deg ≥ 77.2; vnoise_nv_rthz ≤ 1400 | power_uw | met in SPICE | 53.2 → 53.27 (anchor 58.11) | 1 | 4 |
| gen-10 | generated | gain_db ≥ 73.9; gbw_mhz ≥ 3.44; pm_deg ≥ 75.4; vnoise_nv_rthz ≤ 1430 | power_uw | met in SPICE | 49.17 → 48.99 (anchor 66.24) | 1 | 4 |
| gen-11 | generated | gain_db ≥ 68.2; gbw_mhz ≥ 4.44; pm_deg ≥ 82.9; vnoise_nv_rthz ≤ 637 | power_uw | met in SPICE | 74.24 → 74.16 (anchor 91.36) | 1 | 4 |

## 2 · Did SPICE agree?

For each case's chosen design, how far inside each spec SPICE measured it, in units of the metric's tolerance — the margin the search designs inside by. A point left of 0 is a miss.

![Slack per case and spec](plots/slack.png)

## 3 · How accurate is the surrogate where the search drives it?

The forward flow measures its error on *random* fresh points. The search, though, sends designs to the edges of the feasible region — where specs are active. Here is the error at every design the campaign checked in SPICE, against the forward flow's own figure:

| metric | tolerance | forward p90 (random points) | campaign p50 | campaign p90 | campaign max | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| gain_db | 0.5 | 0.3352 | 0.1634 | **0.3323** | 0.4343 | 93 |
| gbw_mhz | 3% | 1.526% | 0.6251% | **1.742%** | 3.528% | 93 |
| pm_deg | 1 | 0.6512 | 0.3718 | **0.9482** | 2.718 | 93 |
| power_uw | 3% | 0.3817% | 0.1317% | **0.3649%** | 0.52% | 93 |
| vocm_v | 0.015 | 0.003086 | 0.001092 | **0.003258** | 0.009605 | 93 |
| vnoise_nv_rthz | 3% | 2.946% | 1.032% | **2.379%** | 3.871% | 93 |

![Error at the checked designs, in tolerances](plots/accuracy.png)

![Surrogate against SPICE at the checked designs](plots/parity.png)

## 4 · Is the answer good?

Each generated case was built from a realisable design, so that design's objective is an upper bound on the best answer. In 12 of 12 cases the search found a design at least as cheap, confirmed in SPICE:

![Objective found against the anchor](plots/optimality.png)

## 5 · What it cost

- one shared screen of 3000 surrogate designs, then per case 12 generations of differential evolution;
- 96 SPICE designs over 24 cases (4.0 each) — besides the forward flow's one-off calibration set, which every case reused;
- 48.3 min in all.

## Files

| file | holds |
| --- | --- |
| `campaign.json` | every case: specs asked, outcome, chosen design, per-spec surrogate and SPICE |
| `cases.csv` | one row per case |
| `checked.csv` | every design checked in SPICE, every metric surrogate against SPICE |
| `cases/<case>/log.txt` | the case's search and SPICE rounds, as the inverse flow logs them |
| `plots/` | the figures above |
