# Forward model — fdda-ina

Generated 2026-11-29 21:50 by `asz forward fdda-ina`. Topology `fdda_cmfb`; testbenches `dido_fdda_AC`, `dido_fdda_OP`, `dido_fdda_CMRR`, `dido_fdda_PSRR`, `dido_fdda_NOISE`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Converged at pass 3.** Every metric's 90th-percentile error on fresh points is inside its tolerance.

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
| MP11 | 1 × 1 of 3.17 | 4 × 1 (1–8 × 1–1) | 3.38 (1.03–14.1) | 3.85 × 3.38 |
| MP1 | 1 × 1 of 285 | 22 × 1 (8–50 × 1–1) | 15.7 (5.46–20) | 15.6 × 15.7 |
| MP2 | 1 × 1 of 285 | 22 × 1 (8–50 × 1–1) | 15.7 (5.46–20) | 15.6 × 15.7 |
| MP12 | 1 × 1 of 3.17 | 4 × 1 (1–8 × 1–1) | 3.38 (1.03–14.1) | 3.85 × 3.38 |
| MP3 | 1 × 1 of 285 | 22 × 1 (8–50 × 1–1) | 15.7 (5.46–20) | 15.6 × 15.7 |
| MP4 | 1 × 1 of 285 | 22 × 1 (8–50 × 1–1) | 15.7 (5.46–20) | 15.6 × 15.7 |
| MP5 | 1 × 1 of 9.45 | 1 × 1 (1–5 × 1–2) | 7.39 (0.211–25) | 2.58 × 7.39 |
| MP7 | 1 × 1 of 0.81 | 2 × 1 (1–4 × 1–1) | 2 (0.515–10) | 2.07 × 2 |
| MN3 | 1 × 1 of 1.14 | 1 × 1 (1–2 × 1–2) | 1.62 (0.224–6.64) | 2.58 × 1.62 |
| MN9 | 1 × 1 of 3.53 | 1 × 1 (1–2 × 1–1) | 2.3 (0.469–8.6) | 2.52 × 2.3 |
| MP6 | 1 × 1 of 9.45 | 1 × 1 (1–5 × 1–2) | 7.39 (0.211–25) | 2.58 × 7.39 |
| MP8 | 1 × 1 of 0.81 | 2 × 1 (1–4 × 1–1) | 2 (0.515–10) | 2.07 × 2 |
| MN4 | 1 × 1 of 1.14 | 1 × 1 (1–2 × 1–2) | 1.62 (0.224–6.64) | 2.58 × 1.62 |
| MN10 | 1 × 1 of 3.53 | 1 × 1 (1–2 × 1–1) | 2.3 (0.469–8.6) | 2.52 × 2.3 |
| MP9 | 1 × 1 of 23.2 | 2 × 1 (1–6 × 1–1) | 5.87 (1.65–19.8) | 5.45 × 5.87 |
| MN1 | 1 × 1 of 49.5 | 2 × 1 (1–6 × 1–1) | 4.92 (0.956–17.6) | 4.87 × 4.92 |
| MP13 | 1 × 1 of 46.5 | 4 × 1 (1–8 × 1–1) | 8.96 (2.07–19) | 9.45 × 8.96 |
| MN2 | 1 × 1 of 49.5 | 2 × 1 (1–6 × 1–1) | 4.92 (0.956–17.6) | 4.87 × 4.92 |
| MN7 | 1 × 1 of 3.53 | 1 × 1 (1–2 × 1–1) | 2.3 (0.469–8.6) | 2.52 × 2.3 |
| MN5 | 1 × 1 of 49.5 | 2 × 1 (1–6 × 1–1) | 4.92 (0.956–17.6) | 4.87 × 4.92 |
| MP10 | 1 × 1 of 23.2 | 2 × 1 (1–6 × 1–1) | 5.87 (1.65–19.8) | 5.45 × 5.87 |
| MN6 | 1 × 1 of 49.5 | 2 × 1 (1–6 × 1–1) | 4.92 (0.956–17.6) | 4.87 × 4.92 |
| MN8 | 1 × 1 of 3.53 | 1 × 1 (1–2 × 1–1) | 2.3 (0.469–8.6) | 2.52 × 2.3 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| gain_db | 75 | 74.53 | +0.468 dB |
| gbw_mhz | 2.205 | 2.146 | +2.745 % |
| pm_deg | 74.73 | 73.42 | +1.314 deg |
| power_uw | 37.8 | 37.79 | +0.007 % |
| vocm_v | 0.9473 | 0.9497 | -0.002 V |
| vnoise_nv_rthz | 789.4 | 777 | +1.608 % |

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
| nfet_01v8 | 22 × 8 × 3 × 7 × 2 | -15.7 … +47.1 | 0.80 … 2.59 | 0.82 … 1.03 | 0.79 … 1.44 | 0.80 … 1.23 | — | — |
| pfet_01v8 | 22 × 11 × 3 × 7 × 2 | -135.2 … +16.8 | 0.52 … 4.09 | 0.89 … 1.08 | 0.64 … 1.20 | 0.94 … 1.23 | 0.04 … 0.78 | 0.03 … 0.33 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | power_uw (%) | vocm_v (V) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.654** ✗<br><sub>tables 98.786 · widths 0.654</sub> | **2.036**<br><sub>tables 61.768 · widths 2.036</sub> | **3.595** ✗<br><sub>tables 8.650 · widths 3.595</sub> | **0.498**<br><sub>tables 13.632 · widths 0.498</sub> | **0.003**<br><sub>tables 0.396 · widths 0.003</sub> | **4.252** ✗<br><sub>tables 4663655.313 · widths 4.252</sub> |
| 1 | 30 | **0.426**<br><sub>tables 201.630 · widths 0.761</sub> | **2.254**<br><sub>tables 33.272 · widths 2.254</sub> | **2.776** ✗<br><sub>tables 9.084 · widths 4.987</sub> | **0.361**<br><sub>tables 13.439 · widths 0.569</sub> | **0.004**<br><sub>tables 0.692 · widths 0.004</sub> | **2.440**<br><sub>tables 173183746.428 · widths 3.141</sub> |
| 2 | 30 | **0.505** ✗<br><sub>tables 36.762 · widths 0.787</sub> | **1.843**<br><sub>tables 53.871 · widths 2.152</sub> | **1.232** ✗<br><sub>tables 7.499 · widths 4.473</sub> | **0.405**<br><sub>tables 14.650 · widths 0.541</sub> | **0.004**<br><sub>tables 0.226 · widths 0.004</sub> | **3.048** ✗<br><sub>tables 6282.702 · widths 3.256</sub> |
| 3 | 30 | **0.335**<br><sub>tables 69.789 · widths 0.768</sub> | **1.526**<br><sub>tables 79.225 · widths 2.059</sub> | **0.651**<br><sub>tables 8.887 · widths 3.779</sub> | **0.382**<br><sub>tables 15.899 · widths 0.587</sub> | **0.003**<br><sub>tables 0.346 · widths 0.005</sub> | **2.946**<br><sub>tables 5268040.671 · widths 3.192</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 3.000 | 0.015 | 3.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 180 candidates, 76 were realisable; rejected — MP11 not saturated: 59, width out of range: 17, no DC solution: KCL VDD: 11, MP12 not saturated: 10, no DC solution: pair gm/ID: 2, no DC solution: pcasc gm/ID: 2, no DC solution: KCL x1.xdut.f_net1: 1, MP5 not saturated: 1, no DC solution: KCL x1.xdut.f_net2: 1.
2. **Simulate.** 60 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 98.786 | 0.654 | **0.654** ✗ | 0.344 | 1.319 | 0.500 |
   | gbw_mhz (%) | 61.768 | 2.036 | **2.036** ✓ | -0.050 | 4.761 | 3.000 |
   | pm_deg (deg) | 8.650 | 3.595 | **3.595** ✗ | 2.211 | 7.437 | 1.000 |
   | power_uw (%) | 13.632 | 0.498 | **0.498** ✓ | -0.231 | 1.129 | 3.000 |
   | vocm_v (V) | 0.396 | 0.003 | **0.003** ✓ | -0.000 | 0.008 | 0.015 |
   | vnoise_nv_rthz (%) | 4663655.313 | 4.252 | **4.252** ✗ | 1.372 | 6.254 | 3.000 |

