# Inverse design — fdota-mmwave

Generated 2026-11-29 11:38 by `asz inverse fdota-mmwave`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 141.4 (surrogate 140.9). Sized schematic: [`fdota_mmwave_sized.sch`](fdota_mmwave_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 61 | ≥ 61.5 | 63.46 | 63.5 | 63.5 | ✓ |
| gbw_mhz | ≥ 6.5 | ≥ 6.695 | 7.332 | 7.414 | 7.414 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 86.86 | 86.66 | 86.66 | ✓ |
| vnoise_nv_rthz | ≤ 160 | ≤ 152 | 128.6 | 126.9 | 126.9 | ✓ |
| vocm_v | ≥ 0.9 ≤ 1.2 | ≥ 0.905 ≤ 1.195 | 1.024 | 1.027 | 1.027 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 25.2 S/A |
| ncasc.gm_id | 19.98 S/A |
| pcasc.gm_id | 9.814 S/A |
| sink.gm_id | 19.06 S/A |
| pair.L | 0.8 µm |
| ncasc.L | 4 µm |
| pcasc.L | 3 µm |
| sink.L | 4.8 µm |
| I_B | 6.71 µA |
| K_s | 1.184  |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M41 | 150 | 4.8 | 23.7 | 6.53 | 0.617 |
| M42 | 6 | 4.8 | 7.99 | 6.53 | -0.067 |
| M43 | 54 | 4.8 | 19.5 | 6.53 | 0.341 |
| M44 | 52.01 | 4.8 | 19.1 | 6.53 | 0.039 |
| M45 | 3 | 4.8 | 6.48 | 6.64 | 0.534 |
| M46 | 12 | 4.8 | 12.7 | 6.62 | 0.245 |
| M47 | 12 | 4.8 | 12.7 | 6.62 | 0.245 |
| M48 | 16 | 0.8 | 16.5 | 2.52 | 0.856 |
| M49 | 16 | 0.8 | 13.8 | 8.22 | 0.910 |
| M50 | 12 | 4.8 | 12.7 | 6.71 | 0.530 |
| M56 | 16 | 0.8 | 13.8 | 8.26 | 1.051 |
| M57 | 16 | 0.8 | 16.5 | 2.52 | 0.856 |
| M1 | 18 | 4.8 | 3.72 | 6.64 | -0.435 |
| M5 | 54 | 4.8 | 18.6 | 8.21 | 0.417 |
| M8 | 86.88 | 0.8 | 25.2 | 7.52 | 1.074 |
| M3 | 18 | 4.8 | 7.86 | 6.53 | -0.025 |
| M2 | 18 | 4.8 | 3.71 | 6.53 | -0.439 |
| M6 | 18 | 4.8 | 3.72 | 6.64 | -0.435 |
| M4 | 18 | 4.8 | 8.28 | 6.64 | 0.513 |
| M13 | 18 | 4.8 | 8.29 | 6.64 | 0.614 |
| M7 | 52.01 | 4.8 | 19.1 | 6.82 | 0.420 |
| M10 | 61.55 | 4.8 | 19.1 | 7.76 | 0.051 |
| M14 | 61.55 | 4.8 | 19.1 | 7.76 | 0.051 |
| M11 | 62.15 | 4 | 20 | 7.76 | 0.772 |
| M16 | 62.15 | 4 | 20 | 7.76 | 0.772 |
| M12 | 19.5 | 3 | 9.81 | 7.76 | 0.447 |
| M17 | 19.5 | 3 | 9.81 | 7.76 | 0.447 |
| M15 | 36 | 4.8 | 3.83 | 15.3 | -0.400 |
| M18 | 36 | 4.8 | 3.83 | 15.3 | -0.400 |
| M19 | 54 | 4.8 | 18.6 | 8.26 | 0.496 |
| M20 | 4 | 0.8 | 18.4 | 4.11 | 0.234 |
| M21 | 4 | 0.8 | 20.2 | 2.52 | 0.322 |
| M22 | 4 | 0.8 | 18.4 | 4.11 | 0.234 |
| M23 | 4 | 0.8 | 20.2 | 2.52 | 0.322 |
| M9 | 86.88 | 0.8 | 25.2 | 7.52 | 1.074 |
| M26 | 12 | 4.8 | 12.7 | 6.64 | 0.278 |
| M27 | 168 | 4.8 | 23.1 | 6.64 | 0.422 |

Bias source `IB` = 6.70964e-06

Bias source `VOCM` = 1

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 2455 realisable over the whole search, 134 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 4920 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, vnoise_nv_rthz 0.05, vocm_v 0.005 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 1961 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | vnoise_nv_rthz | vocm_v |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 140.9 → 141.4 | 63.46 → 63.5 ✓ | 7.332 → 7.414 ✓ | 86.86 → 86.66 ✓ | 128.6 → 126.9 ✓ | 1.024 → 1.027 ✓ |
| 0 | 1 | 141.3 → 141.7 | 64.1 → 64.08 ✓ | 7.553 → 7.549 ✓ | 90.28 → 89.85 ✓ | 131.6 → 130.8 ✓ | 1.027 → 1.029 ✓ |
| 0 | 2 | 141.7 → 142.1 | 63.88 → 63.9 ✓ | 7.397 → 7.437 ✓ | 88.69 → 88.56 ✓ | 134.4 → 133.1 ✓ | 1.024 → 1.026 ✓ |
| 0 | 3 | 146.6 → 146.9 | 63.11 → 63.12 ✓ | 7.703 → 7.701 ✓ | 89.83 → 89.46 ✓ | 127 → 126.3 ✓ | 1.001 → 1.003 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isup_ua | 78.5733 |
| power_uw | 141.432 |
| vocm_v | 1.0272 |
| gain_db | 63.5003 |
| gbw_mhz | 7.41416 |
| pm_deg | 86.6635 |
| vnoise_nv_rthz | 126.882 |
| vnoise_rms_uv_rms | 875.717 |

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
| gain_db | ≥ 61 | 63.5 | 66.12 | 61.78 | yes |
| gbw_mhz | ≥ 6.5 | 7.414 | 8.455 | 6.774 | yes |
| pm_deg | ≥ 60 | 86.66 | 86.33 | 87.12 | yes |
| vnoise_nv_rthz | ≤ 160 | 126.9 | 109.3 | 140.7 | yes |
| vocm_v | ≥ 0.9 … ≤ 1.2 | 1.027 | 1.021 | 1.037 | yes |
