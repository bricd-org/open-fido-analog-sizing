# Inverse design — vthref-tt08

Generated 2026-11-29 16:22 by `asz inverse vthref-tt08`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising area_um2: 510.3 (surrogate 510.3). Sized schematic: [`vthref_tt08_sized.sch`](vthref_tt08_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

startup_us: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| isink_ua | ≥ 9 ≤ 11 | ≥ 9.18 ≤ 10.78 | 9.247 | 9.252 | 9.252 | ✓ |
| isource_ua | ≥ 9 ≤ 11 | ≥ 9.18 ≤ 10.78 | 9.243 | 9.248 | 9.248 | ✓ |
| isink_pp_ua | ≤ 0.21 | ≤ 0.2016 | 0.1921 | 0.2024 | 0.2024 | ✓ |
| isource_pp_ua | ≤ 0.21 | ≤ 0.2016 | 0.1943 | 0.2057 | 0.2057 | ✓ |
| isink_line_pct_per_v | ≤ 1.3 | ≤ 1.25 | 1.198 | 1.196 | 1.196 | ✓ |
| startup_us | ≤ 20000 | ≤ 2e+04 | – | 7.96 | 7.96 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| mir.gm_id | 2.65 S/A |
| fb.gm_id | 8.511 S/A |
| vth.gm_id | 21.01 S/A |
| casc.gm_id | 10.79 S/A |
| sink.gm_id | 6.283 S/A |
| src.gm_id | 2.709 S/A |
| mir.L | 7 µm |
| fb.L | 1.5 µm |
| vth.L | 2 µm |
| casc.L | 1.5 µm |
| sink.L | 4.8 µm |
| src.L | 5 µm |
| R_ref | 60.42 kΩ |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MMIR1L | 8.482 | 7 | 2.65 | 9.28 | 0.774 |
| MMIR1R | 8.482 | 7 | 2.65 | 9.29 | 0.952 |
| MSIT | 8.482 | 7 | 2.65 | 9.25 | 0.466 |
| MFB | 5.023 | 1.5 | 8.51 | 9.29 | 0.798 |
| MVTH | 63.79 | 2 | 21 | 9.28 | 1.677 |
| MSUL | 20 | 2 | 0.14 | 7.5 | -14.291 |
| MMCB1 | 8.632 | 1.5 | 10.8 | 9.25 | 1.049 |
| MMCB2 | 8.632 | 1.5 | 10.8 | 9.25 | 0.619 |
| MMCB3 | 8.632 | 1.5 | 10.7 | 9.25 | 0.581 |
| MMB1 | 3.949 | 4.8 | 6.28 | 9.25 | 0.527 |
| MMB2 | 3.949 | 4.8 | 6.28 | 9.25 | 0.526 |
| MMB3 | 3.949 | 4.8 | 6.28 | 9.25 | 0.526 |
| MSOTL | 6.134 | 5 | 2.71 | 9.25 | 0.950 |
| MSOTR | 6.134 | 5 | 2.71 | 9.24 | 0.912 |

Bias source `RREF1` = 60417.7

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 7875 realisable over the whole search, 60 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 6396 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 3 | isink_ua 0.02, isource_ua 0.02, isink_pp_ua 0.04, isource_pp_ua 0.04, isink_line_pct_per_v 0.05, startup_us 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 1134 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | area_um2 (surrogate → SPICE) | isink_ua | isource_ua | isink_pp_ua | isource_pp_ua | isink_line_pct_per_v | startup_us |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 510.3 → 510.3 | 9.247 → 9.252 ✓ | 9.243 → 9.248 ✓ | 0.1921 → 0.2024 ✓ | 0.1943 → 0.2057 ✓ | 1.198 → 1.196 ✓ | – → 7.96 ✓ |
| 0 | 1 | 544 → 544 | 9.513 → 9.518 ✓ | 9.516 → 9.522 ✓ | 0.2005 → 0.2056 ✓ | 0.2011 → 0.2107 ✗ | 1.171 → 1.17 ✓ | – → 8.242 ✓ |
| 0 | 2 | 553.1 → 553.1 | 9.39 → 9.395 ✓ | 9.385 → 9.39 ✓ | 0.2005 → 0.2014 ✓ | 0.1998 → 0.2046 ✓ | 1.194 → 1.192 ✓ | – → 7.764 ✓ |
| 0 | 3 | 566.3 → 566.3 | 9.278 → 9.283 ✓ | 9.276 → 9.281 ✓ | 0.1941 → 0.2026 ✓ | 0.1981 → 0.2066 ✓ | 1.245 → 1.245 ✓ | – → 7.925 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isink_ua | 9.25189 |
| isource_ua | 9.2481 |
| isup_ua | 53.8196 |
| isink_line_pct_per_v | 1.19626 |
| isink_pp_ua | 0.20244 |
| isource_pp_ua | 0.205741 |
| startup_us | 7.96049 |

## Files

| file | holds |
| --- | --- |
| `vthref_tt08_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
