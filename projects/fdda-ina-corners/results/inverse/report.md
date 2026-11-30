# Inverse design — fdda-ina-corners

Generated 2026-11-30 04:55 by `asz inverse fdda-ina-corners`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Not every spec met in SPICE**: vnoise_nv_rthz. The closest design is below; see [how it was found](#3--how-it-was-found) for whether the specs are within this design space's reach.

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

cmrr_db, psrr_db: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 72 | ≥ 72.5 | 73.59 | 73.81 | 73.81 | ✓ |
| gbw_mhz | ≥ 1 | ≥ 1.03 | 2.412 | 2.444 | 2.444 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 69.22 | 68.74 | 68.74 | ✓ |
| cmrr_db | ≥ 120 | ≥ 120 | – | 190.1 | 228.8 | ✓ |
| psrr_db | ≥ 60 | ≥ 60 | – | 218.2 | 215.1 | ✓ |
| vnoise_nv_rthz | ≤ 400 | ≤ 388 | 415.8 | 406 | 406 | ✗ |
| power_uw | ≤ 40 | ≤ 38.8 | 31.15 | 31.22 | 31.22 | ✓ |
| area_um2 | ≤ 5000 | ≤ 5000 | 1372 | 1372 | 1372 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 20.98 S/A |
| tail.gm_id | 13.29 S/A |
| sink.gm_id | 14.94 S/A |
| ncasc.gm_id | 16.97 S/A |
| pcasc.gm_id | 13.36 S/A |
| pload.gm_id | 16.77 S/A |
| cmfb_pair.gm_id | 20.85 S/A |
| cmfb_load.gm_id | 16.49 S/A |
| pair.L | 0.3 µm |
| tail.L | 0.5 µm |
| sink.L | 3 µm |
| ncasc.L | 3 µm |
| pcasc.L | 0.6 µm |
| pload.L | 3 µm |
| cmfb_pair.L | 2 µm |
| cmfb_load.L | 2 µm |
| I_tail | 3.692 µA |
| I_casc | 0.6088 µA |
| V_fold | 0.2066 V |
| V_load | 1.515 V |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MP11 | 4.43 | 0.5 | 13.3 | 3.69 | 0.052 |
| MP1 | 538.4 | 0.3 | 21 | 1.86 | 1.296 |
| MP2 | 538.4 | 0.3 | 21 | 1.84 | 1.296 |
| MP12 | 4.43 | 0.5 | 13.3 | 3.69 | 0.052 |
| MP3 | 538.4 | 0.3 | 21 | 1.86 | 1.296 |
| MP4 | 538.4 | 0.3 | 21 | 1.84 | 1.296 |
| MP5 | 15.55 | 3 | 16.8 | 0.609 | 0.166 |
| MP7 | 0.7661 | 0.6 | 13.4 | 0.609 | 0.465 |
| MN3 | 1.579 | 3 | 17 | 0.609 | 0.576 |
| MN9 | 7.708 | 3 | 14.9 | 4.3 | 0.073 |
| MP6 | 15.55 | 3 | 16.8 | 0.609 | 0.166 |
| MP8 | 0.7661 | 0.6 | 13.4 | 0.609 | 0.465 |
| MN4 | 1.579 | 3 | 17 | 0.609 | 0.576 |
| MN10 | 7.708 | 3 | 14.9 | 4.3 | 0.073 |
| MP9 | 28.09 | 2 | 16.5 | 2.18 | 0.928 |
| MN1 | 10.43 | 2 | 20.9 | 2.18 | 0.400 |
| MP13 | 109.8 | 3 | 16.8 | 4.32 | 0.923 |
| MN2 | 10.43 | 2 | 20.9 | 2.16 | 0.407 |
| MN7 | 7.708 | 3 | 15 | 4.34 | 0.121 |
| MN5 | 10.43 | 2 | 20.9 | 2.16 | 0.407 |
| MP10 | 28.09 | 2 | 16.5 | 2.18 | 0.928 |
| MN6 | 10.43 | 2 | 20.9 | 2.18 | 0.400 |
| MN8 | 7.708 | 3 | 15 | 4.34 | 0.121 |

Bias source `V4` = 0.442058

Bias source `V3` = 0.895079

Bias source `V2` = 0.66079

Bias source `V1` = 0.760187

Bias source `VCM` = 0.9

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 9240 realisable over the whole search, 0 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 9840 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 0 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, cmrr_db 0, psrr_db 0, vnoise_nv_rthz 0.03, power_uw 0.03, area_um2 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 1148 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | cmrr_db | psrr_db | vnoise_nv_rthz | power_uw | area_um2 |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 31.51 → 31.6 | 74.06 → 74.07 ✓ | 2.519 → 2.535 ✓ | 66.33 → 66.51 ✓ | – → 204.8 ✓ | – → 208.1 ✓ | 407.5 → 403.7 ✗ | 31.51 → 31.6 ✓ | 1106 → 1106 ✓ |
| 0 | 1 | 30.65 → 30.66 | 73.76 → 73.86 ✓ | 2.459 → 2.458 ✓ | 68.16 → 68.23 ✓ | – → 211.7 ✗ | – → 202.1 ✓ | 423 → 425.4 ✗ | 30.65 → 30.66 ✓ | 1005 → 1005 ✓ |
| 0 | 2 | 30.85 → 30.95 | 74.34 → 74.33 ✓ | 2.499 → 2.512 ✓ | 66.72 → 67.16 ✓ | – → 189.5 ✓ | – → 235.4 ✓ | 419.5 → 413.5 ✗ | 30.85 → 30.95 ✓ | 1256 → 1256 ✓ |
| 0 | 3 | 31.15 → 31.22 | 73.59 → 73.81 ✓ | 2.412 → 2.444 ✓ | 69.22 → 68.74 ✓ | – → 190.1 ✓ | – → 218.2 ✓ | 415.8 → 406 ✗ | 31.15 → 31.22 ✓ | 1372 → 1372 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 73.8125 |
| gbw_mhz | 2.44399 |
| pm_deg | 68.7397 |
| isup_ua | 17.3459 |
| power_uw | 31.2227 |
| vocm_v | 0.901668 |
| cmrr_db | 228.813 |
| psrr_db | 215.148 |
| vnoise_nv_rthz | 405.998 |
| vnoise_rms_uv_rms | 7435.27 |
| area_um2 | 1371.91 |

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
| gain_db | ≥ 72 | 73.81 | 74.52 | 73.13 | yes |
| gbw_mhz | ≥ 1 | 2.444 | 1.975 | 2.967 | yes |
| pm_deg | ≥ 60 | 68.74 | 67.88 | 69.31 | yes |
| cmrr_db | ≥ 120 | 190.1 | 194.8 | 203.6 | yes |
| psrr_db | ≥ 60 | 218.2 | 211.8 | 206.6 | yes |
| vnoise_nv_rthz | ≤ 400 | 406 | 427.1 | 384.8 | **no** |
| power_uw | ≤ 40 | 31.22 | 24.27 | 39.51 | yes |
| area_um2 | ≤ 5000 | 1372 | 1372 | 1372 | yes |
