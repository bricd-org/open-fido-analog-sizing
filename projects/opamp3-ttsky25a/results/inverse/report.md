# Inverse design — opamp3-ttsky25a

Generated 2026-11-28 19:00 by `asz inverse opamp3-ttsky25a`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 892.8 (surrogate 892.4). Sized schematic: [`opamp3_ttsky25a_sized.sch`](opamp3_ttsky25a_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

slew_up_vus, slew_dn_vus, verr_src_mv, verr_snk_mv: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 85 | ≥ 85.25 | 85.84 | 85.89 | 85.89 | ✓ |
| gbw_mhz | ≥ 8.8 | ≥ 8.888 | 8.906 | 8.852 | 8.852 | ✓ |
| pm_deg | ≥ 60 | ≥ 60.5 | 66.96 | 67.12 | 67.12 | ✓ |
| pm_cl_deg | ≥ 45 | ≥ 47 | 48.38 | 48.62 | 48.62 | ✓ |
| vnoise_nv_rthz | ≤ 12 | ≤ 11.88 | 11.85 | 11.88 | 11.88 | ✓ |
| vnoise_1hz_nv_rthz | ≤ 2000 | ≤ 1980 | 1478 | 1484 | 1484 | ✓ |
| slew_up_vus | ≥ 5 | ≥ 5 | – | 6.515 | 6.515 | ✓ |
| slew_dn_vus | ≥ 5 | ≥ 5 | – | 8.079 | 8.079 | ✓ |
| verr_src_mv | ≤ 5 | ≤ 5 | – | 0.08647 | 0.08647 | ✓ |
| verr_snk_mv | ≤ 5 | ≤ 5 | – | 0.1533 | 0.1533 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 21.5 S/A |
| load1.gm_id | 11.09 S/A |
| pair2.gm_id | 16.27 S/A |
| load2.gm_id | 11.76 S/A |
| outp.gm_id | 10.3 S/A |
| outn.gm_id | 16.69 S/A |
| psrc.gm_id | 14.26 S/A |
| pair.L | 0.38 µm |
| load1.L | 8 µm |
| pair2.L | 0.6 µm |
| load2.L | 0.9 µm |
| outp.L | 0.36 µm |
| outn.L | 0.4 µm |
| psrc.L | 0.8 µm |
| K_q | 21.45  |
| K_tail | 3.68  |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M2 | 130.8 | 0.36 | 9.1 | 341 | 0.680 |
| M6 | 6.099 | 0.36 | 10.3 | 10 | 0.244 |
| M8 | 6.099 | 0.36 | 11.2 | 9.61 | 0.563 |
| M7 | 6.099 | 0.36 | 11 | 10 | 0.326 |
| M3 | 3.453 | 0.4 | 17.1 | 10 | 0.577 |
| M5 | 3.453 | 0.4 | 17 | 10.4 | 0.623 |
| M4 | 3.453 | 0.4 | 16.7 | 10 | 0.485 |
| M1 | 114.5 | 0.4 | 16.6 | 341 | 0.779 |
| M9 | 2.837 | 0.9 | 11.8 | 9.96 | 0.434 |
| M10 | 2.837 | 0.9 | 11.8 | 10 | 0.470 |
| M11 | 32.17 | 0.6 | 16.3 | 10 | 0.619 |
| M12 | 32.17 | 0.6 | 16.3 | 9.95 | 0.656 |
| M13 | 44.99 | 8 | 11.1 | 18.6 | 0.090 |
| M14 | 44.99 | 8 | 11.1 | 18.6 | 0.091 |
| M15 | 490.1 | 0.38 | 21.5 | 18.6 | 0.850 |
| M16 | 490.1 | 0.38 | 21.5 | 18.6 | 0.851 |
| M19 | 44.99 | 8 | 11.1 | 19 | 0.402 |
| M20 | 10 | 0.35 | 12.1 | 19 | 0.457 |
| M17 | 10 | 0.35 | 14.7 | 8.95 | 1.239 |
| M18 | 10 | 0.35 | 14.7 | 9.03 | 1.239 |
| M21 | 3 | 4 | 15.7 | 1.01 | 0.498 |
| M23 | 30 | 4 | 15.7 | 10.1 | 0.075 |
| M25 | 23.21 | 0.8 | 14.3 | 10 | 0.284 |
| M26 | 23.21 | 0.8 | 14.3 | 10.1 | 0.431 |
| M27 | 10 | 0.35 | 5.81 | 10 | -0.307 |
| M28 | 10 | 0.35 | 12.7 | 10.1 | 0.342 |
| M22 | 3 | 4 | 15.4 | 1.01 | 0.401 |
| M24 | 30 | 4 | 15.4 | 10.1 | 0.398 |
| M29 | 2.5 | 0.35 | 16.3 | 10 | 0.589 |
| M30 | 2.5 | 0.35 | 15.9 | 10 | 0.111 |
| M31 | 8 | 4 | 9.35 | 10 | 0.413 |
| M32 | 8 | 4 | 9.35 | 10 | 0.404 |
| M34 | 16 | 4 | 9.35 | 20 | 0.390 |
| M33 | 23.21 | 0.8 | 14.3 | 10 | 0.313 |
| M35 | 10 | 0.35 | 6.78 | 10 | -0.247 |
| M36 | 46.42 | 0.8 | 14.3 | 20 | 0.279 |
| M37 | 20 | 0.35 | 5.66 | 20 | -0.317 |
| M38 | 46.42 | 0.8 | 14.3 | 20 | 0.247 |
| M39 | 20 | 0.35 | 4.9 | 20 | -0.378 |
| M40 | 85.42 | 0.8 | 14.2 | 37.3 | 0.365 |
| M41 | 40 | 0.35 | 9.37 | 37.3 | -0.134 |
| M42 | 85.42 | 0.8 | 14.2 | 37 | 0.256 |
| M43 | 40 | 0.35 | 5.08 | 37 | -0.365 |
| M44 | 2.5 | 0.35 | 3.89 | 19 | -0.344 |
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

1. **Screen** — 1500 designs from a Latin hypercube over the design space, on the surrogate: 5469 realisable over the whole search, 250 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 4032 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.25, gbw_mhz 0.01, pm_deg 0.5, pm_cl_deg 2, vnoise_nv_rthz 0.01, vnoise_1hz_nv_rthz 0.01, slew_up_vus 0, slew_dn_vus 0, verr_src_mv 0, verr_snk_mv 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 2047 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | pm_cl_deg | vnoise_nv_rthz | vnoise_1hz_nv_rthz | slew_up_vus | slew_dn_vus | verr_src_mv | verr_snk_mv |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 892.4 → 892.8 | 85.84 → 85.89 ✓ | 8.906 → 8.852 ✓ | 66.96 → 67.12 ✓ | 48.38 → 48.62 ✓ | 11.85 → 11.88 ✓ | 1478 → 1484 ✓ | – → 6.515 ✓ | – → 8.079 ✓ | – → 0.08647 ✓ | – → 0.1533 ✓ |
| 0 | 1 | 904.1 → 903 | 86.63 → 86.67 ✓ | 9.027 → 9.031 ✓ | 66.06 → 65.99 ✓ | 48.08 → 48.12 ✓ | 11.72 → 11.74 ✓ | 1439 → 1437 ✓ | – → 6.673 ✓ | – → 9.779 ✓ | – → 0.08549 ✓ | – → 0.1078 ✓ |
| 0 | 2 | 904.8 → 904.6 | 85.48 → 85.55 ✓ | 9.208 → 9.158 ✓ | 66.45 → 66.65 ✓ | 47.97 → 47.7 ✓ | 11.75 → 11.78 ✓ | 1444 → 1454 ✓ | – → 6.704 ✓ | – → 8.797 ✓ | – → 0.06801 ✓ | – → 0.2142 ✓ |
| 0 | 3 | 925.7 → 926.1 | 86.87 → 86.92 ✓ | 9.161 → 9.162 ✓ | 65.43 → 65.52 ✓ | 47.59 → 46.92 ✓ | 11.86 → 11.84 ✓ | 1255 → 1252 ✓ | – → 6.829 ✓ | – → 11.45 ✓ | – → 0.06008 ✓ | – → 0.1563 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isup_ua | 495.994 |
| power_uw | 892.789 |
| vout_v | 0.899973 |
| gain_db | 85.8926 |
| gbw_mhz | 8.85226 |
| pm_deg | 67.1231 |
| pm_cl_deg | 48.6195 |
| vnoise_nv_rthz | 11.8824 |
| vnoise_1hz_nv_rthz | 1484.5 |
| slew_up_vus | 6.51509 |
| slew_dn_vus | 8.07903 |
| verr_src_mv | 0.0864728 |
| verr_snk_mv | 0.153306 |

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
