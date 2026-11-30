# Inverse design — fdda-ina

Generated 2026-11-28 21:20 by `asz inverse fdda-ina`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 34.74 (surrogate 34.65). Sized schematic: [`fdda_cmfb_sized.sch`](fdda_cmfb_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

cmrr_db, psrr_db: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 72 | ≥ 72.5 | 72.5 | 72.6 | 72.6 | ✓ |
| gbw_mhz | ≥ 1 | ≥ 1.03 | 2.378 | 2.332 | 2.332 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 62.02 | 60.8 | 60.8 | ✓ |
| cmrr_db | ≥ 120 | ≥ 120 | – | 205.9 | 210.9 | ✓ |
| psrr_db | ≥ 60 | ≥ 60 | – | 222.3 | 208.2 | ✓ |
| vnoise_nv_rthz | ≤ 400 | ≤ 388 | 384.4 | 396.3 | 396.3 | ✓ |
| power_uw | ≤ 40 | ≤ 38.8 | 34.65 | 34.74 | 34.74 | ✓ |
| area_um2 | ≤ 5000 | ≤ 5000 | 1462 | 1462 | 1462 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 20.62 S/A |
| tail.gm_id | 11.63 S/A |
| sink.gm_id | 14.69 S/A |
| ncasc.gm_id | 14.69 S/A |
| pcasc.gm_id | 13.98 S/A |
| pload.gm_id | 16.79 S/A |
| cmfb_pair.gm_id | 20.38 S/A |
| cmfb_load.gm_id | 13.31 S/A |
| pair.L | 0.3 µm |
| tail.L | 2 µm |
| sink.L | 3 µm |
| ncasc.L | 3 µm |
| pcasc.L | 0.35 µm |
| pload.L | 3 µm |
| cmfb_pair.L | 3 µm |
| cmfb_load.L | 1 µm |
| I_tail | 4.163 µA |
| I_casc | 0.6359 µA |
| V_fold | 0.2081 V |
| V_load | 1.575 V |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MP1 | 544.2 | 0.3 | 20.6 | 2.18 | 1.301 |
| MP2 | 544.2 | 0.3 | 20.8 | 1.99 | 1.302 |
| MP3 | 544.2 | 0.3 | 20.6 | 2.18 | 1.301 |
| MP4 | 544.2 | 0.3 | 20.8 | 1.99 | 1.302 |
| MP5 | 15.82 | 3 | 16.7 | 0.636 | 0.106 |
| MP6 | 15.82 | 3 | 16.7 | 0.636 | 0.106 |
| MP7 | 0.6046 | 0.35 | 14 | 0.636 | 0.527 |
| MP8 | 0.6046 | 0.35 | 14 | 0.636 | 0.527 |
| MP11 | 12.1 | 2 | 11.6 | 4.16 | 0.022 |
| MP12 | 12.1 | 2 | 11.6 | 4.16 | 0.022 |
| MN3 | 1.022 | 3 | 14.7 | 0.636 | 0.560 |
| MN4 | 1.022 | 3 | 14.7 | 0.636 | 0.560 |
| MN9 | 8.181 | 3 | 14.7 | 4.8 | 0.072 |
| MN10 | 8.181 | 3 | 14.7 | 4.8 | 0.072 |
| MN1 | 16.05 | 3 | 20.4 | 2.53 | 0.341 |
| MN2 | 16.05 | 3 | 20.6 | 2.32 | 0.396 |
| MN7 | 8.181 | 3 | 14.8 | 4.85 | 0.128 |
| MN6 | 16.05 | 3 | 20.4 | 2.53 | 0.341 |
| MN5 | 16.05 | 3 | 20.6 | 2.32 | 0.396 |
| MN8 | 8.181 | 3 | 14.8 | 4.85 | 0.128 |
| MP9 | 5.291 | 1 | 13.3 | 2.53 | 0.947 |
| MP13 | 119.4 | 3 | 16.8 | 4.64 | 0.925 |
| MP10 | 5.291 | 1 | 13.3 | 2.53 | 0.947 |

Bias source `V4` = 0.564635

Bias source `V3` = 0.933421

Bias source `V2` = 0.657732

Bias source `V1` = 0.641109

Bias source `VCM` = 0.9

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 9457 realisable over the whole search, 75 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 9840 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 3 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, cmrr_db 0, psrr_db 0, vnoise_nv_rthz 0.03, power_uw 0.03, area_um2 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 689 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | cmrr_db | psrr_db | vnoise_nv_rthz | power_uw | area_um2 |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 34.65 → 34.74 | 72.5 → 72.6 ✓ | 2.378 → 2.332 ✓ | 62.02 → 60.8 ✓ | – → 205.9 ✓ | – → 222.3 ✓ | 384.4 → 396.3 ✓ | 34.65 → 34.74 ✓ | 1462 → 1462 ✓ |
| 0 | 1 | 34.83 → 34.88 | 72.6 → 72.83 ✓ | 2.48 → 2.438 ✓ | 61.87 → 60.22 ✓ | – → 209.6 ✓ | – → 200.6 ✓ | 383.2 → 392.7 ✓ | 34.83 → 34.88 ✓ | 1412 → 1412 ✓ |
| 0 | 2 | 35.06 → 35.12 | 73.13 → 73.25 ✓ | 2.506 → 2.482 ✓ | 61.29 → 59.88 ✗ | – → 202.3 ✓ | – → 228.9 ✓ | 387.6 → 392.8 ✓ | 35.06 → 35.12 ✓ | 1384 → 1384 ✓ |
| 0 | 3 | 35.15 → 35.23 | 73.1 → 73.29 ✓ | 2.436 → 2.398 ✓ | 62.98 → 61.51 ✓ | – → 201.9 ✓ | – → 210 ✓ | 383 → 389.9 ✓ | 35.15 → 35.23 ✓ | 1356 → 1356 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 72.604 |
| gbw_mhz | 2.33194 |
| pm_deg | 60.7965 |
| isup_ua | 19.3008 |
| power_uw | 34.7415 |
| vocm_v | 0.90231 |
| cmrr_db | 210.912 |
| psrr_db | 208.175 |
| vnoise_nv_rthz | 396.301 |
| vnoise_rms_uv_rms | 15743.6 |
| area_um2 | 1462.45 |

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
