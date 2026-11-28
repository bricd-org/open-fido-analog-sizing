# Inverse design — vthref-tt08

Generated 2026-11-28 03:05 by `asz inverse vthref-tt08`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Not every spec met in SPICE**: startup_us. The closest design is below; see [how it was found](#3--how-it-was-found) for whether the specs are within this design space's reach.

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

startup_us: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| isink_ua | ≥ 9 ≤ 11 | ≥ 9.18 ≤ 10.78 | 9.221 | 9.229 | 9.229 | ✓ |
| isource_ua | ≥ 9 ≤ 11 | ≥ 9.18 ≤ 10.78 | 9.278 | 9.287 | 9.287 | ✓ |
| isink_pp_ua | ≤ 1 | ≤ 0.85 | 0.1846 | 0.1974 | 0.1974 | ✓ |
| isource_pp_ua | ≤ 1 | ≤ 0.85 | 0.2013 | 0.2144 | 0.2144 | ✓ |
| startup_us | ≤ 20000 | ≤ 2e+04 | – | – | – | ✗ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| mir.gm_id | 2.76 S/A |
| fb.gm_id | 8.177 S/A |
| vth.gm_id | 21.19 S/A |
| casc.gm_id | 8.773 S/A |
| sink.gm_id | 9.983 S/A |
| src.gm_id | 6.511 S/A |
| mir.L | 4 µm |
| fb.L | 1.2 µm |
| vth.L | 5 µm |
| casc.L | 2.5 µm |
| sink.L | 5 µm |
| src.L | 4 µm |
| R_ref | 58.52 kΩ |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MMIR1L | 4.996 | 4 | 2.76 | 9.26 | 0.820 |
| MMIR1R | 4.996 | 4 | 2.76 | 9.27 | 0.945 |
| MSIT | 4.996 | 4 | 2.76 | 9.22 | 0.589 |
| MFB | 3.612 | 1.2 | 8.18 | 9.27 | 0.845 |
| MVTH | 169.9 | 5 | 21.2 | 9.26 | 1.661 |
| MSUL | 20 | 2 | 0.145 | 7.5 | -13.759 |
| MMCB1 | 9.106 | 2.5 | 8.77 | 9.22 | 1.033 |
| MMCB2 | 9.106 | 2.5 | 8.76 | 9.22 | 0.697 |
| MMCB3 | 9.106 | 2.5 | 8.77 | 9.22 | 1.041 |
| MMB1 | 9.963 | 5 | 9.98 | 9.22 | 0.524 |
| MMB2 | 9.963 | 5 | 9.98 | 9.22 | 0.524 |
| MMB3 | 9.963 | 5 | 9.98 | 9.22 | 0.524 |
| MSOTL | 22.82 | 4 | 6.51 | 9.22 | 0.999 |
| MSOTR | 22.82 | 4 | 6.5 | 9.28 | 1.343 |

Bias source `RREF1` = 58517.4

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 7105 realisable over the whole search, 3688 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 6396 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 0 | isink_ua 0.02, isource_ua 0.02, isink_pp_ua 0.15, isource_pp_ua 0.15, startup_us 0 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 7268 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | isink_pp_ua (surrogate → SPICE) | isink_ua | isource_ua | isink_pp_ua | isource_pp_ua | startup_us |
| ---: | ---: | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 0.1846 → 0.1974 | 9.221 → 9.229 ✓ | 9.278 → 9.287 ✓ | 0.1846 → 0.1974 ✓ | 0.2013 → 0.2144 ✓ | – → nan ✗ |
| 0 | 1 | 0.1849 → 0.1985 | 9.214 → 9.224 ✓ | 9.276 → 9.285 ✓ | 0.1849 → 0.1985 ✓ | 0.1943 → 0.2082 ✓ | – → nan ✗ |
| 0 | 2 | 0.1854 → 0.1953 | 9.19 → 9.198 ✓ | 9.254 → 9.262 ✓ | 0.1854 → 0.1953 ✓ | 0.1982 → 0.2085 ✓ | – → nan ✗ |
| 0 | 3 | 0.1854 → 0.1976 | 9.197 → 9.207 ✓ | 9.266 → 9.276 ✓ | 0.1854 → 0.1976 ✓ | 0.1952 → 0.2078 ✓ | – → nan ✗ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| isink_ua | 9.2294 |
| isource_ua | 9.28687 |
| isup_ua | 53.7855 |
| isink_line_pct_per_v | 2.02983 |
| isink_pp_ua | 0.197367 |
| isource_pp_ua | 0.214394 |

## Files

| file | holds |
| --- | --- |
| `vthref_tt08_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
