# Inverse design — opamp2-zoom

Generated 2026-12-12 05:06 by `asz inverse opamp2-zoom`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 38.28 (surrogate 38.27). Sized schematic: [`opamp2_sized.sch`](opamp2_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

slew_up_vus, slew_dn_vus, swing_vpp, ring_pct, min_vov_mv, min_vdsm_mv: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| isup_ua | ≤ 110 | ≤ 106.7 | 21.26 | 21.27 | 21.27 | ✓ |
| gain_db | ≥ 55 | ≥ 55.5 | 59.72 | 59.71 | 59.71 | ✓ |
| cmrr_db | ≥ 50 | ≥ 51 | 56.94 | 56.37 | 56.37 | ✓ |
| gbw_mhz | ≥ 50 | ≥ 51.5 | 62.33 | 63.17 | 63.17 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 82.66 | 80.73 | 80.73 | ✓ |
| vos_mv | ≥ -1 ≤ 1 | ≥ -0.8 ≤ 0.8 | -0.1239 | -0.1378 | -0.1378 | ✓ |
| slew_up_vus | ≥ 10 | ≥ 10 | – | 10.06 | 10.06 | ✓ |
| slew_dn_vus | ≥ 10 | ≥ 10 | – | 91.76 | 91.77 | ✓ |
| swing_vpp | ≥ 0.5 | ≥ 0.5 | – | 1.09 | 1.09 | ✓ |
| ring_pct | ≤ 1 | ≤ 1 | – | 0.0003798 | 0.000382 | ✓ |
| min_vov_mv | ≥ 10 | ≥ 10 | – | 33.1 | 33.1 | ✓ |
| min_vdsm_mv | ≥ 50 | ≥ 50 | – | 51.03 | 51.03 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| bias.gm_id | 7.732 S/A |
| pair.gm_id | 14.85 S/A |
| load.gm_id | 10.55 S/A |
| stage2.gm_id | 12.99 S/A |
| bias.L | 0.7 µm |
| pair.L | 0.19 µm |
| load.L | 0.6 µm |
| stage2.L | 0.3 µm |
| I_B | 2.98 µA |
| K_tail | 1.993  |
| K_2 | 4.499  |
| R_z | 88.96 kΩ |
| C_c | 0.1377 pF |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MB | 0.9746 | 0.7 | 7.73 | 2.98 | 0.916 |
| MT | 1.942 | 0.7 | 7.51 | 5.57 | 0.027 |
| M7 | 4.385 | 0.7 | 7.92 | 12.7 | 0.928 |
| M1 | 2.491 | 0.19 | 14.8 | 2.78 | 0.585 |
| M2 | 2.491 | 0.19 | 14.9 | 2.78 | 0.587 |
| M3 | 0.4264 | 0.6 | 10.5 | 2.78 | 0.598 |
| M4 | 0.4264 | 0.6 | 10.5 | 2.78 | 0.595 |
| M6 | 1.621 | 0.3 | 13 | 12.7 | 0.466 |

Bias source `IB` = 2.97999e-06

Bias source `RZ` = 88960.5

Bias source `CC` = 1.37728e-13

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 5436 realisable over the whole search, 1290 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 6396 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 1 | isup_ua 0.03, gain_db 0.5, cmrr_db 1, gbw_mhz 0.03, pm_deg 1, vos_mv 0.2, slew_up_vus 0, slew_dn_vus 0, swing_vpp 0, ring_pct 0, min_vov_mv 0, min_vdsm_mv 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall, or by the surrogate's error at the candidates where that was larger, and searched again, skipping the designs SPICE had checked.
   Total: 555 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | isup_ua | gain_db | cmrr_db | gbw_mhz | pm_deg | vos_mv | slew_up_vus | slew_dn_vus | swing_vpp | ring_pct | min_vov_mv | min_vdsm_mv |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 36.14 → 36.14 | 20.08 → 20.08 ✓ | 59.75 → 59.7 ✓ | 58.1 → 57.74 ✓ | 60.82 → 60.71 ✓ | 80.85 → 78.62 ✓ | -0.02063 → -0.05066 ✓ | – → 9.523 ✗ | – → 104.6 ✓ | – → 1.092 ✓ | – → 0.0004419 ✓ | – → 47.57 ✓ | – → 63.48 ✓ |
| 0 | 1 | 36.77 → 36.78 | 20.43 → 20.43 ✓ | 59.57 → 59.5 ✓ | 57.46 → 57.15 ✓ | 56.64 → 56.53 ✓ | 83.64 → 81.7 ✓ | 0.5355 → 0.4978 ✓ | – → 9.805 ✗ | – → 90.62 ✓ | – → 1.092 ✓ | – → 0.0002491 ✓ | – → 69.39 ✓ | – → 50.49 ✓ |
| 0 | 2 | 37.96 → 37.98 | 21.09 → 21.1 ✓ | 59.75 → 59.74 ✓ | 56.64 → 56.1 ✓ | 62.43 → 62.38 ✓ | 82.34 → 80.02 ✓ | 0.03259 → 0.01718 ✓ | – → 10.18 ✓ | – → 97.9 ✓ | – → 1.092 ✓ | – → 0.0003745 ✓ | – → 52.48 ✓ | – → 48.63 ✗ |
| 0 | 3 | 38.27 → 38.28 | 21.26 → 21.27 ✓ | 59.72 → 59.71 ✓ | 56.94 → 56.37 ✓ | 62.33 → 63.17 ✓ | 82.66 → 80.73 ✓ | -0.1239 → -0.1378 ✓ | – → 10.06 ✓ | – → 91.76 ✓ | – → 1.09 ✓ | – → 0.0003798 ✓ | – → 33.1 ✓ | – → 51.03 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isup_ua | 21.2653 |
| power_uw | 38.2776 |
| vos_mv | -0.137801 |
| gain_db | 59.7105 |
| gbw_mhz | 63.1686 |
| pm_deg | 80.7271 |
| cmrr_db | 56.373 |
| slew_up_vus | 10.0575 |
| slew_dn_vus | 91.7676 |
| ring_pct | 0.000382006 |
| swing_vpp | 1.09007 |
| min_vov_mv | 33.0966 |
| min_vdsm_mv | 51.0281 |

![diso_opamp_AC.png](plots/diso_opamp_AC.png)

## Files

| file | holds |
| --- | --- |
| `opamp2_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
