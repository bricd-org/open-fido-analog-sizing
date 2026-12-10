# Test campaign — 5t-ota-zoom

Generated 2026-12-10 06:48 by `asz campaign 5t-ota-zoom`: 35 spec sets sized on **one** calibrated surrogate, every answer checked in SPICE. Method: [the campaign](../../../../src/analog_sizing/inverse/README.md#test-campaign).

> **23 of 32 achievable cases met every spec in SPICE** (20 in the first round); 3 of 3 impossible cases were recognised as such. 172 designs simulated in all — 4.9 per case — in 63 min.

## 1 · The cases

*hand*: written for a purpose; *generated*: built from a design the surrogate can realise (achievable by construction — its own objective is an upper bound); *impossible*: asked for what the circuit cannot do.

| case | kind | specs | minimise | outcome | objective, surrogate → SPICE | rounds | SPICE designs |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| spec-sheet | hand | gain_db ≥ 30; gbw_mhz ≥ 20; pm_deg ≥ 60; vnoise_nv_rthz ≤ 400 | power_uw | met in SPICE | 20.07 → 20.01 | 1 | 4 |
| low-power | hand | gain_db ≥ 30; gbw_mhz ≥ 5; pm_deg ≥ 60 | power_uw | met in SPICE | 4.761 → 4.781 | 1 | 4 |
| high-speed | hand | gain_db ≥ 25; gbw_mhz ≥ 100; pm_deg ≥ 60 | power_uw | met in SPICE | 111 → 110.4 | 1 | 4 |
| high-gain | hand | gain_db ≥ 40; gbw_mhz ≥ 5; pm_deg ≥ 60 | power_uw | met in SPICE | 4.899 → 4.903 | 1 | 4 |
| low-noise | hand | gain_db ≥ 30; gbw_mhz ≥ 10; pm_deg ≥ 60; vnoise_nv_rthz ≤ 200 | power_uw | met in SPICE | 10.42 → 10.46 | 1 | 4 |
| balanced | hand | gain_db ≥ 35; gbw_mhz ≥ 40; pm_deg ≥ 70; vnoise_nv_rthz ≤ 500 | power_uw | met in SPICE | 44.75 → 44.46 | 1 | 4 |
| tight-pm | hand | gain_db ≥ 30; gbw_mhz ≥ 50; pm_deg ≥ 88 | power_uw | met in SPICE | 62.24 → 62.17 | 1 | 4 |
| out-window | hand | gain_db ≥ 35; gbw_mhz ≥ 20; vout_v ≥ 0.55 and ≤ 0.65 | power_uw | met in SPICE | 20.87 → 20.83 | 1 | 4 |
| min-area | hand | gain_db ≥ 30; gbw_mhz ≥ 20; pm_deg ≥ 60; power_uw ≤ 100 | area | met in SPICE | 2.662 → 2.662 | 1 | 4 |
| small-quiet | hand | gbw_mhz ≥ 10; vnoise_nv_rthz ≤ 300 | area | met in SPICE | 29.31 → 29.31 | 1 | 4 |
| very-high-gain | hand | gain_db ≥ 45; gbw_mhz ≥ 5 | power_uw | met in SPICE | 5.375 → 5.375 | 1 | 4 |
| very-fast | hand | gbw_mhz ≥ 300 | power_uw | met in SPICE | 370.2 → 369.2 | 1 | 4 |
| fast-and-quiet | impossible | gbw_mhz ≥ 100; pm_deg ≥ 60; vnoise_nv_rthz ≤ 150; power_uw ≤ 30 | power_uw | out of reach (surrogate) | 29.38 → 29.31 | 1 | 4 |
| too-fast-100uw | impossible | gbw_mhz ≥ 300; pm_deg ≥ 60; power_uw ≤ 100 | power_uw | out of reach (surrogate) | 97.8 → 98.18 | 1 | 4 |
| too-quiet-10uw | impossible | vnoise_nv_rthz ≤ 10; power_uw ≤ 10 | power_uw | out of reach (surrogate) | 12.2 → 12.23 | 1 | 4 |
| gen-00 | generated | gain_db ≥ 42; gbw_mhz ≥ 1.41; pm_deg ≥ 86.8; vnoise_nv_rthz ≤ 875 | power_uw | met in SPICE | 1.804 → 1.807 (anchor 1.872) | 1 | 4 |
| gen-01 | generated | gain_db ≥ 46.2; gbw_mhz ≥ 0.956; pm_deg ≥ 86.7; vnoise_nv_rthz ≤ 485 | power_uw | met in SPICE | 1.8 → 1.804 (anchor 2.458) | 1 | 4 |
| gen-02 | generated | gain_db ≥ 28.7; gbw_mhz ≥ 1.89; pm_deg ≥ 86.8; vnoise_nv_rthz ≤ 623 | power_uw | met in SPICE | 1.877 → 1.883 (anchor 3.766) | 1 | 4 |
| gen-03 | generated | gain_db ≥ 30.7; gbw_mhz ≥ 3.81; pm_deg ≥ 86.5; vnoise_nv_rthz ≤ 688 | power_uw | met in SPICE | 3.791 → 3.805 (anchor 4.767) | 1 | 4 |
| gen-04 | generated | gain_db ≥ 25.6; gbw_mhz ≥ 5.89; pm_deg ≥ 85.3; vnoise_nv_rthz ≤ 428 | power_uw | met in SPICE | 6.516 → 6.505 (anchor 6.854) | 1 | 4 |
| gen-05 | generated | gain_db ≥ 39.5; gbw_mhz ≥ 8.25; pm_deg ≥ 85.6; vnoise_nv_rthz ≤ 559 | power_uw | met in SPICE | 8.442 → 8.28 (anchor 8.73) | 1 | 4 |
| gen-06 | generated | gain_db ≥ 40.5; gbw_mhz ≥ 4.46; pm_deg ≥ 85.9; vnoise_nv_rthz ≤ 476 | power_uw | missed in SPICE | 4.809 → 4.809 (anchor 11.92) | 1 | 4 |
| gen-07 | generated | gain_db ≥ 46.8; gbw_mhz ≥ 5.42; pm_deg ≥ 68; vnoise_nv_rthz ≤ 101 | power_uw | missed in SPICE | 6.767 → 6.79 (anchor 12.85) | 1 | 4 |
| gen-08 | generated | gain_db ≥ 46.7; gbw_mhz ≥ 8.94; pm_deg ≥ 71.7; vnoise_nv_rthz ≤ 191 | power_uw | missed in SPICE | 11.51 → 11.47 (anchor 17.53) | 1 | 4 |
| gen-09 | generated | gain_db ≥ 43; gbw_mhz ≥ 5.86; pm_deg ≥ 67.3; vnoise_nv_rthz ≤ 108 | power_uw | missed in SPICE | 6.994 → 7.006 (anchor 20.15) | 1 | 4 |
| gen-10 | generated | gain_db ≥ 38.3; gbw_mhz ≥ 24.4; pm_deg ≥ 77.1; vnoise_nv_rthz ≤ 190 | power_uw | met in SPICE | 98.58 → 98.24 (anchor 27.22) | 2 | 8 |
| gen-11 | generated | gain_db ≥ 45.5; gbw_mhz ≥ 16.5; pm_deg ≥ 66.6; vnoise_nv_rthz ≤ 82.1 | power_uw | missed in SPICE | 23.06 → 23.07 (anchor 38.2) | 1 | 4 |
| gen-12 | generated | gain_db ≥ 47.4; gbw_mhz ≥ 22.2; pm_deg ≥ 64.2; vnoise_nv_rthz ≤ 47.2 | power_uw | missed in SPICE | 42.85 → 42.84 (anchor 46.3) | 3 | 12 |
| gen-13 | generated | gain_db ≥ 24.8; gbw_mhz ≥ 30.2; pm_deg ≥ 87.2; vnoise_nv_rthz ≤ 317 | power_uw | met in SPICE | 36.74 → 36.74 (anchor 51.38) | 2 | 8 |
| gen-14 | generated | gain_db ≥ 39.6; gbw_mhz ≥ 59.9; pm_deg ≥ 70.5; vnoise_nv_rthz ≤ 118 | power_uw | missed in SPICE | 77.75 → 77.9 (anchor 77.75) | 1 | 4 |
| gen-15 | generated | gain_db ≥ 48; gbw_mhz ≥ 20.5; pm_deg ≥ 72.3; vnoise_nv_rthz ≤ 40.5 | power_uw | missed in SPICE | 54.79 → 55.05 (anchor 92.99) | 3 | 12 |
| gen-16 | generated | gain_db ≥ 32.6; gbw_mhz ≥ 113; pm_deg ≥ 84.7; vnoise_nv_rthz ≤ 512 | power_uw | met in SPICE | 136.3 → 136.2 (anchor 157.8) | 1 | 4 |
| gen-17 | generated | gain_db ≥ 40.6; gbw_mhz ≥ 143; pm_deg ≥ 66.9; vnoise_nv_rthz ≤ 86.1 | power_uw | missed in SPICE | 254.3 → 253.8 (anchor 289.3) | 1 | 4 |
| gen-18 | generated | gain_db ≥ 34.8; gbw_mhz ≥ 357; pm_deg ≥ 70.6; vnoise_nv_rthz ≤ 109 | power_uw | met in SPICE | 1376 → 1379 (anchor 579.3) | 3 | 12 |
| gen-19 | generated | gain_db ≥ 26.3; gbw_mhz ≥ 622; pm_deg ≥ 73; vnoise_nv_rthz ≤ 154 | power_uw | met in SPICE | 865.4 → 860.8 (anchor 946.4) | 1 | 4 |

## 2 · Did SPICE agree?

For each case's chosen design, how far inside each spec SPICE measured it, in units of the metric's tolerance — the margin the search designs inside by. A point left of 0 is a miss.

![Slack per case and spec](plots/slack.png)

Missed cases:

- **gen-06** — pm_deg: SPICE 85.61 against ≥ 85.9, surrogate said 88.54
- **gen-07** — pm_deg: SPICE 23 against ≥ 68, surrogate said 74.64
- **gen-08** — pm_deg: SPICE 51.28 against ≥ 71.7, surrogate said 80.78
- **gen-09** — pm_deg: SPICE 46.44 against ≥ 67.3, surrogate said 73.26
- **gen-11** — pm_deg: SPICE 9.124 against ≥ 66.6, surrogate said 71.34
- **gen-12** — gbw_mhz: SPICE – against ≥ 22.2, surrogate said 23.16; pm_deg: SPICE – against ≥ 64.2, surrogate said 66.09
- **gen-14** — pm_deg: SPICE 62.05 against ≥ 70.5, surrogate said 72.08
- **gen-15** — gbw_mhz: SPICE – against ≥ 20.5, surrogate said 22.03; pm_deg: SPICE – against ≥ 72.3, surrogate said 73.71
- **gen-17** — pm_deg: SPICE 43.23 against ≥ 66.9, surrogate said 69.79

## 3 · How accurate is the surrogate where the search drives it?

The forward flow measures its error on *random* fresh points. The search, though, sends designs to the edges of the feasible region — where specs are active. Here is the error at every design the campaign checked in SPICE, against the forward flow's own figure:

| metric | tolerance | forward p90 (random points) | campaign p50 | campaign p90 | campaign max | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| gain_db | 0.5 | 0.05358 | 0.03621 | **0.2026** | 2.689 | 172 |
| gbw_mhz | 3% | 2.025% | 1.283% | **28%** | 89.32% | 142 |
| pm_deg | 1 | 0.8618 | 3.265 | **46.62** | 87.68 | 142 |
| isup_ua | 3% | 2.203% | 0.9503% | **1.617%** | 30.8% | 172 |
| vout_v | 0.015 | 0.001788 | 0.0008071 | **0.0023** | 0.01714 | 172 |
| vnoise_nv_rthz | 3% | 1.602% | 0.7689% | **2.769%** | 7.838% | 172 |

![Error at the checked designs, in tolerances](plots/accuracy.png)

![Surrogate against SPICE at the checked designs](plots/parity.png)

## 4 · Is the answer good?

Each generated case was built from a realisable design, so that design's objective is an upper bound on the best answer. In 9 of 20 cases the search found a design at least as cheap, confirmed in SPICE:

![Objective found against the anchor](plots/optimality.png)

## 5 · What it cost

- one shared screen of 5000 surrogate designs, then per case 25 generations of differential evolution;
- 172 SPICE designs over 35 cases (4.9 each) — besides the forward flow's one-off calibration set, which every case reused;
- 62.6 min in all.

## Files

| file | holds |
| --- | --- |
| `campaign.json` | every case: specs asked, outcome, chosen design, per-spec surrogate and SPICE |
| `cases.csv` | one row per case |
| `checked.csv` | every design checked in SPICE, every metric surrogate against SPICE |
| `cases/<case>/log.txt` | the case's search and SPICE rounds, as the inverse flow logs them |
| `plots/` | the figures above |
