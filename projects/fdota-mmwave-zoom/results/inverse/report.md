# Inverse design — fdota-mmwave-zoom

Generated 2026-12-10 01:01 by `asz inverse fdota-mmwave-zoom`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 104.2 (surrogate 104.3). Sized schematic: [`fdota_mmwave_sized.sch`](fdota_mmwave_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 61 | ≥ 61.5 | 64.45 | 64.51 | 64.51 | ✓ |
| gbw_mhz | ≥ 6.5 | ≥ 12.18 | 13.15 | 7.63 | 7.63 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 149.7 | 133.8 | 133.8 | ✓ |
| vnoise_nv_rthz | ≤ 160 | ≤ 152 | 104.7 | 104.7 | 104.7 | ✓ |
| vocm_v | ≥ 0.9 ≤ 1.2 | ≥ 0.905 ≤ 1.195 | 1.025 | 1.025 | 1.025 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 25 S/A |
| ncasc.gm_id | 20.69 S/A |
| pcasc.gm_id | 11.96 S/A |
| sink.gm_id | 10.94 S/A |
| pair.L | 3 µm |
| ncasc.L | 3 µm |
| pcasc.L | 3 µm |
| sink.L | 10 µm |
| I_B | 4.754 µA |
| K_s | 1.509  |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M41 | 150 | 4.8 | 24.5 | 4.52 | 0.609 |
| M42 | 6 | 4.8 | 10.1 | 4.52 | -0.025 |
| M43 | 54 | 4.8 | 20.8 | 4.52 | 0.360 |
| M44 | 12.52 | 10 | 10.9 | 4.52 | 0.058 |
| M45 | 3 | 4.8 | 7.8 | 4.72 | 0.537 |
| M46 | 12 | 4.8 | 14.4 | 4.7 | 0.278 |
| M47 | 12 | 4.8 | 14.4 | 4.7 | 0.278 |
| M48 | 16 | 0.8 | 16.9 | 1.8 | 0.839 |
| M49 | 16 | 0.8 | 14.8 | 5.8 | 0.895 |
| M50 | 12 | 4.8 | 14.4 | 4.75 | 0.523 |
| M56 | 16 | 0.8 | 14.8 | 5.83 | 1.079 |
| M57 | 16 | 0.8 | 16.9 | 1.8 | 0.839 |
| M1 | 18 | 4.8 | 4.14 | 4.72 | -0.397 |
| M5 | 54 | 4.8 | 19.8 | 5.81 | 0.437 |
| M8 | 162.2 | 3 | 25 | 5.2 | 1.065 |
| M3 | 18 | 4.8 | 8.36 | 4.52 | -0.082 |
| M2 | 18 | 4.8 | 4.11 | 4.52 | -0.405 |
| M6 | 18 | 4.8 | 4.14 | 4.72 | -0.397 |
| M4 | 18 | 4.8 | 9.56 | 4.72 | 0.507 |
| M13 | 18 | 4.8 | 9.57 | 4.72 | 0.711 |
| M7 | 12.52 | 10 | 11 | 4.59 | 0.356 |
| M10 | 18.88 | 10 | 11 | 6.79 | 0.058 |
| M14 | 18.88 | 10 | 11 | 6.79 | 0.058 |
| M11 | 48.67 | 3 | 20.7 | 6.79 | 0.687 |
| M16 | 48.67 | 3 | 20.7 | 6.79 | 0.687 |
| M12 | 29.7 | 3 | 12 | 6.79 | 0.490 |
| M17 | 29.7 | 3 | 12 | 6.79 | 0.490 |
| M15 | 36 | 4.8 | 4.35 | 12 | -0.342 |
| M18 | 36 | 4.8 | 4.35 | 12 | -0.342 |
| M19 | 54 | 4.8 | 19.8 | 5.83 | 0.485 |
| M20 | 4 | 0.8 | 19.8 | 2.9 | 0.252 |
| M21 | 4 | 0.8 | 21.3 | 1.8 | 0.332 |
| M22 | 4 | 0.8 | 19.8 | 2.9 | 0.252 |
| M23 | 4 | 0.8 | 21.3 | 1.8 | 0.332 |
| M9 | 162.2 | 3 | 25 | 5.2 | 1.065 |
| M26 | 12 | 4.8 | 14.4 | 4.72 | 0.354 |
| M27 | 168 | 4.8 | 24.1 | 4.72 | 0.421 |

Bias source `IB` = 4.75448e-06

Bias source `VOCM` = 1

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 6375 realisable over the whole search, 386 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 9960 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 0 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, vnoise_nv_rthz 0.05, vocm_v 0.005 |
   | 1 | 4 | 0 | gain_db 0.5, gbw_mhz 0.589, pm_deg 1, vnoise_nv_rthz 0.05, vocm_v 0.005 |
   | 2 | 4 | 4 | gain_db 0.5, gbw_mhz 0.874, pm_deg 1, vnoise_nv_rthz 0.05, vocm_v 0.005 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall, or by the surrogate's error at the candidates where that was larger, and searched again, skipping the designs SPICE had checked.
   Total: 4092 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | vnoise_nv_rthz | vocm_v |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 72.38 → 72.43 | 63.62 → 63.64 ✓ | 7.567 → 4.884 ✗ | 145.9 → 133 ✓ | 138.8 → 139.6 ✓ | 1.002 → 1.002 ✓ |
| 0 | 1 | 72.59 → 72.68 | 63.42 → 63.48 ✓ | 10.25 → 5.037 ✗ | 154.1 → 136 ✓ | 144.5 → 144.8 ✓ | 0.9918 → 0.9923 ✓ |
| 0 | 2 | 72.8 → 72.86 | 63.63 → 63.67 ✓ | 7.765 → 4.932 ✗ | 146.5 → 133.2 ✓ | 114.5 → 115.1 ✓ | 1.001 → 1.002 ✓ |
| 0 | 3 | 75.4 → 75.66 | 63.49 → 63.61 ✓ | 8.359 → 5.127 ✗ | 147.7 → 133.1 ✓ | 141.2 → 140.1 ✓ | 0.9946 → 0.9963 ✓ |
| 1 | 0 | 84.87 → 85.01 | 63.96 → 64.11 ✓ | 11.72 → 5.858 ✗ | 153.7 → 134.9 ✓ | 132.7 → 131.8 ✓ | 0.9996 → 1 ✓ |
| 1 | 1 | 84.89 → 85.03 | 63.92 → 64.08 ✓ | 12.11 → 5.893 ✗ | 154.4 → 135.1 ✓ | 132.1 → 131.3 ✓ | 0.9998 → 1 ✓ |
| 1 | 2 | 86.42 → 86.47 | 64.22 → 64.36 ✓ | 12.29 → 6.041 ✗ | 153.8 → 133.9 ✓ | 126.7 → 126.4 ✓ | 1.003 → 1.003 ✓ |
| 1 | 3 | 88.07 → 88.2 | 64.03 → 64.19 ✓ | 12.3 → 6.048 ✗ | 153.9 → 134.3 ✓ | 130.5 → 129.7 ✓ | 0.9974 → 0.998 ✓ |
| 2 | 0 | 104.3 → 104.2 | 64.45 → 64.51 ✓ | 13.15 → 7.63 ✓ | 149.7 → 133.8 ✓ | 104.7 → 104.7 ✓ | 1.025 → 1.025 ✓ |
| 2 | 1 | 106.4 → 106.4 | 64.84 → 64.91 ✓ | 13.51 → 7.766 ✓ | 149.9 → 133.6 ✓ | 103.9 → 103.8 ✓ | 1.028 → 1.028 ✓ |
| 2 | 2 | 106.7 → 106.6 | 64.78 → 64.85 ✓ | 12.76 → 7.679 ✓ | 148.4 → 133.2 ✓ | 102.9 → 103.2 ✓ | 1.026 → 1.025 ✓ |
| 2 | 3 | 107.8 → 107.6 | 64.61 → 64.64 ✓ | 14.43 → 7.819 ✓ | 151.6 → 134.1 ✓ | 124.6 → 125.2 ✓ | 1.02 → 1.019 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isup_ua | 57.9076 |
| power_uw | 104.234 |
| vocm_v | 1.02454 |
| gain_db | 64.5055 |
| gbw_mhz | 7.62996 |
| pm_deg | 133.768 |
| vnoise_nv_rthz | 104.705 |
| vnoise_rms_uv_rms | 155.757 |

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
| gain_db | ≥ 61 | 64.51 | 67.93 | 62.43 | yes |
| gbw_mhz | ≥ 6.5 | 7.63 | 7.928 | 7.483 | yes |
| pm_deg | ≥ 60 | 133.8 | 129.8 | 136.3 | yes |
| vnoise_nv_rthz | ≤ 160 | 104.7 | 90.6 | 114.7 | yes |
| vocm_v | ≥ 0.9 … ≤ 1.2 | 1.025 | 1.014 | 1.042 | yes |
