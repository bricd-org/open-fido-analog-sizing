# Inverse design — opamp3-ttsky25a

Generated 2026-11-30 01:58 by `asz inverse opamp3-ttsky25a`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 953.4 (surrogate 952). Sized schematic: [`opamp3_ttsky25a_sized.sch`](opamp3_ttsky25a_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

slew_up_vus, slew_dn_vus, verr_src_mv, verr_snk_mv: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 85 | ≥ 85.25 | 85.99 | 86.06 | 86.06 | ✓ |
| gbw_mhz | ≥ 8.8 | ≥ 8.888 | 9.074 | 9.068 | 9.068 | ✓ |
| pm_deg | ≥ 60 | ≥ 60.5 | 66.13 | 66.17 | 66.17 | ✓ |
| pm_cl_deg | ≥ 45 | ≥ 47 | 49.79 | 50.3 | 50.3 | ✓ |
| vnoise_nv_rthz | ≤ 12 | ≤ 11.88 | 11.45 | 11.47 | 11.47 | ✓ |
| vnoise_1hz_nv_rthz | ≤ 2000 | ≤ 1980 | 1495 | 1491 | 1491 | ✓ |
| slew_up_vus | ≥ 5 | ≥ 5 | – | 6.863 | 6.863 | ✓ |
| slew_dn_vus | ≥ 5 | ≥ 5 | – | 9.555 | 9.555 | ✓ |
| verr_src_mv | ≤ 5 | ≤ 5 | – | 0.06395 | 0.06395 | ✓ |
| verr_snk_mv | ≤ 5 | ≤ 5 | – | 0.1537 | 0.1537 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 20.35 S/A |
| load1.gm_id | 9.918 S/A |
| pair2.gm_id | 16.35 S/A |
| load2.gm_id | 11.92 S/A |
| outp.gm_id | 12.86 S/A |
| outn.gm_id | 17.26 S/A |
| psrc.gm_id | 15.68 S/A |
| pair.L | 0.5 µm |
| load1.L | 8 µm |
| pair2.L | 0.6 µm |
| load2.L | 1.2 µm |
| outp.L | 0.36 µm |
| outn.L | 0.4 µm |
| psrc.L | 0.7 µm |
| K_q | 19.52  |
| K_tail | 4.017  |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M2 | 282.4 | 0.36 | 11.2 | 369 | 0.722 |
| M6 | 14.47 | 0.36 | 12.9 | 10 | 0.221 |
| M8 | 14.47 | 0.36 | 13.3 | 11.1 | 0.653 |
| M7 | 14.47 | 0.36 | 13.4 | 10 | 0.291 |
| M3 | 3.971 | 0.4 | 17.8 | 10 | 0.571 |
| M5 | 3.971 | 0.4 | 18.3 | 8.79 | 0.695 |
| M4 | 3.971 | 0.4 | 17.3 | 10 | 0.480 |
| M1 | 119.8 | 0.4 | 16.5 | 369 | 0.779 |
| M9 | 3.938 | 1.2 | 11.9 | 9.92 | 0.436 |
| M10 | 3.938 | 1.2 | 11.9 | 9.95 | 0.454 |
| M11 | 33.74 | 0.6 | 16.4 | 9.95 | 0.644 |
| M12 | 33.74 | 0.6 | 16.4 | 10 | 0.662 |
| M13 | 37.52 | 8 | 9.92 | 20.1 | 0.078 |
| M14 | 37.52 | 8 | 9.92 | 20.1 | 0.078 |
| M15 | 625.4 | 0.5 | 20.4 | 20.1 | 0.912 |
| M16 | 625.4 | 0.5 | 20.3 | 20.1 | 0.912 |
| M19 | 37.52 | 8 | 9.92 | 20.5 | 0.405 |
| M20 | 10 | 0.35 | 11.8 | 20.5 | 0.434 |
| M17 | 10 | 0.35 | 14.5 | 9.77 | 1.248 |
| M18 | 10 | 0.35 | 14.5 | 9.74 | 1.248 |
| M21 | 3 | 4 | 15.7 | 1.01 | 0.498 |
| M23 | 30 | 4 | 15.7 | 10.1 | 0.117 |
| M25 | 34.87 | 0.7 | 15.7 | 10 | 0.288 |
| M26 | 34.87 | 0.7 | 15.7 | 10.1 | 0.406 |
| M27 | 10 | 0.35 | 6.7 | 10 | -0.252 |
| M28 | 10 | 0.35 | 12.7 | 10.1 | 0.337 |
| M22 | 3 | 4 | 15.4 | 1.01 | 0.401 |
| M24 | 30 | 4 | 15.4 | 10.1 | 0.398 |
| M29 | 2.5 | 0.35 | 16.3 | 10 | 0.589 |
| M30 | 2.5 | 0.35 | 16.2 | 10 | 0.238 |
| M31 | 8 | 4 | 9.35 | 10 | 0.413 |
| M32 | 8 | 4 | 9.35 | 10 | 0.407 |
| M34 | 16 | 4 | 9.35 | 20 | 0.390 |
| M33 | 34.87 | 0.7 | 15.7 | 10 | 0.324 |
| M35 | 10 | 0.35 | 8.37 | 10 | -0.170 |
| M36 | 69.75 | 0.7 | 15.7 | 19.9 | 0.234 |
| M37 | 20 | 0.35 | 5.1 | 19.9 | -0.360 |
| M38 | 69.75 | 0.7 | 15.7 | 19.9 | 0.249 |
| M39 | 20 | 0.35 | 5.5 | 19.9 | -0.329 |
| M40 | 140.1 | 0.7 | 15.7 | 40.3 | 0.318 |
| M41 | 40 | 0.35 | 8.04 | 40.3 | -0.184 |
| M42 | 140.1 | 0.7 | 15.7 | 40 | 0.251 |
| M43 | 40 | 0.35 | 5.53 | 40 | -0.326 |
| M44 | 2.5 | 0.35 | 3.72 | 20.5 | -0.361 |
| MB9 | 8 | 1 | 24.4 | 1.01 | 0.450 |
| MB10 | 8 | 1 | 24.5 | 1.01 | 0.153 |
| MB2 | 64 | 1 | 24.8 | 1.01 | 0.396 |
| MB18 | 0.42 | 8 | 27.1 | 1.28e-08 | 0.708 |
| MB17 | 8 | 1 | 7.98 | 0.217 | -0.241 |
| MB1 | 8 | 1 | 22.3 | 1.01 | 0.461 |
| MB5 | 2 | 8 | 2.18 | 2.02 | -0.846 |
| MB7 | 1 | 13.1 | 5.74 | 1.01 | 0.585 |
| MB8 | 1 | 8 | 2.76 | 1.01 | -0.638 |
| MB4 | 8 | 1 | 16.5 | 1.01 | 0.315 |
| MB6 | 8 | 1 | 16.5 | 1.01 | 0.310 |
| MB14 | 8 | 1 | 16.5 | 1.01 | 0.308 |
| MB3 | 8 | 1 | 16.5 | 1.01 | 0.310 |
| MB16 | 0.42 | 8 | 5.49 | 0.217 | 1.426 |
| MB12 | 8 | 1 | 16.1 | 1.01 | 0.458 |
| MB13 | 8 | 1 | 16.3 | 1.01 | 0.155 |
| MB15 | 8 | 1 | 16.2 | 1.01 | 0.091 |
| MB11 | 8 | 1 | 16.3 | 1.01 | 0.163 |

## 3 · How it was found

1. **Screen** — 1500 designs from a Latin hypercube over the design space, on the surrogate: 5449 realisable over the whole search, 112 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 4032 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.25, gbw_mhz 0.01, pm_deg 0.5, pm_cl_deg 2, vnoise_nv_rthz 0.01, vnoise_1hz_nv_rthz 0.01, slew_up_vus 0, slew_dn_vus 0, verr_src_mv 0, verr_snk_mv 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 2036 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | pm_cl_deg | vnoise_nv_rthz | vnoise_1hz_nv_rthz | slew_up_vus | slew_dn_vus | verr_src_mv | verr_snk_mv |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 952 → 953.4 | 85.99 → 86.06 ✓ | 9.074 → 9.068 ✓ | 66.13 → 66.17 ✓ | 49.79 → 50.3 ✓ | 11.45 → 11.47 ✓ | 1495 → 1491 ✓ | – → 6.863 ✓ | – → 9.555 ✓ | – → 0.06395 ✓ | – → 0.1537 ✓ |
| 0 | 1 | 959.3 → 960.5 | 87.23 → 87.29 ✓ | 9.181 → 9.189 ✓ | 66.84 → 66.8 ✓ | 47.29 → 47.98 ✓ | 11.41 → 11.42 ✓ | 1763 → 1760 ✓ | – → 7.862 ✓ | – → 9.25 ✓ | – → 0.08317 ✓ | – → 0.1279 ✓ |
| 0 | 2 | 973.3 → 972.9 | 87.5 → 87.5 ✓ | 8.925 → 8.93 ✓ | 66.37 → 66.43 ✓ | 50.07 → 50.99 ✓ | 11.76 → 11.73 ✓ | 1339 → 1338 ✓ | – → 6.695 ✓ | – → 11.17 ✓ | – → 0.0414 ✓ | – → 0.1558 ✓ |
| 0 | 3 | 984.2 → 983.2 | 91.24 → 91.17 ✓ | 8.975 → 8.946 ✓ | 66.38 → 66.39 ✓ | 48.52 → 49.46 ✓ | 11.69 → 11.68 ✓ | 1646 → 1649 ✓ | – → 7.645 ✓ | – → 10.51 ✓ | – → 0.0668 ✓ | – → 0.06134 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isup_ua | 529.679 |
| power_uw | 953.421 |
| vout_v | 0.900011 |
| gain_db | 86.0586 |
| gbw_mhz | 9.06761 |
| pm_deg | 66.1696 |
| pm_cl_deg | 50.2952 |
| vnoise_nv_rthz | 11.4702 |
| vnoise_1hz_nv_rthz | 1491.43 |
| slew_up_vus | 6.863 |
| slew_dn_vus | 9.55481 |
| verr_src_mv | 0.0639498 |
| verr_snk_mv | 0.153746 |

![diso_opamp_NOISE.png](plots/diso_opamp_NOISE.png)

![diso_opamp_TRAN.png](plots/diso_opamp_TRAN.png)

## Files

| file | holds |
| --- | --- |
| `opamp3_ttsky25a_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
