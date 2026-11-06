# Forward model — ldo

Generated 2026-11-06 00:19 by `asz forward ldo`. Topology `ldo_pmos`; testbenches `siso_ldo_OP`, `siso_ldo_REG`, `siso_ldo_LOOP`, `siso_ldo_PSRR`, `siso_ldo_TRAN`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 6 passes.** Inside tolerance on fresh points: vout_v, ignd_ua, iq_ua, dropout_err_mv, load_reg_mv_per_ma, psrr_db, lg_heavy_db, ugf_heavy_khz, pm_heavy_deg, pm_light_deg. Still outside: line_reg_mv_per_v — see [where the error is left](#7--where-the-error-is-left).

**Contents** — [1 · Workflow](#1--workflow) · [2 · Design space](#2--design-space) · [3 · Baseline](#3--baseline--the-circuit-as-drawn) · [4 · Tier 1](#4--tier-1--the-width-characterization) · [5 · Passes](#5--the-passes) · [6 · Final surrogate](#6--the-final-surrogate) · [7 · What is left](#7--where-the-error-is-left)

## 1 · Workflow

A design point — one gm/ID and one L per group of matched transistors, and the bias currents — goes through the model's levels; SPICE runs the same decks at the sizes the model chose; the difference is what calibration removes.

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":300}}}%%
flowchart TB
    subgraph PAGE[" "]
    direction TB
        P["`**design point** — gm/ID, L per group · currents`"]
        L1["`**level 0 · device** — lookup tables, shifted to each transistor's width (tier 1)`"]
        L2["`**level 1 · bias** — DC solve: widths, bias sources, node voltages`"]
        L3["`**level 2 · small signal** — every gm, gds, C, noise → AC, noise`"]
        L4["`**level 3 · metrics** — the testbenches' own measurements`"]
        L5["`**level 4 · metric calibration** (tier 2) — refitted after every pass`"]
        S["`**SPICE** — the same decks at the same sizes`"]
        E["`**error on fresh points** → stop, or another pass`"]
        P --> L1 --> L2 --> L3 --> L4 --> L5 --> E
        L2 --> S --> E
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef input fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000
    classDef work fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef cont fill:#fef3c7,stroke:#b45309,stroke-width:1.5px,color:#000000
    classDef out fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    class P input
    class L1,L2,L3,L4,L5 work
    class S cont
    class E out
```

Every pass is scored **before** its points are used for fitting, on three versions of the model at the same sizes, so each layer's contribution shows separately:

| version | what it is |
| --- | --- |
| **bare tables** | the lookup tables as swept (W = 5 µm) |
| **+ widths** | + tier 1: each transistor's measured VGS shift, gds and capacitance factors at its own W, L, VDS, VSB |
| **surrogate** | + tier 2: the per-metric residual model fitted after the previous pass |

## 2 · Design space

| group | devices | gm/ID [S/A] | L [µm] |
| --- | --- | --- | --- |
| pair | M1, M2 | 12 – 20 | 0.4 – 2 |
| load | M3, M4 | 6 – 14 | 0.15 – 2 |
| tail | M5 | 6 – 14 | 0.3 – 3 |
| pass | MP | 5 – 14 | 0.15 – 0.5 |

- `I_tail`: 2 – 50 µA (M5's drain current, solved through V1)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| vout_v | 1.203 | 1.203 | +0.000 V |
| ignd_ua | 9.634 | 9.677 | -0.449 % |
| iq_ua | 9.667 | 9.709 | -0.432 % |
| dropout_err_mv | 3.679 | 4.024 | -1.725 % |
| load_reg_mv_per_ma | 1.655 | 1.626 | +0.029 mV/mA |
| line_reg_mv_per_v | 1.044 | 0.8243 | +1.100 % |
| psrr_db | 51.55 | 51.61 | -0.133 % |
| lg_heavy_db | 48 | 48 | -0.006 dB |
| ugf_heavy_khz | 343.1 | 332.2 | +3.298 % |
| pm_heavy_deg | 80.01 | 80.1 | -0.087 deg |
| pm_light_deg | 90.27 | 90.26 | +0.008 deg |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M3 | 4.857 µA | 4.878 µA | 10.14 | 9.76 | 1.0479 | 1.0466 | 1.0479 | 1.0449 |
| M1 | 4.857 µA | 4.878 µA | 16.07 | 15.80 | 0.6473 | 0.6469 | 0.4971 | 0.4958 |
| M4 | 4.777 µA | 4.800 µA | 10.17 | 9.79 | 1.0479 | 1.0467 | 0.9456 | 0.9422 |
| M2 | 4.777 µA | 4.800 µA | 16.16 | 15.89 | 0.6450 | 0.6447 | 0.5994 | 0.5986 |
| M5 | 9.634 µA | 9.677 µA | 10.13 | 9.88 | 0.7700 | 0.7694 | 0.2550 | 0.2538 |
| MP | 10007.519 µA | 10007.500 µA | 8.00 | 8.06 | 0.9456 | 0.9418 | 0.5970 | 0.5892 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge.

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor |
| --- | --- | --- | --- | --- | --- | --- |
| nfet_01v8 | 22 × 10 × 3 × 15 × 2 | -40.8 … +51.6 | 0.80 … 2.59 | 0.82 … 1.03 | 0.79 … 1.53 | 0.80 … 1.27 |
| nfet_01v8_lvt | 19 × 8 × 3 × 15 × 2 | -13.5 … +55.0 | 0.76 … 1.46 | 0.80 … 1.04 | 0.80 … 1.15 | 0.85 … 1.09 |
| pfet_01v8 | 22 × 15 × 3 × 15 × 2 | -132.9 … +44.7 | 0.39 … 4.09 | 0.87 … 1.07 | 0.01 … 13.44 | 0.89 … 1.34 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | vout_v (V) | ignd_ua (%) | iq_ua (%) | dropout_err_mv (%) | load_reg_mv_per_ma (mV/mA) | line_reg_mv_per_v (%) | psrr_db (%) | lg_heavy_db (dB) | ugf_heavy_khz (%) | pm_heavy_deg (deg) | pm_light_deg (deg) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.000**<br><sub>tables 0.003 · widths 0.000</sub> | **0.375**<br><sub>tables 16.211 · widths 0.375</sub> | **0.357**<br><sub>tables 16.646 · widths 0.357</sub> | **2.719**<br><sub>tables 108.069 · widths 2.719</sub> | **0.041**<br><sub>tables 0.257 · widths 0.041</sub> | **6.247** ✗<br><sub>tables 218.915 · widths 6.247</sub> | **1.086**<br><sub>tables 21.257 · widths 1.086</sub> | **0.402**<br><sub>tables 2.642 · widths 0.402</sub> | **3.248**<br><sub>tables 8.646 · widths 3.248</sub> | **0.581**<br><sub>tables 3.633 · widths 0.581</sub> | **0.098**<br><sub>tables 0.524 · widths 0.098</sub> |
| 1 | 30 | **0.000**<br><sub>tables 0.003 · widths 0.000</sub> | **0.349**<br><sub>tables 16.967 · widths 0.349</sub> | **0.342**<br><sub>tables 16.970 · widths 0.342</sub> | **2.381**<br><sub>tables 57.341 · widths 2.381</sub> | **0.042**<br><sub>tables 0.354 · widths 0.042</sub> | **6.313** ✗<br><sub>tables 120.314 · widths 6.313</sub> | **1.051**<br><sub>tables 11.907 · widths 0.568</sub> | **0.177**<br><sub>tables 3.036 · widths 0.370</sub> | **1.509**<br><sub>tables 10.117 · widths 3.775</sub> | **0.469**<br><sub>tables 3.450 · widths 0.476</sub> | **0.066**<br><sub>tables 0.734 · widths 0.066</sub> |
| 2 | 30 | **0.000**<br><sub>tables 0.003 · widths 0.000</sub> | **0.320**<br><sub>tables 15.022 · widths 0.390</sub> | **0.376**<br><sub>tables 15.219 · widths 0.376</sub> | **1.505**<br><sub>tables 78.329 · widths 1.505</sub> | **0.055**<br><sub>tables 0.346 · widths 0.055</sub> | **7.554** ✗<br><sub>tables 484.118 · widths 7.554</sub> | **0.768**<br><sub>tables 20.023 · widths 0.947</sub> | **0.212**<br><sub>tables 2.715 · widths 0.370</sub> | **1.901**<br><sub>tables 9.532 · widths 3.145</sub> | **0.490**<br><sub>tables 3.336 · widths 0.502</sub> | **0.064**<br><sub>tables 0.243 · widths 0.064</sub> |
| 3 | 30 | **0.000**<br><sub>tables 0.002 · widths 0.000</sub> | **0.257**<br><sub>tables 17.941 · widths 0.338</sub> | **0.271**<br><sub>tables 18.011 · widths 0.320</sub> | **1.103**<br><sub>tables 67.921 · widths 1.103</sub> | **0.048**<br><sub>tables 0.275 · widths 0.048</sub> | **8.629** ✗<br><sub>tables 96.388 · widths 9.889</sub> | **0.911**<br><sub>tables 19.498 · widths 0.984</sub> | **0.174**<br><sub>tables 2.154 · widths 0.299</sub> | **1.243**<br><sub>tables 7.482 · widths 2.188</sub> | **0.441**<br><sub>tables 3.865 · widths 0.438</sub> | **0.116**<br><sub>tables 0.270 · widths 0.050</sub> |
| 4 | 30 | **0.000**<br><sub>tables 0.003 · widths 0.000</sub> | **0.421**<br><sub>tables 16.092 · widths 0.427</sub> | **0.408**<br><sub>tables 16.183 · widths 0.402</sub> | **3.022**<br><sub>tables 214.095 · widths 3.022</sub> | **0.031**<br><sub>tables 0.210 · widths 0.031</sub> | **5.262** ✗<br><sub>tables 1076.987 · widths 5.649</sub> | **1.325**<br><sub>tables 22.431 · widths 1.325</sub> | **0.133**<br><sub>tables 2.871 · widths 0.304</sub> | **1.441**<br><sub>tables 9.006 · widths 2.485</sub> | **0.303**<br><sub>tables 3.793 · widths 0.312</sub> | **0.102**<br><sub>tables 0.138 · widths 0.028</sub> |
| 5 | 30 | **0.000**<br><sub>tables 0.003 · widths 0.000</sub> | **0.340**<br><sub>tables 16.125 · widths 0.390</sub> | **0.318**<br><sub>tables 16.855 · widths 0.384</sub> | **2.164**<br><sub>tables 196.175 · widths 2.164</sub> | **0.041**<br><sub>tables 0.269 · widths 0.041</sub> | **6.755** ✗<br><sub>tables 543.553 · widths 8.075</sub> | **0.866**<br><sub>tables 21.992 · widths 0.866</sub> | **0.197**<br><sub>tables 3.365 · widths 0.314</sub> | **1.704**<br><sub>tables 8.970 · widths 3.199</sub> | **0.249**<br><sub>tables 3.213 · widths 0.460</sub> | **0.064**<br><sub>tables 0.505 · widths 0.064</sub> |
| tolerance | | 0.003 | 3.000 | 3.000 | 5.000 | 0.100 | 5.000 | 2.000 | 1.000 | 5.000 | 2.000 | 2.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 180 candidates, 119 were realisable; rejected — width out of range: 33, M5 not saturated: 23, no DC solution on a testbench: 5.
2. **Simulate.** 60 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.003 | 0.000 | **0.000** ✓ | 0.000 | 0.000 | 0.003 |
   | ignd_ua (%) | 16.211 | 0.375 | **0.375** ✓ | -0.077 | 0.836 | 3.000 |
   | iq_ua (%) | 16.646 | 0.357 | **0.357** ✓ | -0.069 | 0.815 | 3.000 |
   | dropout_err_mv (%) | 108.069 | 2.719 | **2.719** ✓ | -0.057 | 6.578 | 5.000 |
   | load_reg_mv_per_ma (mV/mA) | 0.257 | 0.041 | **0.041** ✓ | 0.009 | 0.081 | 0.100 |
   | line_reg_mv_per_v (%) | 218.915 | 6.247 | **6.247** ✗ | 1.192 | 13.714 | 5.000 |
   | psrr_db (%) | 21.257 | 1.086 | **1.086** ✓ | -0.165 | 1.716 | 2.000 |
   | lg_heavy_db (dB) | 2.642 | 0.402 | **0.402** ✓ | -0.110 | 0.546 | 1.000 |
   | ugf_heavy_khz (%) | 8.646 | 3.248 | **3.248** ✓ | 0.750 | 5.516 | 5.000 |
   | pm_heavy_deg (deg) | 3.633 | 0.581 | **0.581** ✓ | 0.032 | 0.862 | 2.000 |
   | pm_light_deg (deg) | 0.524 | 0.098 | **0.098** ✓ | -0.016 | 0.453 | 2.000 |

4. **Refit tier 2** on all 60 SPICE points so far — the form cross-validation chose: `vout_v` none, `ignd_ua` none, `iq_ua` none, `dropout_err_mv` none, `load_reg_mv_per_ma` none, `line_reg_mv_per_v` none, `psrr_db` linear, `lg_heavy_db` linear, `ugf_heavy_khz` linear, `pm_heavy_deg` linear, `pm_light_deg` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pass.gm_id | pair.L | load.L | tail.L | pass.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 48 | 20 | 12.9 | 6.17 | 5.67 | 1 | 2 | 2 | 0.15 | 2.63 µ | line_reg_mv_per_v | +13.714 % |
   | 5 | 12.7 | 13.2 | 11.6 | 10.7 | 0.5 | 2 | 0.6 | 0.2 | 5.38 µ | line_reg_mv_per_v | +12.003 % |
   | 32 | 19.8 | 11.6 | 7.73 | 8.96 | 0.9 | 0.5 | 0.8 | 0.15 | 21.1 µ | line_reg_mv_per_v | +11.219 % |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 0. Of 90 candidates, 65 were realisable; rejected — width out of range: 15, M5 not saturated: 10.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.003 | 0.000 | **0.000** ✓ | 0.000 | 0.000 | 0.003 |
   | ignd_ua (%) | 16.967 | 0.349 | **0.349** ✓ | -0.123 | 0.554 | 3.000 |
   | iq_ua (%) | 16.970 | 0.342 | **0.342** ✓ | -0.114 | 0.521 | 3.000 |
   | dropout_err_mv (%) | 57.341 | 2.381 | **2.381** ✓ | -0.226 | 3.951 | 5.000 |
   | load_reg_mv_per_ma (mV/mA) | 0.354 | 0.042 | **0.042** ✓ | 0.003 | 0.073 | 0.100 |
   | line_reg_mv_per_v (%) | 120.314 | 6.313 | **6.313** ✗ | 1.466 | 14.215 | 5.000 |
   | psrr_db (%) | 11.907 | 0.568 | **1.051** ✓ | -0.057 | 1.242 | 2.000 |
   | lg_heavy_db (dB) | 3.036 | 0.370 | **0.177** ✓ | -0.007 | 0.263 | 1.000 |
   | ugf_heavy_khz (%) | 10.117 | 3.775 | **1.509** ✓ | 0.228 | 4.200 | 5.000 |
   | pm_heavy_deg (deg) | 3.450 | 0.476 | **0.469** ✓ | -0.003 | 1.138 | 2.000 |
   | pm_light_deg (deg) | 0.734 | 0.066 | **0.066** ✓ | -0.051 | 1.499 | 2.000 |

4. **Refit tier 2** on all 90 SPICE points so far — the form cross-validation chose: `vout_v` none, `ignd_ua` offset, `iq_ua` none, `dropout_err_mv` none, `load_reg_mv_per_ma` none, `line_reg_mv_per_v` none, `psrr_db` linear, `lg_heavy_db` linear, `ugf_heavy_khz` linear, `pm_heavy_deg` linear, `pm_light_deg` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pass.gm_id | pair.L | load.L | tail.L | pass.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 11 | 13.4 | 12 | 11.4 | 12.2 | 0.5 | 0.3 | 0.8 | 0.5 | 9.13 µ | line_reg_mv_per_v | +14.215 % |
   | 15 | 14.5 | 13 | 9.14 | 10.7 | 0.6 | 0.5 | 2 | 0.3 | 5.51 µ | line_reg_mv_per_v | +6.727 % |
   | 27 | 18.5 | 10.5 | 11.1 | 8.32 | 0.7 | 1 | 0.4 | 0.19 | 11.1 µ | line_reg_mv_per_v | +6.394 % |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 1. Of 90 candidates, 57 were realisable; rejected — width out of range: 20, M5 not saturated: 12, no DC solution on a testbench: 1.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.003 | 0.000 | **0.000** ✓ | 0.000 | 0.001 | 0.003 |
   | ignd_ua (%) | 15.022 | 0.390 | **0.320** ✓ | -0.019 | 0.820 | 3.000 |
   | iq_ua (%) | 15.219 | 0.376 | **0.376** ✓ | -0.104 | 0.838 | 3.000 |
   | dropout_err_mv (%) | 78.329 | 1.505 | **1.505** ✓ | -0.222 | 2.574 | 5.000 |
   | load_reg_mv_per_ma (mV/mA) | 0.346 | 0.055 | **0.055** ✓ | 0.011 | 0.075 | 0.100 |
   | line_reg_mv_per_v (%) | 484.118 | 7.554 | **7.554** ✗ | 2.634 | 17.110 | 5.000 |
   | psrr_db (%) | 20.023 | 0.947 | **0.768** ✓ | -0.097 | 2.126 | 2.000 |
   | lg_heavy_db (dB) | 2.715 | 0.370 | **0.212** ✓ | -0.011 | 0.409 | 1.000 |
   | ugf_heavy_khz (%) | 9.532 | 3.145 | **1.901** ✓ | -0.062 | 4.100 | 5.000 |
   | pm_heavy_deg (deg) | 3.336 | 0.502 | **0.490** ✓ | -0.040 | 1.064 | 2.000 |
   | pm_light_deg (deg) | 0.243 | 0.064 | **0.064** ✓ | -0.009 | 0.234 | 2.000 |

4. **Refit tier 2** on all 120 SPICE points so far — the form cross-validation chose: `vout_v` none, `ignd_ua` offset, `iq_ua` offset, `dropout_err_mv` none, `load_reg_mv_per_ma` none, `line_reg_mv_per_v` offset, `psrr_db` linear, `lg_heavy_db` linear, `ugf_heavy_khz` linear, `pm_heavy_deg` linear, `pm_light_deg` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pass.gm_id | pair.L | load.L | tail.L | pass.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 15 | 13.6 | 11.5 | 12.3 | 7.78 | 2 | 1 | 1 | 0.16 | 2.72 µ | line_reg_mv_per_v | +17.110 % |
   | 0 | 17.1 | 6.45 | 10.3 | 6.89 | 0.6 | 0.4 | 0.7 | 0.19 | 7.32 µ | line_reg_mv_per_v | +8.262 % |
   | 14 | 18.9 | 13.3 | 7.73 | 10.9 | 0.6 | 1 | 0.4 | 0.4 | 12.9 µ | line_reg_mv_per_v | +8.091 % |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 2. Of 90 candidates, 61 were realisable; rejected — width out of range: 15, M5 not saturated: 12, no DC solution on a testbench: 2.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.002 | 0.000 | **0.000** ✓ | 0.000 | 0.000 | 0.003 |
   | ignd_ua (%) | 17.941 | 0.338 | **0.257** ✓ | 0.032 | 0.516 | 3.000 |
   | iq_ua (%) | 18.011 | 0.320 | **0.271** ✓ | 0.034 | 0.563 | 3.000 |
   | dropout_err_mv (%) | 67.921 | 1.103 | **1.103** ✓ | -0.016 | 2.399 | 5.000 |
   | load_reg_mv_per_ma (mV/mA) | 0.275 | 0.048 | **0.048** ✓ | 0.011 | 0.055 | 0.100 |
   | line_reg_mv_per_v (%) | 96.388 | 9.889 | **8.629** ✗ | 0.063 | 11.525 | 5.000 |
   | psrr_db (%) | 19.498 | 0.984 | **0.911** ✓ | 0.438 | 13.761 | 2.000 |
   | lg_heavy_db (dB) | 2.154 | 0.299 | **0.174** ✓ | 0.001 | 0.325 | 1.000 |
   | ugf_heavy_khz (%) | 7.482 | 2.188 | **1.243** ✓ | -0.013 | 6.419 | 5.000 |
   | pm_heavy_deg (deg) | 3.865 | 0.438 | **0.441** ✓ | -0.062 | 0.565 | 2.000 |
   | pm_light_deg (deg) | 0.270 | 0.050 | **0.116** ✓ | 0.032 | 0.246 | 2.000 |

4. **Refit tier 2** on all 150 SPICE points so far — the form cross-validation chose: `vout_v` none, `ignd_ua` offset, `iq_ua` offset, `dropout_err_mv` none, `load_reg_mv_per_ma` none, `line_reg_mv_per_v` offset, `psrr_db` none, `lg_heavy_db` linear, `ugf_heavy_khz` linear, `pm_heavy_deg` linear, `pm_light_deg` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pass.gm_id | pair.L | load.L | tail.L | pass.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 22 | 12 | 6.86 | 9.72 | 8 | 0.6 | 0.3 | 2 | 0.3 | 46.4 µ | psrr_db | +13.761 % |
   | 4 | 18.6 | 8.61 | 9.11 | 6.25 | 1 | 1 | 2 | 0.19 | 3.73 µ | line_reg_mv_per_v | -11.525 % |
   | 0 | 19.5 | 7.97 | 12.3 | 11.5 | 1 | 0.17 | 0.4 | 0.4 | 11.4 µ | line_reg_mv_per_v | +9.130 % |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 3. Of 90 candidates, 57 were realisable; rejected — width out of range: 20, M5 not saturated: 11, no DC solution on a testbench: 2.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.003 | 0.000 | **0.000** ✓ | 0.000 | 0.000 | 0.003 |
   | ignd_ua (%) | 16.092 | 0.427 | **0.421** ✓ | 0.015 | 0.587 | 3.000 |
   | iq_ua (%) | 16.183 | 0.402 | **0.408** ✓ | 0.014 | 0.578 | 3.000 |
   | dropout_err_mv (%) | 214.095 | 3.022 | **3.022** ✓ | 0.694 | 11.711 | 5.000 |
   | load_reg_mv_per_ma (mV/mA) | 0.210 | 0.031 | **0.031** ✓ | 0.008 | 0.046 | 0.100 |
   | line_reg_mv_per_v (%) | 1076.987 | 5.649 | **5.262** ✗ | -0.722 | 11.591 | 5.000 |
   | psrr_db (%) | 22.431 | 1.325 | **1.325** ✓ | -0.116 | 6.799 | 2.000 |
   | lg_heavy_db (dB) | 2.871 | 0.304 | **0.133** ✓ | -0.018 | 0.244 | 1.000 |
   | ugf_heavy_khz (%) | 9.006 | 2.485 | **1.441** ✓ | -0.087 | 3.449 | 5.000 |
   | pm_heavy_deg (deg) | 3.793 | 0.312 | **0.303** ✓ | 0.015 | 0.413 | 2.000 |
   | pm_light_deg (deg) | 0.138 | 0.028 | **0.102** ✓ | -0.000 | 0.121 | 2.000 |

4. **Refit tier 2** on all 180 SPICE points so far — the form cross-validation chose: `vout_v` none, `ignd_ua` offset, `iq_ua` offset, `dropout_err_mv` none, `load_reg_mv_per_ma` none, `line_reg_mv_per_v` offset, `psrr_db` none, `lg_heavy_db` linear, `ugf_heavy_khz` linear, `pm_heavy_deg` linear, `pm_light_deg` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pass.gm_id | pair.L | load.L | tail.L | pass.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 18 | 16.3 | 11.9 | 8.35 | 12.7 | 0.7 | 0.4 | 1 | 0.16 | 26.6 µ | psrr_db | +6.799 % |
   | 1 | 14.7 | 7.65 | 9.94 | 8.59 | 1 | 0.8 | 1 | 0.3 | 3.76 µ | dropout_err_mv | +11.711 % |
   | 21 | 19.7 | 12.5 | 11.9 | 11.3 | 0.4 | 1 | 2 | 0.18 | 8.25 µ | line_reg_mv_per_v | +6.817 % |

![Pass 4: error distributions](plots/pass-4.png)

### Pass 5

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 4. Of 90 candidates, 64 were realisable; rejected — width out of range: 17, M5 not saturated: 9.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.003 | 0.000 | **0.000** ✓ | 0.000 | 0.000 | 0.003 |
   | ignd_ua (%) | 16.125 | 0.390 | **0.340** ✓ | 0.032 | 0.393 | 3.000 |
   | iq_ua (%) | 16.855 | 0.384 | **0.318** ✓ | 0.029 | 0.386 | 3.000 |
   | dropout_err_mv (%) | 196.175 | 2.164 | **2.164** ✓ | -0.275 | 4.515 | 5.000 |
   | load_reg_mv_per_ma (mV/mA) | 0.269 | 0.041 | **0.041** ✓ | 0.003 | 0.054 | 0.100 |
   | line_reg_mv_per_v (%) | 543.553 | 8.075 | **6.755** ✗ | 0.813 | 11.348 | 5.000 |
   | psrr_db (%) | 21.992 | 0.866 | **0.866** ✓ | -0.113 | 3.051 | 2.000 |
   | lg_heavy_db (dB) | 3.365 | 0.314 | **0.197** ✓ | 0.016 | 0.273 | 1.000 |
   | ugf_heavy_khz (%) | 8.970 | 3.199 | **1.704** ✓ | 0.054 | 2.169 | 5.000 |
   | pm_heavy_deg (deg) | 3.213 | 0.460 | **0.249** ✓ | -0.003 | 0.541 | 2.000 |
   | pm_light_deg (deg) | 0.505 | 0.064 | **0.064** ✓ | -0.016 | 0.378 | 2.000 |

4. **Refit tier 2** on all 210 SPICE points so far — the form cross-validation chose: `vout_v` none, `ignd_ua` linear, `iq_ua` linear, `dropout_err_mv` none, `load_reg_mv_per_ma` linear, `line_reg_mv_per_v` offset, `psrr_db` none, `lg_heavy_db` quadratic, `ugf_heavy_khz` quadratic, `pm_heavy_deg` quadratic, `pm_light_deg` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pass.gm_id | pair.L | load.L | tail.L | pass.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 29 | 17 | 8.94 | 8.92 | 11.8 | 1 | 0.4 | 2 | 0.2 | 8.69 µ | line_reg_mv_per_v | +11.348 % |
   | 16 | 14.7 | 10.5 | 12 | 8.15 | 2 | 1 | 0.6 | 0.3 | 6.83 µ | line_reg_mv_per_v | -9.813 % |
   | 18 | 14.7 | 8.01 | 11.6 | 9.71 | 0.9 | 0.3 | 0.4 | 0.17 | 6.52 µ | line_reg_mv_per_v | +7.892 % |

![Pass 5: error distributions](plots/pass-5.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| vout_v (V) | none | 0.0001 | 0.000 | 0.000 | 0.001 | 210 |
| ignd_ua (%) | linear | 0.0022 (ln) | 0.000 | 0.315 | 0.953 | 210 |
| iq_ua (%) | linear | 0.0022 (ln) | 0.000 | 0.312 | 0.926 | 210 |
| dropout_err_mv (%) | none | 0.0110 (ln) | -0.023 | 2.248 | 11.711 | 210 |
| load_reg_mv_per_ma (mV/mA) | linear | 0.0257 | 0.000 | 0.038 | 0.088 | 210 |
| line_reg_mv_per_v (%) | offset | 0.0253 (ln) | 0.236 | 5.820 | 15.131 | 210 |
| psrr_db (%) | none | 0.0072 (ln) | -0.107 | 1.073 | 12.960 | 210 |
| lg_heavy_db (dB) | quadratic | 0.0755 | 0.000 | 0.060 | 0.190 | 210 |
| ugf_heavy_khz (%) | quadratic | 0.0086 (ln) | 0.001 | 0.663 | 2.451 | 210 |
| pm_heavy_deg (deg) | quadratic | 0.2277 | -0.000 | 0.180 | 0.666 | 210 |
| pm_light_deg (deg) | linear | 0.1154 | 0.000 | 0.099 | 1.251 | 210 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| vout_v (V) | M3.W | -0.13 | 0.000 | 0.000 | yes |
| ignd_ua (%) | M5.W | +0.46 | 0.390 | 0.340 | yes |
| iq_ua (%) | M5.W | +0.45 | 0.384 | 0.318 | yes |
| dropout_err_mv (%) | load.L | -0.23 | 2.164 | 2.164 | yes |
| load_reg_mv_per_ma (mV/mA) | pass.L | -0.20 | 0.041 | 0.041 | yes |
| line_reg_mv_per_v (%) | load.gm_id | +0.18 | 8.075 | 6.755 | no |
| psrr_db (%) | pair.gm_id | -0.12 | 0.866 | 0.866 | yes |
| lg_heavy_db (dB) | M1.W | -0.76 | 0.314 | 0.197 | yes |
| ugf_heavy_khz (%) | M1.W | -0.59 | 3.199 | 1.704 | yes |
| pm_heavy_deg (deg) | MP.W | +0.47 | 0.460 | 0.249 | yes |
| pm_light_deg (deg) | M1.W | +0.37 | 0.064 | 0.064 | yes |

![What tier 2 corrects, against the variable it follows most](plots/residuals.png)

**Reading it.** |r| above about 0.5 against a group's L or W points at the device level (tier 1 — a quantity the characterization does not yet measure, such as the transcapacitances or flicker noise per bin, or a VDS/VSB at the edge of its grid); against a gm/ID or a current it points at the circuit level (a missing element, or the operating-point solve); a weak correlation with a large spread is binning or sampling noise, which more passes average down.

## Files

| file | holds |
| --- | --- |
| `surrogate.json` | the metric calibration, the design space, tolerances, every pass's statistics and draw counts |
| `model/` | the testbench decks the model reads, `model.json`, `devices.json` (tier 1), and the characterization decks |
| `samples.csv` | every SPICE point: design variables, sizes, SPICE, and the three versions of the model |
| `baseline_curves.json` | the drawn circuit's AC and noise curves, model and SPICE |
| `plots/` | the figures above |
| `spice/` | the decks and logs of every SPICE run (git-ignored, regenerated) |
