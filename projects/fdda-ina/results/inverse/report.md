# Inverse design — fdda-ina

Generated 2026-11-30 12:30 by `asz inverse fdda-ina`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 35.1 (surrogate 34.99). Sized schematic: [`fdda_cmfb_sized.sch`](fdda_cmfb_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

cmrr_db, psrr_db: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 72 | ≥ 72.5 | 74.14 | 74.15 | 74.15 | ✓ |
| gbw_mhz | ≥ 1 | ≥ 1.03 | 2.687 | 2.699 | 2.699 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 64.89 | 65 | 65 | ✓ |
| cmrr_db | ≥ 120 | ≥ 120 | – | 200.6 | 201.3 | ✓ |
| psrr_db | ≥ 60 | ≥ 60 | – | 205 | 203.9 | ✓ |
| vnoise_nv_rthz | ≤ 400 | ≤ 388 | 387.3 | 385 | 385 | ✓ |
| power_uw | ≤ 40 | ≤ 38.8 | 34.99 | 35.1 | 35.1 | ✓ |
| area_um2 | ≤ 5000 | ≤ 5000 | 1252 | 1252 | 1252 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 20.66 S/A |
| tail.gm_id | 13.25 S/A |
| sink.gm_id | 14.78 S/A |
| ncasc.gm_id | 16.18 S/A |
| pcasc.gm_id | 11.85 S/A |
| pload.gm_id | 15.92 S/A |
| cmfb_pair.gm_id | 16.05 S/A |
| cmfb_load.gm_id | 11.63 S/A |
| pair.L | 0.35 µm |
| tail.L | 0.35 µm |
| sink.L | 3 µm |
| ncasc.L | 3 µm |
| pcasc.L | 0.8 µm |
| pload.L | 3 µm |
| cmfb_pair.L | 2 µm |
| cmfb_load.L | 2 µm |
| I_tail | 4.242 µA |
| I_casc | 0.6169 µA |
| V_fold | 0.2022 V |
| V_load | 1.425 V |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MP11 | 4.008 | 0.35 | 13.2 | 4.24 | 0.020 |
| MP1 | 576 | 0.35 | 20.7 | 2.22 | 1.330 |
| MP2 | 576 | 0.35 | 20.9 | 2.02 | 1.332 |
| MP12 | 4.008 | 0.35 | 13.2 | 4.24 | 0.020 |
| MP3 | 576 | 0.35 | 20.7 | 2.22 | 1.330 |
| MP4 | 576 | 0.35 | 20.9 | 2.02 | 1.332 |
| MP5 | 9.381 | 3 | 15.8 | 0.617 | 0.248 |
| MP7 | 0.6697 | 0.8 | 11.8 | 0.617 | 0.352 |
| MN3 | 1.349 | 3 | 16.2 | 0.617 | 0.579 |
| MN9 | 8.465 | 3 | 14.8 | 4.86 | 0.067 |
| MP6 | 9.381 | 3 | 15.8 | 0.617 | 0.248 |
| MP8 | 0.6697 | 0.8 | 11.8 | 0.617 | 0.352 |
| MN4 | 1.349 | 3 | 16.2 | 0.617 | 0.579 |
| MN10 | 8.465 | 3 | 14.8 | 4.86 | 0.067 |
| MP9 | 6.644 | 2 | 11.6 | 2.51 | 0.970 |
| MN1 | 3.414 | 2 | 16 | 2.51 | 0.335 |
| MP13 | 73.89 | 3 | 15.9 | 4.69 | 0.946 |
| MN2 | 3.414 | 2 | 16.4 | 2.35 | 0.408 |
| MN7 | 8.465 | 3 | 14.8 | 4.85 | 0.063 |
| MN5 | 3.414 | 2 | 16.4 | 2.35 | 0.408 |
| MP10 | 6.644 | 2 | 11.6 | 2.51 | 0.970 |
| MN6 | 3.414 | 2 | 16 | 2.51 | 0.335 |
| MN8 | 8.465 | 3 | 14.8 | 4.85 | 0.063 |

Bias source `V4` = 0.294184

Bias source `V3` = 0.901766

Bias source `V2` = 0.661531

Bias source `V1` = 0.793751

Bias source `VCM` = 0.9

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 9728 realisable over the whole search, 216 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 9840 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, cmrr_db 0, psrr_db 0, vnoise_nv_rthz 0.03, power_uw 0.03, area_um2 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 700 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | cmrr_db | psrr_db | vnoise_nv_rthz | power_uw | area_um2 |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 34.99 → 35.1 | 74.14 → 74.15 ✓ | 2.687 → 2.699 ✓ | 64.89 → 65 ✓ | – → 200.6 ✓ | – → 205 ✓ | 387.3 → 385 ✓ | 34.99 → 35.1 ✓ | 1252 → 1252 ✓ |
| 0 | 1 | 35.12 → 35.21 | 72.77 → 72.87 ✓ | 2.763 → 2.775 ✓ | 63.36 → 63.3 ✓ | – → 200.3 ✓ | – → 207 ✓ | 387.9 → 385.1 ✓ | 35.12 → 35.21 ✓ | 1439 → 1439 ✓ |
| 0 | 2 | 35.18 → 35.31 | 72.52 → 72.88 ✓ | 2.8 → 2.73 ✓ | 64.9 → 64.59 ✓ | – → 197.5 ✓ | – → 213.2 ✓ | 385.3 → 395.9 ✓ | 35.18 → 35.31 ✓ | 1425 → 1425 ✓ |
| 0 | 3 | 35.19 → 35.34 | 73.33 → 73.28 ✓ | 2.667 → 2.647 ✓ | 61.05 → 60.99 ✓ | – → 203.2 ✓ | – → 227.2 ✓ | 384.8 → 391.1 ✓ | 35.19 → 35.34 ✓ | 1475 → 1475 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 74.1476 |
| gbw_mhz | 2.69938 |
| pm_deg | 65.0003 |
| isup_ua | 19.5022 |
| power_uw | 35.1039 |
| vocm_v | 0.907548 |
| cmrr_db | 201.26 |
| psrr_db | 203.879 |
| vnoise_nv_rthz | 385.046 |
| vnoise_rms_uv_rms | 5526.95 |
| area_um2 | 1251.83 |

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
