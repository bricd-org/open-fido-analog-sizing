# Test campaign — 5t-ota

Generated 2026-11-05 19:29 by `asz campaign 5t-ota`: 33 spec sets sized on **one** calibrated surrogate, every answer checked in SPICE. Method: [the campaign](../../../../src/analog_sizing/inverse/README.md#test-campaign).

> **30 of 30 achievable cases met every spec in SPICE** (30 in the first round); 3 of 3 impossible cases were recognised as such. 132 designs simulated in all — 4.0 per case — in 24 min.

## 1 · The cases

*hand*: written for a purpose; *generated*: built from a design the surrogate can realise (achievable by construction — its own objective is an upper bound); *impossible*: asked for what the circuit cannot do.

| case | kind | specs | minimise | outcome | objective, surrogate → SPICE | rounds | SPICE designs |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| spec-sheet | hand | gain_db ≥ 30; gbw_mhz ≥ 20; pm_deg ≥ 60; vnoise_nv_rthz ≤ 400 | power_uw | met in SPICE | 21.48 → 21.79 | 1 | 4 |
| low-power | hand | gain_db ≥ 30; gbw_mhz ≥ 5; pm_deg ≥ 60 | power_uw | met in SPICE | 9 → 8.95 | 1 | 4 |
| high-speed | hand | gain_db ≥ 25; gbw_mhz ≥ 100; pm_deg ≥ 60 | power_uw | met in SPICE | 113.9 → 113.9 | 1 | 4 |
| high-gain | hand | gain_db ≥ 40; gbw_mhz ≥ 5; pm_deg ≥ 60 | power_uw | met in SPICE | 9 → 9.029 | 1 | 4 |
| low-noise | hand | gain_db ≥ 30; gbw_mhz ≥ 10; pm_deg ≥ 60; vnoise_nv_rthz ≤ 200 | power_uw | met in SPICE | 43.43 → 43.25 | 1 | 4 |
| balanced | hand | gain_db ≥ 35; gbw_mhz ≥ 40; pm_deg ≥ 70; vnoise_nv_rthz ≤ 500 | power_uw | met in SPICE | 43.67 → 43.58 | 1 | 4 |
| tight-pm | hand | gain_db ≥ 30; gbw_mhz ≥ 50; pm_deg ≥ 88 | power_uw | met in SPICE | 55.58 → 55.6 | 1 | 4 |
| out-window | hand | gain_db ≥ 35; gbw_mhz ≥ 20; vout_v ≥ 0.55 and ≤ 0.65 | power_uw | met in SPICE | 21.55 → 21.66 | 1 | 4 |
| min-area | hand | gain_db ≥ 30; gbw_mhz ≥ 20; pm_deg ≥ 60; power_uw ≤ 100 | area | met in SPICE | 2.132 → 2.132 | 1 | 4 |
| small-quiet | hand | gbw_mhz ≥ 10; vnoise_nv_rthz ≤ 300 | area | met in SPICE | 38.58 → 38.58 | 1 | 4 |
| too-much-gain | impossible | gain_db ≥ 45; gbw_mhz ≥ 5 | power_uw | out of reach (surrogate) | 11.64 → 11.62 | 1 | 4 |
| too-fast | impossible | gbw_mhz ≥ 300 | power_uw | out of reach (surrogate) | 179.9 → 179.5 | 1 | 4 |
| fast-and-quiet | impossible | gbw_mhz ≥ 100; vnoise_nv_rthz ≤ 150; power_uw ≤ 30 | power_uw | out of reach (surrogate) | 30.67 → 30.63 | 1 | 4 |
| gen-00 | generated | gain_db ≥ 38.2; gbw_mhz ≥ 7.83; pm_deg ≥ 88.4; vnoise_nv_rthz ≤ 954 | power_uw | met in SPICE | 9.016 → 9.029 (anchor 9.228) | 1 | 4 |
| gen-01 | generated | gain_db ≥ 31.1; gbw_mhz ≥ 8.28; pm_deg ≥ 89.9; vnoise_nv_rthz ≤ 1770 | power_uw | met in SPICE | 9.167 → 9.186 (anchor 11.22) | 1 | 4 |
| gen-02 | generated | gain_db ≥ 26.6; gbw_mhz ≥ 12.6; pm_deg ≥ 90.6; vnoise_nv_rthz ≤ 1230 | power_uw | met in SPICE | 14.46 → 14.47 (anchor 15.47) | 1 | 4 |
| gen-03 | generated | gain_db ≥ 33.8; gbw_mhz ≥ 12.3; pm_deg ≥ 88; vnoise_nv_rthz ≤ 1560 | power_uw | met in SPICE | 12.97 → 12.99 (anchor 17.51) | 1 | 4 |
| gen-04 | generated | gain_db ≥ 34.8; gbw_mhz ≥ 17.9; pm_deg ≥ 87.7; vnoise_nv_rthz ≤ 590 | power_uw | met in SPICE | 19.43 → 19.45 (anchor 21.15) | 1 | 4 |
| gen-05 | generated | gain_db ≥ 25.9; gbw_mhz ≥ 20.2; pm_deg ≥ 90.5; vnoise_nv_rthz ≤ 1120 | power_uw | met in SPICE | 23.19 → 23.14 (anchor 24.87) | 1 | 4 |
| gen-06 | generated | gain_db ≥ 26.9; gbw_mhz ≥ 15.8; pm_deg ≥ 89.9; vnoise_nv_rthz ≤ 832 | power_uw | met in SPICE | 18.41 → 18.45 (anchor 29.21) | 1 | 4 |
| gen-07 | generated | gain_db ≥ 20.4; gbw_mhz ≥ 19.7; pm_deg ≥ 92.4; vnoise_nv_rthz ≤ 1450 | power_uw | met in SPICE | 22.27 → 22.3 (anchor 30.75) | 1 | 4 |
| gen-08 | generated | gain_db ≥ 32.4; gbw_mhz ≥ 30.8; pm_deg ≥ 88.3; vnoise_nv_rthz ≤ 776 | power_uw | met in SPICE | 34.35 → 34.42 (anchor 37.92) | 1 | 4 |
| gen-09 | generated | gain_db ≥ 37.6; gbw_mhz ≥ 29.2; pm_deg ≥ 84.6; vnoise_nv_rthz ≤ 618 | power_uw | met in SPICE | 32.92 → 32.84 (anchor 41.7) | 1 | 4 |
| gen-10 | generated | gain_db ≥ 23.5; gbw_mhz ≥ 37.9; pm_deg ≥ 90.1; vnoise_nv_rthz ≤ 894 | power_uw | met in SPICE | 42.92 → 42.75 (anchor 49.78) | 1 | 4 |
| gen-11 | generated | gain_db ≥ 25.6; gbw_mhz ≥ 50.5; pm_deg ≥ 89.5; vnoise_nv_rthz ≤ 573 | power_uw | met in SPICE | 57.6 → 57.54 (anchor 60.91) | 1 | 4 |
| gen-12 | generated | gain_db ≥ 34.3; gbw_mhz ≥ 56; pm_deg ≥ 84.3; vnoise_nv_rthz ≤ 346 | power_uw | met in SPICE | 64.35 → 64.2 (anchor 66.3) | 1 | 4 |
| gen-13 | generated | gain_db ≥ 33.7; gbw_mhz ≥ 50.4; pm_deg ≥ 81.1; vnoise_nv_rthz ≤ 743 | power_uw | met in SPICE | 55.77 → 55.6 (anchor 70.47) | 1 | 4 |
| gen-14 | generated | gain_db ≥ 27; gbw_mhz ≥ 68.2; pm_deg ≥ 88; vnoise_nv_rthz ≤ 674 | power_uw | met in SPICE | 78.26 → 78.59 (anchor 85.85) | 1 | 4 |
| gen-15 | generated | gain_db ≥ 28.3; gbw_mhz ≥ 52.3; pm_deg ≥ 88.6; vnoise_nv_rthz ≤ 593 | power_uw | met in SPICE | 60.48 → 60.59 (anchor 93.82) | 1 | 4 |
| gen-16 | generated | gain_db ≥ 34.5; gbw_mhz ≥ 85.5; pm_deg ≥ 82.8; vnoise_nv_rthz ≤ 474 | power_uw | met in SPICE | 101.7 → 101.4 (anchor 117.6) | 1 | 4 |
| gen-17 | generated | gain_db ≥ 27.4; gbw_mhz ≥ 87.5; pm_deg ≥ 86.3; vnoise_nv_rthz ≤ 327 | power_uw | met in SPICE | 110.7 → 110.3 (anchor 136.3) | 1 | 4 |
| gen-18 | generated | gain_db ≥ 34.6; gbw_mhz ≥ 121; pm_deg ≥ 77.6; vnoise_nv_rthz ≤ 296 | power_uw | met in SPICE | 146.8 → 146 (anchor 156.5) | 1 | 4 |
| gen-19 | generated | gain_db ≥ 32; gbw_mhz ≥ 108; pm_deg ≥ 85.3; vnoise_nv_rthz ≤ 325 | power_uw | met in SPICE | 142.2 → 141.9 (anchor 171.1) | 1 | 4 |

## 2 · Did SPICE agree?

For each case's chosen design, how far inside each spec SPICE measured it, in units of the metric's tolerance — the margin the search designs inside by. A point left of 0 is a miss.

![Slack per case and spec](plots/slack.png)

## 3 · How accurate is the surrogate where the search drives it?

The forward flow measures its error on *random* fresh points. The search, though, sends designs to the edges of the feasible region — where specs are active. Here is the error at every design the campaign checked in SPICE, against the forward flow's own figure:

| metric | tolerance | forward p90 (random points) | campaign p50 | campaign p90 | campaign max | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| gain_db | 0.5 | 0.2797 | 0.105 | **0.2155** | 0.4132 | 132 |
| gbw_mhz | 3% | 2.476% | 0.8169% | **1.841%** | 3.858% | 132 |
| pm_deg | 1 | 0.7611 | 0.2299 | **0.5065** | 2.702 | 132 |
| isup_ua | 3% | 0.8255% | 0.3258% | **0.8376%** | 1.284% | 132 |
| vout_v | 0.015 | 0.00192 | 0.0004017 | **0.001268** | 0.002412 | 132 |
| vnoise_nv_rthz | 3% | 2.425% | 0.9053% | **2.182%** | 5.626% | 132 |

![Error at the checked designs, in tolerances](plots/accuracy.png)

![Surrogate against SPICE at the checked designs](plots/parity.png)

## 4 · Is the answer good?

Each generated case was built from a realisable design, so that design's objective is an upper bound on the best answer. In 20 of 20 cases the search found a design at least as cheap, confirmed in SPICE:

![Objective found against the anchor](plots/optimality.png)

## 5 · What it cost

- one shared screen of 5000 surrogate designs, then per case 25 generations of differential evolution;
- 132 SPICE designs over 33 cases (4.0 each) — besides the forward flow's one-off calibration set, which every case reused;
- 24.4 min in all.

## Files

| file | holds |
| --- | --- |
| `campaign.json` | every case: specs asked, outcome, chosen design, per-spec surrogate and SPICE |
| `cases.csv` | one row per case |
| `checked.csv` | every design checked in SPICE, every metric surrogate against SPICE |
| `cases/<case>/log.txt` | the case's search and SPICE rounds, as the inverse flow logs them |
| `plots/` | the figures above |
