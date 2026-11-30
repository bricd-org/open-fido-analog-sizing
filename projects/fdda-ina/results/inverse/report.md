# Inverse design — fdda-ina

Generated 2026-11-29 22:05 by `asz inverse fdda-ina`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 36.27 (surrogate 36.12). Sized schematic: [`fdda_cmfb_sized.sch`](fdda_cmfb_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

cmrr_db, psrr_db: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 72 | ≥ 72.5 | 72.8 | 73.01 | 73.01 | ✓ |
| gbw_mhz | ≥ 1 | ≥ 1.03 | 2.624 | 2.637 | 2.637 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 65.82 | 66.39 | 66.39 | ✓ |
| cmrr_db | ≥ 120 | ≥ 120 | – | 193.6 | 205 | ✓ |
| psrr_db | ≥ 60 | ≥ 60 | – | 204.8 | 207 | ✓ |
| vnoise_nv_rthz | ≤ 400 | ≤ 388 | 387 | 386 | 386 | ✓ |
| power_uw | ≤ 40 | ≤ 38.8 | 36.12 | 36.27 | 36.27 | ✓ |
| area_um2 | ≤ 5000 | ≤ 5000 | 1679 | 1679 | 1679 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 20.8 S/A |
| tail.gm_id | 14.5 S/A |
| sink.gm_id | 14.88 S/A |
| ncasc.gm_id | 17.87 S/A |
| pcasc.gm_id | 16.95 S/A |
| pload.gm_id | 16.33 S/A |
| cmfb_pair.gm_id | 23.27 S/A |
| cmfb_load.gm_id | 13.72 S/A |
| pair.L | 0.4 µm |
| tail.L | 0.9 µm |
| sink.L | 3 µm |
| ncasc.L | 2 µm |
| pcasc.L | 0.8 µm |
| pload.L | 2 µm |
| cmfb_pair.L | 2 µm |
| cmfb_load.L | 2 µm |
| I_tail | 4.321 µA |
| I_casc | 0.667 µA |
| V_fold | 0.2142 V |
| V_load | 1.531 V |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MP11 | 13.88 | 0.9 | 14.5 | 4.32 | 0.016 |
| MP1 | 642.1 | 0.4 | 20.8 | 2.26 | 1.335 |
| MP2 | 642.1 | 0.4 | 21 | 2.06 | 1.337 |
| MP12 | 13.88 | 0.9 | 14.5 | 4.32 | 0.016 |
| MP3 | 642.1 | 0.4 | 20.8 | 2.26 | 1.335 |
| MP4 | 642.1 | 0.4 | 21 | 2.06 | 1.337 |
| MP5 | 7.54 | 2 | 16.2 | 0.667 | 0.146 |
| MP7 | 5.258 | 0.8 | 17 | 0.667 | 0.508 |
| MN3 | 1.369 | 2 | 17.9 | 0.667 | 0.578 |
| MN9 | 8.802 | 3 | 14.9 | 4.99 | 0.080 |
| MP6 | 7.54 | 2 | 16.2 | 0.667 | 0.146 |
| MP8 | 5.258 | 0.8 | 17 | 0.667 | 0.508 |
| MN4 | 1.369 | 2 | 17.9 | 0.667 | 0.578 |
| MN10 | 8.802 | 3 | 14.9 | 4.99 | 0.080 |
| MP9 | 12.32 | 2 | 13.7 | 2.65 | 0.968 |
| MN1 | 39.34 | 2 | 23.3 | 2.65 | 0.297 |
| MP13 | 56.38 | 2 | 16.3 | 4.81 | 0.936 |
| MN2 | 39.34 | 2 | 23.4 | 2.41 | 0.353 |
| MN7 | 8.802 | 3 | 14.9 | 5.06 | 0.169 |
| MN5 | 39.34 | 2 | 23.4 | 2.41 | 0.353 |
| MP10 | 12.32 | 2 | 13.7 | 2.65 | 0.968 |
| MN6 | 39.34 | 2 | 23.3 | 2.65 | 0.297 |
| MN8 | 8.802 | 3 | 14.9 | 5.06 | 0.169 |

Bias source `V4` = 0.493068

Bias source `V3` = 0.902528

Bias source `V2` = 0.659943

Bias source `V1` = 0.748504

Bias source `VCM` = 0.9

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 9080 realisable over the whole search, 85 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 9840 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, cmrr_db 0, psrr_db 0, vnoise_nv_rthz 0.03, power_uw 0.03, area_um2 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 869 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | cmrr_db | psrr_db | vnoise_nv_rthz | power_uw | area_um2 |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 36.12 → 36.27 | 72.8 → 73.01 ✓ | 2.624 → 2.637 ✓ | 65.82 → 66.39 ✓ | – → 193.6 ✓ | – → 204.8 ✓ | 387 → 386 ✓ | 36.12 → 36.27 ✓ | 1679 → 1679 ✓ |
| 0 | 1 | 36.13 → 36.27 | 73.36 → 73.24 ✓ | 2.496 → 2.526 ✓ | 62.18 → 62.96 ✓ | – → 205.6 ✓ | – → 213.1 ✓ | 384.9 → 384.3 ✓ | 36.13 → 36.27 ✓ | 2171 → 2171 ✓ |
| 0 | 2 | 36.15 → 36.28 | 72.65 → 72.69 ✓ | 2.381 → 2.38 ✓ | 68.56 → 69.09 ✓ | – → 217.3 ✓ | – → 208.9 ✓ | 387.6 → 385.1 ✓ | 36.15 → 36.28 ✓ | 1937 → 1937 ✓ |
| 0 | 3 | 36.16 → 36.3 | 73.94 → 74.15 ✓ | 2.567 → 2.617 ✓ | 65.19 → 64.94 ✓ | – → 215.6 ✓ | – → 204.7 ✓ | 381.5 → 375.3 ✓ | 36.16 → 36.3 ✓ | 1709 → 1709 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 73.0087 |
| gbw_mhz | 2.63701 |
| pm_deg | 66.3864 |
| isup_ua | 20.1475 |
| power_uw | 36.2654 |
| vocm_v | 0.902565 |
| cmrr_db | 204.986 |
| psrr_db | 207.017 |
| vnoise_nv_rthz | 385.953 |
| vnoise_rms_uv_rms | 8335.18 |
| area_um2 | 1678.77 |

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
