# Test campaign — fdda-ina-zoom

Generated 2026-12-11 07:58 by `asz campaign fdda-ina-zoom`: 26 spec sets sized on **one** calibrated surrogate, every answer checked in SPICE. Method: [the campaign](../../../../src/analog_sizing/inverse/README.md#test-campaign).

> **23 of 23 achievable cases met every spec in SPICE** (22 in the first round); 3 of 3 impossible cases were recognised as such. 92 designs simulated in all — 3.5 per case — in 154 min.

## 1 · The cases

*hand*: written for a purpose; *generated*: built from a design the surrogate can realise (achievable by construction — its own objective is an upper bound); *impossible*: asked for what the circuit cannot do.

| case | kind | specs | minimise | outcome | objective, surrogate → SPICE | rounds | SPICE designs |
| --- | --- | --- | --- | --- | --- | ---: | ---: |
| study-specs | hand | gain_db ≥ 72; gbw_mhz ≥ 1; pm_deg ≥ 60; cmrr_db ≥ 120; psrr_db ≥ 60; vnoise_nv_rthz ≤ 250; power_uw ≤ 40; area_um2 ≤ 5000 | power_uw | met in SPICE | 29.82 → 29.79 | 1 | 1 |
| study-noise-400 | hand | gain_db ≥ 72; gbw_mhz ≥ 1; pm_deg ≥ 60; cmrr_db ≥ 120; psrr_db ≥ 60; vnoise_nv_rthz ≤ 400; area_um2 ≤ 5000 | power_uw | met in SPICE | 33.41 → 33.31 | 1 | 4 |
| low-power | hand | gain_db ≥ 65; gbw_mhz ≥ 1; pm_deg ≥ 60 | power_uw | met in SPICE | 20.11 → 19.85 | 1 | 4 |
| high-gain | hand | gain_db ≥ 78; gbw_mhz ≥ 1; pm_deg ≥ 60 | power_uw | met in SPICE | 62.49 → 62.52 | 1 | 3 |
| fast | hand | gain_db ≥ 65; gbw_mhz ≥ 4; pm_deg ≥ 60 | power_uw | met in SPICE | 64.47 → 64.81 | 1 | 4 |
| low-noise | hand | gain_db ≥ 65; gbw_mhz ≥ 1; pm_deg ≥ 60; vnoise_nv_rthz ≤ 500 | power_uw | met in SPICE | 29.39 → 29.39 | 1 | 4 |
| robust-pm | hand | gain_db ≥ 70; gbw_mhz ≥ 1.5; pm_deg ≥ 80 | power_uw | met in SPICE | 60.77 → 60.82 | 1 | 4 |
| cm-window | hand | gain_db ≥ 70; gbw_mhz ≥ 1; pm_deg ≥ 60; vocm_v ≥ 0.89 and ≤ 0.91 | power_uw | met in SPICE | 87.18 → 87.56 | 1 | 4 |
| min-area | hand | gain_db ≥ 70; gbw_mhz ≥ 1; pm_deg ≥ 60; power_uw ≤ 50 | area | met in SPICE | 470.3 → 470.3 | 1 | 4 |
| very-quiet | hand | gain_db ≥ 65; vnoise_nv_rthz ≤ 200 | power_uw | met in SPICE | 29.88 → 29.92 | 1 | 4 |
| very-fast | hand | gbw_mhz ≥ 10 | power_uw | met in SPICE | 317.3 → 317.6 | 1 | 2 |
| too-much-gain | impossible | gain_db ≥ 90; gbw_mhz ≥ 1 | power_uw | out of reach (surrogate) | 77.62 → 77.59 | 1 | 4 |
| too-fast-10uw | impossible | gbw_mhz ≥ 10; pm_deg ≥ 60; power_uw ≤ 10 | power_uw | out of reach (surrogate) | 19.64 → 20.11 | 1 | 4 |
| too-quiet-10uw | impossible | vnoise_nv_rthz ≤ 10; power_uw ≤ 10 | power_uw | out of reach (surrogate) | 63.55 → 63.36 | 1 | 4 |
| gen-00 | generated | gain_db ≥ 38.9; gbw_mhz ≥ 0.938; pm_deg ≥ 85.4; vnoise_nv_rthz ≤ 1220 | power_uw | met in SPICE | 38.92 → 38.32 (anchor 31.29) | 1 | 4 |
| gen-01 | generated | gain_db ≥ 61.6; gbw_mhz ≥ 2.02; pm_deg ≥ 70.8; vnoise_nv_rthz ≤ 5240 | power_uw | met in SPICE | 28.61 → 28.7 (anchor 51.76) | 1 | 4 |
| gen-02 | generated | gain_db ≥ 57; gbw_mhz ≥ 3.04; pm_deg ≥ 82.6; vnoise_nv_rthz ≤ 207 | power_uw | met in SPICE | 77.4 → 77.34 (anchor 77.4) | 1 | 1 |
| gen-03 | generated | gain_db ≥ 49; gbw_mhz ≥ 2.76; pm_deg ≥ 78.8; vnoise_nv_rthz ≤ 905 | power_uw | met in SPICE | 45.76 → 45.46 (anchor 92.54) | 1 | 4 |
| gen-04 | generated | gain_db ≥ 59.2; gbw_mhz ≥ 1; pm_deg ≥ 79.5; vnoise_nv_rthz ≤ 3300 | power_uw | met in SPICE | 21.6 → 21.55 (anchor 121.9) | 1 | 4 |
| gen-05 | generated | gain_db ≥ 49.5; gbw_mhz ≥ 2; pm_deg ≥ 79.1; vnoise_nv_rthz ≤ 367 | power_uw | met in SPICE | 29.94 → 30.01 (anchor 147.6) | 1 | 4 |
| gen-06 | generated | gain_db ≥ 72.4; gbw_mhz ≥ 1.87; pm_deg ≥ 81.2; vnoise_nv_rthz ≤ 564 | power_uw | met in SPICE | 59.81 → 59.95 (anchor 178.2) | 2 | 3 |
| gen-07 | generated | gain_db ≥ 53; gbw_mhz ≥ 0.161; pm_deg ≥ 86.5; vnoise_nv_rthz ≤ 6060 | power_uw | met in SPICE | 29.57 → 29.58 (anchor 184) | 1 | 4 |
| gen-08 | generated | gain_db ≥ 41.6; gbw_mhz ≥ 1.98; pm_deg ≥ 85.8; vnoise_nv_rthz ≤ 1810 | power_uw | met in SPICE | 244.8 → 244.3 (anchor 244.8) | 1 | 2 |
| gen-09 | generated | gain_db ≥ 37; gbw_mhz ≥ 1.45; pm_deg ≥ 85.5; vnoise_nv_rthz ≤ 15300 | power_uw | met in SPICE | 40.13 → 40.27 (anchor 306.7) | 1 | 4 |
| gen-10 | generated | gain_db ≥ 46.3; gbw_mhz ≥ 2.69; pm_deg ≥ 86.2; vnoise_nv_rthz ≤ 4410 | power_uw | met in SPICE | 247.2 → 244.3 (anchor 435.5) | 1 | 4 |
| gen-11 | generated | gain_db ≥ 47.6; gbw_mhz ≥ 2.05; pm_deg ≥ 79.7; vnoise_nv_rthz ≤ 2470 | power_uw | met in SPICE | 29.11 → 29.03 (anchor 1381) | 1 | 4 |

## 2 · Did SPICE agree?

For each case's chosen design, how far inside each spec SPICE measured it, in units of the metric's tolerance — the margin the search designs inside by. A point left of 0 is a miss.

![Slack per case and spec](plots/slack.png)

## 3 · How accurate is the surrogate where the search drives it?

The forward flow measures its error on *random* fresh points. The search, though, sends designs to the edges of the feasible region — where specs are active. Here is the error at every design the campaign checked in SPICE, against the forward flow's own figure:

| metric | tolerance | forward p90 (random points) | campaign p50 | campaign p90 | campaign max | n |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| gain_db | 0.5 | 0.5555 | 0.3166 | **1.488** | 8.906 | 92 |
| gbw_mhz | 3% | 2.507% | 1.769% | **5.354%** | 13.62% | 92 |
| pm_deg | 1 | 1.768 | 1.097 | **2.262** | 11.63 | 92 |
| power_uw | 3% | 0.2251% | 0.2083% | **0.5934%** | 2.518% | 92 |
| vocm_v | 0.015 | 0.002058 | 0.00121 | **0.005097** | 0.02034 | 92 |
| vnoise_nv_rthz | 3% | 3.355% | 1.651% | **6.654%** | 21.26% | 92 |

![Error at the checked designs, in tolerances](plots/accuracy.png)

![Surrogate against SPICE at the checked designs](plots/parity.png)

## 4 · Is the answer good?

Each generated case was built from a realisable design, so that design's objective is an upper bound on the best answer. In 11 of 12 cases the search found a design at least as cheap, confirmed in SPICE:

![Objective found against the anchor](plots/optimality.png)

## 5 · What it cost

- one shared screen of 3000 surrogate designs, then per case 12 generations of differential evolution;
- 92 SPICE designs over 26 cases (3.5 each) — besides the forward flow's one-off calibration set, which every case reused;
- 153.6 min in all.

## Files

| file | holds |
| --- | --- |
| `campaign.json` | every case: specs asked, outcome, chosen design, per-spec surrogate and SPICE |
| `cases.csv` | one row per case |
| `checked.csv` | every design checked in SPICE, every metric surrogate against SPICE |
| `cases/<case>/log.txt` | the case's search and SPICE rounds, as the inverse flow logs them |
| `plots/` | the figures above |
