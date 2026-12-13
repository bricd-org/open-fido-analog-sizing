# Inverse design — fdda-ina-corners-zoom

Generated 2026-12-11 05:24 by `asz inverse fdda-ina-corners-zoom`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 15.31 (surrogate 15.33). Sized schematic: [`fdda_cmfb_sized.sch`](fdda_cmfb_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

cmrr_db, psrr_db: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 72 | ≥ 72.5 | 81.12 | 81.25 | 81.25 | ✓ |
| gbw_mhz | ≥ 1 | ≥ 1.03 | 1.141 | 1.141 | 1.141 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 73.31 | 72.72 | 72.72 | ✓ |
| cmrr_db | ≥ 120 | ≥ 120 | – | 184 | 190.9 | ✓ |
| psrr_db | ≥ 60 | ≥ 60 | – | 205.3 | 194.7 | ✓ |
| vnoise_nv_rthz | ≤ 400 | ≤ 388 | 269.8 | 269.6 | 269.6 | ✓ |
| power_uw | ≤ 40 | ≤ 38.8 | 15.33 | 15.31 | 15.31 | ✓ |
| area_um2 | ≤ 5000 | ≤ 5000 | 2574 | 2574 | 2574 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 24.98 S/A |
| tail.gm_id | 9.122 S/A |
| sink.gm_id | 11.15 S/A |
| ncasc.gm_id | 18.27 S/A |
| pcasc.gm_id | 15.44 S/A |
| pload.gm_id | 14.9 S/A |
| cmfb_pair.gm_id | 14.95 S/A |
| cmfb_load.gm_id | 12.15 S/A |
| pair.L | 0.5 µm |
| tail.L | 8 µm |
| sink.L | 13.1 µm |
| ncasc.L | 3 µm |
| pcasc.L | 0.3 µm |
| pload.L | 3 µm |
| cmfb_pair.L | 0.8 µm |
| cmfb_load.L | 1 µm |
| I_tail | 1.191 µA |
| I_casc | 1.001 µA |
| V_fold | 0.3616 V |
| V_load | 1.18 V |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MP11 | 8.075 | 8 | 9.12 | 1.19 | -0.030 |
| MP1 | 932.1 | 0.5 | 25 | 0.533 | 1.169 |
| MP2 | 932.1 | 0.5 | 24.5 | 0.658 | 1.167 |
| MP12 | 8.075 | 8 | 9.12 | 1.19 | -0.030 |
| MP3 | 932.1 | 0.5 | 25 | 0.533 | 1.169 |
| MP4 | 932.1 | 0.5 | 24.5 | 0.658 | 1.167 |
| MP5 | 10.46 | 3 | 14.9 | 1 | 0.486 |
| MP7 | 1.183 | 0.3 | 15.4 | 1 | 0.159 |
| MN3 | 3.453 | 3 | 18.3 | 1 | 0.420 |
| MN9 | 8.067 | 13.1 | 11.1 | 2.19 | 0.182 |
| MP6 | 10.46 | 3 | 14.9 | 1 | 0.486 |
| MP8 | 1.183 | 0.3 | 15.4 | 1 | 0.159 |
| MN4 | 3.453 | 3 | 18.3 | 1 | 0.420 |
| MN10 | 8.067 | 13.1 | 11.1 | 2.19 | 0.182 |
| MP9 | 1.467 | 1 | 12.1 | 0.975 | 0.921 |
| MN1 | 0.5039 | 0.8 | 14.9 | 0.975 | 0.424 |
| MP13 | 22.89 | 3 | 14.9 | 2.19 | 0.962 |
| MN2 | 0.5039 | 0.8 | 14.4 | 1.09 | 0.408 |
| MN7 | 8.067 | 13.1 | 10.3 | 2.07 | -0.037 |
| MN5 | 0.5039 | 0.8 | 14.4 | 1.09 | 0.408 |
| MP10 | 1.467 | 1 | 12.1 | 0.975 | 0.921 |
| MN6 | 0.5039 | 0.8 | 14.9 | 0.975 | 0.424 |
| MN8 | 8.067 | 13.1 | 10.3 | 2.07 | -0.037 |

Bias source `V4` = 0.101697

Bias source `V3` = 1.06213

Bias source `V2` = 0.694605

Bias source `V1` = 0.577135

Bias source `VCM` = 0.9

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 7067 realisable over the whole search, 3418 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 9840 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, cmrr_db 0, psrr_db 0, vnoise_nv_rthz 0.03, power_uw 0.03, area_um2 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall, or by the surrogate's error at the candidates where that was larger, and searched again, skipping the designs SPICE had checked.
   Total: 1998 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | cmrr_db | psrr_db | vnoise_nv_rthz | power_uw | area_um2 |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 15.33 → 15.31 | 81.12 → 81.25 ✓ | 1.141 → 1.141 ✓ | 73.31 → 72.72 ✓ | – → 184 ✓ | – → 205.3 ✓ | 269.8 → 269.6 ✓ | 15.33 → 15.31 ✓ | 2574 → 2574 ✓ |
| 0 | 1 | 15.37 → 15.34 | 81.6 → 81.77 ✓ | 1.141 → 1.139 ✓ | 73.14 → 72.52 ✓ | – → 186.2 ✓ | – → 206.3 ✓ | 324 → 324.4 ✓ | 15.37 → 15.34 ✓ | 2327 → 2327 ✓ |
| 0 | 2 | 15.37 → 15.35 | 79.37 → 79.49 ✓ | 1.143 → 1.144 ✓ | 73.96 → 73.46 ✓ | – → 179.7 ✓ | – → 213.5 ✓ | 323.5 → 322.9 ✓ | 15.37 → 15.35 ✓ | 2347 → 2347 ✓ |
| 0 | 3 | 15.37 → 15.41 | 82.77 → 82.79 ✓ | 1.142 → 1.142 ✓ | 72.59 → 71.93 ✓ | – → 185.9 ✓ | – → 209 ✓ | 327.1 → 326.7 ✓ | 15.37 → 15.41 ✓ | 2285 → 2285 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 81.2536 |
| gbw_mhz | 1.14141 |
| pm_deg | 72.7172 |
| isup_ua | 8.50389 |
| power_uw | 15.307 |
| vocm_v | 0.892888 |
| cmrr_db | 190.906 |
| psrr_db | 194.725 |
| vnoise_nv_rthz | 269.643 |
| vnoise_rms_uv_rms | 2749.46 |
| area_um2 | 2573.54 |

![dido_fdda_AC.png](plots/dido_fdda_AC.png)

![dido_fdda_NOISE.png](plots/dido_fdda_NOISE.png)

## Files

| file | holds |
| --- | --- |
| `fdda_cmfb_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |

## Process corners

Sized at **tt** (design mode) for every spec at its **worst** corner: each spec's margin applies at every corner, and a candidate passes only if SPICE meets every spec at tt, ss, ff.

| spec | bound | tt SPICE | ss SPICE | ff SPICE | every corner |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 72 | 81.25 | 81.62 | 80.49 | yes |
| gbw_mhz | ≥ 1 | 1.141 | 1.03 | 1.222 | yes |
| pm_deg | ≥ 60 | 72.72 | 71.95 | 73.96 | yes |
| cmrr_db | ≥ 120 | 184 | 202.7 | 183.4 | yes |
| psrr_db | ≥ 60 | 205.3 | 190.5 | 204.5 | yes |
| vnoise_nv_rthz | ≤ 400 | 269.6 | 262.8 | 283.8 | yes |
| power_uw | ≤ 40 | 15.31 | 12.76 | 18.16 | yes |
| area_um2 | ≤ 5000 | 2574 | 2574 | 2574 | yes |
