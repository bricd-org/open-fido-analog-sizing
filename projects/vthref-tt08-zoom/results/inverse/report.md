# Inverse design — vthref-tt08-zoom

Generated 2026-12-12 19:06 by `asz inverse vthref-tt08-zoom`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising area_um2: 339.2 (surrogate 339.2). Sized schematic: [`vthref_tt08_sized.sch`](vthref_tt08_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

startup_us: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| isink_ua | ≥ 9 ≤ 11 | ≥ 9.027 ≤ 10.97 | 9.062 | 9.068 | 9.068 | ✓ |
| isource_ua | ≥ 9 ≤ 11 | ≥ 9.027 ≤ 10.97 | 9.187 | 9.193 | 9.193 | ✓ |
| isink_pp_ua | ≤ 0.21 | ≤ 0.194 | 0.1909 | 0.1903 | 0.1903 | ✓ |
| isource_pp_ua | ≤ 0.21 | ≤ 0.1938 | 0.1875 | 0.2003 | 0.2003 | ✓ |
| isink_line_pct_per_v | ≤ 1.3 | ≤ 1.24 | 1.192 | 1.196 | 1.196 | ✓ |
| startup_us | ≤ 20000 | ≤ 2e+04 | – | 8.004 | 8.004 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| mir.gm_id | 3.008 S/A |
| fb.id_w | 7.712 µA/µm |
| vth.gm_id | 21.93 S/A |
| casc.id_w | 2.068 µA/µm |
| sink.gm_id | 11.38 S/A |
| src.gm_id | 6.347 S/A |
| mir.L | 7 µm |
| fb.L | 0.6 µm |
| vth.L | 0.5 µm |
| casc.L | 0.8 µm |
| sink.L | 0.7 µm |
| src.L | 2 µm |
| R_ref | 62.42 kΩ |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MMIR1L | 10.45 | 7 | 3.01 | 9.08 | 0.861 |
| MMIR1R | 10.45 | 7 | 3.01 | 9.09 | 0.961 |
| MSIT | 10.45 | 7 | 3.01 | 9.06 | 0.696 |
| MFB | 1.178 | 0.6 | 7.73 | 9.09 | 0.850 |
| MVTH | 42.01 | 0.5 | 21.9 | 9.08 | 1.683 |
| MSUL | 20 | 2 | 0.139 | 7.5 | -14.351 |
| MMCB1 | 4.383 | 0.8 | 12.2 | 9.06 | 1.015 |
| MMCB2 | 4.383 | 0.8 | 12.1 | 9.06 | 0.726 |
| MMCB3 | 4.383 | 0.8 | 12.3 | 9.06 | 1.080 |
| MMB1 | 1.934 | 0.7 | 11.4 | 9.06 | 0.585 |
| MMB2 | 1.934 | 0.7 | 11.4 | 9.06 | 0.583 |
| MMB3 | 1.934 | 0.7 | 11.4 | 9.06 | 0.586 |
| MSOTL | 10.88 | 2 | 6.35 | 9.06 | 0.981 |
| MSOTR | 10.88 | 2 | 6.33 | 9.19 | 1.334 |

Bias source `RREF1` = 62424.1

## 3 · How it was found

1. **Screen** — 5000 designs from a Latin hypercube over the design space, on the surrogate: 15901 realisable over the whole search, 973 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 12636 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | isink_ua 0.003, isource_ua 0.003, isink_pp_ua 0.076, isource_pp_ua 0.077, isink_line_pct_per_v 0.06, startup_us 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall, or by the surrogate's error at the candidates where that was larger, and searched again, skipping the designs SPICE had checked.
   Total: 2515 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | area_um2 (surrogate → SPICE) | isink_ua | isource_ua | isink_pp_ua | isource_pp_ua | isink_line_pct_per_v | startup_us |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 339.2 → 339.2 | 9.062 → 9.068 ✓ | 9.187 → 9.193 ✓ | 0.1909 → 0.1903 ✓ | 0.1875 → 0.2003 ✓ | 1.192 → 1.196 ✓ | – → 8.004 ✓ |
| 0 | 1 | 339.6 → 339.6 | 9.072 → 9.079 ✓ | 9.186 → 9.192 ✓ | 0.1937 → 0.1934 ✓ | 0.1844 → 0.1969 ✓ | 1.191 → 1.195 ✓ | – → 7.922 ✓ |
| 0 | 2 | 340 → 340 | 9.122 → 9.128 ✓ | 9.236 → 9.242 ✓ | 0.189 → 0.1886 ✓ | 0.1899 → 0.2023 ✓ | 1.177 → 1.181 ✓ | – → 7.845 ✓ |
| 0 | 3 | 342.9 → 342.9 | 9.065 → 9.073 ✓ | 9.183 → 9.19 ✓ | 0.1937 → 0.194 ✓ | 0.1887 → 0.1972 ✓ | 1.177 → 1.182 ✓ | – → 7.925 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isink_ua | 9.06841 |
| isource_ua | 9.19305 |
| isup_ua | 53.0073 |
| isink_line_pct_per_v | 1.19586 |
| isink_pp_ua | 0.190326 |
| isource_pp_ua | 0.200297 |
| startup_us | 8.00366 |

## Files

| file | holds |
| --- | --- |
| `vthref_tt08_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
