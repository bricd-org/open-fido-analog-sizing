# Inverse design — cs-amp

Generated 2026-11-05 12:33 by `asz inverse cs-amp`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising power_uw: 58.68 (surrogate 58.68). Sized schematic: [`cs_amp_sized.sch`](cs_amp_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| gain_db | ≥ 30 | ≥ 30.5 | 44.88 | 44.84 | 44.84 | ✓ |
| gbw_mhz | ≥ 100 | ≥ 103 | 103.1 | 100.7 | 100.7 | ✓ |
| power_uw | ≤ 360 | ≤ 352.8 | 58.68 | 58.68 | – | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| m1.gm_id | 19.97 |
| m1.L | 0.8 |
| I_bias | 32.6 µA |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| M1 | 69.55 | 0.8 | 20 | 32.6 | 0.800 |

Bias source `I0` = 3.25974e-05

## 3 · How it was found

1. **Screen** — 2000 designs from a Latin hypercube over the design space, on the surrogate: 3431 realisable over the whole search, 1120 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 1476 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 3 | gain_db 0.5, gbw_mhz 0.03, power_uw 0.02 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 24 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | power_uw (surrogate → SPICE) | gain_db | gbw_mhz | power_uw |
| ---: | ---: | --- | --- | --- | --- |
| 0 | 0 | 58.39 → 58.39 | 45.47 → 45.44 ✓ | 103 → 99.92 ✗ | 58.39 → 58.39 ✓ |
| 0 | 1 | 58.68 → 58.68 | 44.88 → 44.84 ✓ | 103.1 → 100.7 ✓ | 58.68 → 58.68 ✓ |
| 0 | 2 | 59.33 → 59.33 | 45.34 → 45.29 ✓ | 103.1 → 100.4 ✓ | 59.33 → 59.33 ✓ |
| 0 | 3 | 59.37 → 59.37 | 43.53 → 43.47 ✓ | 103.7 → 102.3 ✓ | 59.37 → 59.37 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| gain_db | 44.8426 |
| gbw_mhz | 100.71 |
| pm_deg | 84.893 |

![siso_amp_AC.png](plots/siso_amp_AC.png)

## Files

| file | holds |
| --- | --- |
| `cs_amp_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
