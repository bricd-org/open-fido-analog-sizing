# Inverse design — fdda-ina-corners

Generated 2026-11-29 07:58 by `asz inverse fdda-ina-corners`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Not every spec met in SPICE**: vnoise_nv_rthz. The closest design is below; see [how it was found](#3--how-it-was-found) for whether the specs are within this design space's reach.

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

cmrr_db, psrr_db: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 72 | ≥ 72.5 | 75.03 | 75.23 | 75.23 | ✓ |
| gbw_mhz | ≥ 1 | ≥ 1.03 | 2.428 | 2.438 | 2.438 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 66.42 | 66.33 | 66.33 | ✓ |
| cmrr_db | ≥ 120 | ≥ 120 | – | 223.9 | 188.2 | ✓ |
| psrr_db | ≥ 60 | ≥ 60 | – | 208.4 | 199.1 | ✓ |
| vnoise_nv_rthz | ≤ 400 | ≤ 388 | 416.1 | 412.6 | 412.6 | ✗ |
| power_uw | ≤ 40 | ≤ 38.8 | 30.88 | 30.98 | 30.98 | ✓ |
| area_um2 | ≤ 5000 | ≤ 5000 | 1386 | 1386 | 1386 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 20.92 S/A |
| tail.gm_id | 12.49 S/A |
| sink.gm_id | 14.8 S/A |
| ncasc.gm_id | 16.58 S/A |
| pcasc.gm_id | 16.07 S/A |
| pload.gm_id | 16.19 S/A |
| cmfb_pair.gm_id | 17.69 S/A |
| cmfb_load.gm_id | 13.76 S/A |
| pair.L | 0.4 µm |
| tail.L | 0.4 µm |
| sink.L | 3 µm |
| ncasc.L | 3 µm |
| pcasc.L | 0.6 µm |
| pload.L | 3 µm |
| cmfb_pair.L | 3 µm |
| cmfb_load.L | 1 µm |
| I_tail | 3.663 µA |
| I_casc | 0.609 µA |
| V_fold | 0.206 V |
| V_load | 1.347 V |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MP11 | 3.284 | 0.4 | 12.5 | 3.66 | -0.004 |
| MP1 | 567.4 | 0.4 | 20.9 | 1.9 | 1.342 |
| MP2 | 567.4 | 0.4 | 21.1 | 1.76 | 1.343 |
| MP12 | 3.284 | 0.4 | 12.5 | 3.66 | -0.004 |
| MP3 | 567.4 | 0.4 | 20.9 | 1.9 | 1.342 |
| MP4 | 567.4 | 0.4 | 21.1 | 1.76 | 1.343 |
| MP5 | 10.48 | 3 | 16.1 | 0.609 | 0.329 |
| MP7 | 1.743 | 0.6 | 16.1 | 0.609 | 0.319 |
| MN3 | 1.451 | 3 | 16.6 | 0.609 | 0.577 |
| MN9 | 7.458 | 3 | 14.8 | 4.27 | 0.071 |
| MP6 | 10.48 | 3 | 16.1 | 0.609 | 0.329 |
| MP8 | 1.743 | 0.6 | 16.1 | 0.609 | 0.319 |
| MN4 | 1.451 | 3 | 16.6 | 0.609 | 0.577 |
| MN10 | 7.458 | 3 | 14.8 | 4.27 | 0.071 |
| MP9 | 5.337 | 1 | 13.8 | 2.22 | 0.926 |
| MN1 | 6.782 | 3 | 17.7 | 2.22 | 0.385 |
| MP13 | 73.54 | 3 | 16.2 | 4.16 | 0.941 |
| MN2 | 6.782 | 3 | 18 | 2.08 | 0.393 |
| MN7 | 7.458 | 3 | 14.8 | 4.3 | 0.096 |
| MN5 | 6.782 | 3 | 18 | 2.08 | 0.393 |
| MP10 | 5.337 | 1 | 13.8 | 2.22 | 0.926 |
| MN6 | 6.782 | 3 | 17.7 | 2.22 | 0.385 |
| MN8 | 7.458 | 3 | 14.8 | 4.3 | 0.096 |

Bias source `V4` = 0.251088

Bias source `V3` = 0.900316

Bias source `V2` = 0.663077

Bias source `V1` = 0.773858

Bias source `VCM` = 0.9

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 7831 realisable over the whole search, 0 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 9840 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 0 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, cmrr_db 0, psrr_db 0, vnoise_nv_rthz 0.03, power_uw 0.03, area_um2 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 1327 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | cmrr_db | psrr_db | vnoise_nv_rthz | power_uw | area_um2 |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 30.88 → 30.98 | 75.03 → 75.23 ✓ | 2.428 → 2.438 ✓ | 66.42 → 66.33 ✓ | – → 223.9 ✓ | – → 208.4 ✓ | 416.1 → 412.6 ✗ | 30.88 → 30.98 ✓ | 1386 → 1386 ✓ |
| 0 | 1 | 30.84 → 30.92 | 76.84 → 77.09 ✓ | 2.494 → 2.509 ✓ | 63.34 → 63.07 ✓ | – → 227.5 ✓ | – → 209.5 ✓ | 417.9 → 414 ✗ | 30.84 → 30.92 ✓ | 1713 → 1713 ✓ |
| 0 | 2 | 31.37 → 31.32 | 74.47 → 74.63 ✓ | 2.451 → 2.449 ✓ | 65.93 → 65.74 ✓ | – → 197.3 ✓ | – → 206.7 ✓ | 419.5 → 418 ✗ | 31.37 → 31.32 ✓ | 1342 → 1342 ✓ |
| 0 | 3 | 31.38 → 31.36 | 73.95 → 74.24 ✓ | 2.544 → 2.54 ✓ | 61.98 → 61.92 ✓ | – → 209.3 ✓ | – → 199.2 ✓ | 418.3 → 426.1 ✗ | 31.38 → 31.36 ✓ | 1558 → 1558 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 75.2297 |
| gbw_mhz | 2.43782 |
| pm_deg | 66.3251 |
| isup_ua | 17.2097 |
| power_uw | 30.9775 |
| vocm_v | 0.907227 |
| cmrr_db | 188.225 |
| psrr_db | 199.136 |
| vnoise_nv_rthz | 412.563 |
| vnoise_rms_uv_rms | 6281.79 |
| area_um2 | 1386.38 |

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
| gain_db | ≥ 72 | 75.23 | 75.86 | 74.7 | yes |
| gbw_mhz | ≥ 1 | 2.438 | 1.975 | 2.943 | yes |
| pm_deg | ≥ 60 | 66.33 | 66.03 | 66.54 | yes |
| cmrr_db | ≥ 120 | 223.9 | 194.1 | 203.9 | yes |
| psrr_db | ≥ 60 | 208.4 | 227.4 | 217.7 | yes |
| vnoise_nv_rthz | ≤ 400 | 412.6 | 435.1 | 394.2 | **no** |
| power_uw | ≤ 40 | 30.98 | 24.1 | 39.16 | yes |
| area_um2 | ≤ 5000 | 1386 | 1386 | 1386 | yes |
