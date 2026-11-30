# Forward model — bgr-tt08

Generated 2026-11-29 23:34 by `asz forward bgr-tt08`. Topology `bgr_tt08`; testbenches `siso_ref_OP`, `siso_ref_LINE`, `siso_ref_TEMP`, `siso_ref_PSRR`, `siso_ref_START`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 4 passes.** Inside tolerance on fresh points: isup_ua, psrr_db, vref_pp_mv. Still outside: vref_v, line_mv_per_v, tc20_uv_per_c — see [where the error is left](#7--where-the-error-is-left).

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
| MSIT | 1 × 1 of 20 | 2 × 1 (1–10 × 1–1) | 4.2 (0.707–19.9) | 3.86 × 4.2 |
| MSIT1 | 1 × 1 of 20 | 2 × 1 (1–10 × 1–1) | 4.2 (0.707–19.9) | 3.86 × 4.2 |
| MSIT2 | 1 × 1 of 20 | 2 × 1 (1–10 × 1–1) | 4.2 (0.707–19.9) | 3.86 × 4.2 |
| MSIT3 | 1 × 5 of 20 | 8 × 1 (1–8 × 1–1) | 12.5 (12.5–100) | 10.6 × 12.5 |
| MSIT4 | 1 × 1 of 20 | 4 × 1 (1–4 × 1–1) | 5 (5–20) | 3.45 × 5 |
| MAMIR1 | 1 × 1 of 5 | 2 × 1 (1–6 × 1–1) | 4.19 (1.08–20) | 4.87 × 4.19 |
| MAMIR2 | 1 × 2 of 5 | 4 × 1 (1–13 × 1–3) | 4.17 (0.666–20.7) | 7.02 × 5.01 |
| MAMIR3 | 1 × 3 of 5 | 4 × 1 (1–14 × 1–4) | 4.27 (1.04–21.1) | 7.19 × 5.69 |
| MADL | 1 × 8 of 20 | 6 × 1 (1–20 × 1–2) | 8.86 (1.26–81.2) | 9.01 × 8.86 |
| MADR | 1 × 8 of 20 | 6 × 1 (1–20 × 1–2) | 8.86 (1.26–81.2) | 9.01 × 8.86 |
| MAMIRL | 1 × 4 of 5 | 3 × 1 (1–16 × 1–2) | 5.59 (0.637–19.8) | 6.23 × 5.59 |
| MAMIRR | 1 × 4 of 5 | 3 × 1 (1–16 × 1–2) | 5.59 (0.637–19.8) | 6.23 × 5.59 |
| MAO | 1 × 4 of 5 | 4 × 1 (1–18 × 1–2) | 7.12 (0.425–19.7) | 6.87 × 7.12 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| vref_v | 1.226 | 1.226 | +0.000 V |
| isup_ua | 80.04 | 80.06 | -0.023 % |
| line_mv_per_v | 3.414 | 3.677 | -0.264 mV/V |
| psrr_db | 48.76 | 48.82 | -0.056 dB |
| vref_pp_mv | 9.018 | 7.406 | +21.761 % |
| tc20_uv_per_c | 20.77 | -3.139 | +23.906  |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MSIT | 5.192 µA | 5.193 µA | 14.96 | 15.30 | 1.0912 | 1.0917 | 2.4157 | 2.4156 |
| MSIT1 | 5.192 µA | 5.193 µA | 14.96 | 15.30 | 1.0912 | 1.0917 | 2.4164 | 2.4163 |
| MSIT2 | 5.089 µA | 5.090 µA | 15.01 | 15.35 | 1.0912 | 1.0917 | 2.0737 | 2.0738 |
| MSIT3 | 5.122 µA | 5.137 µA | 4.79 | 10.82 | 1.0912 | 1.0918 | 0.0203 | 0.0166 |
| MSIT4 | 0.000 µA | 0.000 µA | 25.63 | 25.96 | -1.0709 | 1.0752 | 2.2088 | 2.2082 |
| MAMIR1 | 10.000 µA | 10.000 µA | 4.00 | 4.00 | 1.4683 | 1.4673 | 1.4683 | 1.4665 |
| MAMIR2 | 19.842 µA | 19.843 µA | 4.00 | 4.00 | 1.4683 | 1.4674 | 1.2327 | 1.2314 |
| MAMIR3 | 29.606 µA | 29.607 µA | 4.00 | 4.00 | 1.4683 | 1.4674 | 1.0912 | 1.0900 |
| MADL | 9.913 µA | 9.914 µA | 20.15 | 20.63 | 1.3443 | 1.3440 | 1.1515 | 1.1511 |
| MADR | 9.929 µA | 9.929 µA | 20.14 | 20.62 | 1.3450 | 1.3446 | 1.0400 | 1.0394 |
| MAMIRL | 9.913 µA | 9.914 µA | 12.15 | 12.16 | 0.9158 | 0.9156 | 0.9158 | 0.9156 |
| MAMIRR | 9.929 µA | 9.929 µA | 12.15 | 12.16 | 0.9158 | 0.9156 | 1.0273 | 1.0272 |
| MAO | 29.606 µA | 29.607 µA | 7.72 | 7.72 | 1.0273 | 1.0272 | 2.2088 | 2.2078 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge. Every width is a finger's — ngspice bins a multi-finger transistor by W/nf — and the same transistor drawn as three fingers gives the share of Cdd and Css one diffusion strip carries, which a plan's shared strips save (JD, JS).

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor | JD strip share | JS strip share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nfet_g5v0d10v5 | 28 × 11 × 3 × 9 × 5 | -60.1 … +117.6 | 0.80 … 493.38 | 0.69 … 1.70 | 0.66 … 7672.41 | 0.78 … 45.73 | 0.07 … 0.66 | 0.06 … 0.47 |
| pfet_g5v0d10v5 | 25 × 11 × 4 × 9 × 5 | -114.3 … +34.8 | 0.48 … 2.47 | 0.74 … 1.31 | 0.70 … 1.52 | 0.86 … 1.35 | 0.08 … 0.65 | 0.06 … 0.53 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | vref_v (V) | isup_ua (%) | line_mv_per_v (mV/V) | psrr_db (dB) | vref_pp_mv (%) | tc20_uv_per_c () |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 40 | **0.002** ✗<br><sub>tables 0.007 · widths 0.002</sub> | **0.139**<br><sub>tables 2.977 · widths 0.139</sub> | **2.879** ✗<br><sub>tables 3.953 · widths 2.879</sub> | **1.379** ✗<br><sub>tables 3.022 · widths 1.379</sub> | **13.168**<br><sub>tables 15.172 · widths 13.168</sub> | **106.942** ✗<br><sub>tables 136.913 · widths 106.942</sub> |
| 1 | 20 | **0.001**<br><sub>tables 0.006 · widths 0.001</sub> | **0.186**<br><sub>tables 2.195 · widths 0.155</sub> | **5.445** ✗<br><sub>tables 7.943 · widths 5.445</sub> | **13.899** ✗<br><sub>tables 17.162 · widths 13.899</sub> | **6.822**<br><sub>tables 11.683 · widths 6.822</sub> | **43.126** ✗<br><sub>tables 118.235 · widths 43.126</sub> |
| 2 | 20 | **0.002** ✗<br><sub>tables 0.010 · widths 0.002</sub> | **0.199**<br><sub>tables 1.850 · widths 0.199</sub> | **5.672** ✗<br><sub>tables 5.168 · widths 5.672</sub> | **0.777**<br><sub>tables 1.552 · widths 0.777</sub> | **9.616**<br><sub>tables 32.101 · widths 9.616</sub> | **212.087** ✗<br><sub>tables 225.438 · widths 212.087</sub> |
| 3 | 20 | **0.003** ✗<br><sub>tables 0.011 · widths 0.003</sub> | **0.171**<br><sub>tables 1.946 · widths 0.171</sub> | **3.273** ✗<br><sub>tables 2.995 · widths 3.273</sub> | **0.767**<br><sub>tables 2.919 · widths 0.767</sub> | **14.592**<br><sub>tables 18.431 · widths 14.592</sub> | **119.686** ✗<br><sub>tables 129.609 · widths 119.686</sub> |
| tolerance | | 0.002 | 3.000 | 0.500 | 1.000 | 15.000 | 20.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 40 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 120 candidates, 101 were realisable; rejected — width out of range: 18, pair gm/ID above its peak at this L: 1.
2. **Simulate.** 40 points × 4 testbenches in SPICE. **0 did not converge in SPICE and 2 settled on a bias far from the circuit's** (a probed transistor's current more than 3× off) — excluded from scoring and fitting; SPICE's numbers there are not the circuit's.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.007 | 0.002 | **0.002** ✗ | 0.000 | 0.005 | 0.002 |
   | isup_ua (%) | 2.977 | 0.139 | **0.139** ✓ | -0.039 | 0.237 | 3.000 |
   | line_mv_per_v (mV/V) | 3.953 | 2.879 | **2.879** ✗ | 0.377 | 6.874 | 0.500 |
   | psrr_db (dB) | 3.022 | 1.379 | **1.379** ✗ | -0.437 | 4.713 | 1.000 |
   | vref_pp_mv (%) | 15.172 | 13.168 | **13.168** ✓ | 0.834 | 30.384 | 15.000 |
   | tc20_uv_per_c () | 136.913 | 106.942 | **106.942** ✗ | 6.108 | 343.443 | 20.000 |

