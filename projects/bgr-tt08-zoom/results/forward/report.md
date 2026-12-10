# Forward model — bgr-tt08-zoom

Generated 2026-12-08 02:14 by `asz forward bgr-tt08-zoom`. Topology `bgr_tt08`; testbenches `siso_ref_OP`, `siso_ref_LINE`, `siso_ref_TEMP`, `siso_ref_PSRR`, `siso_ref_START`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 8 passes.** Inside tolerance on fresh points: isup_ua. Still outside: vref_v, line_mv_per_v, psrr_db, vref_pp_mv, tc20_uv_per_c — see [where the error is left](#7--where-the-error-is-left).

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
| src | MSIT, MSIT1, MSIT2 | 3 – 25 | 0.5 – 10 |
| pair | MADL, MADR | 3 – 25 | 0.5 – 10 |
| load | MAMIRL, MAMIRR | ID/W 0.01 – 10 µA/µm | 0.5 – 5 |
| stage2 | MAO | ID/W 0.01 – 10 µA/µm | 0.5 – 5 |
| bias | MAMIR1, MAMIR2, MAMIR3 | 3 – 25 | 0.5 – 10 |

- `K_tail`: 0.1 – 10 (the width ratio MAMIR2/MAMIR1)

- `K_2`: 0.1 – 10 (the width ratio MAMIR3/MAMIR1)

- `R_ptat`: 1 – 1e+03 kΩ (RREF2's resistance)

- `R_out`: 1 – 1e+03 kΩ (RREF1's resistance)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### Zoom — the region the specs point to

After each pass the project's specs were searched on the surrogate so far, over the whole declared space (no SPICE), and the next pass drew only inside a trust region: a box centred on the best design, 25% of each range to either side after the first pass, shrinking by 0.6 per pass down to 5%.

| after pass | designs searched | meet every spec | best objective | of them in the region | region / declared range (mean) | search [s] |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 5528 | 151 | vref_pp_mv 4.413 | 2 | 49% | 1445 |
| 1 | 5528 | 111 | vref_pp_mv 4.635 | 0 | 30% | 1456 |
| 2 | 5528 | 156 | vref_pp_mv 2.872 | 1 | 21% | 1376 |
| 3 | 5528 | 172 | vref_pp_mv 2.872 | 0 | 13% | 1477 |
| 4 | 5528 | 278 | vref_pp_mv 2.872 | 0 | 12% | 1408 |
| 5 | 5528 | 88 | vref_pp_mv 2.872 | 0 | 12% | 1411 |
| 6 | 5528 | 374 | vref_pp_mv 2.02 | 1 | 12% | 1376 |

The last pass drew in, and the inverse flow searches: src.gm_id 3–4.76 S/A, pair.gm_id 11.8–14 S/A, load.id_w 7.07–10 µA/µm, stage2.id_w 0.95–1.89 µA/µm, bias.gm_id 4.79–6.99 S/A, src.L 2–3 µm, pair.L 0.8–1.2 µm, load.L 0.6–0.8 µm, stage2.L 2–3 µm, bias.L 1–1.5 µm, K_tail 0.84–1.33, K_2 0.576–0.912, R_ptat 2.54–5.06 kΩ, R_out 20.2–40.3 kΩ.

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| MSIT | 1 × 1 of 20 | 4 × 1 (1–16 × 1–3) | 4 (0.422–19.6) | 4.65 × 4 |
| MSIT1 | 1 × 1 of 20 | 4 × 1 (1–16 × 1–3) | 4 (0.422–19.6) | 4.65 × 4 |
| MSIT2 | 1 × 1 of 20 | 4 × 1 (1–16 × 1–3) | 4 (0.422–19.6) | 4.65 × 4 |
| MSIT3 | 1 × 5 of 20 | 8 × 1 (8–8 × 1–1) | 12.5 (12.5–12.5) | 10.6 × 12.5 |
| MSIT4 | 1 × 1 of 20 | 4 × 1 (4–4 × 1–1) | 5 (5–5) | 3.45 × 5 |
| MAMIR1 | 1 × 1 of 5 | 8 × 1 (1–24 × 1–3) | 15.8 (1.23–20) | 18.6 × 16 |
| MAMIR2 | 1 × 2 of 5 | 9 × 1 (1–24 × 1–4) | 15.4 (0.672–21) | 22.6 × 17 |
| MAMIR3 | 1 × 3 of 5 | 4 × 1 (1–16 × 1–4) | 14.9 (1–20.8) | 11.4 × 15.4 |
| MADL | 1 × 8 of 20 | 2 × 1 (1–12 × 1–2) | 4.69 (1.32–17.8) | 4.87 × 4.69 |
| MADR | 1 × 8 of 20 | 2 × 1 (1–12 × 1–2) | 4.69 (1.32–17.8) | 4.87 × 4.69 |
| MAMIRL | 1 × 4 of 5 | 2 × 1 (1–36 × 1–3) | 4.4 (0.501–19.8) | 4.87 × 4.4 |
| MAMIRR | 1 × 4 of 5 | 2 × 1 (1–36 × 1–3) | 4.4 (0.501–19.8) | 4.87 × 4.4 |
| MAO | 1 × 4 of 5 | 2 × 1 (1–36 × 1–3) | 4.25 (0.6–19.5) | 3.87 × 4.25 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| vref_v | 1.226 | 1.226 | +0.000 V |
| isup_ua | 80.04 | 80.06 | -0.023 % |
| line_mv_per_v | 3.411 | 3.677 | -0.266 mV/V |
| psrr_db | 48.76 | 48.82 | -0.060 dB |
| vref_pp_mv | 9.016 | 7.406 | +21.732 % |
| tc20_uv_per_c | 20.78 | -3.139 | +23.922  |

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
| nfet_g5v0d10v5 | 28 × 12 × 3 × 9 × 5 | -60.1 … +128.1 | 0.80 … 493.38 | 0.69 … 2.02 | 0.65 … 7672.41 | 0.76 … 2571.75 | 0.06 … 0.66 | 0.05 … 0.47 |
| pfet_g5v0d10v5 | 25 × 14 × 4 × 9 × 5 | -120.7 … +34.8 | 0.48 … 2.47 | 0.74 … 1.31 | 0.70 … 1.52 | 0.86 … 1.35 | 0.03 … 0.65 | 0.03 … 0.53 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | vref_v (V) | isup_ua (%) | line_mv_per_v (mV/V) | psrr_db (dB) | vref_pp_mv (%) | tc20_uv_per_c () |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 40 | **0.002**<br><sub>tables 0.008 · widths 0.002</sub> | **0.134**<br><sub>tables 2.516 · widths 0.134</sub> | **1.570** ✗<br><sub>tables 2.608 · widths 1.570</sub> | **5.545** ✗<br><sub>tables 8.907 · widths 5.545</sub> | **5.884**<br><sub>tables 8.886 · widths 5.884</sub> | **71.677** ✗<br><sub>tables 68.884 · widths 71.677</sub> |
| 1 | 20 | **0.003** ✗<br><sub>tables 0.010 · widths 0.003</sub> | **0.188**<br><sub>tables 0.819 · widths 0.188</sub> | **3.654** ✗<br><sub>tables 3.872 · widths 3.654</sub> | **2.348** ✗<br><sub>tables 8.359 · widths 2.348</sub> | **6.409**<br><sub>tables 9.268 · widths 6.409</sub> | **258.869** ✗<br><sub>tables 169.619 · widths 258.869</sub> |
| 2 | 20 | **0.004** ✗<br><sub>tables 0.023 · widths 0.004</sub> | **0.122**<br><sub>tables 1.319 · widths 0.122</sub> | **4.713** ✗<br><sub>tables 6.747 · widths 4.713</sub> | **1.874** ✗<br><sub>tables 12.314 · widths 1.874</sub> | **18.884** ✗<br><sub>tables 9.511 · widths 16.382</sub> | **170.105** ✗<br><sub>tables 301.891 · widths 170.105</sub> |
| 3 | 20 | **0.001**<br><sub>tables 0.004 · widths 0.002</sub> | **0.039**<br><sub>tables 0.098 · widths 0.039</sub> | **0.974** ✗<br><sub>tables 0.765 · widths 0.974</sub> | **1.186** ✗<br><sub>tables 5.896 · widths 1.186</sub> | **19.755** ✗<br><sub>tables 21.066 · widths 19.755</sub> | **66.348** ✗<br><sub>tables 66.594 · widths 66.348</sub> |
| 4 | 20 | **0.001**<br><sub>tables 0.002 · widths 0.001</sub> | **0.023**<br><sub>tables 0.107 · widths 0.048</sub> | **0.305**<br><sub>tables 0.269 · widths 0.305</sub> | **0.265**<br><sub>tables 3.741 · widths 0.265</sub> | **43.808** ✗<br><sub>tables 53.515 · widths 43.808</sub> | **21.620** ✗<br><sub>tables 25.718 · widths 34.650</sub> |
| 5 | 20 | **0.000**<br><sub>tables 0.001 · widths 0.001</sub> | **0.021**<br><sub>tables 0.101 · widths 0.032</sub> | **0.343**<br><sub>tables 0.283 · widths 0.343</sub> | **0.423**<br><sub>tables 3.864 · widths 0.423</sub> | **27.303** ✗<br><sub>tables 30.298 · widths 27.303</sub> | **13.924**<br><sub>tables 31.700 · widths 32.500</sub> |
| 6 | 20 | **0.000**<br><sub>tables 0.001 · widths 0.001</sub> | **0.017**<br><sub>tables 0.073 · widths 0.038</sub> | **0.271**<br><sub>tables 0.278 · widths 0.271</sub> | **1.182** ✗<br><sub>tables 10.298 · widths 1.182</sub> | **43.831** ✗<br><sub>tables 40.678 · widths 43.831</sub> | **13.884**<br><sub>tables 28.878 · widths 29.341</sub> |
| 7 | 20 | **0.004** ✗<br><sub>tables 0.008 · widths 0.003</sub> | **0.237**<br><sub>tables 0.948 · widths 0.261</sub> | **3.097** ✗<br><sub>tables 3.326 · widths 3.097</sub> | **3.020** ✗<br><sub>tables 5.102 · widths 3.020</sub> | **49.546** ✗<br><sub>tables 38.279 · widths 49.546</sub> | **79.136** ✗<br><sub>tables 86.617 · widths 94.767</sub> |
| tolerance | | 0.002 | 3.000 | 0.500 | 1.000 | 15.000 | 20.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 40 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 240 candidates, 45 were realisable; rejected — width out of range: 59, src gm/ID above its peak at this L: 37, pair gm/ID above its peak at this L: 35, bias gm/ID above its peak at this L: 23, no DC solution: KCL VDD: 21, no DC solution on a testbench: 16, MSIT2 not saturated: 3, no DC solution: KCL x1.xdut.VT: 1.
2. **Simulate.** 40 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.008 | 0.002 | **0.002** ✓ | 0.003 | 0.085 | 0.002 |
   | isup_ua (%) | 2.516 | 0.134 | **0.134** ✓ | 0.022 | 0.975 | 3.000 |
   | line_mv_per_v (mV/V) | 2.608 | 1.570 | **1.570** ✗ | 0.638 | 18.606 | 0.500 |
   | psrr_db (dB) | 8.907 | 5.545 | **5.545** ✗ | -0.097 | 18.981 | 1.000 |
   | vref_pp_mv (%) | 8.886 | 5.884 | **5.884** ✓ | -2.844 | 79.213 | 15.000 |
   | tc20_uv_per_c () | 68.884 | 71.677 | **71.677** ✗ | 38.268 | 487.281 | 20.000 |

4. **Refit tier 2** on all 40 SPICE points so far — the form cross-validation chose: `vref_v` none, `isup_ua` none, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 15 | 4.93 | 14.6 | 0.152 | 0.259 | 11.3 | 1.2 | 3 | 2.5 | 4 | 4 | 0.233 | 1.07 | 27.5 | 260 | vref_v | +0.085 V |
   | 12 | 12.9 | 9.19 | 0.0617 | 0.12 | 12.1 | 10 | 0.8 | 0.6 | 1.2 | 1.2 | 0.516 | 2.17 | 6.83 | 274 | line_mv_per_v | +18.606 mV/V |
   | 31 | 5.05 | 12.2 | 0.0207 | 0.0329 | 16.4 | 3 | 3 | 0.6 | 2.5 | 1.5 | 1.65 | 0.958 | 65.2 | 5.07 | psrr_db | +18.774 dB |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 20 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 0. Of 60 candidates, 48 were realisable; rejected — MSIT2 not saturated: 8, width out of range: 4.
2. **Simulate.** 20 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.010 | 0.003 | **0.003** ✗ | 0.000 | 0.010 | 0.002 |
   | isup_ua (%) | 0.819 | 0.188 | **0.188** ✓ | -0.021 | 0.248 | 3.000 |
   | line_mv_per_v (mV/V) | 3.872 | 3.654 | **3.654** ✗ | 0.648 | 7.364 | 0.500 |
   | psrr_db (dB) | 8.359 | 2.348 | **2.348** ✗ | -0.464 | 8.090 | 1.000 |
   | vref_pp_mv (%) | 9.268 | 6.409 | **6.409** ✓ | -1.952 | 9.186 | 15.000 |
   | tc20_uv_per_c () | 169.619 | 258.869 | **258.869** ✗ | -0.142 | 375.104 | 20.000 |

4. **Refit tier 2** on all 20 SPICE points so far — the form cross-validation chose: `vref_v` none, `isup_ua` none, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` offset, `tc20_uv_per_c` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 18 | 7.39 | 11.9 | 7.75 | 0.0347 | 8.68 | 1.2 | 0.7 | 1.2 | 3 | 4 | 7.44 | 0.387 | 11.4 | 167 | tc20_uv_per_c | -375.104  |
   | 0 | 7.74 | 14.3 | 0.438 | 0.0726 | 9.22 | 0.8 | 0.5 | 1.2 | 1.5 | 2.5 | 2.52 | 0.185 | 1.13 | 46.7 | line_mv_per_v | +7.364 mV/V |
   | 2 | 12 | 12.1 | 3.44 | 0.0396 | 15.8 | 3 | 0.6 | 1 | 2 | 1.5 | 1.46 | 0.19 | 4.11 | 71.6 | tc20_uv_per_c | +266.560  |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 20 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 1. Of 60 candidates, 60 were realisable; rejected — none.
2. **Simulate.** 20 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.023 | 0.004 | **0.004** ✗ | 0.001 | 0.007 | 0.002 |
   | isup_ua (%) | 1.319 | 0.122 | **0.122** ✓ | -0.029 | 0.198 | 3.000 |
   | line_mv_per_v (mV/V) | 6.747 | 4.713 | **4.713** ✗ | -1.570 | 11.619 | 0.500 |
   | psrr_db (dB) | 12.314 | 1.874 | **1.874** ✗ | -1.104 | 17.137 | 1.000 |
   | vref_pp_mv (%) | 9.511 | 16.382 | **18.884** ✗ | 1.778 | 40.622 | 15.000 |
   | tc20_uv_per_c () | 301.891 | 170.105 | **170.105** ✗ | 57.427 | 1230.765 | 20.000 |

4. **Refit tier 2** on all 20 SPICE points so far — the form cross-validation chose: `vref_v` offset, `isup_ua` none, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 1 | 8.81 | 12.5 | 4.11 | 0.0577 | 16.1 | 2 | 0.5 | 0.8 | 2 | 1.2 | 1.76 | 0.137 | 3.6 | 96.1 | tc20_uv_per_c | +1230.765  |
   | 14 | 9.92 | 11.2 | 4.27 | 0.108 | 16.2 | 1 | 0.5 | 0.7 | 1.2 | 2.5 | 1.98 | 0.127 | 1.91 | 29.4 | line_mv_per_v | -11.619 mV/V |
   | 5 | 3.65 | 12.8 | 2.25 | 0.0489 | 12 | 1.5 | 0.6 | 0.8 | 2.5 | 2.5 | 4.27 | 0.225 | 10.2 | 39.6 | psrr_db | -17.137 dB |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 20 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 2. Of 60 candidates, 60 were realisable; rejected — none.
2. **Simulate.** 20 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.004 | 0.002 | **0.001** ✓ | 0.000 | 0.005 | 0.002 |
   | isup_ua (%) | 0.098 | 0.039 | **0.039** ✓ | -0.025 | 0.115 | 3.000 |
   | line_mv_per_v (mV/V) | 0.765 | 0.974 | **0.974** ✗ | -0.049 | 4.635 | 0.500 |
   | psrr_db (dB) | 5.896 | 1.186 | **1.186** ✗ | 0.193 | 9.732 | 1.000 |
   | vref_pp_mv (%) | 21.066 | 19.755 | **19.755** ✗ | -4.868 | 55.430 | 15.000 |
   | tc20_uv_per_c () | 66.594 | 66.348 | **66.348** ✗ | 26.486 | 88.489 | 20.000 |

4. **Refit tier 2** on all 20 SPICE points so far — the form cross-validation chose: `vref_v` offset, `isup_ua` offset, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 18 | 10 | 6.31 | 0.307 | 0.936 | 14.7 | 0.6 | 2 | 3 | 1.2 | 2 | 0.935 | 0.615 | 2.77 | 34.3 | psrr_db | +9.732 dB |
   | 16 | 11.1 | 7.89 | 0.385 | 0.897 | 17 | 0.7 | 1.5 | 2.5 | 1 | 3 | 0.706 | 0.43 | 5.82 | 25 | psrr_db | -4.649 dB |
   | 19 | 9.41 | 9.3 | 0.619 | 0.608 | 17.1 | 0.8 | 2 | 3 | 1.2 | 2 | 1.2 | 0.457 | 2.21 | 61.6 | tc20_uv_per_c | +88.489  |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 20 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 3. Of 60 candidates, 60 were realisable; rejected — none.
2. **Simulate.** 20 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.002 | 0.001 | **0.001** ✓ | -0.000 | 0.001 | 0.002 |
   | isup_ua (%) | 0.107 | 0.048 | **0.023** ✓ | -0.002 | 0.033 | 3.000 |
   | line_mv_per_v (mV/V) | 0.269 | 0.305 | **0.305** ✓ | 0.119 | 0.973 | 0.500 |
   | psrr_db (dB) | 3.741 | 0.265 | **0.265** ✓ | -0.043 | 0.619 | 1.000 |
   | vref_pp_mv (%) | 53.515 | 43.808 | **43.808** ✗ | 7.894 | 59.973 | 15.000 |
   | tc20_uv_per_c () | 25.718 | 34.650 | **21.620** ✗ | -7.909 | 30.846 | 20.000 |

4. **Refit tier 2** on all 20 SPICE points so far — the form cross-validation chose: `vref_v` offset, `isup_ua` offset, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 1 | 10.5 | 7.47 | 0.384 | 0.85 | 16.4 | 0.7 | 2 | 2.5 | 1.2 | 2.5 | 0.829 | 0.673 | 4.5 | 37.8 | vref_pp_mv | +59.973 % |
   | 16 | 10 | 6.86 | 0.71 | 0.76 | 16.4 | 0.7 | 2.5 | 2.5 | 1 | 2 | 0.933 | 0.603 | 3.55 | 28.1 | vref_pp_mv | +44.479 % |
   | 12 | 8.92 | 7.26 | 0.549 | 0.934 | 15.8 | 0.7 | 2.5 | 3 | 1.2 | 2 | 0.814 | 0.581 | 4.03 | 32.3 | vref_pp_mv | +43.734 % |

![Pass 4: error distributions](plots/pass-4.png)

### Pass 5

1. **Draw.** 20 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 4. Of 60 candidates, 60 were realisable; rejected — none.
2. **Simulate.** 20 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.001 | 0.001 | **0.000** ✓ | 0.000 | 0.001 | 0.002 |
   | isup_ua (%) | 0.101 | 0.032 | **0.021** ✓ | 0.007 | 0.025 | 3.000 |
   | line_mv_per_v (mV/V) | 0.283 | 0.343 | **0.343** ✓ | 0.008 | 0.756 | 0.500 |
   | psrr_db (dB) | 3.864 | 0.423 | **0.423** ✓ | 0.076 | 3.634 | 1.000 |
   | vref_pp_mv (%) | 30.298 | 27.303 | **27.303** ✗ | -2.562 | 60.081 | 15.000 |
   | tc20_uv_per_c () | 31.700 | 32.500 | **13.924** ✓ | 4.370 | 28.248 | 20.000 |

4. **Refit tier 2** on all 35 SPICE points so far — the form cross-validation chose: `vref_v` offset, `isup_ua` offset, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 13 | 10.5 | 8.57 | 0.584 | 0.697 | 15 | 0.8 | 1.5 | 2.5 | 1.2 | 2.5 | 0.849 | 0.72 | 3.84 | 30.9 | vref_pp_mv | +60.081 % |
   | 17 | 8.87 | 8.19 | 0.416 | 0.765 | 14.7 | 0.8 | 2.5 | 2.5 | 1 | 2.5 | 0.998 | 0.649 | 4.71 | 27.6 | psrr_db | +3.634 dB |
   | 8 | 10.7 | 7.04 | 0.547 | 1.2 | 16 | 0.8 | 2 | 2 | 1 | 3 | 1.03 | 0.549 | 4.52 | 39.6 | vref_pp_mv | -35.713 % |

![Pass 5: error distributions](plots/pass-5.png)

### Pass 6

1. **Draw.** 20 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 5. Of 60 candidates, 60 were realisable; rejected — none.
2. **Simulate.** 20 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.001 | 0.001 | **0.000** ✓ | -0.000 | 0.000 | 0.002 |
   | isup_ua (%) | 0.073 | 0.038 | **0.017** ✓ | -0.004 | 0.033 | 3.000 |
   | line_mv_per_v (mV/V) | 0.278 | 0.271 | **0.271** ✓ | -0.037 | 0.344 | 0.500 |
   | psrr_db (dB) | 10.298 | 1.182 | **1.182** ✗ | -0.017 | 1.387 | 1.000 |
   | vref_pp_mv (%) | 40.678 | 43.831 | **43.831** ✗ | 9.368 | 66.963 | 15.000 |
   | tc20_uv_per_c () | 28.878 | 29.341 | **13.884** ✓ | -4.343 | 17.537 | 20.000 |

4. **Refit tier 2** on all 43 SPICE points so far — the form cross-validation chose: `vref_v` offset, `isup_ua` offset, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 15 | 9.61 | 9.05 | 0.395 | 0.728 | 15.1 | 0.8 | 2 | 2 | 1 | 2.5 | 0.844 | 0.784 | 4.3 | 36 | vref_pp_mv | +66.963 % |
   | 9 | 9.25 | 7.65 | 0.436 | 0.895 | 16.8 | 0.7 | 1.5 | 2 | 1.5 | 2.5 | 0.94 | 0.667 | 4.48 | 38.6 | vref_pp_mv | +60.307 % |
   | 10 | 8.95 | 7.76 | 0.501 | 0.901 | 16.8 | 0.7 | 1.5 | 2 | 1 | 2.5 | 0.946 | 0.508 | 3.24 | 25.9 | vref_pp_mv | +42.001 % |

![Pass 6: error distributions](plots/pass-6.png)

### Pass 7

1. **Draw.** 20 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 6. Of 60 candidates, 60 were realisable; rejected — none.
2. **Simulate.** 20 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vref_v (V) | 0.008 | 0.003 | **0.004** ✗ | -0.004 | 0.045 | 0.002 |
   | isup_ua (%) | 0.948 | 0.261 | **0.237** ✓ | -0.193 | 2.066 | 3.000 |
   | line_mv_per_v (mV/V) | 3.326 | 3.097 | **3.097** ✗ | -1.978 | 29.340 | 0.500 |
   | psrr_db (dB) | 5.102 | 3.020 | **3.020** ✗ | 2.296 | 28.481 | 1.000 |
   | vref_pp_mv (%) | 38.279 | 49.546 | **49.546** ✗ | 17.280 | 430.273 | 15.000 |
   | tc20_uv_per_c () | 86.617 | 94.767 | **79.136** ✗ | -17.038 | 219.138 | 20.000 |

4. **Refit tier 2** on all 20 SPICE points so far — the form cross-validation chose: `vref_v` none, `isup_ua` none, `line_mv_per_v` none, `psrr_db` none, `vref_pp_mv` none, `tc20_uv_per_c` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | src.gm_id | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | src.L | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_ptat | R_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 19 | 3.07 | 13.8 | 8.47 | 1.4 | 6.82 | 2 | 0.8 | 0.7 | 3 | 1 | 1.12 | 0.859 | 3.08 | 21.6 | line_mv_per_v | -29.340 mV/V |
   | 9 | 3.6 | 13.5 | 8.84 | 1.22 | 5.91 | 2 | 1.2 | 0.7 | 2.5 | 1 | 0.916 | 0.901 | 4.18 | 22.6 | line_mv_per_v | -10.407 mV/V |
   | 11 | 3.78 | 12.9 | 9.06 | 1.55 | 5.8 | 2.5 | 0.8 | 0.7 | 2 | 1.5 | 1.13 | 0.591 | 3.48 | 38.8 | line_mv_per_v | +2.285 mV/V |

![Pass 7: error distributions](plots/pass-7.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| vref_v (V) | none | 0.0116 | 0.001 | 0.002 | 0.085 | 180 |
| isup_ua (%) | none | 0.0058 (ln) | -0.036 | 0.119 | 2.090 | 180 |
| line_mv_per_v (mV/V) | none | 7.0358 | -0.176 | 1.947 | 29.340 | 180 |
| psrr_db (dB) | none | 7.8199 | 0.083 | 1.935 | 28.481 | 180 |
| vref_pp_mv (%) | none | 0.3167 (ln) | 2.120 | 26.416 | 430.273 | 180 |
| tc20_uv_per_c () | none | 63.2044 | 24.701 | 70.494 | 1230.765 | 180 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| vref_v (V) | load.id_w | -0.17 | 0.003 | 0.004 | no |
| isup_ua (%) | src.gm_id | +0.20 | 0.261 | 0.237 | yes |
| line_mv_per_v (mV/V) | load.id_w | -0.25 | 3.097 | 3.097 | no |
| psrr_db (dB) | bias.L | -0.16 | 3.020 | 3.020 | no |
| vref_pp_mv (%) | bias.L | -0.12 | 49.546 | 49.546 | no |
| tc20_uv_per_c () | bias.gm_id | +0.13 | 94.767 | 79.136 | no |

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
