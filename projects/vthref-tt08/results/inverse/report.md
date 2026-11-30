# Inverse design — vthref-tt08

Generated 2026-11-29 21:03 by `asz inverse vthref-tt08`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising area_um2: 760.7 (surrogate 760.7). Sized schematic: [`vthref_tt08_sized.sch`](vthref_tt08_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

startup_us: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| isink_ua | ≥ 9 ≤ 11 | ≥ 9.18 ≤ 10.78 | 9.288 | 9.299 | 9.299 | ✓ |
| isource_ua | ≥ 9 ≤ 11 | ≥ 9.18 ≤ 10.78 | 9.297 | 9.309 | 9.309 | ✓ |
| isink_pp_ua | ≤ 0.21 | ≤ 0.2016 | 0.2005 | 0.1941 | 0.1941 | ✓ |
| isource_pp_ua | ≤ 0.21 | ≤ 0.2016 | 0.1927 | 0.2014 | 0.2014 | ✓ |
| isink_line_pct_per_v | ≤ 1.3 | ≤ 1.25 | 1.218 | 1.211 | 1.211 | ✓ |
| startup_us | ≤ 20000 | ≤ 2e+04 | – | 8.084 | 8.084 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| mir.gm_id | 2.623 S/A |
| fb.gm_id | 15.28 S/A |
| vth.gm_id | 21.33 S/A |
| casc.gm_id | 8.399 S/A |
| sink.gm_id | 6.886 S/A |
| src.gm_id | 3.213 S/A |
| mir.L | 7 µm |
| fb.L | 2 µm |
| vth.L | 3 µm |
| casc.L | 1.5 µm |
| sink.L | 5 µm |
| src.L | 4 µm |
| R_ref | 58.92 kΩ |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MMIR1L | 8.363 | 7 | 2.62 | 9.33 | 0.931 |
| MMIR1R | 8.363 | 7 | 2.62 | 9.33 | 0.952 |
| MSIT | 8.363 | 7 | 2.63 | 9.29 | 0.434 |
| MFB | 40.55 | 2 | 15.3 | 9.33 | 0.907 |
| MVTH | 105.3 | 3 | 21.3 | 9.33 | 1.513 |
| MSUL | 20 | 2 | 0.208 | 7.5 | -9.585 |
| MMCB1 | 4.979 | 1.5 | 8.4 | 9.29 | 1.050 |
| MMCB2 | 4.979 | 1.5 | 8.36 | 9.29 | 0.596 |
| MMCB3 | 4.979 | 1.5 | 8.37 | 9.29 | 0.664 |
| MMB1 | 4.885 | 5 | 6.89 | 9.29 | 0.526 |
| MMB2 | 4.885 | 5 | 6.89 | 9.29 | 0.524 |
| MMB3 | 4.885 | 5 | 6.89 | 9.29 | 0.524 |
| MSOTL | 6.568 | 4 | 3.21 | 9.29 | 0.960 |
| MSOTR | 6.568 | 4 | 3.21 | 9.3 | 1.027 |

Bias source `RREF1` = 58916.1

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 7497 realisable over the whole search, 81 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 6396 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 1 | isink_ua 0.02, isource_ua 0.02, isink_pp_ua 0.04, isource_pp_ua 0.04, isink_line_pct_per_v 0.05, startup_us 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 1356 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | area_um2 (surrogate → SPICE) | isink_ua | isource_ua | isink_pp_ua | isource_pp_ua | isink_line_pct_per_v | startup_us |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 698.1 → nan | 9.234 → nan ✗ | 9.244 → nan ✗ | 0.195 → nan ✗ | 0.1963 → nan ✗ | 1.239 → nan ✗ | – → nan ✗ |
| 0 | 1 | 716.3 → nan | 9.212 → nan ✗ | 9.207 → nan ✗ | 0.1917 → nan ✗ | 0.1948 → nan ✗ | 1.219 → nan ✗ | – → nan ✗ |
| 0 | 2 | 759 → nan | 9.201 → nan ✗ | 9.238 → nan ✗ | 0.1948 → nan ✗ | 0.2013 → nan ✗ | 1.163 → nan ✗ | – → nan ✗ |
| 0 | 3 | 760.7 → 760.7 | 9.288 → 9.299 ✓ | 9.297 → 9.309 ✓ | 0.2005 → 0.1941 ✓ | 0.1927 → 0.2014 ✓ | 1.218 → 1.211 ✓ | – → 8.084 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isink_ua | 9.29948 |
| isource_ua | 9.30914 |
| isup_ua | 54.0882 |
| isink_line_pct_per_v | 1.21054 |
| isink_pp_ua | 0.194079 |
| isource_pp_ua | 0.201387 |
| startup_us | 8.08385 |

## Files

| file | holds |
| --- | --- |
| `vthref_tt08_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
