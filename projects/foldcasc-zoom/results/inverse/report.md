# Inverse design — foldcasc-zoom

Generated 2026-12-12 12:17 by `asz inverse foldcasc-zoom`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 543.2 (surrogate 543.4). Sized schematic: [`foldcasc_sized.sch`](foldcasc_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

slew_up_vus, slew_dn_vus, ts_ns, tr_ns, ring_pct, min_vdsm_mv: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| isup_ua | ≤ 400 | ≤ 388 | 301.9 | 301.8 | 301.8 | ✓ |
| gain_db | ≥ 54 | ≥ 54.5 | 54.69 | 54.26 | 54.26 | ✓ |
| cmrr_db | ≥ 60 | ≥ 61 | 80.97 | 80.19 | 80.19 | ✓ |
| psrr_db | ≥ 48 | ≥ 49 | 65.14 | 65.31 | 65.31 | ✓ |
| gbw_mhz | ≥ 110 | ≥ 113.3 | 114.4 | 117 | 117 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 57.9 | 61.71 | 61.71 | ✓ |
| vos_mv | ≥ -1 ≤ 1 | ≥ -0.8 ≤ 0.8 | 0.3847 | 0.4029 | 0.4029 | ✓ |
| slew_up_vus | ≥ 45 | ≥ 45 | – | 64.21 | 64.21 | ✓ |
| slew_dn_vus | ≥ 45 | ≥ 45 | – | 46.14 | 46.14 | ✓ |
| ts_ns | ≤ 7.4 | ≤ 7.4 | – | 5.922 | 5.922 | ✓ |
| tr_ns | ≤ 3.4 | ≤ 3.4 | – | 1.978 | 1.978 | ✓ |
| ring_pct | ≤ 1 | ≤ 1 | – | 0.0005453 | 0.0005452 | ✓ |
| min_vdsm_mv | ≥ 50 | ≥ 50 | – | 59 | 59 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pbias.gm_id | 8.102 S/A |
| nbias.gm_id | 12.07 S/A |
| pstack.gm_id | 12.85 S/A |
| nstack.gm_id | 7.048 S/A |
| pair.gm_id | 14.52 S/A |
| ncasc.gm_id | 20.61 S/A |
| pcasc.gm_id | 12.7 S/A |
| pmir.gm_id | 15.55 S/A |
| pbias.L | 0.7 µm |
| nbias.L | 1 µm |
| pstack.L | 0.35 µm |
| nstack.L | 13.1 µm |
| pair.L | 0.35 µm |
| ncasc.L | 0.4 µm |
| pcasc.L | 0.35 µm |
| pmir.L | 0.5 µm |
| I_B | 56.26 µA |
| K_n | 0.4022  |
| K_c | 0.5643  |
| K_tail | 2.388  |
| K_b | 0.9242  |
| K_s | 4.013  |
| K_ps | 0.1695  |
| K_ns | 1.662  |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MB0 | 20.38 | 0.7 | 8.1 | 56.3 | 0.969 |
| MB1 | 8.196 | 0.7 | 8 | 23.1 | 0.821 |
| MB2 | 11.5 | 0.7 | 8.19 | 30.7 | 0.674 |
| MT | 48.66 | 0.7 | 8.01 | 128 | 0.110 |
| MN0 | 8.084 | 1 | 12.1 | 23.1 | 0.564 |
| MN1 | 7.471 | 1 | 12.1 | 20.9 | 0.345 |
| MPS1 | 2.339 | 0.35 | 4.07 | 20.9 | -0.285 |
| MPS2 | 13.79 | 0.35 | 12.9 | 20.9 | 0.927 |
| MNS2 | 44.16 | 13.1 | 7.05 | 30.7 | 0.531 |
| MNS1 | 73.39 | 13.1 | 3.19 | 30.7 | -0.560 |
| M1 | 69.72 | 0.35 | 14.5 | 64.2 | 1.098 |
| M2 | 69.72 | 0.35 | 14.5 | 63.9 | 1.104 |
| MSL | 32.44 | 1 | 12 | 85.6 | 0.038 |
| MSR | 32.44 | 1 | 12 | 85.3 | 0.032 |
| MCNL | 27.5 | 0.4 | 20.6 | 21.4 | 0.487 |
| MCNR | 27.5 | 0.4 | 20.3 | 21.4 | 0.053 |
| MCPL | 13.7 | 0.35 | 12.7 | 21.4 | 0.651 |
| MCPR | 13.7 | 0.35 | 12.8 | 21.4 | 1.086 |
| MPL | 54.92 | 0.5 | 15.5 | 21.4 | 0.074 |
| MPR | 54.92 | 0.5 | 15.6 | 21.4 | 0.079 |

Bias source `IB` = 5.62603e-05

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 10586 realisable over the whole search, 0 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 11808 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 1 | isup_ua 0.03, gain_db 0.5, cmrr_db 1, psrr_db 1, gbw_mhz 0.03, pm_deg 1, vos_mv 0.2, slew_up_vus 0, slew_dn_vus 0, ts_ns 0, tr_ns 0, ring_pct 0, min_vdsm_mv 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall, or by the surrogate's error at the candidates where that was larger, and searched again, skipping the designs SPICE had checked.
   Total: 2471 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | isup_ua | gain_db | cmrr_db | psrr_db | gbw_mhz | pm_deg | vos_mv | slew_up_vus | slew_dn_vus | ts_ns | tr_ns | ring_pct | min_vdsm_mv |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 573.6 → 574 | 318.6 → 318.9 ✓ | 54.25 → 53.71 ✗ | 87.28 → 85.57 ✓ | 64.24 → 64.31 ✓ | 117.8 → 120.5 ✓ | 58.93 → 63.18 ✓ | 0.3861 → 0.4205 ✓ | – → 71.13 ✓ | – → 51.73 ✓ | – → 5.52 ✓ | – → 1.898 ✓ | – → 0.0001539 ✓ | – → 61.44 ✓ |
| 0 | 1 | 549 → 548.8 | 305 → 304.9 ✓ | 53.94 → 53.73 ✗ | 82.85 → 81.83 ✓ | 64.91 → 65.18 ✓ | 114.6 → 117.3 ✓ | 59.36 → 63.33 ✓ | 0.3822 → 0.4017 ✓ | – → 63.76 ✓ | – → 46.61 ✓ | – → 5.671 ✓ | – → 1.987 ✓ | – → 0.0002186 ✓ | – → 61.26 ✓ |
| 0 | 2 | 543.8 → 543.8 | 302.1 → 302.1 ✓ | 54.04 → 53.94 ✗ | 77.88 → 80.17 ✓ | 66.2 → 65.78 ✓ | 113.7 → 116.6 ✓ | 59.03 → 63.22 ✓ | 0.4545 → 0.3922 ✓ | – → 60.67 ✓ | – → 43.79 ✗ | – → 5.705 ✓ | – → 1.999 ✓ | – → 6.462e-05 ✓ | – → 53.57 ✓ |
| 0 | 3 | 543.4 → 543.2 | 301.9 → 301.8 ✓ | 54.69 → 54.26 ✓ | 80.97 → 80.19 ✓ | 65.14 → 65.31 ✓ | 114.4 → 117 ✓ | 57.9 → 61.71 ✓ | 0.3847 → 0.4029 ✓ | – → 64.21 ✓ | – → 46.14 ✓ | – → 5.922 ✓ | – → 1.978 ✓ | – → 0.0005453 ✓ | – → 59 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isup_ua | 301.778 |
| power_uw | 543.201 |
| vos_mv | 0.40292 |
| gain_db | 54.2648 |
| gbw_mhz | 116.976 |
| pm_deg | 61.7111 |
| cmrr_db | 80.1857 |
| psrr_db | 65.3063 |
| slew_up_vus | 64.2096 |
| slew_dn_vus | 46.1443 |
| ring_pct | 0.000545219 |
| ts_ns | 5.92184 |
| tr_ns | 1.97765 |
| swing_vpp | 0 |
| min_vov_mv | -6.32102 |
| min_vdsm_mv | 58.9987 |

![diso_opamp_AC.png](plots/diso_opamp_AC.png)

## Files

| file | holds |
| --- | --- |
| `foldcasc_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
