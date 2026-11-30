# Inverse design — fdota-mmwave

Generated 2026-11-30 03:32 by `asz inverse fdota-mmwave`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 139.7 (surrogate 139.1). Sized schematic: [`fdota_mmwave_sized.sch`](fdota_mmwave_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 61 | ≥ 61.5 | 63.09 | 63.26 | 63.26 | ✓ |
| gbw_mhz | ≥ 6.5 | ≥ 6.695 | 7.402 | 7.492 | 7.492 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 86.85 | 86.63 | 86.63 | ✓ |
| vnoise_nv_rthz | ≤ 160 | ≤ 152 | 120.6 | 119.1 | 119.1 | ✓ |
| vocm_v | ≥ 0.9 ≤ 1.2 | ≥ 0.905 ≤ 1.195 | 1.031 | 1.034 | 1.034 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 25.91 S/A |
| ncasc.gm_id | 18.22 S/A |
| pcasc.gm_id | 9.75 S/A |
| sink.gm_id | 19.09 S/A |
| pair.L | 0.6 µm |
| ncasc.L | 4 µm |
| pcasc.L | 3 µm |
| sink.L | 4.8 µm |
| I_B | 6.626 µA |
| K_s | 1.13  |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M41 | 150 | 4.8 | 23.7 | 6.45 | 0.616 |
| M42 | 6 | 4.8 | 8.05 | 6.45 | -0.066 |
| M43 | 54 | 4.8 | 19.5 | 6.45 | 0.341 |
| M44 | 51.74 | 4.8 | 19.1 | 6.45 | 0.039 |
| M45 | 3 | 4.8 | 6.53 | 6.56 | 0.534 |
| M46 | 12 | 4.8 | 12.8 | 6.54 | 0.250 |
| M47 | 12 | 4.8 | 12.8 | 6.54 | 0.250 |
| M48 | 16 | 0.8 | 16.6 | 2.29 | 0.851 |
| M49 | 16 | 0.8 | 13.7 | 8.5 | 0.911 |
| M50 | 12 | 4.8 | 12.7 | 6.63 | 0.530 |
| M56 | 16 | 0.8 | 13.7 | 8.54 | 1.048 |
| M57 | 16 | 0.8 | 16.6 | 2.29 | 0.851 |
| M1 | 18 | 4.8 | 3.74 | 6.55 | -0.434 |
| M5 | 54 | 4.8 | 18.5 | 8.51 | 0.432 |
| M8 | 114.9 | 0.6 | 25.9 | 7.63 | 1.063 |
| M3 | 18 | 4.8 | 7.93 | 6.45 | -0.021 |
| M2 | 18 | 4.8 | 3.73 | 6.45 | -0.437 |
| M6 | 18 | 4.8 | 3.74 | 6.56 | -0.434 |
| M4 | 18 | 4.8 | 8.33 | 6.55 | 0.512 |
| M13 | 18 | 4.8 | 8.33 | 6.56 | 0.618 |
| M7 | 51.74 | 4.8 | 19.1 | 6.74 | 0.436 |
| M10 | 58.46 | 4.8 | 19 | 7.25 | 0.029 |
| M14 | 58.46 | 4.8 | 19 | 7.25 | 0.029 |
| M11 | 35.7 | 4 | 18.2 | 7.25 | 0.791 |
| M16 | 35.7 | 4 | 18.2 | 7.25 | 0.791 |
| M12 | 17.92 | 3 | 9.75 | 7.25 | 0.442 |
| M17 | 17.92 | 3 | 9.75 | 7.25 | 0.442 |
| M15 | 36 | 4.8 | 3.83 | 14.9 | -0.403 |
| M18 | 36 | 4.8 | 3.83 | 14.9 | -0.403 |
| M19 | 54 | 4.8 | 18.4 | 8.54 | 0.497 |
| M20 | 4 | 0.8 | 18.2 | 4.25 | 0.227 |
| M21 | 4 | 0.8 | 20.6 | 2.29 | 0.325 |
| M22 | 4 | 0.8 | 18.2 | 4.25 | 0.227 |
| M23 | 4 | 0.8 | 20.6 | 2.29 | 0.325 |
| M9 | 114.9 | 0.6 | 25.9 | 7.63 | 1.063 |
| M26 | 12 | 4.8 | 12.8 | 6.55 | 0.281 |
| M27 | 168 | 4.8 | 23.1 | 6.55 | 0.422 |

Bias source `IB` = 6.62601e-06

Bias source `VOCM` = 1

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 2118 realisable over the whole search, 95 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 4920 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, vnoise_nv_rthz 0.05, vocm_v 0.005 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 2052 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | vnoise_nv_rthz | vocm_v |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 139.1 → 139.7 | 63.09 → 63.26 ✓ | 7.402 → 7.492 ✓ | 86.85 → 86.63 ✓ | 120.6 → 119.1 ✓ | 1.031 → 1.034 ✓ |
| 0 | 1 | 143 → 143.4 | 63.78 → 63.82 ✓ | 7.622 → 7.683 ✓ | 85.33 → 85.41 ✓ | 127.9 → 126.2 ✓ | 1.023 → 1.025 ✓ |
| 0 | 2 | 143.5 → 144 | 63.43 → 63.47 ✓ | 7.502 → 7.542 ✓ | 89.2 → 88.83 ✓ | 125.9 → 124.4 ✓ | 1.019 → 1.021 ✓ |
| 0 | 3 | 145.3 → 145.5 | 63.96 → 63.94 ✓ | 7.891 → 7.77 ✓ | 96.83 → 95.4 ✓ | 124.9 → 124.6 ✓ | 1.031 → 1.032 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isup_ua | 77.6079 |
| power_uw | 139.694 |
| vocm_v | 1.03415 |
| gain_db | 63.2559 |
| gbw_mhz | 7.49246 |
| pm_deg | 86.6319 |
| vnoise_nv_rthz | 119.109 |
| vnoise_rms_uv_rms | 757.644 |

![dido_fdota_AC.png](plots/dido_fdota_AC.png)

![dido_fdota_NOISE.png](plots/dido_fdota_NOISE.png)

## Files

| file | holds |
| --- | --- |
| `fdota_mmwave_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |

## Process corners

Sized at **tt** (design mode) for every spec at its **worst** corner: each spec's margin applies at every corner, and a candidate passes only if SPICE meets every spec at tt, ss, ff.

| spec | bound | tt SPICE | ss SPICE | ff SPICE | every corner |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 61 | 63.26 | 65.82 | 61.55 | yes |
| gbw_mhz | ≥ 6.5 | 7.492 | 8.644 | 6.78 | yes |
| pm_deg | ≥ 60 | 86.63 | 86.2 | 87.25 | yes |
| vnoise_nv_rthz | ≤ 160 | 119.1 | 101.4 | 133.4 | yes |
| vocm_v | ≥ 0.9 … ≤ 1.2 | 1.034 | 1.029 | 1.043 | yes |
