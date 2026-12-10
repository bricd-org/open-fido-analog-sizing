# Inverse design — 5t-ota-corners-zoom

Generated 2026-12-10 07:59 by `asz inverse 5t-ota-corners-zoom`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 23.59 (surrogate 23.62). Sized schematic: [`ota_5t_sized.sch`](ota_5t_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 30 | ≥ 30.5 | 39.87 | 39.86 | 39.86 | ✓ |
| gbw_mhz | ≥ 20 | ≥ 20.6 | 23.04 | 23.19 | 23.19 | ✓ |
| pm_deg | ≥ 60 | ≥ 61 | 85.02 | 83.5 | 83.5 | ✓ |
| power_uw | ≤ 1000 | ≤ 980 | 23.62 | 23.59 | 23.59 | ✓ |
| vnoise_nv_rthz | ≤ 400 | ≤ 388 | 261.2 | 260.5 | 260.5 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.gm_id | 23.03 S/A |
| load.gm_id | 9.422 S/A |
| tail.gm_id | 7.199 S/A |
| pair.L | 0.8 µm |
| load.L | 0.6 µm |
| tail.L | 10 µm |
| I_tail | 13.12 µA |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M3 | 2.935 | 0.6 | 9.42 | 6.56 | 0.922 |
| M4 | 2.935 | 0.6 | 9.42 | 6.56 | 0.922 |
| M1 | 52.64 | 0.8 | 23 | 6.56 | 0.292 |
| M2 | 52.64 | 0.8 | 23 | 6.56 | 0.292 |
| M5 | 16.05 | 10 | 7.2 | 13.1 | 0.009 |

Bias source `V1` = 0.786992

## 3 · How it was found

1. **Screen** — 2000 designs from a Latin hypercube over the design space, on the surrogate: 3528 realisable over the whole search, 1657 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 3444 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | gain_db 0.5, gbw_mhz 0.03, pm_deg 1, power_uw 0.02, vnoise_nv_rthz 0.03 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall, or by the surrogate's error at the candidates where that was larger, and searched again, skipping the designs SPICE had checked.
   Total: 97 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | pm_deg | power_uw | vnoise_nv_rthz |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 23.62 → 23.59 | 40.27 → 40.26 ✓ | 23.04 → 23.14 ✓ | 83.83 → 82.8 ✓ | 23.62 → 23.59 ✓ | 251.4 → 251.3 ✓ |
| 0 | 1 | 23.62 → 23.59 | 39.87 → 39.86 ✓ | 23.04 → 23.19 ✓ | 85.02 → 83.5 ✓ | 23.62 → 23.59 ✓ | 261.2 → 260.5 ✓ |
| 0 | 2 | 23.63 → 23.61 | 40.25 → 40.24 ✓ | 23.08 → 23.17 ✓ | 83.66 → 82.75 ✓ | 23.63 → 23.61 ✓ | 248.9 → 248.5 ✓ |
| 0 | 3 | 23.64 → 23.61 | 40.26 → 40.26 ✓ | 23.1 → 23.17 ✓ | 83.56 → 82.79 ✓ | 23.64 → 23.61 ✓ | 250.5 → 250.3 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 39.8593 |
| gbw_mhz | 23.1866 |
| pm_deg | 83.5015 |
| isup_ua | 13.1039 |
| power_uw | 23.587 |
| vout_v | 0.665822 |
| vnoise_nv_rthz | 260.536 |
| vnoise_rms_uv_rms | 687.735 |

![diso_amp_AC.png](plots/diso_amp_AC.png)

![diso_amp_NOISE.png](plots/diso_amp_NOISE.png)

## Files

| file | holds |
| --- | --- |
| `ota_5t_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |

## Process corners

Sized at **tt** (design mode) for every spec at its **worst** corner: each spec's margin applies at every corner, and a candidate passes only if SPICE meets every spec at tt, ss, ff.

| spec | bound | tt SPICE | ss SPICE | ff SPICE | every corner |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 30 | 39.86 | 40 | 39.71 | yes |
| gbw_mhz | ≥ 20 | 23.19 | 20.67 | 25.85 | yes |
| pm_deg | ≥ 60 | 83.5 | 83.52 | 83.51 | yes |
| power_uw | ≤ 1000 | 23.59 | 20.95 | 26.39 | yes |
| vnoise_nv_rthz | ≤ 400 | 260.5 | 263.6 | 257.8 | yes |
