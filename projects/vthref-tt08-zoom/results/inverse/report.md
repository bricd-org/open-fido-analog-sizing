# Inverse design — vthref-tt08-zoom

Generated 2026-12-07 22:23 by `asz inverse vthref-tt08-zoom`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising area_um2: 425.9 (surrogate 425.9). Sized schematic: [`vthref_tt08_sized.sch`](vthref_tt08_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

startup_us: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| isink_ua | ≥ 9 ≤ 11 | ≥ 9.18 ≤ 10.78 | 9.307 | 9.316 | 9.316 | ✓ |
| isource_ua | ≥ 9 ≤ 11 | ≥ 9.18 ≤ 10.78 | 9.392 | 9.401 | 9.401 | ✓ |
| isink_pp_ua | ≤ 0.21 | ≤ 0.2016 | 0.1915 | 0.1922 | 0.1922 | ✓ |
| isource_pp_ua | ≤ 0.21 | ≤ 0.2016 | 0.1942 | 0.1987 | 0.1987 | ✓ |
| isink_line_pct_per_v | ≤ 1.3 | ≤ 1.25 | 1.21 | 1.208 | 1.208 | ✓ |
| startup_us | ≤ 20000 | ≤ 2e+04 | – | 8.03 | 8.03 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| mir.gm_id | 3.089 S/A |
| fb.id_w | 2.835 µA/µm |
| vth.gm_id | 21.96 S/A |
| casc.id_w | 2.131 µA/µm |
| sink.gm_id | 11.75 S/A |
| src.gm_id | 6.557 S/A |
| mir.L | 7 µm |
| fb.L | 0.6 µm |
| vth.L | 0.5 µm |
| casc.L | 1 µm |
| sink.L | 0.8 µm |
| src.L | 3 µm |
| R_ref | 60.75 kΩ |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MMIR1L | 11.26 | 7 | 3.09 | 9.34 | 0.983 |
| MMIR1R | 11.26 | 7 | 3.09 | 9.34 | 0.963 |
| MSIT | 11.26 | 7 | 3.09 | 9.31 | 0.683 |
| MFB | 3.293 | 0.6 | 12.3 | 9.34 | 0.961 |
| MVTH | 43.9 | 0.5 | 22 | 9.34 | 1.579 |
| MSUL | 20 | 2 | 0.177 | 7.5 | -11.271 |
| MMCB1 | 4.368 | 1 | 9.86 | 9.31 | 1.022 |
| MMCB2 | 4.368 | 1 | 9.83 | 9.31 | 0.702 |
| MMCB3 | 4.368 | 1 | 9.87 | 9.31 | 1.054 |
| MMB1 | 2.447 | 0.8 | 11.7 | 9.31 | 0.575 |
| MMB2 | 2.447 | 0.8 | 11.7 | 9.31 | 0.574 |
| MMB3 | 2.447 | 0.8 | 11.7 | 9.31 | 0.576 |
| MSOTL | 17.76 | 3 | 6.56 | 9.31 | 0.993 |
| MSOTR | 17.76 | 3 | 6.55 | 9.39 | 1.344 |

Bias source `RREF1` = 60746.8

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 8303 realisable over the whole search, 44 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 6396 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 3 | isink_ua 0.02, isource_ua 0.02, isink_pp_ua 0.04, isource_pp_ua 0.04, isink_line_pct_per_v 0.05, startup_us 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 1413 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | area_um2 (surrogate → SPICE) | isink_ua | isource_ua | isink_pp_ua | isource_pp_ua | isink_line_pct_per_v | startup_us |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 425.9 → 425.9 | 9.307 → 9.316 ✓ | 9.392 → 9.401 ✓ | 0.1915 → 0.1922 ✓ | 0.1942 → 0.1987 ✓ | 1.21 → 1.208 ✓ | – → 8.03 ✓ |
| 0 | 1 | 494.7 → 494.7 | 9.318 → 9.326 ✓ | 9.409 → 9.418 ✓ | 0.1887 → 0.1892 ✓ | 0.1926 → 0.2007 ✓ | 1.217 → 1.218 ✓ | – → 7.926 ✓ |
| 0 | 2 | 544.2 → 544.2 | 9.531 → 9.54 ✓ | 9.636 → 9.645 ✓ | 0.1938 → 0.1944 ✓ | 0.1991 → 0.2074 ✓ | 1.151 → 1.153 ✓ | – → 7.625 ✓ |
| 0 | 3 | 576.4 → 576.4 | 9.632 → 9.642 ✓ | 9.744 → 9.754 ✓ | 0.1998 → 0.2007 ✓ | 0.1978 → 0.2104 ✗ | 1.2 → 1.202 ✓ | – → 7.602 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isink_ua | 9.31594 |
| isource_ua | 9.40075 |
| isup_ua | 54.2172 |
| isink_line_pct_per_v | 1.20813 |
| isink_pp_ua | 0.192199 |
| isource_pp_ua | 0.198674 |
| startup_us | 8.02993 |

## Files

| file | holds |
| --- | --- |
| `vthref_tt08_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
