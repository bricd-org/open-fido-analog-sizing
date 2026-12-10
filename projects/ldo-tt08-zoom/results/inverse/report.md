# Inverse design — ldo-tt08-zoom

Generated 2026-12-07 21:41 by `asz inverse ldo-tt08-zoom`: the specs in `project.yaml`, searched on the calibrated forward model, checked in SPICE. Method: [the inverse flow](../../../../src/analog_sizing/inverse/README.md).

> **Every spec met in SPICE.** Minimising area_um2: 61.88 (surrogate 61.88). Sized schematic: [`ldo_tt08_sized.sch`](ldo_tt08_sized.sch).

## 1 · Specs

Each spec is designed to with a margin — the forward model's tolerance for that metric, widened by any SPICE miss along the way — so the surrogate's p90 error still lands inside it.

load_tran_mv, line_tran_mv: not predicted by the forward model, so not searched — checked in SPICE only (*surrogate* —).

| metric | spec | designed to | surrogate | SPICE | confirmed | met |
| --- | --- | --- | ---: | ---: | ---: | --- |
| vout_v | ≥ 1.7 ≤ 1.9 | ≥ 1.703 ≤ 1.897 | 1.772 | 1.771 | 1.771 | ✓ |
| load_reg_mv_per_ma | ≤ 10 | ≤ 9.5 | 9.159 | 9.685 | 9.685 | ✓ |
| line_reg_mv_per_v | ≤ 20 | ≤ 19 | 6.191 | 6.431 | 6.431 | ✓ |
| psrr_db | ≥ 40 | ≥ 41 | 44.48 | 44.54 | 44.54 | ✓ |
| pm_deg | ≥ 45 | ≥ 47 | 65.97 | 65.91 | 65.91 | ✓ |
| pm_max_deg | ≥ 45 | ≥ 47 | 86.97 | 87 | 87 | ✓ |
| load_tran_mv | ≤ 50 | ≤ 50 | – | 6.39 | 6.39 | ✓ |
| line_tran_mv | ≤ 50 | ≤ 50 | – | 31.15 | 31.15 | ✓ |
| ugf_khz | ≥ 2000 | ≥ 2100 | 2104 | 2115 | 2115 | ✓ |

*SPICE*: the checked candidate on the same decks; *confirmed*: the chosen design rerun through the framework (`Design.measure`), which also wrote the sized schematic.

![Each spec: the bound, the margin, the surrogate and SPICE](plots/specs.png)

## 2 · The design

| design variable | value |
| --- | ---: |
| pair.id_w | 0.818 µA/µm |
| pload.gm_id | 6.183 S/A |
| nmir.id_w | 9.886 µA/µm |
| bias.id_w | 2.166 µA/µm |
| pass.gm_id | 10.5 S/A |
| pair.L | 0.7 µm |
| pload.L | 1 µm |
| nmir.L | 2 µm |
| bias.L | 0.5 µm |
| pass.L | 0.5 µm |
| B | 4.398  |
| K_tail | 1.498  |
| K_out | 1.042  |

| instance | W [µm] | L [µm] | gm/ID [S/A] | ID [µA] | VDS − 2/(gm/ID) [V] |
| --- | ---: | ---: | ---: | ---: | ---: |
| MMIRL1 | 2.238 | 1 | 6.18 | 4.97 | 1.540 |
| MMIRL | 2.238 | 1 | 6.18 | 4.78 | 0.947 |
| MMIRR | 2.238 | 1 | 5.95 | 5.11 | 0.945 |
| MO | 9.845 | 1 | 6 | 21.7 | 0.735 |
| MOT | 47.08 | 0.5 | 10.5 | 74.2 | 1.338 |
| MDL | 5.848 | 0.7 | 15.7 | 4.78 | 1.652 |
| MDR | 5.848 | 0.7 | 15.6 | 5.11 | 1.639 |
| MMIR1 | 4.617 | 0.5 | 13.8 | 10 | 0.740 |
| MMIR2 | 6.915 | 0.5 | 14.8 | 9.89 | 0.116 |
| MOB | 4.808 | 0.5 | 12.6 | 14.6 | 1.613 |
| MMIRL2 | 0.5023 | 2 | 2.88 | 4.97 | 0.743 |
| MMIR3 | 2.209 | 2 | 2.9 | 21.7 | 1.543 |

