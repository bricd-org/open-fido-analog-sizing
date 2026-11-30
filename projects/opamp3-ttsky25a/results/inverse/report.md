# Inverse design — opamp3-ttsky25a

Generated 2026-11-30 11:31 by `asz inverse opamp3-ttsky25a`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 847.2 (surrogate 847.9). Sized schematic: [`opamp3_ttsky25a_sized.sch`](opamp3_ttsky25a_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

slew_up_vus, slew_dn_vus, verr_src_mv, verr_snk_mv: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 85 | ≥ 85.25 | 85.28 | 85.19 | 85.19 | ✓ |
| gbw_mhz | ≥ 8.8 | ≥ 8.888 | 8.959 | 8.938 | 8.938 | ✓ |
| pm_deg | ≥ 60 | ≥ 60.5 | 66.42 | 66.38 | 66.38 | ✓ |
| pm_cl_deg | ≥ 45 | ≥ 47 | 47.01 | 46.78 | 46.78 | ✓ |
| vnoise_nv_rthz | ≤ 12 | ≤ 11.88 | 11.72 | 11.73 | 11.73 | ✓ |
| vnoise_1hz_nv_rthz | ≤ 2000 | ≤ 1980 | 1773 | 1784 | 1784 | ✓ |
| slew_up_vus | ≥ 5 | ≥ 5 | – | 6.812 | 6.812 | ✓ |
| slew_dn_vus | ≥ 5 | ≥ 5 | – | 8.524 | 8.524 | ✓ |
| verr_src_mv | ≤ 5 | ≤ 5 | – | 0.08789 | 0.08789 | ✓ |
| verr_snk_mv | ≤ 5 | ≤ 5 | – | 0.1689 | 0.1689 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 21.07 S/A |
| load1.gm_id | 10.61 S/A |
| pair2.gm_id | 16.1 S/A |
| load2.gm_id | 7.697 S/A |
| outp.gm_id | 13.71 S/A |
| outn.gm_id | 15.63 S/A |
| psrc.gm_id | 15.04 S/A |
| pair.L | 0.4 µm |
| load1.L | 8 µm |
| pair2.L | 0.8 µm |
| load2.L | 0.8 µm |
| outp.L | 0.36 µm |
| outn.L | 0.35 µm |
| psrc.L | 1 µm |
| K_q | 16.07  |
| K_tail | 3.673  |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M2 | 321 | 0.36 | 12.1 | 314 | 0.734 |
| M6 | 19.97 | 0.36 | 13.7 | 10 | 0.205 |
| M8 | 19.97 | 0.36 | 13.9 | 11.8 | 0.645 |
| M7 | 19.97 | 0.36 | 14.2 | 10 | 0.269 |
| M3 | 2.347 | 0.35 | 16 | 10 | 0.601 |
| M5 | 2.347 | 0.35 | 17 | 8.1 | 0.671 |
| M4 | 2.347 | 0.35 | 15.6 | 10 | 0.506 |
| M1 | 58.3 | 0.35 | 14.6 | 314 | 0.763 |
| M9 | 1.007 | 0.8 | 7.72 | 9.87 | 0.388 |
| M10 | 1.007 | 0.8 | 7.7 | 9.99 | 0.491 |
| M11 | 40.23 | 0.8 | 16.1 | 9.99 | 0.530 |
| M12 | 40.23 | 0.8 | 16.1 | 10 | 0.634 |
| M13 | 41.6 | 8 | 10.6 | 19.1 | 0.085 |
| M14 | 41.6 | 8 | 10.6 | 19.1 | 0.085 |
| M15 | 476.2 | 0.4 | 21.1 | 19.1 | 0.866 |
| M16 | 476.2 | 0.4 | 21.1 | 19.1 | 0.866 |
| M19 | 41.6 | 8 | 10.6 | 19.4 | 0.403 |
| M20 | 10 | 0.35 | 12 | 19.4 | 0.448 |
| M17 | 10 | 0.35 | 14.6 | 9.23 | 1.242 |
| M18 | 10 | 0.35 | 14.6 | 9.29 | 1.241 |
| M21 | 3 | 4 | 15.7 | 1.01 | 0.498 |
| M23 | 30 | 4 | 15.7 | 10.1 | 0.084 |
| M25 | 38.17 | 1 | 15 | 10 | 0.289 |
| M26 | 38.17 | 1 | 15 | 10.1 | 0.430 |
| M27 | 10 | 0.35 | 5.98 | 10 | -0.295 |
| M28 | 10 | 0.35 | 12.7 | 10.1 | 0.341 |
| M22 | 3 | 4 | 15.4 | 1.01 | 0.401 |
| M24 | 30 | 4 | 15.4 | 10.1 | 0.398 |
| M29 | 2.5 | 0.35 | 16.3 | 10 | 0.589 |
| M30 | 2.5 | 0.35 | 16.2 | 10 | 0.293 |
| M31 | 8 | 4 | 9.34 | 10 | 0.413 |
| M32 | 8 | 4 | 9.34 | 10 | 0.408 |
| M34 | 16 | 4 | 9.34 | 20.1 | 0.433 |
| M33 | 38.17 | 1 | 15 | 10 | 0.272 |
| M35 | 10 | 0.35 | 5.5 | 10 | -0.329 |
| M36 | 76.35 | 1 | 15 | 19.9 | 0.208 |
| M37 | 20 | 0.35 | 4.02 | 19.9 | -0.474 |
| M38 | 76.35 | 1 | 15 | 20 | 0.235 |
| M39 | 20 | 0.35 | 4.65 | 20 | -0.403 |
| M40 | 140.2 | 1 | 15 | 38.2 | 0.358 |
| M41 | 40 | 0.35 | 8.96 | 38.2 | -0.149 |
| M42 | 140.2 | 1 | 14.9 | 38 | 0.258 |
| M43 | 40 | 0.35 | 5.14 | 38 | -0.359 |
| M44 | 2.5 | 0.35 | 3.84 | 19.4 | -0.349 |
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

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 10741 realisable over the whole search, 568 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 7872 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.25, gbw_mhz 0.01, pm_deg 0.5, pm_cl_deg 2, vnoise_nv_rthz 0.01, vnoise_1hz_nv_rthz 0.01, slew_up_vus 0, slew_dn_vus 0, verr_src_mv 0, verr_snk_mv 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 4688 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | pm_cl_deg | vnoise_nv_rthz | vnoise_1hz_nv_rthz | slew_up_vus | slew_dn_vus | verr_src_mv | verr_snk_mv |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 846.5 → 847.3 | 85.45 → 85.39 ✓ | 8.94 → 8.919 ✓ | 66.92 → 66.83 ✓ | 47.51 → 47.15 ✓ | 11.82 → 11.83 ✓ | 1572 → 1574 ✓ | – → 6.886 ✓ | – → 8.2 ✓ | – → 0.04976 ✓ | – → 0.243 ✓ |
| 0 | 1 | 847.9 → 847.2 | 85.28 → 85.19 ✓ | 8.959 → 8.938 ✓ | 66.42 → 66.38 ✓ | 47.01 → 46.78 ✓ | 11.72 → 11.73 ✓ | 1773 → 1784 ✓ | – → 6.812 ✓ | – → 8.524 ✓ | – → 0.08789 ✓ | – → 0.1689 ✓ |
| 0 | 2 | 852.3 → 852 | 85.48 → 85.44 ✓ | 9.086 → 9.062 ✓ | 66.43 → 66.37 ✓ | 47.44 → 47.32 ✓ | 11.61 → 11.63 ✓ | 1595 → 1603 ✓ | – → 6.777 ✓ | – → 8.619 ✓ | – → 0.0604 ✓ | – → 0.209 ✓ |
| 0 | 3 | 853.1 → 853.2 | 86.04 → 86.03 ✓ | 8.971 → 8.938 ✓ | 67.5 → 67.51 ✓ | 48.1 → 48.11 ✓ | 11.83 → 11.84 ✓ | 1610 → 1617 ✓ | – → 6.861 ✓ | – → 8.087 ✓ | – → 0.06853 ✓ | – → 0.1881 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isup_ua | 470.652 |
| power_uw | 847.174 |
| vout_v | 0.899983 |
| gain_db | 85.1945 |
| gbw_mhz | 8.9379 |
| pm_deg | 66.376 |
| pm_cl_deg | 46.7763 |
| vnoise_nv_rthz | 11.735 |
| vnoise_1hz_nv_rthz | 1784.41 |
| slew_up_vus | 6.81219 |
| slew_dn_vus | 8.52353 |
| verr_src_mv | 0.0878882 |
| verr_snk_mv | 0.168922 |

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
