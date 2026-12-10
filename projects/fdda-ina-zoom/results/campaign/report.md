# Test campaign — fdda-ina-zoom

Generated 2026-12-10 05:45 by `asz campaign fdda-ina-zoom`: 26 spec sets sized on **one** calibrated surrogate, every answer checked in SPICE. Method: [the campaign](../../../../src/analog_sizing/inverse/README.md#test-campaign).

> **22 of 23 achievable cases met every spec in SPICE** (22 in the first round); 3 of 3 impossible cases were recognised as such. 99 designs simulated in all — 3.8 per case — in 155 min.

## 1 · The cases

*hand*: written for a purpose; *generated*: built from a design the surrogate can realise (achievable by construction — its own objective is an upper bound); *impossible*: asked for what the circuit cannot do.

| case | kind | specs | minimise | outcome | objective, surrogate → SPICE | rounds | SPICE designs |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| study-specs | hand | gain_db ≥ 72; gbw_mhz ≥ 1; pm_deg ≥ 60; cmrr_db ≥ 120; psrr_db ≥ 60; vnoise_nv_rthz ≤ 250; power_uw ≤ 40; area_um2 ≤ 5000 | power_uw | out of reach (surrogate) | 26.41 → 26.46 | 1 | 4 |
| study-noise-400 | hand | gain_db ≥ 72; gbw_mhz ≥ 1; pm_deg ≥ 60; cmrr_db ≥ 120; psrr_db ≥ 60; vnoise_nv_rthz ≤ 400; area_um2 ≤ 5000 | power_uw | met in SPICE | 17.91 → 17.86 | 1 | 4 |
| low-power | hand | gain_db ≥ 65; gbw_mhz ≥ 1; pm_deg ≥ 60 | power_uw | met in SPICE | 17.48 → 17.59 | 1 | 4 |
| high-gain | hand | gain_db ≥ 78; gbw_mhz ≥ 1; pm_deg ≥ 60 | power_uw | met in SPICE | 51.42 → 51.34 | 1 | 4 |
| fast | hand | gain_db ≥ 65; gbw_mhz ≥ 4; pm_deg ≥ 60 | power_uw | met in SPICE | 62.16 → 62.17 | 1 | 4 |
| low-noise | hand | gain_db ≥ 65; gbw_mhz ≥ 1; pm_deg ≥ 60; vnoise_nv_rthz ≤ 500 | power_uw | met in SPICE | 19.94 → 19.94 | 1 | 4 |
| robust-pm | hand | gain_db ≥ 70; gbw_mhz ≥ 1.5; pm_deg ≥ 80 | power_uw | met in SPICE | 32.11 → 32.19 | 1 | 4 |
| cm-window | hand | gain_db ≥ 70; gbw_mhz ≥ 1; pm_deg ≥ 60; vocm_v ≥ 0.89 and ≤ 0.91 | power_uw | met in SPICE | 19.26 → 19.25 | 1 | 4 |
| min-area | hand | gain_db ≥ 70; gbw_mhz ≥ 1; pm_deg ≥ 60; power_uw ≤ 50 | area | met in SPICE | 616.1 → 616.1 | 1 | 4 |
| very-quiet | hand | gain_db ≥ 65; vnoise_nv_rthz ≤ 200 | power_uw | met in SPICE | 42.66 → 42.67 | 1 | 4 |
| very-fast | hand | gbw_mhz ≥ 10 | power_uw | met in SPICE | 152.5 → 153 | 1 | 4 |
| too-much-gain | impossible | gain_db ≥ 90; gbw_mhz ≥ 1 | power_uw | out of reach (surrogate) | 29.64 → 29.7 | 1 | 4 |
| too-fast-10uw | impossible | gbw_mhz ≥ 10; pm_deg ≥ 60; power_uw ≤ 10 | power_uw | out of reach (surrogate) | 15.39 → 15.49 | 1 | 4 |
| too-quiet-10uw | impossible | vnoise_nv_rthz ≤ 10; power_uw ≤ 10 | power_uw | out of reach (surrogate) | 26.73 → 26.52 | 1 | 4 |
| gen-00 | generated | gain_db ≥ 59; gbw_mhz ≥ 1.05; pm_deg ≥ 73.1; vnoise_nv_rthz ≤ 1600 | power_uw | met in SPICE | 20.38 → 20.34 (anchor 20.04) | 1 | 4 |
| gen-01 | generated | gain_db ≥ 70.9; gbw_mhz ≥ 1.54; pm_deg ≥ 78.8; vnoise_nv_rthz ≤ 2820 | power_uw | met in SPICE | 32.11 → 32.19 (anchor 32.11) | 1 | 2 |
| gen-02 | generated | gain_db ≥ 64.4; gbw_mhz ≥ 1.44; pm_deg ≥ 70.5; vnoise_nv_rthz ≤ 984 | power_uw | met in SPICE | 34.77 → 34.87 (anchor 44.13) | 1 | 4 |
| gen-03 | generated | gain_db ≥ 66.1; gbw_mhz ≥ 1.47; pm_deg ≥ 77.4; vnoise_nv_rthz ≤ 820 | power_uw | met in SPICE | 25.02 → 25.02 (anchor 48.45) | 1 | 4 |
| gen-04 | generated | gain_db ≥ 36.1; gbw_mhz ≥ 1.12; pm_deg ≥ 86.7; vnoise_nv_rthz ≤ 4520 | power_uw | met in SPICE | 57.06 → 57.13 (anchor 57.06) | 1 | 1 |
| gen-05 | generated | gain_db ≥ 58.9; gbw_mhz ≥ 1.08; pm_deg ≥ 84.9; vnoise_nv_rthz ≤ 1270 | power_uw | met in SPICE | 44.57 → 44.63 (anchor 65.72) | 1 | 4 |
| gen-06 | generated | gain_db ≥ 59.3; gbw_mhz ≥ 0.698; pm_deg ≥ 59.1; vnoise_nv_rthz ≤ 3410 | power_uw | met in SPICE | 16.22 → 16.29 (anchor 77.01) | 1 | 4 |
| gen-07 | generated | gain_db ≥ 49.3; gbw_mhz ≥ 0.599; pm_deg ≥ 86.7; vnoise_nv_rthz ≤ 2220 | power_uw | met in SPICE | 56.43 → 56.38 (anchor 78.38) | 1 | 4 |
| gen-08 | generated | gain_db ≥ 59.3; gbw_mhz ≥ 0.965; pm_deg ≥ 80.5; vnoise_nv_rthz ≤ 2320 | power_uw | met in SPICE | 17.48 → 17.59 (anchor 118) | 1 | 4 |
| gen-09 | generated | gain_db ≥ 42.7; gbw_mhz ≥ 0.947; pm_deg ≥ 84.7; vnoise_nv_rthz ≤ 8080 | power_uw | met in SPICE | 23.46 → 23.28 (anchor 128.4) | 1 | 4 |
| gen-10 | generated | gain_db ≥ 52.6; gbw_mhz ≥ 3.97; pm_deg ≥ 85.2; vnoise_nv_rthz ≤ 4640 | power_uw | met in SPICE | 166.5 → 168.1 (anchor 166.5) | 1 | 4 |
| gen-11 | generated | gain_db ≥ 30; gbw_mhz ≥ 2; pm_deg ≥ 85.6; vnoise_nv_rthz ≤ 8190 | power_uw | met in SPICE | 54.03 → 54.27 (anchor 2124) | 1 | 4 |

## 2 · Did SPICE agree?

For each case's chosen design, how far inside each spec SPICE measured it, in units of the metric's tolerance — the margin the search designs inside by. A point left of 0 is a miss.

![Slack per case and spec](plots/slack.png)

## 3 · How accurate is the surrogate where the search drives it?

The forward flow measures its error on *random* fresh points. The search, though, sends designs to the edges of the feasible region — where specs are active. Here is the error at every design the campaign checked in SPICE, against the forward flow's own figure:

| metric | tolerance | forward p90 (random points) | campaign p50 | campaign p90 | campaign max | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| gain_db | 0.5 | 0.5555 | 0.4469 | **1.662** | 8.323 | 99 |
| gbw_mhz | 3% | 2.507% | 1.293% | **4.056%** | 9.531% | 99 |
| pm_deg | 1 | 1.768 | 0.9777 | **2.755** | 7.408 | 99 |
| power_uw | 3% | 0.2251% | 0.246% | **0.7015%** | 1.12% | 99 |
| vocm_v | 0.015 | 0.002058 | 0.001286 | **0.005973** | 0.02213 | 99 |
| vnoise_nv_rthz | 3% | 3.355% | 1.736% | **4.863%** | 12% | 99 |

![Error at the checked designs, in tolerances](plots/accuracy.png)

![Surrogate against SPICE at the checked designs](plots/parity.png)

## 4 · Is the answer good?

Each generated case was built from a realisable design, so that design's objective is an upper bound on the best answer. In 8 of 12 cases the search found a design at least as cheap, confirmed in SPICE:

![Objective found against the anchor](plots/optimality.png)

## 5 · What it cost

- one shared screen of 3000 surrogate designs, then per case 12 generations of differential evolution;
- 99 SPICE designs over 26 cases (3.8 each) — besides the forward flow's one-off calibration set, which every case reused;
- 154.5 min in all.

## Files

| file | holds |
| --- | --- |
| `campaign.json` | every case: specs asked, outcome, chosen design, per-spec surrogate and SPICE |
| `cases.csv` | one row per case |
| `checked.csv` | every design checked in SPICE, every metric surrogate against SPICE |
| `cases/<case>/log.txt` | the case's search and SPICE rounds, as the inverse flow logs them |
| `plots/` | the figures above |
