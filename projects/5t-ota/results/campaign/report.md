# Test campaign — 5t-ota

Generated 2026-11-30 12:05 by `asz campaign 5t-ota`: 33 spec sets sized on **one** calibrated surrogate, every answer checked in SPICE. Method: [the campaign](../../../../src/analog_sizing/inverse/README.md#test-campaign).

> **27 of 30 achievable cases met every spec in SPICE** (27 in the first round); 3 of 3 impossible cases were recognised as such. 156 designs simulated in all — 4.7 per case — in 20 min.

## 1 · The cases

*hand*: written for a purpose; *generated*: built from a design the surrogate can realise (achievable by construction — its own objective is an upper bound); *impossible*: asked for what the circuit cannot do.

| case | kind | specs | minimise | outcome | objective, surrogate → SPICE | rounds | SPICE designs |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| spec-sheet | hand | gain_db ≥ 30; gbw_mhz ≥ 20; pm_deg ≥ 60; vnoise_nv_rthz ≤ 400 | power_uw | met in SPICE | 21.33 → 21.39 | 1 | 4 |
| low-power | hand | gain_db ≥ 30; gbw_mhz ≥ 5; pm_deg ≥ 60 | power_uw | met in SPICE | 9 → 9.046 | 1 | 4 |
| high-speed | hand | gain_db ≥ 25; gbw_mhz ≥ 100; pm_deg ≥ 60 | power_uw | met in SPICE | 111.6 → 112.1 | 1 | 4 |
| high-gain | hand | gain_db ≥ 40; gbw_mhz ≥ 5; pm_deg ≥ 60 | power_uw | met in SPICE | 9.005 → 9.004 | 1 | 4 |
| low-noise | hand | gain_db ≥ 30; gbw_mhz ≥ 10; pm_deg ≥ 60; vnoise_nv_rthz ≤ 200 | power_uw | met in SPICE | 43.87 → 43.89 | 1 | 4 |
| balanced | hand | gain_db ≥ 35; gbw_mhz ≥ 40; pm_deg ≥ 70; vnoise_nv_rthz ≤ 500 | power_uw | met in SPICE | 43.42 → 43.35 | 1 | 4 |
| tight-pm | hand | gain_db ≥ 30; gbw_mhz ≥ 50; pm_deg ≥ 88 | power_uw | met in SPICE | 58.4 → 58.78 | 1 | 4 |
| out-window | hand | gain_db ≥ 35; gbw_mhz ≥ 20; vout_v ≥ 0.55 and ≤ 0.65 | power_uw | met in SPICE | 21.55 → 21.54 | 1 | 4 |
| min-area | hand | gain_db ≥ 30; gbw_mhz ≥ 20; pm_deg ≥ 60; power_uw ≤ 100 | area | met in SPICE | 2.424 → 2.424 | 1 | 4 |
| small-quiet | hand | gbw_mhz ≥ 10; vnoise_nv_rthz ≤ 300 | area | met in SPICE | 32.77 → 32.77 | 1 | 4 |
| too-much-gain | impossible | gain_db ≥ 45; gbw_mhz ≥ 5 | power_uw | out of reach (surrogate) | 52.43 → 52.47 | 1 | 4 |
| too-fast | impossible | gbw_mhz ≥ 300 | power_uw | out of reach (surrogate) | 180 → 183 | 1 | 4 |
| fast-and-quiet | impossible | gbw_mhz ≥ 100; vnoise_nv_rthz ≤ 150; power_uw ≤ 30 | power_uw | out of reach (surrogate) | 30.13 → 30.34 | 1 | 4 |
| gen-00 | generated | gain_db ≥ 38.2; gbw_mhz ≥ 7.72; pm_deg ≥ 88; vnoise_nv_rthz ≤ 971 | power_uw | met in SPICE | 9.002 → 8.999 (anchor 9.228) | 1 | 4 |
| gen-01 | generated | gain_db ≥ 36; gbw_mhz ≥ 9.61; pm_deg ≥ 87.9; vnoise_nv_rthz ≤ 759 | power_uw | met in SPICE | 10.42 → 10.46 (anchor 11.13) | 1 | 4 |
| gen-02 | generated | gain_db ≥ 37.5; gbw_mhz ≥ 11.8; pm_deg ≥ 86.7; vnoise_nv_rthz ≤ 637 | power_uw | met in SPICE | 12.75 → 12.72 (anchor 15.23) | 1 | 4 |
| gen-03 | generated | gain_db ≥ 25; gbw_mhz ≥ 9.3; pm_deg ≥ 91.8; vnoise_nv_rthz ≤ 3230 | power_uw | met in SPICE | 10.98 → 11.01 (anchor 17.12) | 1 | 4 |
| gen-04 | generated | gain_db ≥ 31.2; gbw_mhz ≥ 12; pm_deg ≥ 90.1; vnoise_nv_rthz ≤ 2000 | power_uw | met in SPICE | 14.45 → 14.6 (anchor 20.56) | 1 | 4 |
| gen-05 | generated | gain_db ≥ 33.4; gbw_mhz ≥ 19.2; pm_deg ≥ 88; vnoise_nv_rthz ≤ 1030 | power_uw | met in SPICE | 21.1 → 21.21 (anchor 24.1) | 1 | 4 |
| gen-06 | generated | gain_db ≥ 36.6; gbw_mhz ≥ 20.6; pm_deg ≥ 88.2; vnoise_nv_rthz ≤ 653 | power_uw | met in SPICE | 23.55 → 23.84 (anchor 28.19) | 1 | 4 |
| gen-07 | generated | gain_db ≥ 31.5; gbw_mhz ≥ 19.8; pm_deg ≥ 88.8; vnoise_nv_rthz ≤ 726 | power_uw | met in SPICE | 23.56 → 23.82 (anchor 29.63) | 1 | 4 |
| gen-08 | generated | gain_db ≥ 37.8; gbw_mhz ≥ 28.8; pm_deg ≥ 85.9; vnoise_nv_rthz ≤ 428 | power_uw | met in SPICE | 31.83 → 32.2 (anchor 36.8) | 1 | 4 |
| gen-09 | generated | gain_db ≥ 31.9; gbw_mhz ≥ 26.9; pm_deg ≥ 88.9; vnoise_nv_rthz ≤ 618 | power_uw | met in SPICE | 34.84 → 35.02 (anchor 40.42) | 1 | 4 |
| gen-10 | generated | gain_db ≥ 38.6; gbw_mhz ≥ 40.2; pm_deg ≥ 83.8; vnoise_nv_rthz ≤ 343 | power_uw | missed in SPICE | 44.58 → 45.17 (anchor 48) | 3 | 12 |
| gen-11 | generated | gain_db ≥ 29.8; gbw_mhz ≥ 38.9; pm_deg ≥ 89.9; vnoise_nv_rthz ≤ 965 | power_uw | met in SPICE | 50.64 → 50.99 (anchor 59.12) | 1 | 4 |
| gen-12 | generated | gain_db ≥ 22; gbw_mhz ≥ 37.7; pm_deg ≥ 91.3; vnoise_nv_rthz ≤ 810 | power_uw | met in SPICE | 43.72 → 43.57 (anchor 64.23) | 1 | 4 |
| gen-13 | generated | gain_db ≥ 26; gbw_mhz ≥ 43.2; pm_deg ≥ 89.3; vnoise_nv_rthz ≤ 1320 | power_uw | met in SPICE | 50.81 → 51.19 (anchor 68.86) | 1 | 4 |
| gen-14 | generated | gain_db ≥ 30.3; gbw_mhz ≥ 66.9; pm_deg ≥ 85.3; vnoise_nv_rthz ≤ 292 | power_uw | met in SPICE | 75.82 → 75.96 (anchor 83.07) | 1 | 4 |
| gen-15 | generated | gain_db ≥ 37.2; gbw_mhz ≥ 70.4; pm_deg ≥ 78.6; vnoise_nv_rthz ≤ 340 | power_uw | met in SPICE | 79.1 → 78.87 (anchor 90.58) | 1 | 4 |
| gen-16 | generated | gain_db ≥ 39.8; gbw_mhz ≥ 81.9; pm_deg ≥ 76.1; vnoise_nv_rthz ≤ 258 | power_uw | missed in SPICE | 96.34 → 97.09 (anchor 115.4) | 3 | 12 |
| gen-17 | generated | gain_db ≥ 27.6; gbw_mhz ≥ 92.5; pm_deg ≥ 81.7; vnoise_nv_rthz ≤ 690 | power_uw | met in SPICE | 103.5 → 103.1 (anchor 134.9) | 1 | 4 |
| gen-18 | generated | gain_db ≥ 32.5; gbw_mhz ≥ 75.4; pm_deg ≥ 87.5; vnoise_nv_rthz ≤ 491 | power_uw | met in SPICE | 102 → 101.8 (anchor 155.8) | 1 | 4 |
| gen-19 | generated | gain_db ≥ 29.4; gbw_mhz ≥ 134; pm_deg ≥ 80.5; vnoise_nv_rthz ≤ 182 | power_uw | missed in SPICE | 157.5 → 159.9 (anchor 171) | 3 | 12 |

## 2 · Did SPICE agree?

For each case's chosen design, how far inside each spec SPICE measured it, in units of the metric's tolerance — the margin the search designs inside by. A point left of 0 is a miss.

![Slack per case and spec](plots/slack.png)

Missed cases:

- **gen-10** — pm_deg: SPICE 83.34 against ≥ 83.8, surrogate said 84.86
- **gen-16** — pm_deg: SPICE 75.28 against ≥ 76.1, surrogate said 80.12
- **gen-19** — pm_deg: SPICE 79.07 against ≥ 80.5, surrogate said 82.33

## 3 · How accurate is the surrogate where the search drives it?

The forward flow measures its error on *random* fresh points. The search, though, sends designs to the edges of the feasible region — where specs are active. Here is the error at every design the campaign checked in SPICE, against the forward flow's own figure:

| metric | tolerance | forward p90 (random points) | campaign p50 | campaign p90 | campaign max | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| gain_db | 0.5 | 0.1458 | 0.0932 | **0.1838** | 0.227 | 156 |
| gbw_mhz | 3% | 0.8311% | 0.4735% | **0.9553%** | 1.907% | 156 |
| pm_deg | 1 | 0.9007 | 0.6552 | **3.68** | 4.842 | 156 |
| isup_ua | 3% | 0.5671% | 0.2627% | **0.8091%** | 1.607% | 156 |
| vout_v | 0.015 | 0.0009249 | 0.0003889 | **0.001153** | 0.00471 | 156 |
| vnoise_nv_rthz | 3% | 1.704% | 1.142% | **2.25%** | 3.234% | 156 |

![Error at the checked designs, in tolerances](plots/accuracy.png)

![Surrogate against SPICE at the checked designs](plots/parity.png)

## 4 · Is the answer good?

Each generated case was built from a realisable design, so that design's objective is an upper bound on the best answer. In 17 of 20 cases the search found a design at least as cheap, confirmed in SPICE:

![Objective found against the anchor](plots/optimality.png)

## 5 · What it cost

- one shared screen of 5000 surrogate designs, then per case 25 generations of differential evolution;
- 156 SPICE designs over 33 cases (4.7 each) — besides the forward flow's one-off calibration set, which every case reused;
- 20.3 min in all.

## Files

| file | holds |
| --- | --- |
| `campaign.json` | every case: specs asked, outcome, chosen design, per-spec surrogate and SPICE |
| `cases.csv` | one row per case |
| `checked.csv` | every design checked in SPICE, every metric surrogate against SPICE |
| `cases/<case>/log.txt` | the case's search and SPICE rounds, as the inverse flow logs them |
| `plots/` | the figures above |