4. **Refit tier 2** on all 38 SPICE points so far — the form cross-validation chose: `vref_v` none, `isup_ua` offset, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 21 | 12.4 | 9.98 | 2.99 | 4.13 | 11 | 2.5 | 0.6 | 1.5 | 2.5 | 1.2 | 2.63 | 1.65 | 8.03 | 123 | tc20_uv_per_c | -343.443  |
   | 39 | 5.18 | 8.05 | 0.0509 | 1.89 | 11.7 | 0.5 | 1.2 | 0.8 | 2 | 1 | 0.685 | 0.5 | 8.9 | 121 | tc20_uv_per_c | +323.855  |
   | 23 | 14.7 | 16.5 | 3.75 | 0.103 | 5.64 | 4 | 0.8 | 2 | 3 | 0.7 | 2.86 | 4.17 | 7.13 | 121 | line_mv_per_v | +6.874 mV/V |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 20 fresh points from a Latin hypercube, sized by the surrogate of pass 0. Of 60 candidates, 50 were realisable; rejected — width out of range: 9, no DC solution: KCL VDD: 1.
2. **Simulate.** 20 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.006 | 0.001 | **0.001** ✓ | 0.001 | 0.014 | 0.002 |
   | isup_ua (%) | 2.195 | 0.155 | **0.186** ✓ | 0.024 | 0.475 | 3.000 |
   | line_mv_per_v (mV/V) | 7.943 | 5.445 | **5.445** ✗ | 0.558 | 21.239 | 0.500 |
   | psrr_db (dB) | 17.162 | 13.899 | **13.899** ✗ | 1.340 | 19.015 | 1.000 |
   | vref_pp_mv (%) | 11.683 | 6.822 | **6.822** ✓ | -2.626 | 9.932 | 15.000 |
   | tc20_uv_per_c () | 118.235 | 43.126 | **43.126** ✗ | 11.285 | 140.477 | 20.000 |

