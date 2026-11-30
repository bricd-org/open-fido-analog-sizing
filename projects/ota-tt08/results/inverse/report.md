# Inverse design — ota-tt08

Generated 2026-11-29 23:03 by `asz inverse ota-tt08`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 104.1 (surrogate 104.1). Sized schematic: [`ota_tt08_sized.sch`](ota_tt08_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

psrr_db, slew_up_vus, slew_dn_vus: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 90 | ≥ 90.5 | 91.96 | 92 | 92 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 64.28 | 64.15 | 64.15 | ✓ |
| gbw_mhz | ≥ 25 | ≥ 25.75 | 25.91 | 26.21 | 26.21 | ✓ |
| psrr_db | ≥ 40 | ≥ 40 | – | 108.6 | 108.6 | ✓ |
| vnoise_nv_rthz | ≤ 10000 | ≤ 9500 | 1644 | 1650 | 1650 | ✓ |
| slew_up_vus | ≥ 10 | ≥ 10 | – | 45.06 | 45.06 | ✓ |
| slew_dn_vus | ≥ 10 | ≥ 10 | – | 47.99 | 47.99 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 20.37 S/A |
| load.id_w | 0.242 µA/µm |
| stage2.id_w | 0.1651 µA/µm |
| bias.gm_id | 8.132 S/A |
| pair.L | 1 µm |
| load.L | 1 µm |
| stage2.L | 1.5 µm |
| bias.L | 2.5 µm |
| K_tail | 1.475  |
| K_2 | 0.6582  |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MMIR1 | 24.86 | 2.5 | 8.13 | 10 | 0.985 |
| MMIR2 | 36.67 | 2.5 | 8.12 | 14.8 | 1.014 |
| MMIR3 | 16.37 | 2.5 | 8.05 | 6.74 | 1.052 |
| MDL | 136.6 | 1 | 20.4 | 7.4 | 1.123 |
| MDR | 136.6 | 1 | 20.4 | 7.4 | 1.123 |
| MMIRL | 30.59 | 1 | 17.3 | 7.4 | 0.703 |
| MMIRR | 30.59 | 1 | 17.3 | 7.4 | 0.703 |
| MO | 40.82 | 1.5 | 17.1 | 6.74 | 1.883 |

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 7789 realisable over the whole search, 520 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 4920 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 3 | gain_db 0.5, pm_deg 1, gbw_mhz 0.03, psrr_db 0, vnoise_nv_rthz 0.05, slew_up_vus 0, slew_dn_vus 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 370 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | pm_deg | gbw_mhz | psrr_db | vnoise_nv_rthz | slew_up_vus | slew_dn_vus |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 104.1 → 104.1 | 91.96 → 92 ✓ | 64.28 → 64.15 ✓ | 25.91 → 26.21 ✓ | – → 108.6 ✓ | 1644 → 1650 ✓ | – → 45.06 ✓ | – → 47.99 ✓ |
| 0 | 1 | 104.3 → 104.3 | 93.44 → 99.63 ✓ | 61.61 → 0.1287 ✗ | 26.3 → 0.0003981 ✗ | – → 103 ✓ | 2401 → 2405 ✓ | – → 62.17 ✓ | – → 64.66 ✓ |
| 0 | 2 | 105.5 → 105.5 | 92.9 → 92.88 ✓ | 65.89 → 65.69 ✓ | 26.9 → 27.06 ✓ | – → 88.35 ✓ | 1323 → 1329 ✓ | – → 61.76 ✓ | – → 67.1 ✓ |
| 0 | 3 | 105.6 → 105.6 | 91.84 → 91.87 ✓ | 62.27 → 62.04 ✓ | 26.62 → 26.89 ✓ | – → 129.3 ✓ | 1649 → 1650 ✓ | – → 50.14 ✓ | – → 53.57 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isup_ua | 31.5512 |
| power_uw | 104.119 |
| gain_db | 91.9966 |
| gbw_mhz | 26.2078 |
| pm_deg | 64.1463 |
| psrr_db | 108.581 |
| vnoise_nv_rthz | 1650.5 |
| vnoise_rms_uv_rms | 432.383 |
| slew_up_vus | 45.0585 |
| slew_dn_vus | 47.9921 |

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
