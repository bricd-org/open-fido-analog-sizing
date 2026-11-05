# Inverse design — fdda-ina

Generated 2026-11-05 14:06 by `asz inverse fdda-ina`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Not every spec met in SPICE**: pm_deg, vnoise_nv_rthz. The closest design is below; see [how it was found](#3--how-it-was-found) for whether the specs are within this design space's reach.

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

cmrr_db, psrr_db: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 72 | ≥ 72.5 | 73.45 | 73.57 | 73.57 | ✓ |
| gbw_mhz | ≥ 1 | ≥ 1.03 | 2.331 | 2.315 | 2.315 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 59.77 | 58.91 | 58.91 | ✗ |
| cmrr_db | ≥ 120 | ≥ 120 | – | 204.2 | 210.1 | ✓ |
| psrr_db | ≥ 60 | ≥ 60 | – | 224.7 | 209.9 | ✓ |
| vnoise_nv_rthz | ≤ 250 | ≤ 242.5 | 348.2 | 356.6 | 356.6 | ✗ |
| power_uw | ≤ 40 | ≤ 38.8 | 39.76 | 39.86 | 39.86 | ✓ |
| area_um2 | ≤ 5000 | ≤ 5000 | 2238 | 2238 | 2238 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 20.81  |
| tail.gm_id | 11.58  |
| sink.gm_id | 14.68  |
| ncasc.gm_id | 17.67  |
| pcasc.gm_id | 16.61  |
| pload.gm_id | 16.44  |
| cmfb_pair.gm_id | 23.12  |
| cmfb_load.gm_id | 16.52  |
| pair.L | 0.3  |
| tail.L | 0.6  |
| sink.L | 3  |
| ncasc.L | 3  |
| pcasc.L | 0.6  |
| pload.L | 3  |
| cmfb_pair.L | 3  |
| cmfb_load.L | 2  |
| I_tail | 4.87 µA |
| I_casc | 0.6174 µA |
| V_fold | 0.2045 V |
| V_load | 1.484 V |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MP1 | 699.3 | 0.3 | 20.8 | 2.59 | 1.302 |
| MP2 | 699.3 | 0.3 | 21.1 | 2.28 | 1.303 |
| MP3 | 699.3 | 0.3 | 20.8 | 2.59 | 1.302 |
| MP4 | 699.3 | 0.3 | 21.1 | 2.28 | 1.303 |
| MP5 | 11.99 | 3 | 16.3 | 0.617 | 0.194 |
| MP6 | 11.99 | 3 | 16.3 | 0.617 | 0.194 |
| MP7 | 2.745 | 0.6 | 16.6 | 0.617 | 0.457 |
| MP8 | 2.745 | 0.6 | 16.6 | 0.617 | 0.457 |
| MP11 | 4.447 | 0.6 | 11.6 | 4.87 | 0.025 |
| MP12 | 4.447 | 0.6 | 11.6 | 4.87 | 0.025 |
| MN3 | 1.882 | 3 | 17.7 | 0.617 | 0.588 |
| MN4 | 1.882 | 3 | 17.7 | 0.617 | 0.588 |
| MN9 | 9.369 | 3 | 14.7 | 5.49 | 0.068 |
| MN10 | 9.369 | 3 | 14.7 | 5.49 | 0.068 |
| MN1 | 59.8 | 3 | 23.1 | 2.99 | 0.351 |
| MN2 | 59.8 | 3 | 23.3 | 2.6 | 0.349 |
| MN7 | 9.369 | 3 | 14.8 | 5.58 | 0.172 |
| MN6 | 59.8 | 3 | 23.1 | 2.99 | 0.351 |
| MN5 | 59.8 | 3 | 23.3 | 2.6 | 0.349 |
| MN8 | 9.369 | 3 | 14.8 | 5.58 | 0.172 |
| MP9 | 39.18 | 2 | 16.5 | 2.99 | 0.934 |
| MP13 | 106.6 | 3 | 16.4 | 5.19 | 0.936 |
| MP10 | 39.18 | 2 | 16.5 | 2.99 | 0.934 |

Bias source `V4` = 0.433827

Bias source `V3` = 0.881926

Bias source `V2` = 0.657526

Bias source `V1` = 0.695082

Bias source `VCM` = 0.9

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 9071 realisable over the whole search, 0 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 9840 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 0 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, cmrr_db 0, psrr_db 0, vnoise_nv_rthz 0.03, power_uw 0.03, area_um2 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 904 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | cmrr_db | psrr_db | vnoise_nv_rthz | power_uw | area_um2 |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 39.82 → 40.15 | 71.2 → 70.18 ✗ | 2.645 → 2.613 ✓ | 61.71 → 61.21 ✓ | – → 201.2 ✓ | – → 220.7 ✓ | 340.3 → 368.9 ✗ | 39.82 → 40.15 ✗ | 1494 → 1494 ✓ |
| 0 | 1 | 39.76 → 39.86 | 73.45 → 73.57 ✓ | 2.331 → 2.315 ✓ | 59.77 → 58.91 ✗ | – → 204.2 ✓ | – → 224.7 ✓ | 348.2 → 356.6 ✗ | 39.76 → 39.86 ✓ | 2238 → 2238 ✓ |
| 0 | 2 | 40.86 → 40.97 | 73.54 → 73.72 ✓ | 2.234 → 2.216 ✓ | 59.33 → 58.48 ✗ | – → 229.3 ✓ | – → 230.7 ✓ | 340.3 → 350.2 ✗ | 40.86 → 40.97 ✗ | 2392 → 2392 ✓ |
| 0 | 3 | 39.45 → 39.53 | 73.43 → 73.81 ✓ | 2.182 → 2.178 ✓ | 61.46 → 60.33 ✓ | – → 207.9 ✓ | – → 210 ✓ | 354.1 → 361.9 ✗ | 39.45 → 39.53 ✓ | 2611 → 2611 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 73.5661 |
| gbw_mhz | 2.31496 |
| pm_deg | 58.9058 |
| isup_ua | 22.1431 |
| power_uw | 39.8576 |
| vocm_v | 0.906199 |
| cmrr_db | 210.146 |
| psrr_db | 209.887 |
| vnoise_nv_rthz | 356.572 |
| vnoise_rms_uv_rms | 12568.5 |
| area_um2 | 2237.54 |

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