4. **Refit tier 2** on all 58 SPICE points so far — the form cross-validation chose: `vref_v` none, `isup_ua` none, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 13 | 4.67 | 18.3 | 0.0637 | 0.569 | 10.8 | 0.8 | 0.5 | 0.6 | 1 | 2 | 0.535 | 1.88 | 12.7 | 76.7 | line_mv_per_v | +21.239 mV/V |
   | 14 | 14.9 | 14.7 | 0.536 | 1.24 | 4.28 | 0.5 | 4 | 1.5 | 0.6 | 2.5 | 0.86 | 0.878 | 13.9 | 94.6 | line_mv_per_v | -14.640 mV/V |
   | 19 | 9.63 | 13.3 | 3.6 | 0.324 | 4.1 | 1.2 | 1 | 3 | 2.5 | 2.5 | 5.3 | 9.79 | 11.7 | 130 | psrr_db | +19.015 dB |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 20 fresh points from a Latin hypercube, sized by the surrogate of pass 1. Of 60 candidates, 47 were realisable; rejected — width out of range: 12, pair gm/ID above its peak at this L: 1.
2. **Simulate.** 20 points × 4 testbenches in SPICE. **0 did not converge in SPICE and 1 settled on a bias far from the circuit's** (a probed transistor's current more than 3× off) — excluded from scoring and fitting; SPICE's numbers there are not the circuit's.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.010 | 0.002 | **0.002** ✗ | 0.003 | 0.058 | 0.002 |
   | isup_ua (%) | 1.850 | 0.199 | **0.199** ✓ | -0.067 | 1.269 | 3.000 |
   | line_mv_per_v (mV/V) | 5.168 | 5.672 | **5.672** ✗ | 3.725 | 75.855 | 0.500 |
   | psrr_db (dB) | 1.552 | 0.777 | **0.777** ✓ | 2.018 | 40.206 | 1.000 |
   | vref_pp_mv (%) | 32.101 | 9.616 | **9.616** ✓ | -4.456 | 51.042 | 15.000 |
   | tc20_uv_per_c () | 225.438 | 212.087 | **212.087** ✗ | 36.401 | 318.061 | 20.000 |

