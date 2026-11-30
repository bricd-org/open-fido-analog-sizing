# Forward model — fdda-ina-corners

Generated 2026-11-29 07:02 by `asz forward fdda-ina-corners`. Topology `fdda_cmfb`; testbenches `dido_fdda_AC`, `dido_fdda_OP`, `dido_fdda_CMRR`, `dido_fdda_PSRR`, `dido_fdda_NOISE`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 5 passes.** Inside tolerance on fresh points at every corner: gain_db, pm_deg, power_uw, vocm_v. Still outside: gbw_mhz (at ss), vnoise_nv_rthz (at ss, ff) — see [where the error is left](#7--where-the-error-is-left).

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
| pair | MP1, MP2, MP3, MP4 | 17 – 21 | 0.3 – 0.8 |
| tail | MP11, MP12 | 11 – 16 | 0.3 – 2 |
| sink | MN9, MN10, MN7, MN8 | 9 – 15 | 0.5 – 3 |
| ncasc | MN3, MN4 | 12 – 18 | 1 – 3 |
| pcasc | MP7, MP8 | 11 – 17 | 0.3 – 2 |
| pload | MP13, MP5, MP6 | 11 – 17 | 1 – 3 |
| cmfb_pair | MN1, MN2, MN5, MN6 | 16 – 24 | 1 – 3 |
| cmfb_load | MP9, MP10 | 11 – 17 | 1 – 3 |

- `I_tail`: 2 – 10 µA (MP11's drain current, solved through V1)

- `I_casc`: 0.6 – 4 µA (MN3's drain current, solved through V2)

- `V_fold`: 0.2 – 0.45 V (the voltage at MN9.d, held by solving V3)

- `V_load`: 1.3 – 1.6 V (the voltage at MP5.d, held by solving V4)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| MP11 | 1 × 1 of 3.17 | 4 × 1 (1–8 × 1–1) | 3.46 (1.03–14.1) | 3.85 × 3.46 |
| MP1 | 1 × 1 of 285 | 22 × 1 (8–50 × 1–1) | 15.3 (5.46–20) | 15.5 × 15.3 |
| MP2 | 1 × 1 of 285 | 22 × 1 (8–50 × 1–1) | 15.3 (5.46–20) | 15.5 × 15.3 |
| MP12 | 1 × 1 of 3.17 | 4 × 1 (1–8 × 1–1) | 3.46 (1.03–14.1) | 3.85 × 3.46 |
| MP3 | 1 × 1 of 285 | 22 × 1 (8–50 × 1–1) | 15.3 (5.46–20) | 15.5 × 15.3 |
| MP4 | 1 × 1 of 285 | 22 × 1 (8–50 × 1–1) | 15.3 (5.46–20) | 15.5 × 15.3 |
| MP5 | 1 × 1 of 9.45 | 1 × 1 (1–5 × 1–1) | 7.27 (0.636–25.8) | 2.58 × 7.27 |
| MP7 | 1 × 1 of 0.81 | 2 × 1 (1–10 × 1–1) | 2.1 (0.522–10) | 2.07 × 2.1 |
| MN3 | 1 × 1 of 1.14 | 1 × 1 (1–2 × 1–2) | 1.63 (0.224–6.84) | 2.58 × 1.63 |
| MN9 | 1 × 1 of 3.53 | 1 × 1 (1–2 × 1–1) | 2.22 (0.469–8.6) | 2.52 × 2.22 |
| MP6 | 1 × 1 of 9.45 | 1 × 1 (1–5 × 1–1) | 7.27 (0.636–25.8) | 2.58 × 7.27 |
| MP8 | 1 × 1 of 0.81 | 2 × 1 (1–10 × 1–1) | 2.1 (0.522–10) | 2.07 × 2.1 |
| MN4 | 1 × 1 of 1.14 | 1 × 1 (1–2 × 1–2) | 1.63 (0.224–6.84) | 2.58 × 1.63 |
| MN10 | 1 × 1 of 3.53 | 1 × 1 (1–2 × 1–1) | 2.22 (0.469–8.6) | 2.52 × 2.22 |
| MP9 | 1 × 1 of 23.2 | 2 × 1 (1–8 × 1–1) | 5.87 (1.65–19.8) | 5.45 × 5.87 |
| MN1 | 1 × 1 of 49.5 | 2 × 1 (1–6 × 1–1) | 5.36 (1.28–19.4) | 4.87 × 5.36 |
| MP13 | 1 × 1 of 46.5 | 4 × 1 (1–8 × 1–1) | 8.73 (2.07–19.6) | 9.45 × 8.73 |
| MN2 | 1 × 1 of 49.5 | 2 × 1 (1–6 × 1–1) | 5.36 (1.28–19.4) | 4.87 × 5.36 |
| MN7 | 1 × 1 of 3.53 | 1 × 1 (1–2 × 1–1) | 2.22 (0.469–8.6) | 2.52 × 2.22 |
| MN5 | 1 × 1 of 49.5 | 2 × 1 (1–6 × 1–1) | 5.36 (1.28–19.4) | 4.87 × 5.36 |
| MP10 | 1 × 1 of 23.2 | 2 × 1 (1–8 × 1–1) | 5.87 (1.65–19.8) | 5.45 × 5.87 |
| MN6 | 1 × 1 of 49.5 | 2 × 1 (1–6 × 1–1) | 5.36 (1.28–19.4) | 4.87 × 5.36 |
| MN8 | 1 × 1 of 3.53 | 1 × 1 (1–2 × 1–1) | 2.22 (0.469–8.6) | 2.52 × 2.22 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| gain_db | 74.59 | 74.53 | +0.058 dB |
| gbw_mhz | 2.148 | 2.146 | +0.070 % |
| pm_deg | 74.44 | 73.42 | +1.022 deg |
| power_uw | 37.8 | 37.79 | +0.007 % |
| vocm_v | 0.9473 | 0.9497 | -0.002 V |
| vnoise_nv_rthz | 789.5 | 777 | +1.616 % |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MP11 | 4.682 µA | 4.703 µA | 10.15 | 10.00 | 1.1022 | 1.1015 | 0.1495 | 0.1477 |
| MP1 | 3.337 µA | 3.412 µA | 18.31 | 18.50 | 0.7505 | 0.7509 | 1.3242 | 1.3220 |
| MP2 | 1.345 µA | 1.292 µA | 20.22 | 20.73 | 0.7032 | 0.7012 | 1.3242 | 1.3220 |
| MP12 | 4.682 µA | 4.703 µA | 10.15 | 10.00 | 1.1022 | 1.1015 | 0.1495 | 0.1477 |
| MP3 | 3.337 µA | 3.412 µA | 18.31 | 18.50 | 0.7505 | 0.7509 | 1.3242 | 1.3220 |
| MP4 | 1.345 µA | 1.292 µA | 20.22 | 20.73 | 0.7032 | 0.7012 | 1.3242 | 1.3220 |
| MP5 | 0.568 µA | 0.547 µA | 16.03 | 16.19 | 1.0660 | 1.0640 | 0.3948 | 0.3979 |
| MP7 | 0.568 µA | 0.547 µA | 14.41 | 14.13 | 1.0662 | 1.0627 | 0.4579 | 0.4516 |
| MN3 | 0.568 µA | 0.547 µA | 15.80 | 15.18 | 0.7339 | 0.7312 | 0.6210 | 0.6207 |
| MN9 | 5.250 µA | 5.250 µA | 12.39 | 12.15 | 0.7133 | 0.7131 | 0.3263 | 0.3285 |
| MP6 | 0.568 µA | 0.547 µA | 16.03 | 16.19 | 1.0660 | 1.0640 | 0.3948 | 0.3979 |
| MP8 | 0.568 µA | 0.547 µA | 14.41 | 14.13 | 1.0662 | 1.0627 | 0.4579 | 0.4516 |
| MN4 | 0.568 µA | 0.547 µA | 15.80 | 15.18 | 0.7339 | 0.7312 | 0.6210 | 0.6207 |
| MN10 | 5.250 µA | 5.250 µA | 12.39 | 12.15 | 0.7133 | 0.7131 | 0.3263 | 0.3285 |
| MP9 | 3.939 µA | 3.990 µA | 13.05 | 13.07 | 1.1396 | 1.1407 | 1.1396 | 1.1406 |
| MN1 | 3.939 µA | 3.990 µA | 22.30 | 22.50 | 0.6225 | 0.6236 | 0.3356 | 0.3332 |
| MP13 | 2.620 µA | 2.517 µA | 16.19 | 16.33 | 1.0660 | 1.0640 | 1.0660 | 1.0640 |
| MN2 | 1.310 µA | 1.258 µA | 24.02 | 24.18 | 0.5752 | 0.5739 | 0.4092 | 0.4099 |
| MN7 | 5.249 µA | 5.248 µA | 12.39 | 12.15 | 0.7133 | 0.7131 | 0.3248 | 0.3256 |
| MN5 | 1.310 µA | 1.258 µA | 24.02 | 24.18 | 0.5752 | 0.5739 | 0.4092 | 0.4099 |
| MP10 | 3.939 µA | 3.990 µA | 13.05 | 13.07 | 1.1396 | 1.1407 | 1.1396 | 1.1406 |
| MN6 | 3.939 µA | 3.990 µA | 22.30 | 22.50 | 0.6225 | 0.6236 | 0.3356 | 0.3332 |
| MN8 | 5.249 µA | 5.248 µA | 12.39 | 12.15 | 0.7133 | 0.7131 | 0.3248 | 0.3256 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge. Every width is a finger's — ngspice bins a multi-finger transistor by W/nf — and the same transistor drawn as three fingers gives the share of Cdd and Css one diffusion strip carries, which a plan's shared strips save (JD, JS).

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor | JD strip share | JS strip share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nfet_01v8 | 22 × 8 × 3 × 7 × 2 | -15.7 … +47.1 | 0.80 … 2.59 | 0.91 … 1.03 | 0.83 … 1.44 | 0.86 … 1.22 | 0.04 … 0.53 | 0.04 … 0.23 |
| pfet_01v8 | 22 × 11 × 3 × 7 × 2 | -135.2 … +16.8 | 0.52 … 4.09 | 0.89 … 1.08 | 0.64 … 1.20 | 0.94 … 1.23 | 0.04 … 0.78 | 0.03 … 0.33 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | power_uw (%) | vocm_v (V) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.334**<br><sub>tables 28.445 · widths 0.334</sub> | **2.172**<br><sub>tables 57.993 · widths 2.172</sub> | **2.995** ✗<br><sub>tables 8.203 · widths 2.995</sub> | **0.494**<br><sub>tables 13.961 · widths 0.494</sub> | **0.003**<br><sub>tables 0.194 · widths 0.003</sub> | **3.528** ✗<br><sub>tables 2913.246 · widths 3.528</sub> |
| 1 | 30 | **0.298**<br><sub>tables 202.328 · widths 0.298</sub> | **1.740**<br><sub>tables 35.787 · widths 1.675</sub> | **1.931** ✗<br><sub>tables 4.485 · widths 3.842</sub> | **0.379**<br><sub>tables 12.334 · widths 0.563</sub> | **0.004**<br><sub>tables 0.692 · widths 0.004</sub> | **2.259**<br><sub>tables 176639917.647 · widths 2.987</sub> |
| 2 | 30 | **0.290**<br><sub>tables 43.618 · widths 0.345</sub> | **1.344**<br><sub>tables 80.795 · widths 1.925</sub> | **1.162** ✗<br><sub>tables 7.500 · widths 3.804</sub> | **0.383**<br><sub>tables 14.130 · widths 0.496</sub> | **0.004**<br><sub>tables 0.299 · widths 0.004</sub> | **2.989**<br><sub>tables 13810.564 · widths 3.497</sub> |
| 3 | 30 | **0.236**<br><sub>tables 30.624 · widths 0.246</sub> | **1.219**<br><sub>tables 60.776 · widths 1.907</sub> | **0.608**<br><sub>tables 8.529 · widths 3.051</sub> | **0.380**<br><sub>tables 15.899 · widths 0.580</sub> | **0.003**<br><sub>tables 0.202 · widths 0.003</sub> | **2.675**<br><sub>tables 8645.800 · widths 3.148</sub> |
| 4 | 30 | **0.272**<br><sub>tables 9.474 · widths 0.387</sub> | **1.162**<br><sub>tables 59.982 · widths 2.309</sub> | **0.690**<br><sub>tables 8.430 · widths 2.550</sub> | **0.355**<br><sub>tables 13.123 · widths 0.562</sub> | **0.003**<br><sub>tables 0.121 · widths 0.003</sub> | **2.112**<br><sub>tables 371.075 · widths 3.744</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 3.000 | 0.015 | 3.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 180 candidates, 61 were realisable; rejected — MP11 not saturated: 57, width out of range: 17, MP12 not saturated: 12, no DC solution: KCL VDD: 11, at ff: MP11 not saturated: 8, no DC solution: pair gm/ID: 2, no DC solution: pcasc gm/ID: 2, at ss: MP11 not saturated: 2, at ff: MP6 not saturated: 1, at ss: MP12 not saturated: 1, at ff: MN8 not saturated: 1, no DC solution: KCL x1.xdut.f_net2: 1, at ff: MP5 not saturated: 1, MP5 not saturated: 1, no DC solution: KCL x1.xdut.f_net1: 1, at ff: MP12 not saturated: 1.
2. **Simulate.** 60 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 28.445 | 0.334 | **0.334** ✓ | 0.062 | 0.546 | 0.500 |
   | gbw_mhz (%) | 57.993 | 2.172 | **2.172** ✓ | -0.927 | 3.902 | 3.000 |
   | pm_deg (deg) | 8.203 | 2.995 | **2.995** ✗ | 1.911 | 6.872 | 1.000 |
   | power_uw (%) | 13.961 | 0.494 | **0.494** ✓ | -0.202 | 0.666 | 3.000 |
   | vocm_v (V) | 0.194 | 0.003 | **0.003** ✓ | -0.000 | 0.008 | 0.015 |
   | vnoise_nv_rthz (%) | 2913.246 | 3.528 | **3.528** ✗ | 1.303 | 6.264 | 3.000 |

4. **Refit tier 2** on all 55 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` offset, `pm_deg` offset, `power_uw` offset, `vocm_v` none, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 29 | 20.8 | 14.3 | 9.81 | 16.5 | 15.1 | 13.1 | 18.7 | 16.4 | 0.7 | 0.6 | 1 | 2 | 0.8 | 1 | 2 | 2 | 5.07 | 2.13 | 0.252 | 1.39 | pm_deg | +6.872 deg |
   | 35 | 20.5 | 15.1 | 9.96 | 14.9 | 15.8 | 14.8 | 18.7 | 15.4 | 0.7 | 0.8 | 3 | 3 | 0.6 | 3 | 3 | 1 | 4.17 | 2.38 | 0.244 | 1.33 | pm_deg | +5.676 deg |
   | 16 | 20.2 | 15.5 | 14.5 | 16.2 | 15.8 | 13.6 | 23.1 | 17 | 0.5 | 2 | 2 | 2 | 0.35 | 1 | 1 | 3 | 6.09 | 1.85 | 0.327 | 1.51 | pm_deg | +4.494 deg |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 0. Of 90 candidates, 31 were realisable; rejected — MP11 not saturated: 35, width out of range: 9, MP12 not saturated: 3, at ss: MP11 not saturated: 3, no DC solution: KCL VDD: 3, at ff: MP11 not saturated: 2, at ff: MN8 not saturated: 1, no DC solution: pcasc gm/ID: 1, at ff: MN7 not saturated: 1, MP6 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 202.328 | 0.298 | **0.298** ✓ | 0.062 | 0.551 | 0.500 |
   | gbw_mhz (%) | 35.787 | 1.675 | **1.740** ✓ | 0.238 | 2.847 | 3.000 |
   | pm_deg (deg) | 4.485 | 3.842 | **1.931** ✗ | 0.196 | 3.605 | 1.000 |
   | power_uw (%) | 12.334 | 0.563 | **0.379** ✓ | -0.090 | 0.626 | 3.000 |
   | vocm_v (V) | 0.692 | 0.004 | **0.004** ✓ | -0.000 | 0.006 | 0.015 |
   | vnoise_nv_rthz (%) | 176639917.647 | 2.987 | **2.259** ✓ | -0.338 | 3.720 | 3.000 |

4. **Refit tier 2** on all 81 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `power_uw` linear, `vocm_v` linear, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 5 | 20.9 | 11.8 | 11.3 | 16.9 | 12.4 | 13.9 | 17.6 | 13 | 0.5 | 2 | 1 | 2 | 1 | 1 | 1 | 2 | 6.3 | 3 | 0.226 | 1.42 | pm_deg | +3.605 deg |
   | 9 | 20.6 | 12.7 | 14.4 | 13.8 | 15.1 | 14.7 | 20 | 12.4 | 0.5 | 2 | 2 | 2 | 0.7 | 1 | 2 | 3 | 5.77 | 2.67 | 0.422 | 1.53 | pm_deg | +2.898 deg |
   | 24 | 20.8 | 13.1 | 10.4 | 13.7 | 11.7 | 13.1 | 18.8 | 14.1 | 0.5 | 1 | 0.6 | 2 | 0.9 | 2 | 3 | 2 | 5.04 | 3.86 | 0.216 | 1.44 | pm_deg | +2.052 deg |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 1. Of 90 candidates, 35 were realisable; rejected — MP11 not saturated: 33, width out of range: 6, MP12 not saturated: 6, no DC solution: KCL VDD: 4, at ff: MP11 not saturated: 2, at ff: MN8 not saturated: 1, no DC solution: pcasc gm/ID: 1, no DC solution: KCL x1.xdut.f_net1: 1, at ff: MN7 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 43.618 | 0.345 | **0.290** ✓ | 0.020 | 0.466 | 0.500 |
   | gbw_mhz (%) | 80.795 | 1.925 | **1.344** ✓ | 0.154 | 1.865 | 3.000 |
   | pm_deg (deg) | 7.500 | 3.804 | **1.162** ✗ | 0.091 | 1.209 | 1.000 |
   | power_uw (%) | 14.130 | 0.496 | **0.383** ✓ | 0.025 | 0.419 | 3.000 |
   | vocm_v (V) | 0.299 | 0.004 | **0.004** ✓ | -0.000 | 0.005 | 0.015 |
   | vnoise_nv_rthz (%) | 13810.564 | 3.497 | **2.989** ✓ | 0.247 | 3.641 | 3.000 |

4. **Refit tier 2** on all 108 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `power_uw` linear, `vocm_v` none, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 13 | 19.1 | 13.9 | 9.03 | 15.4 | 11.6 | 15 | 17.5 | 16.6 | 0.3 | 0.35 | 3 | 2 | 2 | 2 | 2 | 2 | 3.47 | 1.23 | 0.252 | 1.38 | vnoise_nv_rthz | +3.641 % |
   | 9 | 20.6 | 12.9 | 12.3 | 14.3 | 15.3 | 16.7 | 22.4 | 11.8 | 0.35 | 0.35 | 2 | 3 | 0.35 | 1 | 1 | 3 | 7.27 | 1.08 | 0.347 | 1.31 | pm_deg | +1.209 deg |
   | 21 | 19.6 | 13 | 10.8 | 17.8 | 11.4 | 16.3 | 17.4 | 17 | 0.4 | 0.6 | 1 | 3 | 0.5 | 2 | 1 | 3 | 4.94 | 2.46 | 0.272 | 1.35 | pm_deg | -1.192 deg |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 2. Of 90 candidates, 34 were realisable; rejected — MP11 not saturated: 26, width out of range: 12, no DC solution: KCL VDD: 7, MP12 not saturated: 5, at ff: MP11 not saturated: 2, no DC solution: KCL x1.xdut.f_net2: 1, at ss: MP11 not saturated: 1, no DC solution: KCL x1.xdut.f_net1: 1, no DC solution: pcasc gm/ID: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 30.624 | 0.246 | **0.236** ✓ | -0.040 | 0.444 | 0.500 |
   | gbw_mhz (%) | 60.776 | 1.907 | **1.219** ✓ | -0.215 | 2.276 | 3.000 |
   | pm_deg (deg) | 8.529 | 3.051 | **0.608** ✓ | -0.130 | 0.877 | 1.000 |
   | power_uw (%) | 15.899 | 0.580 | **0.380** ✓ | 0.086 | 0.459 | 3.000 |
   | vocm_v (V) | 0.202 | 0.003 | **0.003** ✓ | -0.001 | 0.007 | 0.015 |
   | vnoise_nv_rthz (%) | 8645.800 | 3.148 | **2.675** ✓ | 0.305 | 3.131 | 3.000 |

4. **Refit tier 2** on all 138 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `power_uw` linear, `vocm_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 26 | 20.1 | 15 | 12.8 | 12.5 | 15.7 | 12.4 | 23.2 | 15.2 | 0.6 | 0.5 | 0.5 | 2 | 2 | 2 | 2 | 1 | 2.66 | 1.33 | 0.284 | 1.53 | vnoise_nv_rthz | +3.131 % |
   | 16 | 18.2 | 15.6 | 9.2 | 16.8 | 12.5 | 11.5 | 16.5 | 13.8 | 0.35 | 2 | 1 | 1 | 0.5 | 1 | 2 | 2 | 4.91 | 0.894 | 0.203 | 1.41 | vnoise_nv_rthz | +2.942 % |
   | 13 | 20.1 | 15.4 | 9.37 | 16.7 | 14.5 | 13.8 | 23.9 | 12.3 | 0.7 | 0.7 | 3 | 1 | 1 | 1 | 2 | 2 | 2.06 | 3.67 | 0.362 | 1.44 | vnoise_nv_rthz | +2.717 % |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 3. Of 90 candidates, 31 were realisable; rejected — MP11 not saturated: 27, width out of range: 10, no DC solution: KCL VDD: 9, MP12 not saturated: 4, at ss: MP11 not saturated: 4, at ff: MN8 not saturated: 1, at ff: MP11 not saturated: 1, at ff: MP12 not saturated: 1, at ss: MP12 not saturated: 1, no DC solution: pair gm/ID: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 9.474 | 0.387 | **0.272** ✓ | 0.007 | 0.347 | 0.500 |
   | gbw_mhz (%) | 59.982 | 2.309 | **1.162** ✓ | 0.089 | 2.904 | 3.000 |
   | pm_deg (deg) | 8.430 | 2.550 | **0.690** ✓ | -0.032 | 2.167 | 1.000 |
   | power_uw (%) | 13.123 | 0.562 | **0.355** ✓ | -0.035 | 0.404 | 3.000 |
   | vocm_v (V) | 0.121 | 0.003 | **0.003** ✓ | 0.000 | 0.006 | 0.015 |
   | vnoise_nv_rthz (%) | 371.075 | 3.744 | **2.112** ✓ | -0.112 | 3.337 | 3.000 |

4. **Refit tier 2** on all 167 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `power_uw` linear, `vocm_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 7 | 17.9 | 15.3 | 13 | 16.3 | 17 | 11.2 | 21.1 | 14.6 | 0.35 | 0.4 | 1 | 2 | 0.3 | 2 | 2 | 1 | 4.27 | 3.24 | 0.379 | 1.44 | pm_deg | +2.167 deg |
   | 9 | 20.1 | 13.7 | 12.7 | 13 | 16.9 | 13.3 | 18.6 | 15.2 | 0.5 | 0.5 | 2 | 2 | 0.4 | 2 | 2 | 3 | 9.07 | 4 | 0.414 | 1.47 | pm_deg | +2.068 deg |
   | 25 | 19.7 | 14.4 | 11.2 | 16.4 | 15 | 13.9 | 20.8 | 16.3 | 0.5 | 2 | 0.6 | 3 | 0.3 | 2 | 1 | 2 | 2.75 | 1.46 | 0.392 | 1.42 | vnoise_nv_rthz | +3.337 % |

![Pass 4: error distributions](plots/pass-4.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | linear | 0.1710 | 0.000 | 0.235 | 0.491 | 167 |
| gbw_mhz (%) | linear | 0.0071 (ln) | 0.002 | 0.962 | 2.094 | 167 |
| pm_deg (deg) | linear | 0.5090 | -0.000 | 0.540 | 1.731 | 167 |
| power_uw (%) | linear | 0.0022 (ln) | 0.000 | 0.284 | 0.575 | 167 |
| vocm_v (V) | linear | 0.0018 | 0.000 | 0.002 | 0.005 | 167 |
| vnoise_nv_rthz (%) | linear | 0.0134 (ln) | 0.007 | 1.835 | 3.320 | 167 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | MP11.W | +0.52 | 0.387 | 0.272 | yes |
| gbw_mhz (%) | MP11.W | +0.57 | 2.309 | 1.162 | yes |
| pm_deg (deg) | MP1.W | +0.79 | 2.550 | 0.690 | yes |
| power_uw (%) | MN9.W | +0.51 | 0.562 | 0.355 | yes |
| vocm_v (V) | MP11.W | +0.57 | 0.003 | 0.003 | yes |
| vnoise_nv_rthz (%) | MP11.W | -0.43 | 3.744 | 2.112 | yes |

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

## Process corners

Design mode runs at the reference corner, **tt**; every other corner evaluates the same sizes on its own lookup tables and width characterization, with its own tier-2 calibration, and SPICE runs the same decks with the `.lib` section of that corner. The model has converged when every corner is inside tolerance.

**The circuit as drawn** (model before tier 2, against SPICE):

| metric | tt model | tt SPICE | ss model | ss SPICE | ff model | ff SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| gain_db | 74.59 | 74.53 | 75.09 | 75.05 | 73.99 | 73.95 |
| gbw_mhz | 2.148 | 2.146 | 1.729 | 1.743 | 2.549 | 2.561 |
| pm_deg | 74.44 | 73.42 | 73.44 | 72.59 | 75.13 | 74.11 |
| power_uw | 37.8 | 37.79 | 30.15 | 30.26 | 46.41 | 46.47 |
| vocm_v | 0.9473 | 0.9497 | 0.9522 | 0.9528 | 0.9477 | 0.9495 |
| vnoise_nv_rthz | 789.5 | 777 | 849.5 | 831.5 | 753.9 | 738.2 |

**p90 |error| on the last pass's fresh points** (surrogate):

| metric | tolerance | tt | ss | ff |
| --- | ---: | ---: | ---: | ---: |
| gain_db (dB) | 0.5 | 0.272 | 0.339 | 0.495 |
| gbw_mhz (%) | 3 | 1.16 | 4.16 | 2.35 |
| pm_deg (deg) | 1 | 0.69 | 0.997 | 0.856 |
| power_uw (%) | 3 | 0.355 | 1.11 | 1.14 |
| vocm_v (V) | 0.015 | 0.00264 | 0.00653 | 0.00457 |
| vnoise_nv_rthz (%) | 3 | 2.11 | 5.31 | 3.48 |