## 3 · How it was found

1. **Screen** — 3000 designs from a Latin hypercube over the design space, on the surrogate: 8538 realisable over the whole search, 2655 meeting every spec with its margin.
2. **Optimise** — differential evolution from the screen's best: 6396 more designs.
3. **Check in SPICE** — the best distinct designs, each round:

   | round | candidates | passed in SPICE | margins |
   | ---: | ---: | ---: | --- |
   | 0 | 4 | 4 | vout_v 0.003, load_reg_mv_per_ma 0.5, line_reg_mv_per_v 1, psrr_db 1, pm_deg 2, pm_max_deg 2, load_tran_mv 0, line_tran_mv 0, ugf_khz 0.05 |

   A round where none passed widened each missed spec's margin by SPICE's shortfall and searched again. Total: 586 s.

![The search](plots/search.png)

![What the specs cost](plots/tradeoffs.png)

## 4 · Candidates checked in SPICE

| round | # | area_um2 (surrogate → SPICE) | vout_v | load_reg_mv_per_ma | line_reg_mv_per_v | psrr_db | pm_deg | pm_max_deg | load_tran_mv | line_tran_mv | ugf_khz |
| ---: | ---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0 | 0 | 61.88 → 61.88 | 1.772 → 1.771 ✓ | 9.159 → 9.685 ✓ | 6.191 → 6.431 ✓ | 44.48 → 44.54 ✓ | 65.97 → 65.91 ✓ | 86.97 → 87 ✓ | – → 6.39 ✓ | – → 31.15 ✓ | 2104 → 2115 ✓ |
| 0 | 1 | 62.1 → 62.1 | 1.773 → 1.772 ✓ | 9.224 → 9.875 ✓ | 5.688 → 6.152 ✓ | 44.87 → 44.9 ✓ | 64.13 → 64.13 ✓ | 85.28 → 85.31 ✓ | – → 6.593 ✓ | – → 30.61 ✓ | 2104 → 2102 ✓ |
| 0 | 2 | 62.68 → 62.68 | 1.778 → 1.777 ✓ | 9.192 → 9.957 ✓ | 5.753 → 6.015 ✓ | 45.16 → 45.05 ✓ | 63.95 → 64.01 ✓ | 84.59 → 84.63 ✓ | – → 6.487 ✓ | – → 29.93 ✓ | 2157 → 2145 ✓ |
| 0 | 3 | 62.84 → 62.84 | 1.772 → 1.771 ✓ | 9.211 → 9.525 ✓ | 6.059 → 6.311 ✓ | 44.7 → 44.69 ✓ | 65.73 → 65.77 ✓ | 86.92 → 86.96 ✓ | – → 6.244 ✓ | – → 30.44 ✓ | 2157 → 2153 ✓ |

## 5 · Confirmed through the testbenches

| measurement | value |
| --- | ---: |
| vout_v | 1.77126 |
| isup_ua | 110.901 |
| load_reg_mv_per_ma | 9.68533 |
| line_reg_mv_per_v | 6.43065 |
| iq_ua | 60.8076 |
| lg_db | 68.555 |
| ugf_khz | 2115.4 |
| pm_deg | 65.9112 |
| lg_max_db | 69.0447 |
| ugf_max_khz | 2614.77 |
| pm_max_deg | 87.0042 |
| psrr_db | 44.5381 |
| vnoise_nv_rthz | 315.569 |
| vnoise_rms_uv_rms | 451.721 |
| load_tran_mv | 6.39 |
| line_tran_mv | 31.154 |

![siso_ldo_LOOP.png](plots/siso_ldo_LOOP.png)

![siso_ldo_PSRR.png](plots/siso_ldo_PSRR.png)

![siso_ldo_NOISE.png](plots/siso_ldo_NOISE.png)

## Files

| file | holds |
| --- | --- |
| `ldo_tt08_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, every spec, the search and its rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | the figures above, and the confirmed design's testbench plots |
| `spice/` | the SPICE decks and logs of the checks (git-ignored) |
