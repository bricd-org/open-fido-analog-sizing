# Forward model — bgr-tt08

Generated 2026-11-27 04:35 by `asz forward bgr-tt08`. Topology `bgr_tt08`; testbenches `siso_ref_OP`, `siso_ref_LINE`, `siso_ref_TEMP`, `siso_ref_PSRR`, `siso_ref_START`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 4 passes.** Inside tolerance on fresh points: isup_ua. Still outside: vref_v, line_mv_per_v, psrr_db, vref_pp_mv, tc20_uv_per_c — see [where the error is left](#7--where-the-error-is-left).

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
| src | MSIT, MSIT1, MSIT2 | 4 – 16 | 0.5 – 4 |
| pair | MADL, MADR | 8 – 22 | 0.5 – 4 |
| load | MAMIRL, MAMIRR | ID/W 0.05 – 5 µA/µm | 0.5 – 4 |
| stage2 | MAO | ID/W 0.1 – 10 µA/µm | 0.5 – 4 |
| bias | MAMIR1, MAMIR2, MAMIR3 | 3 – 14 | 0.5 – 4 |

- `K_tail`: 0.5 – 6 (the width ratio MAMIR2/MAMIR1)

- `K_2`: 0.5 – 10 (the width ratio MAMIR3/MAMIR1)

- `R_ptat`: 7 – 14 kΩ (RREF2's resistance)

- `R_out`: 65 – 135 kΩ (RREF1's resistance)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| MSIT | 1 × 1 of 20 | 2 × 1 (1–10 × 1–1) | 4.2 (0.708–19.9) | 3.86 × 4.2 |
| MSIT1 | 1 × 1 of 20 | 2 × 1 (1–10 × 1–1) | 4.2 (0.708–19.9) | 3.86 × 4.2 |
| MSIT2 | 1 × 1 of 20 | 2 × 1 (1–10 × 1–1) | 4.2 (0.708–19.9) | 3.86 × 4.2 |
| MSIT3 | 1 × 5 of 20 | 8 × 1 (1–8 × 1–1) | 12.5 (12.5–100) | 10.6 × 12.5 |
| MSIT4 | 1 × 1 of 20 | 4 × 1 (1–4 × 1–1) | 5 (5–20) | 3.45 × 5 |
| MAMIR1 | 1 × 1 of 5 | 2 × 1 (1–6 × 1–1) | 4.19 (1.08–20) | 4.87 × 4.19 |
| MAMIR2 | 1 × 2 of 5 | 4 × 1 (1–13 × 1–3) | 4.17 (0.667–20.7) | 7.02 × 5.01 |
| MAMIR3 | 1 × 3 of 5 | 4 × 1 (1–14 × 1–4) | 4.27 (1.04–21.1) | 7.19 × 5.69 |
| MADL | 1 × 8 of 20 | 6 × 1 (1–20 × 1–2) | 8.87 (1.26–81.2) | 9.01 × 8.87 |
| MADR | 1 × 8 of 20 | 6 × 1 (1–20 × 1–2) | 8.87 (1.26–81.2) | 9.01 × 8.87 |
| MAMIRL | 1 × 4 of 5 | 3 × 1 (1–16 × 1–2) | 5.59 (0.637–19.8) | 6.23 × 5.59 |
| MAMIRR | 1 × 4 of 5 | 3 × 1 (1–16 × 1–2) | 5.59 (0.637–19.8) | 6.23 × 5.59 |
| MAO | 1 × 4 of 5 | 4 × 1 (1–18 × 1–2) | 7.12 (0.425–19.7) | 6.87 × 7.12 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| vref_v | 1.227 | 1.226 | +0.001 V |
| isup_ua | 80.05 | 80.06 | -0.012 % |
| line_mv_per_v | 3.164 | 3.677 | -0.513 mV/V |
| psrr_db | 48.68 | 48.82 | -0.138 dB |
| vref_pp_mv | 9.435 | 7.406 | +27.395 % |
| tc20_uv_per_c | 28.71 | -3.139 | +31.845  |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MSIT | 5.193 µA | 5.193 µA | 14.96 | 15.30 | 1.0913 | 1.0917 | 2.4157 | 2.4156 |
| MSIT1 | 5.193 µA | 5.193 µA | 14.96 | 15.30 | 1.0913 | 1.0917 | 2.4163 | 2.4163 |
| MSIT2 | 5.091 µA | 5.090 µA | 15.01 | 15.35 | 1.0913 | 1.0917 | 2.0735 | 2.0738 |
| MSIT3 | 5.122 µA | 5.137 µA | 4.78 | 10.82 | 1.0913 | 1.0918 | 0.0203 | 0.0166 |
| MSIT4 | 0.000 µA | 0.000 µA | 25.63 | 25.96 | -1.0710 | 1.0752 | 2.2087 | 2.2082 |
| MAMIR1 | 10.000 µA | 10.000 µA | 4.00 | 4.00 | 1.4683 | 1.4673 | 1.4683 | 1.4665 |
| MAMIR2 | 19.848 µA | 19.843 µA | 4.00 | 4.00 | 1.4683 | 1.4674 | 1.2404 | 1.2314 |
| MAMIR3 | 29.606 µA | 29.607 µA | 4.00 | 4.00 | 1.4683 | 1.4674 | 1.0913 | 1.0900 |
| MADL | 9.916 µA | 9.914 µA | 20.13 | 20.63 | 1.3367 | 1.3440 | 1.1439 | 1.1511 |
| MADR | 9.932 µA | 9.929 µA | 20.13 | 20.62 | 1.3373 | 1.3446 | 1.0323 | 1.0394 |
| MAMIRL | 9.916 µA | 9.914 µA | 12.15 | 12.16 | 0.9158 | 0.9156 | 0.9158 | 0.9156 |
| MAMIRR | 9.932 µA | 9.929 µA | 12.15 | 12.16 | 0.9158 | 0.9156 | 1.0273 | 1.0272 |
| MAO | 29.606 µA | 29.607 µA | 7.72 | 7.72 | 1.0273 | 1.0272 | 2.2087 | 2.2078 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge. Every width is a finger's — ngspice bins a multi-finger transistor by W/nf — and the same transistor drawn as three fingers gives the share of Cdd and Css one diffusion strip carries, which a plan's shared strips save (JD, JS).

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor | JD strip share | JS strip share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nfet_g5v0d10v5 | 28 × 11 × 3 × 7 × 2 | -50.0 … +38.4 | 0.80 … 3.51 | 0.93 … 1.06 | 0.82 … 1.25 | 0.91 … 1.18 | 0.07 … 0.66 | 0.06 … 0.44 |
| pfet_g5v0d10v5 | 25 × 11 × 3 × 7 × 2 | -102.0 … +22.2 | 0.55 … 2.46 | 0.94 … 1.07 | 0.73 … 1.42 | 0.85 … 1.30 | 0.09 … 0.65 | 0.07 … 0.47 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | vref_v (V) | isup_ua (%) | line_mv_per_v (mV/V) | psrr_db (dB) | vref_pp_mv (%) | tc20_uv_per_c () |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 40 | **0.002** ✗<br><sub>tables 0.007 · widths 0.002</sub> | **0.128**<br><sub>tables 2.988 · widths 0.128</sub> | **3.055** ✗<br><sub>tables 3.720 · widths 3.055</sub> | **4.214** ✗<br><sub>tables 3.019 · widths 4.214</sub> | **17.232** ✗<br><sub>tables 15.168 · widths 17.232</sub> | **94.896** ✗<br><sub>tables 138.987 · widths 94.896</sub> |
| 1 | 20 | **0.004** ✗<br><sub>tables 0.006 · widths 0.004</sub> | **0.163**<br><sub>tables 2.195 · widths 0.163</sub> | **3.347** ✗<br><sub>tables 7.856 · widths 3.347</sub> | **6.112** ✗<br><sub>tables 16.776 · widths 6.112</sub> | **6.594**<br><sub>tables 10.581 · widths 6.594</sub> | **58.653** ✗<br><sub>tables 118.269 · widths 58.653</sub> |
| 2 | 20 | **0.009** ✗<br><sub>tables 0.010 · widths 0.009</sub> | **0.233**<br><sub>tables 1.850 · widths 0.233</sub> | **4.625** ✗<br><sub>tables 5.154 · widths 4.625</sub> | **2.592** ✗<br><sub>tables 1.552 · widths 2.592</sub> | **17.759** ✗<br><sub>tables 32.105 · widths 17.759</sub> | **215.032** ✗<br><sub>tables 227.207 · widths 215.032</sub> |
| 3 | 20 | **0.006** ✗<br><sub>tables 0.011 · widths 0.006</sub> | **0.311**<br><sub>tables 1.946 · widths 0.311</sub> | **3.419** ✗<br><sub>tables 3.036 · widths 3.419</sub> | **1.251** ✗<br><sub>tables 2.922 · widths 1.251</sub> | **21.015** ✗<br><sub>tables 18.383 · widths 21.015</sub> | **101.180** ✗<br><sub>tables 129.350 · widths 101.180</sub> |
| tolerance | | 0.002 | 3.000 | 0.500 | 1.000 | 15.000 | 20.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 40 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 120 candidates, 101 were realisable; rejected — width out of range: 18, pair gm/ID above its peak at this L: 1.
2. **Simulate.** 40 points × 4 testbenches in SPICE. **0 did not converge in SPICE and 2 settled on a bias far from the circuit's** (a probed transistor's current more than 3× off) — excluded from scoring and fitting; SPICE's numbers there are not the circuit's.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.007 | 0.002 | **0.002** ✗ | -0.000 | 0.006 | 0.002 |
   | isup_ua (%) | 2.988 | 0.128 | **0.128** ✓ | -0.037 | 0.546 | 3.000 |
   | line_mv_per_v (mV/V) | 3.720 | 3.055 | **3.055** ✗ | 0.170 | 8.798 | 0.500 |
   | psrr_db (dB) | 3.019 | 4.214 | **4.214** ✗ | -0.047 | 8.440 | 1.000 |
   | vref_pp_mv (%) | 15.168 | 17.232 | **17.232** ✗ | 1.658 | 29.715 | 15.000 |
   | tc20_uv_per_c () | 138.987 | 94.896 | **94.896** ✗ | 4.258 | 319.130 | 20.000 |

4. **Refit tier 2** on all 38 SPICE points so far — the form cross-validation chose: `vref_v` none, `isup_ua` none, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 7 | 8.96 | 18.6 | 1.01 | 0.457 | 11.8 | 0.5 | 1 | 0.6 | 1.5 | 1 | 1.63 | 3.48 | 7.24 | 115 | line_mv_per_v | +8.798 mV/V |
   | 21 | 12.4 | 9.98 | 2.99 | 4.13 | 11 | 2.5 | 0.6 | 1.5 | 2.5 | 1.2 | 2.63 | 1.65 | 8.03 | 123 | tc20_uv_per_c | -319.130  |
   | 39 | 5.18 | 8.05 | 0.0509 | 1.89 | 11.7 | 0.5 | 1.2 | 0.8 | 2 | 1 | 0.685 | 0.5 | 8.9 | 121 | tc20_uv_per_c | +292.009  |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 20 fresh points from a Latin hypercube, sized by the surrogate of pass 0. Of 60 candidates, 50 were realisable; rejected — width out of range: 9, no DC solution: KCL VDD: 1.
2. **Simulate.** 20 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.006 | 0.004 | **0.004** ✗ | -0.000 | 0.013 | 0.002 |
   | isup_ua (%) | 2.195 | 0.163 | **0.163** ✓ | -0.019 | 0.438 | 3.000 |
   | line_mv_per_v (mV/V) | 7.856 | 3.347 | **3.347** ✗ | 0.977 | 21.007 | 0.500 |
   | psrr_db (dB) | 16.776 | 6.112 | **6.112** ✗ | 0.135 | 18.705 | 1.000 |
   | vref_pp_mv (%) | 10.581 | 6.594 | **6.594** ✓ | -0.451 | 19.720 | 15.000 |
   | tc20_uv_per_c () | 118.269 | 58.653 | **58.653** ✗ | 1.564 | 156.941 | 20.000 |

4. **Refit tier 2** on all 58 SPICE points so far — the form cross-validation chose: `vref_v` none, `isup_ua` none, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 13 | 4.67 | 18.3 | 0.0637 | 0.569 | 10.8 | 0.8 | 0.5 | 0.6 | 1 | 2 | 0.535 | 1.88 | 12.7 | 76.7 | line_mv_per_v | +21.007 mV/V |
   | 7 | 6.53 | 14 | 0.17 | 0.113 | 12.4 | 0.5 | 3 | 4 | 2.5 | 0.8 | 4.01 | 0.521 | 7.31 | 92 | psrr_db | -17.199 dB |
   | 0 | 10.1 | 16.4 | 0.0781 | 0.867 | 4.64 | 0.8 | 0.6 | 3 | 1.2 | 2 | 1.65 | 1.93 | 7.18 | 99.3 | tc20_uv_per_c | -156.941  |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 20 fresh points from a Latin hypercube, sized by the surrogate of pass 1. Of 60 candidates, 47 were realisable; rejected — width out of range: 12, pair gm/ID above its peak at this L: 1.
2. **Simulate.** 20 points × 4 testbenches in SPICE. **0 did not converge in SPICE and 1 settled on a bias far from the circuit's** (a probed transistor's current more than 3× off) — excluded from scoring and fitting; SPICE's numbers there are not the circuit's.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.010 | 0.009 | **0.009** ✗ | 0.002 | 0.057 | 0.002 |
   | isup_ua (%) | 1.850 | 0.233 | **0.233** ✓ | -0.079 | 1.316 | 3.000 |
   | line_mv_per_v (mV/V) | 5.154 | 4.625 | **4.625** ✗ | 3.653 | 75.789 | 0.500 |
   | psrr_db (dB) | 1.552 | 2.592 | **2.592** ✗ | 2.723 | 40.637 | 1.000 |
   | vref_pp_mv (%) | 32.105 | 17.759 | **17.759** ✗ | -4.014 | 50.784 | 15.000 |
   | tc20_uv_per_c () | 227.207 | 215.032 | **215.032** ✗ | 25.735 | 281.868 | 20.000 |

4. **Refit tier 2** on all 77 SPICE points so far — the form cross-validation chose: `vref_v` none, `isup_ua` none, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 2 | 4.18 | 14.2 | 0.858 | 0.328 | 6.69 | 2 | 0.8 | 1.5 | 2 | 3 | 4.12 | 7.4 | 12.8 | 97.3 | line_mv_per_v | +75.789 mV/V |
   | 19 | 14 | 17.7 | 2.06 | 5.17 | 8.73 | 2 | 0.7 | 1.5 | 3 | 4 | 2.69 | 5.33 | 7.36 | 101 | tc20_uv_per_c | +281.868  |
   | 3 | 11.6 | 15 | 1.79 | 8.21 | 7.84 | 2.5 | 1 | 0.6 | 1.5 | 1.5 | 1.49 | 6.99 | 9.82 | 99.5 | line_mv_per_v | -6.965 mV/V |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 20 fresh points from a Latin hypercube, sized by the surrogate of pass 2. Of 60 candidates, 45 were realisable; rejected — width out of range: 13, pair gm/ID above its peak at this L: 1, no DC solution: KCL VDD: 1.
2. **Simulate.** 20 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.011 | 0.006 | **0.006** ✗ | 0.003 | 0.044 | 0.002 |
   | isup_ua (%) | 1.946 | 0.311 | **0.311** ✓ | 0.144 | 2.024 | 3.000 |
   | line_mv_per_v (mV/V) | 3.036 | 3.419 | **3.419** ✗ | 0.230 | 14.829 | 0.500 |
   | psrr_db (dB) | 2.922 | 1.251 | **1.251** ✗ | 0.074 | 4.559 | 1.000 |
   | vref_pp_mv (%) | 18.383 | 21.015 | **21.015** ✗ | 5.891 | 145.225 | 15.000 |
   | tc20_uv_per_c () | 129.350 | 101.180 | **101.180** ✗ | 56.395 | 834.731 | 20.000 |

4. **Refit tier 2** on all 97 SPICE points so far — the form cross-validation chose: `vref_v` none, `isup_ua` none, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 6 | 8.38 | 8.79 | 0.41 | 4.41 | 3.56 | 2 | 0.5 | 2.5 | 2.5 | 1.2 | 0.753 | 1.12 | 7.76 | 131 | tc20_uv_per_c | +834.731  |
   | 12 | 12.4 | 14 | 0.641 | 0.267 | 7.79 | 0.5 | 2.5 | 0.7 | 0.5 | 1.5 | 4.09 | 0.519 | 12 | 91.3 | line_mv_per_v | +14.829 mV/V |
   | 10 | 11 | 11.7 | 0.79 | 0.197 | 8.67 | 1 | 1.2 | 2.5 | 0.8 | 0.7 | 4.49 | 0.944 | 8.02 | 129 | line_mv_per_v | -2.670 mV/V |

![Pass 3: error distributions](plots/pass-3.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| vref_v (V) | none | 0.0081 | 0.001 | 0.005 | 0.057 | 97 |
| isup_ua (%) | none | 0.0030 (ln) | -0.004 | 0.155 | 2.024 | 97 |
| line_mv_per_v (mV/V) | none | 8.4614 | 1.031 | 3.533 | 75.789 | 97 |
| psrr_db (dB) | none | 5.2056 | 0.558 | 3.722 | 40.637 | 97 |
| vref_pp_mv (%) | none | 0.1292 (ln) | 0.985 | 17.314 | 145.225 | 97 |
| tc20_uv_per_c () | none | 117.9484 | 18.659 | 124.199 | 834.731 | 97 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| vref_v (V) | pair.L | -0.19 | 0.006 | 0.006 | no |
| isup_ua (%) | pair.L | -0.19 | 0.311 | 0.311 | yes |
| line_mv_per_v (mV/V) | MAO.W | +0.24 | 3.419 | 3.419 | no |
| psrr_db (dB) | R_ptat | +0.22 | 1.251 | 1.251 | no |
| vref_pp_mv (%) | MADL.W | -0.27 | 21.015 | 21.015 | no |
| tc20_uv_per_c () | pair.L | -0.17 | 101.180 | 101.180 | no |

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
