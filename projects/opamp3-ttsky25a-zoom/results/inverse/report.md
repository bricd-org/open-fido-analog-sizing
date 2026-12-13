# Inverse design — opamp3-ttsky25a-zoom

Generated 2026-12-12 18:24 by `asz inverse opamp3-ttsky25a-zoom`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 924.9 (surrogate 925.3). Sized schematic: [`opamp3_ttsky25a_sized.sch`](opamp3_ttsky25a_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

slew_up_vus, slew_dn_vus, verr_src_mv, verr_snk_mv: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 85 | ≥ 85.18 | 85.26 | 85.23 | 85.23 | ✓ |
| gbw_mhz | ≥ 8.8 | ≥ 8.932 | 8.936 | 8.901 | 8.901 | ✓ |
| pm_deg | ≥ 60 | ≥ 60.3 | 68.68 | 68.68 | 68.68 | ✓ |
| pm_cl_deg | ≥ 45 | ≥ 51.3 | 51.35 | 55.65 | 55.65 | ✓ |
| vnoise_nv_rthz | ≤ 12 | ≤ 11.95 | 11.2 | 11.22 | 11.22 | ✓ |
| vnoise_1hz_nv_rthz | ≤ 2000 | ≤ 1986 | 1695 | 1698 | 1698 | ✓ |
| slew_up_vus | ≥ 5 | ≥ 5 | – | 6.387 | 6.387 | ✓ |
| slew_dn_vus | ≥ 5 | ≥ 5 | – | 7.746 | 7.746 | ✓ |
| verr_src_mv | ≤ 5 | ≤ 5 | – | 0.06073 | 0.06073 | ✓ |
| verr_snk_mv | ≤ 5 | ≤ 5 | – | 0.1833 | 0.1833 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 21.48 S/A |
| load1.gm_id | 9.251 S/A |
| pair2.gm_id | 17.69 S/A |
| load2.gm_id | 11.83 S/A |
| outp.gm_id | 9.651 S/A |
| outn.gm_id | 18.36 S/A |
| psrc.gm_id | 13.55 S/A |
| pair.L | 0.35 µm |
| load1.L | 8 µm |
| pair2.L | 0.5 µm |
| load2.L | 0.9 µm |
| outp.L | 0.4 µm |
| outn.L | 0.2 µm |
| psrc.L | 0.8 µm |
| K_q | 24.9  |
| K_tail | 3.623  |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M2 | 131.7 | 0.4 | 8.66 | 359 | 0.669 |
| M6 | 5.289 | 0.4 | 9.65 | 9.99 | 0.287 |
| M8 | 5.289 | 0.4 | 10.9 | 8.76 | 0.465 |
| M7 | 5.289 | 0.4 | 10.4 | 9.99 | 0.382 |
| M3 | 2.304 | 0.2 | 19.1 | 9.97 | 0.626 |
| M5 | 2.304 | 0.2 | 18.6 | 11.3 | 0.541 |
| M4 | 2.304 | 0.2 | 18.4 | 9.97 | 0.541 |
| M1 | 88.65 | 0.2 | 18.5 | 359 | 0.792 |
| M9 | 2.883 | 0.9 | 11.8 | 10 | 0.473 |
| M10 | 2.883 | 0.9 | 11.8 | 10 | 0.470 |
| M11 | 64.38 | 0.5 | 17.7 | 10 | 0.582 |
| M12 | 64.38 | 0.5 | 17.7 | 9.99 | 0.579 |
| M13 | 30.06 | 8 | 9.25 | 18.7 | 0.056 |
| M14 | 30.06 | 8 | 9.25 | 18.7 | 0.056 |
| M15 | 415.6 | 0.35 | 21.5 | 18.7 | 0.825 |
| M16 | 415.6 | 0.35 | 21.5 | 18.7 | 0.825 |
| M19 | 30.06 | 8 | 9.28 | 19.1 | 0.407 |
| M20 | 10 | 0.35 | 12.1 | 19.1 | 0.417 |
| M17 | 10 | 0.35 | 14.7 | 8.98 | 1.240 |
| M18 | 10 | 0.35 | 14.7 | 9 | 1.240 |
| M21 | 3 | 4 | 15.7 | 1.01 | 0.498 |
| M23 | 30 | 4 | 15.6 | 10.1 | 0.064 |
| M25 | 18.49 | 0.8 | 13.5 | 10 | 0.279 |
| M26 | 18.49 | 0.8 | 13.5 | 10.1 | 0.433 |
| M27 | 10 | 0.35 | 5.6 | 10 | -0.321 |
| M28 | 10 | 0.35 | 12.7 | 10.1 | 0.344 |
| M22 | 3 | 4 | 15.4 | 1.01 | 0.401 |
| M24 | 30 | 4 | 15.4 | 10.1 | 0.397 |
| M29 | 2.5 | 0.35 | 16.3 | 10 | 0.589 |
| M30 | 2.5 | 0.35 | 14.4 | 9.99 | -0.018 |
| M31 | 8 | 4 | 9.35 | 10 | 0.412 |
| M32 | 8 | 4 | 9.35 | 9.99 | 0.397 |
| M34 | 16 | 4 | 9.35 | 20 | 0.428 |
| M33 | 18.49 | 0.8 | 13.5 | 9.97 | 0.243 |
| M35 | 10 | 0.35 | 4.76 | 9.97 | -0.392 |
| M36 | 36.99 | 0.8 | 13.5 | 20.1 | 0.315 |
| M37 | 20 | 0.35 | 6.75 | 20.1 | -0.249 |
| M38 | 36.99 | 0.8 | 13.5 | 20 | 0.282 |
| M39 | 20 | 0.35 | 5.68 | 20 | -0.316 |
| M40 | 67.01 | 0.8 | 13.5 | 37.4 | 0.373 |
| M41 | 40 | 0.35 | 9.81 | 37.4 | -0.116 |
| M42 | 67.01 | 0.8 | 13.5 | 37 | 0.249 |
| M43 | 40 | 0.35 | 4.89 | 37 | -0.382 |
| M44 | 2.5 | 0.35 | 3.87 | 19.1 | -0.346 |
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

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 9277 realisable over the whole search, 751 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 7872 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.18, gbw_mhz 0.015, pm_deg 0.3, pm_cl_deg 6.3, vnoise_nv_rthz 0.004, vnoise_1hz_nv_rthz 0.007, slew_up_vus 0, slew_dn_vus 0, verr_src_mv 0, verr_snk_mv 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall, or by the surrogate's error at the candidates where that was larger, and searched again, skipping the designs SPICE had checked.
   Total: 4790 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | pm_cl_deg | vnoise_nv_rthz | vnoise_1hz_nv_rthz | slew_up_vus | slew_dn_vus | verr_src_mv | verr_snk_mv |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 925.3 → 924.9 | 85.26 → 85.23 ✓ | 8.936 → 8.901 ✓ | 68.68 → 68.68 ✓ | 51.35 → 55.65 ✓ | 11.2 → 11.22 ✓ | 1695 → 1698 ✓ | – → 6.387 ✓ | – → 7.746 ✓ | – → 0.06073 ✓ | – → 0.1833 ✓ |
| 0 | 1 | 928.6 → 927.1 | 85.56 → 85.54 ✓ | 8.946 → 8.915 ✓ | 68.63 → 68.62 ✓ | 51.35 → 55.61 ✓ | 11.31 → 11.34 ✓ | 1636 → 1639 ✓ | – → 6.389 ✓ | – → 7.921 ✓ | – → 0.06563 ✓ | – → 0.1602 ✓ |
| 0 | 2 | 933 → 930.7 | 85.3 → 85.18 ✓ | 8.961 → 8.917 ✓ | 68.66 → 68.65 ✓ | 51.47 → 55.72 ✓ | 11.31 → 11.34 ✓ | 1615 → 1617 ✓ | – → 6.389 ✓ | – → 7.728 ✓ | – → 0.05728 ✓ | – → 0.194 ✓ |
| 0 | 3 | 933.3 → 931.9 | 85.19 → 85.17 ✓ | 8.939 → 8.897 ✓ | 68.65 → 68.7 ✓ | 51.34 → 55.76 ✓ | 11.3 → 11.32 ✓ | 1646 → 1648 ✓ | – → 6.371 ✓ | – → 7.748 ✓ | – → 0.05235 ✓ | – → 0.2065 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isup_ua | 513.846 |
| power_uw | 924.923 |
| vout_v | 0.899992 |
| gain_db | 85.2318 |
| gbw_mhz | 8.90142 |
| pm_deg | 68.6847 |
| pm_cl_deg | 55.6545 |
| vnoise_nv_rthz | 11.2155 |
| vnoise_1hz_nv_rthz | 1698.23 |
| slew_up_vus | 6.38671 |
| slew_dn_vus | 7.74618 |
| verr_src_mv | 0.0607262 |
| verr_snk_mv | 0.183332 |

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
