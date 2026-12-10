# Inverse design — ota-tt08-zoom

Generated 2026-12-08 15:40 by `asz inverse ota-tt08-zoom`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 55.12 (surrogate 54.87). Sized schematic: [`ota_tt08_sized.sch`](ota_tt08_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

psrr_db, slew_up_vus, slew_dn_vus: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 90 | ≥ 90.5 | 90.93 | 90.96 | 90.96 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 67.54 | 65.38 | 65.38 | ✓ |
| gbw_mhz | ≥ 25 | ≥ 25.75 | 40.78 | 39.57 | 39.57 | ✓ |
| psrr_db | ≥ 40 | ≥ 40 | – | 93.91 | 93.91 | ✓ |
| vnoise_nv_rthz | ≤ 10000 | ≤ 9500 | 967.7 | 968.2 | 968.2 | ✓ |
| slew_up_vus | ≥ 10 | ≥ 10 | – | 20.04 | 20.04 | ✓ |
| slew_dn_vus | ≥ 10 | ≥ 10 | – | 21.82 | 21.82 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 19.45 S/A |
| load.id_w | 0.03804 µA/µm |
| stage2.id_w | 1.367 µA/µm |
| bias.gm_id | 3.828 S/A |
| pair.L | 1.5 µm |
| load.L | 3 µm |
| stage2.L | 1.2 µm |
| bias.L | 5 µm |
| K_tail | 0.266  |
| K_2 | 0.396  |
| R_z | 111.3 kΩ |
| C_c | 1.093 pF |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MMIR1 | 12.32 | 5 | 3.83 | 10 | 0.973 |
| MMIR2 | 3.277 | 5 | 3.75 | 2.75 | 0.733 |
| MMIR3 | 4.879 | 5 | 3.8 | 4 | 0.773 |
| MDL | 45.66 | 1.5 | 19.4 | 1.37 | 1.155 |
| MDR | 45.66 | 1.5 | 19.5 | 1.38 | 0.975 |
| MMIRL | 36.14 | 3 | 18.2 | 1.37 | 0.665 |
| MMIRR | 36.14 | 3 | 18.2 | 1.38 | 0.845 |
| MO | 2.924 | 1.2 | 10.4 | 4 | 1.808 |

Bias source `R1` = 111343

Bias source `C1` = 1.09337e-12

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 8904 realisable over the whole search, 2296 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 5904 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.5, pm_deg 1, gbw_mhz 0.03, psrr_db 0, vnoise_nv_rthz 0.05, slew_up_vus 0, slew_dn_vus 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again.
   Total: 254 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | pm_deg | gbw_mhz | psrr_db | vnoise_nv_rthz | slew_up_vus | slew_dn_vus |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 54.87 → 55.12 | 90.93 → 90.96 ✓ | 67.54 → 65.38 ✓ | 40.78 → 39.57 ✓ | – → 93.91 ✓ | 967.7 → 968.2 ✓ | – → 20.04 ✓ | – → 21.82 ✓ |
| 0 | 1 | 54.88 → 55.13 | 91.23 → 91.25 ✓ | 61.59 → 60.77 ✓ | 36.25 → 35.39 ✓ | – → 92.78 ✓ | 892.8 → 893.1 ✓ | – → 22.95 ✓ | – → 24.07 ✓ |
| 0 | 2 | 54.89 → 55.14 | 91.31 → 91.34 ✓ | 82.51 → 78.78 ✓ | 32.67 → 32.62 ✓ | – → 92.54 ✓ | 1005 → 1004 ✓ | – → 16.25 ✓ | – → 17.25 ✓ |
| 0 | 3 | 54.99 → 55.16 | 92.06 → 91.89 ✓ | 72.94 → 69.87 ✓ | 37.26 → 37.11 ✓ | – → 93.54 ✓ | 1094 → 1095 ✓ | – → 16.15 ✓ | – → 18.16 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isup_ua | 16.7043 |
| power_uw | 55.1241 |
| gain_db | 90.9574 |
| gbw_mhz | 39.5724 |
| pm_deg | 65.383 |
| psrr_db | 93.909 |
| vnoise_nv_rthz | 968.214 |
| vnoise_rms_uv_rms | 1128.01 |
| slew_up_vus | 20.0377 |
| slew_dn_vus | 21.8178 |

![diso_ota_AC.png](plots/diso_ota_AC.png)

![diso_ota_NOISE.png](plots/diso_ota_NOISE.png)

![diso_ota_TRAN.png](plots/diso_ota_TRAN.png)

## Files

| file | holds |
| --- | --- |
| `ota_tt08_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