4. **Refit tier 2** on all 77 SPICE points so far — the form cross-validation chose: `vref_v` none, `isup_ua` none, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 2 | 4.18 | 14.2 | 0.858 | 0.328 | 6.69 | 2 | 0.8 | 1.5 | 2 | 3 | 4.12 | 7.4 | 12.8 | 97.3 | line_mv_per_v | +75.855 mV/V |
   | 3 | 11.6 | 15 | 1.79 | 8.21 | 7.84 | 2.5 | 1 | 0.6 | 1.5 | 1.5 | 1.49 | 6.99 | 9.82 | 99.5 | line_mv_per_v | -8.365 mV/V |
   | 19 | 14 | 17.7 | 2.06 | 5.17 | 8.73 | 2 | 0.7 | 1.5 | 3 | 4 | 2.69 | 5.33 | 7.36 | 101 | tc20_uv_per_c | +282.546  |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 20 fresh points from a Latin hypercube, sized by the surrogate of pass 2. Of 60 candidates, 45 were realisable; rejected — width out of range: 13, pair gm/ID above its peak at this L: 1, no DC solution: KCL VDD: 1.
2. **Simulate.** 20 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.011 | 0.003 | **0.003** ✗ | 0.002 | 0.016 | 0.002 |
   | isup_ua (%) | 1.946 | 0.171 | **0.171** ✓ | 0.059 | 1.262 | 3.000 |
   | line_mv_per_v (mV/V) | 2.995 | 3.273 | **3.273** ✗ | 0.368 | 14.705 | 0.500 |
   | psrr_db (dB) | 2.919 | 0.767 | **0.767** ✓ | 0.118 | 5.392 | 1.000 |
   | vref_pp_mv (%) | 18.431 | 14.592 | **14.592** ✓ | -1.290 | 42.513 | 15.000 |
   | tc20_uv_per_c () | 129.609 | 119.686 | **119.686** ✗ | 40.905 | 501.501 | 20.000 |

4. **Refit tier 2** on all 97 SPICE points so far — the form cross-validation chose: `vref_v` none, `isup_ua` none, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 12 | 12.4 | 14 | 0.641 | 0.267 | 7.79 | 0.5 | 2.5 | 0.7 | 0.5 | 1.5 | 4.09 | 0.519 | 12 | 91.3 | line_mv_per_v | +14.705 mV/V |
   | 6 | 8.38 | 8.79 | 0.41 | 4.41 | 3.56 | 2 | 0.5 | 2.5 | 2.5 | 1.2 | 0.753 | 1.12 | 7.76 | 131 | tc20_uv_per_c | +501.501  |
   | 4 | 4.93 | 10.5 | 0.0871 | 6.97 | 10.3 | 1.2 | 2 | 0.8 | 2.5 | 0.6 | 0.71 | 0.588 | 12.7 | 105 | tc20_uv_per_c | +111.758  |

![Pass 3: error distributions](plots/pass-3.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| vref_v (V) | none | 0.0064 | 0.001 | 0.002 | 0.058 | 97 |
| isup_ua (%) | none | 0.0021 (ln) | -0.019 | 0.153 | 1.269 | 97 |
| line_mv_per_v (mV/V) | none | 8.5523 | 1.068 | 4.521 | 75.855 | 97 |
| psrr_db (dB) | none | 5.1934 | 0.524 | 1.434 | 40.206 | 97 |
| vref_pp_mv (%) | none | 0.0993 (ln) | -1.354 | 12.554 | 51.042 | 97 |
| tc20_uv_per_c () | none | 99.7391 | 20.284 | 129.690 | 501.501 | 97 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| vref_v (V) | src.gm_id | -0.19 | 0.003 | 0.003 | no |
| isup_ua (%) | load.L | -0.21 | 0.171 | 0.171 | yes |
| line_mv_per_v (mV/V) | MAO.W | +0.22 | 3.273 | 3.273 | no |
| psrr_db (dB) | MAO.W | +0.23 | 0.767 | 0.767 | yes |
| vref_pp_mv (%) | load.id_w | -0.17 | 14.592 | 14.592 | yes |
| tc20_uv_per_c () | MSIT.W | -0.17 | 119.686 | 119.686 | no |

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
