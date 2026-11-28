# Forward model — bgr-ihp

Generated 2026-11-27 07:33 by `asz forward bgr-ihp`. Topology `bgr_ihp`; testbenches `siso_ref_OP`, `siso_ref_LINE`, `siso_ref_TEMP`, `siso_ref_PSRR`, `siso_ref_START`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 4 passes.** Inside tolerance on fresh points: vref_v, isup_ua, psrr_db, vref_pp_mv. Still outside: line_mv_per_v, tc20_uv_per_c — see [where the error is left](#7--where-the-error-is-left).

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
| **+ widths** | + tier 1: each transistor's measured VGS shift, gm, gmb, gds and capacitance factors at its own finger width, L, VDS, VSB, and the junction its shared strips save |
| **surrogate** | + tier 2: the per-metric residual model fitted after the previous pass |

## 2 · Design space

| group | devices | gm/ID [S/A] or ID/W | L [µm] |
| --- | --- | --- | --- |
| core | M2, M1 | 16 – 26 | 2 – 10 |
| src | M4, M3, M5 | 6 – 12 | 2 – 10 |
| pair | MA2, MA1 | 7 – 14 | 1.5 – 5 |
| load | MA4, MA3 | 3 – 8 | 5 – 10 |
| stage2 | MA6 | 3.5 – 8 | 5 – 10 |
| bias | MA9, MA7, MA5 | 6 – 11 | 1 – 4 |

- `K_out`: 0.4 – 1.5 (the width ratio MA7/MA9)

- `K_tail`: 0.035 – 0.14 (the width ratio MA5/MA9)

- `R_ptat`: 66 – 137 kΩ (R3's resistance)

- `R_ctat`: 55 – 114 kΩ (R1's resistance)

- `R_out`: 65 – 135 kΩ (R2's resistance)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| M1 | 4 × 1 of 1.78 | 1 × 1 (1–1 × 1–1) | 5.57 (1.3–21.9) | 4.76 × 5.57 |
| M2 | 8 × 1 of 2.62 | 2 × 1 (1–4 × 1–2) | 8.64 (2.93–19.7) | 9.14 × 8.64 |
| M3 | 8 × 1 of 1.87 | 2 × 1 (1–4 × 1–2) | 8.19 (3.01–19.9) | 8.54 × 8.19 |
| M4 | 8 × 1 of 1.87 | 2 × 1 (1–4 × 1–2) | 8.19 (3.01–19.9) | 8.54 × 8.19 |
| M5 | 8 × 1 of 2 | 2 × 1 (1–4 × 1–3) | 8.66 (3.21–21.2) | 8.54 × 8.74 |
| M6 | 1 × 1 of 1 | 1 × 1 (1–1 × 1–1) | 1 (1–1) | 1.76 × 1 |
| M7 | 1 × 1 of 1 | 1 × 1 (1–1 × 1–1) | 1 (1–1) | 1.76 × 1 |
| M8 | 1 × 1 of 0.15 | 1 × 8 (1–1 × 8–8) | 0.0187 (0.0187–0.0187) | 10.8 × 0.15 |
| M9 | 1 × 1 of 0.2 | 1 × 5 (1–1 × 5–5) | 0.04 (0.04–0.04) | 4.76 × 0.2 |
| MA1 | 1 × 2 of 3.64 | 2 × 1 (1–2 × 1–1) | 5.13 (1.28–14.3) | 5.76 × 5.13 |
| MA2 | 1 × 2 of 3.64 | 2 × 1 (1–2 × 1–1) | 5.13 (1.28–14.3) | 5.76 × 5.13 |
| MA3 | 1 × 1 of 0.72 | 1 × 3 (1–1 × 1–6) | 0.451 (0.028–5.12) | 7.76 × 1.21 |
| MA4 | 1 × 1 of 0.72 | 1 × 3 (1–1 × 1–6) | 0.451 (0.028–5.12) | 7.76 × 1.21 |
| MA5 | 1 × 1 of 5.3 | 1 × 1 (1–1 × 1–1) | 7.29 (1.36–24.6) | 2.84 × 7.29 |
| MA6 | 4 × 1 of 7.2 | 2 × 1 (1–4 × 1–2) | 12 (5.72–19.7) | 11.1 × 12.3 |
| MA7 | 8 × 1 of 9.38 | 5 × 1 (2–12 × 1–2) | 15.3 (4.53–21.3) | 13.9 × 15.3 |
| MA9 | 8 × 1 of 9.38 | 6 × 1 (4–12 × 1–2) | 15.3 (5.62–19.8) | 15.4 × 15.3 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| vref_v | 0.6011 | 0.6017 | -0.001 V |
| isup_ua | 183.3 | 183.5 | -0.127 % |
| line_mv_per_v | 3.971 | 5.005 | -1.034 mV/V |
| psrr_db | 46.42 | 46.4 | +0.026 dB |
| vref_pp_mv | 1.633 | 1.936 | -15.118 % |
| tc20_uv_per_c | 50.29 | 19.23 | +31.058  |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M1 | 5.681 µA | 5.756 µA | 11.48 | 11.34 | 0.3566 | 0.3579 | 0.3543 | 0.3556 |
| M2 | 1.452 µA | 1.470 µA | 23.92 | 23.78 | 0.2097 | 0.2109 | 0.2097 | 0.2109 |
| M3 | 5.681 µA | 5.756 µA | 8.71 | 8.87 | 0.5429 | 0.5444 | 0.8457 | 0.8444 |
| M4 | 5.681 µA | 5.756 µA | 8.71 | 8.87 | 0.5429 | 0.5444 | 0.8434 | 0.8421 |
| M5 | 6.000 µA | 6.078 µA | 8.74 | 8.88 | 0.5429 | 0.5444 | 0.5989 | 0.5983 |
| M6 | 0.086 µA | 0.087 µA | 24.22 | 24.62 | 0.3412 | 0.3456 | 0.3412 | 0.3456 |
| M7 | 0.000 µA | 0.000 µA | 0.00 | 11.45 | 0.3412 | 0.3456 | 0.0000 | 0.0000 |
| M8 | 0.086 µA | 0.087 µA | 10.01 | 9.67 | 0.3543 | 0.3556 | 0.8588 | 0.8544 |
| M9 | 0.000 µA | 0.000 µA | 30.51 | 30.39 | 0.0000 | 0.0000 | 0.8457 | 0.8444 |
| MA1 | 3.004 µA | 3.002 µA | 9.25 | 9.30 | 0.5770 | 0.5767 | 0.2431 | 0.2415 |
| MA2 | 2.977 µA | 2.974 µA | 9.42 | 9.46 | 0.5747 | 0.5744 | 0.3613 | 0.3623 |
| MA3 | 3.004 µA | 3.002 µA | 4.12 | 4.04 | 0.6882 | 0.6908 | 0.6882 | 0.6908 |
| MA4 | 2.977 µA | 2.974 µA | 4.12 | 4.05 | 0.6882 | 0.6908 | 0.5700 | 0.5699 |
| MA5 | 5.981 µA | 5.976 µA | 7.94 | 7.94 | 0.5750 | 0.5751 | 0.2687 | 0.2677 |
| MA6 | 79.878 µA | 79.886 µA | 5.05 | 5.07 | 0.5700 | 0.5699 | 0.6571 | 0.6556 |
| MA7 | 79.878 µA | 79.885 µA | 8.11 | 8.03 | 0.5750 | 0.5751 | 0.5429 | 0.5444 |
| MA9 | 80.000 µA | 79.999 µA | 8.11 | 8.03 | 0.5750 | 0.5751 | 0.5750 | 0.5751 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge. Every width is a finger's — ngspice bins a multi-finger transistor by W/nf — and the same transistor drawn as three fingers gives the share of Cdd and Css one diffusion strip carries, which a plan's shared strips save (JD, JS).

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor | JD strip share | JS strip share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| sg13_lv_nmos | 30 × 9 × 3 × 7 × 2 | -118.0 … +25.1 | 0.33 … 1.10 | 0.97 … 1.57 | 0.85 … 1.74 | 0.85 … 1.59 | 0.01 … 0.37 | 0.01 … 0.12 |
| sg13_lv_pmos | 30 × 12 × 3 × 7 × 2 | -120.2 … +300.0 | 0.40 … 1.56 | 0.79 … 1.78 | 0.33 … 2.27 | 0.40 … 2.21 | 0.01 … 0.45 | 0.01 … 0.36 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | vref_v (V) | isup_ua (%) | line_mv_per_v (mV/V) | psrr_db (dB) | vref_pp_mv (%) | tc20_uv_per_c () |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 40 | **0.003** ✗<br><sub>tables 0.035 · widths 0.003</sub> | **0.461**<br><sub>tables 1.195 · widths 0.461</sub> | **1.733** ✗<br><sub>tables 42.834 · widths 1.733</sub> | **0.904**<br><sub>tables 5.930 · widths 0.904</sub> | **9.619**<br><sub>tables 26.576 · widths 9.619</sub> | **39.203** ✗<br><sub>tables 67.776 · widths 39.203</sub> |
| 1 | 20 | **0.003** ✗<br><sub>tables 0.036 · widths 0.004</sub> | **0.316**<br><sub>tables 1.108 · widths 0.438</sub> | **1.032** ✗<br><sub>tables 13.441 · widths 1.032</sub> | **0.478**<br><sub>tables 2.544 · widths 0.478</sub> | **11.431**<br><sub>tables 25.622 · widths 11.431</sub> | **31.228** ✗<br><sub>tables 51.629 · widths 31.438</sub> |
| 2 | 20 | **0.005** ✗<br><sub>tables 0.032 · widths 0.007</sub> | **0.145**<br><sub>tables 0.869 · widths 0.366</sub> | **1.287** ✗<br><sub>tables 6.885 · widths 1.287</sub> | **0.514**<br><sub>tables 2.585 · widths 0.514</sub> | **17.435** ✗<br><sub>tables 47.425 · widths 13.820</sub> | **43.623** ✗<br><sub>tables 46.556 · widths 35.266</sub> |
| 3 | 20 | **0.002**<br><sub>tables 0.046 · widths 0.003</sub> | **0.482**<br><sub>tables 1.408 · widths 0.700</sub> | **2.413** ✗<br><sub>tables 4.112 · widths 2.413</sub> | **0.178**<br><sub>tables 3.250 · widths 0.178</sub> | **12.172**<br><sub>tables 34.212 · widths 12.172</sub> | **39.152** ✗<br><sub>tables 64.687 · widths 40.486</sub> |
| tolerance | | 0.002 | 3.000 | 0.500 | 1.000 | 15.000 | 5.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 40 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 240 candidates, 65 were realisable; rejected — MA5 not saturated: 102, MA4 not saturated: 26, M5 not saturated: 17, MA1 not saturated: 14, width out of range: 11, MA2 not saturated: 5.
2. **Simulate.** 40 points × 4 testbenches in SPICE. **0 did not converge in SPICE and 6 settled on a bias far from the circuit's** (a probed transistor's current more than 3× off) — excluded from scoring and fitting; SPICE's numbers there are not the circuit's.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.035 | 0.003 | **0.003** ✗ | -0.002 | 0.008 | 0.002 |
   | isup_ua (%) | 1.195 | 0.461 | **0.461** ✓ | -0.247 | 1.057 | 3.000 |
   | line_mv_per_v (mV/V) | 42.834 | 1.733 | **1.733** ✗ | -47.828 | 1623.142 | 0.500 |
   | psrr_db (dB) | 5.930 | 0.904 | **0.904** ✓ | 0.739 | 29.979 | 1.000 |
   | vref_pp_mv (%) | 26.576 | 9.619 | **9.619** ✓ | -1.716 | 12.740 | 15.000 |
   | tc20_uv_per_c () | 67.776 | 39.203 | **39.203** ✗ | -13.277 | 71.960 | 5.000 |

4. **Refit tier 2** on all 34 SPICE points so far — the form cross-validation chose: `vref_v` offset, `isup_ua` offset, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | core.gm_id | src.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | bias.gm_id | core.L | src.L | pair.L | load.L | stage2.L | bias.L | K_out | K_tail | R_ptat | R_ctat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 2 | 22.9 | 11.8 | 7.25 | 7.86 | 4.05 | 9.69 | 5 | 2.08 | 3 | 9.75 | 5 | 1.5 | 1.2 | 0.0462 | 109 | 105 | 65.4 | line_mv_per_v | -1623.142 mV/V |
   | 6 | 19 | 8.95 | 13.5 | 5.18 | 6.63 | 9.46 | 2.08 | 3 | 5 | 5 | 7 | 2.08 | 0.751 | 0.0472 | 136 | 94.8 | 67.6 | psrr_db | +29.979 dB |
   | 5 | 20.8 | 11.7 | 8.46 | 7.88 | 3.91 | 10.9 | 9.75 | 4 | 1.95 | 7 | 7 | 2.08 | 0.549 | 0.0396 | 100 | 67.5 | 128 | tc20_uv_per_c | -71.960  |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 20 fresh points from a Latin hypercube, sized by the surrogate of pass 0. Of 120 candidates, 39 were realisable; rejected — MA5 not saturated: 50, MA4 not saturated: 9, MA1 not saturated: 9, M5 not saturated: 8, MA2 not saturated: 2, width out of range: 2, M2 not saturated: 1.
2. **Simulate.** 20 points × 4 testbenches in SPICE. **0 did not converge in SPICE and 3 settled on a bias far from the circuit's** (a probed transistor's current more than 3× off) — excluded from scoring and fitting; SPICE's numbers there are not the circuit's.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.036 | 0.004 | **0.003** ✗ | 0.000 | 0.007 | 0.002 |
   | isup_ua (%) | 1.108 | 0.438 | **0.316** ✓ | 0.077 | 1.102 | 3.000 |
   | line_mv_per_v (mV/V) | 13.441 | 1.032 | **1.032** ✗ | 0.238 | 7.086 | 0.500 |
   | psrr_db (dB) | 2.544 | 0.478 | **0.478** ✓ | 0.140 | 0.645 | 1.000 |
   | vref_pp_mv (%) | 25.622 | 11.431 | **11.431** ✓ | -3.307 | 14.013 | 15.000 |
   | tc20_uv_per_c () | 51.629 | 31.438 | **31.228** ✗ | 2.305 | 33.633 | 5.000 |

4. **Refit tier 2** on all 51 SPICE points so far — the form cross-validation chose: `vref_v` offset, `isup_ua` offset, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` offset, `tc20_uv_per_c` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | core.gm_id | src.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | bias.gm_id | core.L | src.L | pair.L | load.L | stage2.L | bias.L | K_out | K_tail | R_ptat | R_ctat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 12 | 21.6 | 9.42 | 13.5 | 6.73 | 7.37 | 8.76 | 3 | 7 | 1.95 | 7 | 7 | 1.5 | 0.82 | 0.0934 | 115 | 59.6 | 103 | line_mv_per_v | +7.086 mV/V |
   | 13 | 23.3 | 7.08 | 10.9 | 7.84 | 7.19 | 9.74 | 3.7 | 5 | 1.95 | 9.75 | 7 | 2.08 | 0.918 | 0.0449 | 101 | 59 | 102 | tc20_uv_per_c | -33.633  |
   | 3 | 20.5 | 9.23 | 13.4 | 7.21 | 4.46 | 8.16 | 5 | 7 | 1.5 | 7 | 7 | 2.08 | 1.32 | 0.0639 | 69.6 | 65 | 85.9 | tc20_uv_per_c | +31.547  |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 20 fresh points from a Latin hypercube, sized by the surrogate of pass 1. Of 120 candidates, 34 were realisable; rejected — MA5 not saturated: 50, MA4 not saturated: 14, M5 not saturated: 8, width out of range: 7, MA1 not saturated: 6, MA2 not saturated: 1.
2. **Simulate.** 20 points × 4 testbenches in SPICE. **0 did not converge in SPICE and 4 settled on a bias far from the circuit's** (a probed transistor's current more than 3× off) — excluded from scoring and fitting; SPICE's numbers there are not the circuit's.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.032 | 0.007 | **0.005** ✗ | -0.001 | 0.009 | 0.002 |
   | isup_ua (%) | 0.869 | 0.366 | **0.145** ✓ | -0.044 | 0.562 | 3.000 |
   | line_mv_per_v (mV/V) | 6.885 | 1.287 | **1.287** ✗ | -0.406 | 3.368 | 0.500 |
   | psrr_db (dB) | 2.585 | 0.514 | **0.514** ✓ | 0.110 | 0.622 | 1.000 |
   | vref_pp_mv (%) | 47.425 | 13.820 | **17.435** ✗ | 2.706 | 25.009 | 15.000 |
   | tc20_uv_per_c () | 46.556 | 35.266 | **43.623** ✗ | 12.498 | 51.243 | 5.000 |

4. **Refit tier 2** on all 67 SPICE points so far — the form cross-validation chose: `vref_v` offset, `isup_ua` offset, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | core.gm_id | src.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | bias.gm_id | core.L | src.L | pair.L | load.L | stage2.L | bias.L | K_out | K_tail | R_ptat | R_ctat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 5 | 25.2 | 9.52 | 10.9 | 5.32 | 6.2 | 9.97 | 3 | 7 | 4 | 7 | 5 | 3 | 0.937 | 0.063 | 98.4 | 111 | 83.5 | tc20_uv_per_c | +51.243  |
   | 16 | 24.3 | 11.3 | 9.58 | 5.47 | 6.77 | 7.7 | 5 | 3 | 1.95 | 9.75 | 7 | 3 | 1.26 | 0.0929 | 116 | 73.2 | 90.7 | tc20_uv_per_c | +45.480  |
   | 15 | 23.4 | 8.27 | 12.1 | 4.52 | 4.48 | 7.24 | 7 | 4 | 3 | 7 | 7 | 3 | 0.814 | 0.0557 | 68.2 | 57.7 | 95.3 | tc20_uv_per_c | +41.766  |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 20 fresh points from a Latin hypercube, sized by the surrogate of pass 2. Of 120 candidates, 35 were realisable; rejected — MA5 not saturated: 50, MA1 not saturated: 10, MA4 not saturated: 9, width out of range: 6, M5 not saturated: 4, MA2 not saturated: 4, M2 not saturated: 2.
2. **Simulate.** 20 points × 4 testbenches in SPICE. **0 did not converge in SPICE and 3 settled on a bias far from the circuit's** (a probed transistor's current more than 3× off) — excluded from scoring and fitting; SPICE's numbers there are not the circuit's.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.046 | 0.003 | **0.002** ✓ | 0.000 | 0.002 | 0.002 |
   | isup_ua (%) | 1.408 | 0.700 | **0.482** ✓ | -0.084 | 0.835 | 3.000 |
   | line_mv_per_v (mV/V) | 4.112 | 2.413 | **2.413** ✗ | -0.156 | 5.145 | 0.500 |
   | psrr_db (dB) | 3.250 | 0.178 | **0.178** ✓ | 0.089 | 0.459 | 1.000 |
   | vref_pp_mv (%) | 34.212 | 12.172 | **12.172** ✓ | -0.062 | 25.817 | 15.000 |
   | tc20_uv_per_c () | 64.687 | 40.486 | **39.152** ✗ | 6.145 | 67.875 | 5.000 |

4. **Refit tier 2** on all 84 SPICE points so far — the form cross-validation chose: `vref_v` offset, `isup_ua` offset, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | core.gm_id | src.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | bias.gm_id | core.L | src.L | pair.L | load.L | stage2.L | bias.L | K_out | K_tail | R_ptat | R_ctat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 12 | 25.8 | 7.38 | 12.4 | 6.85 | 7.11 | 9.12 | 2.08 | 7 | 3 | 7 | 9.75 | 1.95 | 0.459 | 0.0938 | 67.3 | 73.8 | 95.5 | tc20_uv_per_c | +67.875  |
   | 1 | 19.5 | 9.46 | 13.4 | 6.61 | 7.79 | 9.38 | 3 | 3 | 3.7 | 7 | 9.75 | 2.08 | 1.31 | 0.105 | 116 | 72.7 | 108 | line_mv_per_v | -5.145 mV/V |
   | 3 | 26 | 7.45 | 10.9 | 7.32 | 6.69 | 9.62 | 2.08 | 7 | 1.5 | 5 | 7 | 3.7 | 0.541 | 0.113 | 68.5 | 57.5 | 107 | tc20_uv_per_c | +48.869  |

![Pass 3: error distributions](plots/pass-3.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| vref_v (V) | offset | 0.0019 | 0.000 | 0.002 | 0.008 | 84 |
| isup_ua (%) | offset | 0.0026 (ln) | 0.000 | 0.432 | 1.104 | 84 |
| line_mv_per_v (mV/V) | none | 177.1048 | -19.420 | 1.893 | 1623.142 | 84 |
| psrr_db (dB) | none | 3.5671 | 0.367 | 0.529 | 29.979 | 84 |
| vref_pp_mv (%) | none | 0.0592 (ln) | -1.359 | 11.373 | 25.817 | 84 |
| tc20_uv_per_c () | offset | 22.2947 | 0.000 | 36.452 | 73.652 | 84 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| vref_v (V) | M4.W | -0.21 | 0.003 | 0.002 | yes |
| isup_ua (%) | MA6.W | +0.23 | 0.700 | 0.482 | yes |
| line_mv_per_v (mV/V) | pair.gm_id | +0.25 | 2.413 | 2.413 | no |
| psrr_db (dB) | pair.L | +0.23 | 0.178 | 0.178 | yes |
| vref_pp_mv (%) | core.gm_id | +0.27 | 12.172 | 12.172 | yes |
| tc20_uv_per_c () | core.gm_id | +0.46 | 40.486 | 39.152 | no |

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
