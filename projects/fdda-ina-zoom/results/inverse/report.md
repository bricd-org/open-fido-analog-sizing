# Inverse design — fdda-ina-zoom

Generated 2026-12-11 04:50 by `asz inverse fdda-ina-zoom`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 14.42 (surrogate 14.42). Sized schematic: [`fdda_cmfb_sized.sch`](fdda_cmfb_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

cmrr_db, psrr_db: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 72 | ≥ 72.5 | 74.35 | 74.76 | 74.76 | ✓ |
| gbw_mhz | ≥ 1 | ≥ 1.03 | 1.031 | 1.019 | 1.019 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 79.24 | 78.83 | 78.83 | ✓ |
| cmrr_db | ≥ 120 | ≥ 120 | – | 190.5 | 192.8 | ✓ |
| psrr_db | ≥ 60 | ≥ 60 | – | 201 | 192.4 | ✓ |
| vnoise_nv_rthz | ≤ 400 | ≤ 388 | 319.4 | 324.1 | 324.1 | ✓ |
| power_uw | ≤ 40 | ≤ 38.8 | 14.42 | 14.42 | 14.42 | ✓ |
| area_um2 | ≤ 5000 | ≤ 5000 | 1866 | 1866 | 1866 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 24.94 S/A |
| tail.gm_id | 14.01 S/A |
| sink.gm_id | 9.67 S/A |
| ncasc.gm_id | 22.77 S/A |
| pcasc.gm_id | 9.35 S/A |
| pload.gm_id | 11.73 S/A |
| cmfb_pair.gm_id | 20.82 S/A |
| cmfb_load.gm_id | 14.25 S/A |
| pair.L | 0.4 µm |
| tail.L | 0.7 µm |
| sink.L | 13.1 µm |
| ncasc.L | 0.9 µm |
| pcasc.L | 1 µm |
| pload.L | 3 µm |
| cmfb_pair.L | 0.2 µm |
| cmfb_load.L | 0.9 µm |
| I_tail | 1.036 µA |
| I_casc | 1.005 µA |
| V_fold | 0.3835 V |
| V_load | 1.255 V |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MP11 | 2.065 | 0.7 | 14 | 1.04 | 0.070 |
| MP1 | 945.7 | 0.4 | 24.9 | 0.589 | 1.123 |
| MP2 | 945.7 | 0.4 | 25.5 | 0.447 | 1.125 |
| MP12 | 2.065 | 0.7 | 14 | 1.04 | 0.070 |
| MP3 | 945.7 | 0.4 | 24.9 | 0.589 | 1.123 |
| MP4 | 945.7 | 0.4 | 25.5 | 0.447 | 1.125 |
| MP5 | 3.433 | 3 | 11 | 1 | 0.362 |
| MP7 | 0.7513 | 1 | 9.35 | 1 | 0.130 |
| MN3 | 6.763 | 0.9 | 22.8 | 1 | 0.440 |
| MN9 | 5.51 | 13.1 | 9.67 | 2.04 | 0.177 |
| MP6 | 3.433 | 3 | 11 | 1 | 0.362 |
| MP8 | 0.7513 | 1 | 9.35 | 1 | 0.130 |
| MN4 | 6.763 | 0.9 | 22.8 | 1 | 0.440 |
| MN10 | 5.51 | 13.1 | 9.67 | 2.04 | 0.177 |
| MP9 | 2.848 | 0.9 | 14.3 | 1.13 | 0.893 |
| MN1 | 0.8717 | 0.2 | 20.8 | 1.13 | 0.475 |
| MP13 | 6.972 | 3 | 11.7 | 1.68 | 0.992 |
| MN2 | 0.8717 | 0.2 | 21.4 | 0.841 | 0.348 |
| MN7 | 5.51 | 13.1 | 9.19 | 1.97 | -0.022 |
| MN5 | 0.8717 | 0.2 | 21.4 | 0.841 | 0.348 |
| MP10 | 2.848 | 0.9 | 14.3 | 1.13 | 0.893 |
| MN6 | 0.8717 | 0.2 | 20.8 | 1.13 | 0.475 |
| MN8 | 5.51 | 13.1 | 9.19 | 1.97 | -0.022 |

Bias source `V4` = 0.00727971

Bias source `V3` = 1.02513

Bias source `V2` = 0.726947

Bias source `V1` = 0.756474

Bias source `VCM` = 0.9

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 4263 realisable over the whole search, 1958 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 9840 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, cmrr_db 0, psrr_db 0, vnoise_nv_rthz 0.03, power_uw 0.03, area_um2 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall, or by the surrogate's error at the candidates where that was larger, and searched again, skipping the designs SPICE had checked.
   Total: 407 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | cmrr_db | psrr_db | vnoise_nv_rthz | power_uw | area_um2 |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 14.42 → 14.42 | 74.35 → 74.76 ✓ | 1.031 → 1.019 ✓ | 79.24 → 78.83 ✓ | – → 190.5 ✓ | – → 201 ✓ | 319.4 → 324.1 ✓ | 14.42 → 14.42 ✓ | 1866 → 1866 ✓ |
| 0 | 1 | 14.42 → 14.46 | 75.5 → 75.88 ✓ | 1.031 → 1.022 ✓ | 78.72 → 78.44 ✓ | – → 178.8 ✓ | – → 201.1 ✓ | 288 → 290.1 ✓ | 14.42 → 14.46 ✓ | 1668 → 1668 ✓ |
| 0 | 2 | 14.44 → 14.47 | 73.98 → 74.47 ✓ | 1.032 → 1.019 ✓ | 79.06 → 78.59 ✓ | – → 187.6 ✓ | – → 207.7 ✓ | 384.2 → 388.1 ✓ | 14.44 → 14.47 ✓ | 1780 → 1780 ✓ |
| 0 | 3 | 14.44 → 14.46 | 75.98 → 76.21 ✓ | 1.033 → 1.035 ✓ | 78.84 → 78.48 ✓ | – → 193.8 ✓ | – → 219.5 ✓ | 381.1 → 377.2 ✓ | 14.44 → 14.46 ✓ | 1461 → 1461 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 74.7582 |
| gbw_mhz | 1.0193 |
| pm_deg | 78.8347 |
| isup_ua | 8.00838 |
| power_uw | 14.4151 |
| vocm_v | 0.911372 |
| cmrr_db | 192.764 |
| psrr_db | 192.442 |
| vnoise_nv_rthz | 324.07 |
| vnoise_rms_uv_rms | 3791.27 |
| area_um2 | 1865.79 |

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