4. **Refit tier 2** on all 54 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` none, `pm_deg` offset, `power_uw` offset, `vocm_v` none, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 4 | 20.8 | 13.4 | 13 | 14.5 | 13.8 | 15.1 | 16.8 | 15.1 | 0.7 | 0.5 | 1 | 2 | 0.3 | 2 | 2 | 3 | 4.5 | 1.88 | 0.411 | 1.51 | pm_deg | +7.437 deg |
   | 34 | 20.8 | 14.3 | 9.81 | 16.5 | 15.1 | 13.1 | 18.7 | 16.4 | 0.7 | 0.6 | 1 | 2 | 0.8 | 1 | 2 | 2 | 5.07 | 2.13 | 0.252 | 1.39 | pm_deg | +7.019 deg |
   | 43 | 20.5 | 15.1 | 9.96 | 14.9 | 15.8 | 14.8 | 18.7 | 15.4 | 0.7 | 0.8 | 3 | 3 | 0.6 | 3 | 3 | 1 | 4.17 | 2.38 | 0.244 | 1.33 | pm_deg | +5.703 deg |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 0. Of 90 candidates, 38 were realisable; rejected — MP11 not saturated: 31, width out of range: 9, MP12 not saturated: 7, no DC solution: KCL VDD: 3, no DC solution: pcasc gm/ID: 1, MP5 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 201.630 | 0.761 | **0.426** ✓ | 0.054 | 0.633 | 0.500 |
   | gbw_mhz (%) | 33.272 | 2.254 | **2.254** ✓ | 0.627 | 6.979 | 3.000 |
   | pm_deg (deg) | 9.084 | 4.987 | **2.776** ✗ | 0.385 | 3.324 | 1.000 |
   | power_uw (%) | 13.439 | 0.569 | **0.361** ✓ | -0.064 | 0.655 | 3.000 |
   | vocm_v (V) | 0.692 | 0.004 | **0.004** ✓ | -0.000 | 0.008 | 0.015 |
   | vnoise_nv_rthz (%) | 173183746.428 | 3.141 | **2.440** ✓ | -0.428 | 4.433 | 3.000 |

4. **Refit tier 2** on all 81 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `power_uw` offset, `vocm_v` none, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 6 | 20.9 | 11.8 | 11.3 | 16.9 | 12.4 | 13.9 | 17.6 | 13 | 0.5 | 2 | 1 | 2 | 1 | 1 | 1 | 2 | 6.3 | 3 | 0.226 | 1.42 | pm_deg | +3.324 deg |
   | 12 | 20.2 | 14.6 | 14.6 | 16.7 | 11.2 | 12.4 | 23 | 16.2 | 0.7 | 0.3 | 2 | 3 | 1 | 3 | 2 | 2 | 4.05 | 1.49 | 0.404 | 1.48 | pm_deg | +3.208 deg |
   | 10 | 20.6 | 12.7 | 14.4 | 13.8 | 15.1 | 14.7 | 20 | 12.4 | 0.5 | 2 | 2 | 2 | 0.7 | 1 | 2 | 3 | 5.77 | 2.67 | 0.422 | 1.53 | pm_deg | +2.923 deg |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 1. Of 90 candidates, 39 were realisable; rejected — MP11 not saturated: 33, width out of range: 6, MP12 not saturated: 6, no DC solution: KCL VDD: 4, no DC solution: pcasc gm/ID: 1, no DC solution: KCL x1.xdut.f_net1: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 36.762 | 0.787 | **0.505** ✗ | 0.067 | 0.713 | 0.500 |
   | gbw_mhz (%) | 53.871 | 2.152 | **1.843** ✓ | -0.055 | 2.322 | 3.000 |
   | pm_deg (deg) | 7.499 | 4.473 | **1.232** ✗ | 0.201 | 1.413 | 1.000 |
   | power_uw (%) | 14.650 | 0.541 | **0.405** ✓ | 0.044 | 0.611 | 3.000 |
   | vocm_v (V) | 0.226 | 0.004 | **0.004** ✓ | -0.000 | 0.006 | 0.015 |
   | vnoise_nv_rthz (%) | 6282.702 | 3.256 | **3.048** ✗ | 0.010 | 3.557 | 3.000 |

4. **Refit tier 2** on all 110 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `power_uw` linear, `vocm_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 18 | 20.5 | 15.9 | 11.1 | 14 | 16.2 | 15.9 | 18.8 | 14.8 | 0.4 | 1 | 1 | 3 | 0.4 | 2 | 2 | 1 | 3.67 | 0.677 | 0.249 | 1.57 | gain_db | +0.713 dB |
   | 2 | 17.6 | 13.1 | 12.1 | 14.9 | 14.3 | 14.2 | 23.6 | 13.6 | 0.3 | 0.6 | 2 | 2 | 0.6 | 2 | 2 | 2 | 2.01 | 3.25 | 0.289 | 1.44 | pm_deg | +1.413 deg |
   | 11 | 19.8 | 15.2 | 14.1 | 13.2 | 11.7 | 15.4 | 18.1 | 12 | 0.6 | 2 | 2 | 1 | 0.5 | 2 | 1 | 2 | 6.25 | 1.28 | 0.392 | 1.37 | pm_deg | +1.357 deg |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 2. Of 90 candidates, 37 were realisable; rejected — MP11 not saturated: 25, width out of range: 12, no DC solution: KCL VDD: 7, MP12 not saturated: 6, no DC solution: KCL x1.xdut.f_net2: 2, no DC solution: pcasc gm/ID: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 69.789 | 0.768 | **0.335** ✓ | -0.039 | 0.413 | 0.500 |
   | gbw_mhz (%) | 79.225 | 2.059 | **1.526** ✓ | -0.366 | 2.255 | 3.000 |
   | pm_deg (deg) | 8.887 | 3.779 | **0.651** ✓ | -0.109 | 0.929 | 1.000 |
   | power_uw (%) | 15.899 | 0.587 | **0.382** ✓ | 0.061 | 0.504 | 3.000 |
   | vocm_v (V) | 0.346 | 0.005 | **0.003** ✓ | -0.001 | 0.005 | 0.015 |
   | vnoise_nv_rthz (%) | 5268040.671 | 3.192 | **2.946** ✓ | 0.282 | 3.816 | 3.000 |

