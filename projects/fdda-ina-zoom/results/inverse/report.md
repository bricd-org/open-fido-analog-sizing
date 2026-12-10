# Inverse design — fdda-ina-zoom

Generated 2026-12-10 03:10 by `asz inverse fdda-ina-zoom`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 14.34 (surrogate 14.33). Sized schematic: [`fdda_cmfb_sized.sch`](fdda_cmfb_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

cmrr_db, psrr_db: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 72 | ≥ 72.5 | 74.33 | 74.08 | 74.08 | ✓ |
| gbw_mhz | ≥ 1 | ≥ 1.03 | 1.031 | 1.022 | 1.022 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 78.33 | 77.75 | 77.75 | ✓ |
| cmrr_db | ≥ 120 | ≥ 120 | – | 184.5 | 183.2 | ✓ |
| psrr_db | ≥ 60 | ≥ 60 | – | 186.1 | 188.8 | ✓ |
| vnoise_nv_rthz | ≤ 400 | ≤ 388 | 327.7 | 331.8 | 331.8 | ✓ |
| power_uw | ≤ 40 | ≤ 38.8 | 14.33 | 14.34 | 14.34 | ✓ |
| area_um2 | ≤ 5000 | ≤ 5000 | 1908 | 1908 | 1908 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 24.99 S/A |
| tail.gm_id | 15.17 S/A |
| sink.gm_id | 8.652 S/A |
| ncasc.gm_id | 22.94 S/A |
| pcasc.gm_id | 8.78 S/A |
| pload.gm_id | 11.52 S/A |
| cmfb_pair.gm_id | 20.44 S/A |
| cmfb_load.gm_id | 14.97 S/A |
| pair.L | 0.4 µm |
| tail.L | 0.7 µm |
| sink.L | 13.1 µm |
| ncasc.L | 2 µm |
| pcasc.L | 1 µm |
| pload.L | 3 µm |
| cmfb_pair.L | 0.3 µm |
| cmfb_load.L | 0.9 µm |
| I_tail | 1.039 µA |
| I_casc | 1.002 µA |
| V_fold | 0.4613 V |
| V_load | 1.17 V |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MP11 | 3.109 | 0.7 | 15.2 | 1.04 | 0.081 |
| MP1 | 993.7 | 0.4 | 25 | 0.6 | 1.046 |
| MP2 | 993.7 | 0.4 | 25.6 | 0.439 | 1.048 |
| MP12 | 3.109 | 0.7 | 15.2 | 1.04 | 0.081 |
| MP3 | 993.7 | 0.4 | 25 | 0.6 | 1.046 |
| MP4 | 993.7 | 0.4 | 25.6 | 0.439 | 1.048 |
| MP5 | 3.208 | 3 | 10.7 | 1 | 0.443 |
| MP7 | 0.6927 | 1 | 8.78 | 1 | 0.030 |
| MN3 | 9.024 | 2 | 22.9 | 1 | 0.364 |
| MN9 | 4.39 | 13.1 | 8.65 | 2.04 | 0.230 |
| MP6 | 3.208 | 3 | 10.7 | 1 | 0.443 |
| MP8 | 0.6927 | 1 | 8.78 | 1 | 0.030 |
| MN4 | 9.024 | 2 | 22.9 | 1 | 0.364 |
| MN10 | 4.39 | 13.1 | 8.65 | 2.04 | 0.230 |
| MP9 | 3.632 | 0.9 | 15 | 1.11 | 0.893 |
| MN1 | 0.9393 | 0.3 | 20.4 | 1.11 | 0.475 |
| MP13 | 6.535 | 3 | 11.5 | 1.67 | 0.993 |
| MN2 | 0.9393 | 0.3 | 21.1 | 0.833 | 0.339 |
| MN7 | 4.39 | 13.1 | 8.05 | 1.94 | -0.048 |
| MN5 | 0.9393 | 0.3 | 21.1 | 0.833 | 0.339 |
| MP10 | 3.632 | 0.9 | 15 | 1.11 | 0.893 |
| MN6 | 0.9393 | 0.3 | 20.4 | 1.11 | 0.475 |
| MN8 | 4.39 | 13.1 | 8.05 | 1.94 | -0.048 |

Bias source `V4` = -0.100967

Bias source `V3` = 1.12712

Bias source `V2` = 0.754505

Bias source `V1` = 0.795399

Bias source `VCM` = 0.9

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 8861 realisable over the whole search, 3387 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 9840 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, cmrr_db 0, psrr_db 0, vnoise_nv_rthz 0.03, power_uw 0.03, area_um2 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall, or by the surrogate's error at the candidates where that was larger, and searched again, skipping the designs SPICE had checked.
   Total: 369 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | cmrr_db | psrr_db | vnoise_nv_rthz | power_uw | area_um2 |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 14.33 → 14.34 | 74.33 → 74.08 ✓ | 1.031 → 1.022 ✓ | 78.33 → 77.75 ✓ | – → 184.5 ✓ | – → 186.1 ✓ | 327.7 → 331.8 ✓ | 14.33 → 14.34 ✓ | 1908 → 1908 ✓ |
| 0 | 1 | 14.38 → 14.39 | 74.52 → 74.28 ✓ | 1.033 → 1.019 ✓ | 78.43 → 77.94 ✓ | – → 188.1 ✓ | – → 203.9 ✓ | 383.4 → 387 ✓ | 14.38 → 14.39 ✓ | 1809 → 1809 ✓ |
| 0 | 2 | 14.39 → 14.4 | 75.34 → 75.01 ✓ | 1.04 → 1.03 ✓ | 78.05 → 77.51 ✓ | – → 198.6 ✓ | – → 186.2 ✓ | 325.9 → 330.1 ✓ | 14.39 → 14.4 ✓ | 1901 → 1901 ✓ |
| 0 | 3 | 14.4 → 14.43 | 75.95 → 75.64 ✓ | 1.042 → 1.034 ✓ | 77.69 → 77.21 ✓ | – → 185.9 ✓ | – → 196.1 ✓ | 324.3 → 328.3 ✓ | 14.4 → 14.43 ✓ | 1913 → 1913 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 74.0839 |
| gbw_mhz | 1.0223 |
| pm_deg | 77.7522 |
| isup_ua | 7.96648 |
| power_uw | 14.3397 |
| vocm_v | 0.913933 |
| cmrr_db | 183.241 |
| psrr_db | 188.807 |
| vnoise_nv_rthz | 331.752 |
| vnoise_rms_uv_rms | 2499.39 |
| area_um2 | 1908.25 |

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