4. **Refit tier 2** on all 139 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `power_uw` linear, `vocm_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 11 | 19.1 | 14.9 | 10.7 | 17.2 | 12.3 | 15.7 | 22.3 | 11.9 | 0.5 | 0.4 | 2 | 3 | 0.6 | 2 | 2 | 1 | 2.76 | 1.27 | 0.445 | 1.49 | vnoise_nv_rthz | +3.816 % |
   | 14 | 20 | 14.4 | 14.8 | 17 | 16.4 | 16.9 | 16.4 | 14.1 | 0.4 | 0.7 | 0.9 | 2 | 0.4 | 1 | 3 | 3 | 3.7 | 0.686 | 0.31 | 1.43 | vnoise_nv_rthz | -3.031 % |
   | 28 | 17.5 | 15.4 | 11 | 16.6 | 11.6 | 15.1 | 17.1 | 13.5 | 0.4 | 1 | 3 | 2 | 0.9 | 2 | 1 | 2 | 2.13 | 2.69 | 0.306 | 1.45 | vnoise_nv_rthz | +2.953 % |

![Pass 3: error distributions](plots/pass-3.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | linear | 0.2184 | 0.000 | 0.299 | 0.540 | 139 |
| gbw_mhz (%) | linear | 0.0111 (ln) | 0.003 | 1.252 | 2.852 | 139 |
| pm_deg (deg) | linear | 0.5987 | -0.000 | 0.716 | 1.492 | 139 |
| power_uw (%) | linear | 0.0024 (ln) | 0.000 | 0.288 | 0.512 | 139 |
| vocm_v (V) | linear | 0.0019 | -0.000 | 0.003 | 0.005 | 139 |
| vnoise_nv_rthz (%) | linear | 0.0154 (ln) | 0.007 | 1.945 | 3.008 | 139 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | MN3.W | -0.60 | 0.768 | 0.335 | yes |
| gbw_mhz (%) | MP11.W | +0.47 | 2.059 | 1.526 | yes |
| pm_deg (deg) | MP1.W | +0.81 | 3.779 | 0.651 | yes |
| power_uw (%) | MN9.W | +0.55 | 0.587 | 0.382 | yes |
| vocm_v (V) | MP11.W | +0.58 | 0.005 | 0.003 | yes |
| vnoise_nv_rthz (%) | pair.L | -0.45 | 3.192 | 2.946 | yes |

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
