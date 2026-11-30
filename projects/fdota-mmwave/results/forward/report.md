# Forward model — fdota-mmwave

Generated 2026-11-29 10:48 by `asz forward fdota-mmwave`. Topology `fdota_mmwave`; testbenches `dido_fdota_OP`, `dido_fdota_AC`, `dido_fdota_NOISE`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 6 passes.** Inside tolerance on fresh points at every corner: gbw_mhz, isup_ua, power_uw, vnoise_nv_rthz. Still outside: gain_db (at ss), pm_deg (at ss), vocm_v (at ss, ff) — see [where the error is left](#7--where-the-error-is-left).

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
| pair | M8, M9 | 14 – 26 | 0.5 – 2 |
| ncasc | M11, M16 | 10 – 22 | 1 – 4.8 |
| pcasc | M12, M17 | 4 – 10 | 1 – 4.8 |
| sink | M44, M10, M14, M7 | 10 – 20 | 2 – 4.8 |

- `I_B`: 5 – 20 µA (IB's value)

- `K_s`: 0.5 – 2 (the width ratio M10/M44)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1; fixed: M1 1x6, M2 1x6, M3 1x6, M4 1x6, M5 1x18, M6 1x6, M13 1x6, M15 1x12, M18 1x12, M19 1x18, M20 1x4, M21 1x4, M22 1x4, M23 1x4, M26 1x4, M27 1x56, M41 1x50, M42 1x2, M43 1x18, M45 1x1, M46 1x4, M47 1x4, M48 1x8, M49 1x8, M50 1x4, M56 1x8, M57 1x8. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| M41 | 1 × 50 of 3 | 1 × 50 (1–1 × 50–50) | 3 (3–3) | 5.38 × 150 |
| M42 | 1 × 2 of 3 | 1 × 2 (1–1 × 2–2) | 3 (3–3) | 5.38 × 6 |
| M43 | 1 × 18 of 3 | 1 × 18 (1–1 × 18–18) | 3 (3–3) | 5.38 × 54 |
| M44 | 1 × 18 of 3 | 2 × 1 (1–6 × 1–1) | 7.24 (2.04–19.6) | 6.87 × 7.24 |
| M45 | 1 × 1 of 3 | 1 × 1 (1–1 × 1–1) | 3 (3–3) | 5.38 × 3 |
| M46 | 1 × 4 of 3 | 1 × 4 (1–1 × 4–4) | 3 (3–3) | 5.38 × 12 |
| M47 | 1 × 4 of 3 | 1 × 4 (1–1 × 4–4) | 3 (3–3) | 5.38 × 12 |
| M48 | 1 × 8 of 2 | 1 × 8 (1–1 × 8–8) | 2 (2–2) | 1.38 × 16 |
| M49 | 1 × 8 of 2 | 1 × 8 (1–1 × 8–8) | 2 (2–2) | 1.38 × 16 |
| M50 | 1 × 4 of 3 | 1 × 4 (1–1 × 4–4) | 3 (3–3) | 5.38 × 12 |
| M56 | 1 × 8 of 2 | 1 × 8 (1–1 × 8–8) | 2 (2–2) | 1.38 × 16 |
| M57 | 1 × 8 of 2 | 1 × 8 (1–1 × 8–8) | 2 (2–2) | 1.38 × 16 |
| M1 | 1 × 6 of 3 | 1 × 6 (1–1 × 6–6) | 3 (3–3) | 5.38 × 18 |
| M5 | 1 × 18 of 3 | 1 × 18 (1–1 × 18–18) | 3 (3–3) | 5.38 × 54 |
| M8 | 1 × 18 of 3 | 4 × 1 (1–12 × 1–1) | 5.61 (1.13–19.9) | 5.45 × 5.61 |
| M3 | 1 × 6 of 3 | 1 × 6 (1–1 × 6–6) | 3 (3–3) | 5.38 × 18 |
| M2 | 1 × 6 of 3 | 1 × 6 (1–1 × 6–6) | 3 (3–3) | 5.38 × 18 |
| M6 | 1 × 6 of 3 | 1 × 6 (1–1 × 6–6) | 3 (3–3) | 5.38 × 18 |
| M4 | 1 × 6 of 3 | 1 × 6 (1–1 × 6–6) | 3 (3–3) | 5.38 × 18 |
| M13 | 1 × 6 of 3 | 1 × 6 (1–1 × 6–6) | 3 (3–3) | 5.38 × 18 |
| M7 | 1 × 18 of 3 | 2 × 1 (1–6 × 1–1) | 7.24 (2.04–19.6) | 6.87 × 7.24 |
| M10 | 1 × 18 of 3 | 2 × 1 (1–8 × 1–2) | 7.05 (1.68–22.6) | 8.87 × 7.1 |
| M14 | 1 × 18 of 3 | 2 × 1 (1–8 × 1–2) | 7.05 (1.68–22.6) | 8.87 × 7.1 |
| M11 | 1 × 18 of 3 | 2 × 1 (1–10 × 1–1) | 7.57 (1.97–19.8) | 8.03 × 7.57 |
| M16 | 1 × 18 of 3 | 2 × 1 (1–10 × 1–1) | 7.57 (1.97–19.8) | 8.03 × 7.57 |
| M12 | 1 × 6 of 3 | 2 × 1 (1–4 × 1–1) | 4.13 (0.78–15.4) | 4.87 × 4.13 |
| M17 | 1 × 6 of 3 | 2 × 1 (1–4 × 1–1) | 4.13 (0.78–15.4) | 4.87 × 4.13 |
| M15 | 1 × 12 of 3 | 1 × 12 (1–1 × 12–12) | 3 (3–3) | 5.38 × 36 |
| M18 | 1 × 12 of 3 | 1 × 12 (1–1 × 12–12) | 3 (3–3) | 5.38 × 36 |
| M19 | 1 × 18 of 3 | 1 × 18 (1–1 × 18–18) | 3 (3–3) | 5.38 × 54 |
| M20 | 1 × 4 of 1 | 1 × 4 (1–1 × 4–4) | 1 (1–1) | 1.38 × 4 |
| M21 | 1 × 4 of 1 | 1 × 4 (1–1 × 4–4) | 1 (1–1) | 1.38 × 4 |
| M22 | 1 × 4 of 1 | 1 × 4 (1–1 × 4–4) | 1 (1–1) | 1.38 × 4 |
| M23 | 1 × 4 of 1 | 1 × 4 (1–1 × 4–4) | 1 (1–1) | 1.38 × 4 |
| M9 | 1 × 18 of 3 | 4 × 1 (1–12 × 1–1) | 5.61 (1.13–19.9) | 5.45 × 5.61 |
| M26 | 1 × 4 of 3 | 1 × 4 (1–1 × 4–4) | 3 (3–3) | 5.38 × 12 |
| M27 | 1 × 56 of 3 | 1 × 56 (1–1 × 56–56) | 3 (3–3) | 5.38 × 168 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| gain_db | 62.31 | 62.5 | -0.188 dB |
| gbw_mhz | 8.132 | 8.111 | +0.260 % |
| pm_deg | 86.8 | 80.17 | +6.628 deg |
| isup_ua | 116.6 | 116.6 | -0.025 % |
| power_uw | 209.8 | 209.9 | -0.025 % |
| vocm_v | 1.081 | 1.081 | +0.000 V |
| vnoise_nv_rthz | 127.7 | 127.2 | +0.433 % |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M41 | 8.813 µA | 8.819 µA | 22.96 | 22.02 | 0.7191 | 0.7220 | 0.7191 | 0.7220 |
| M42 | 8.813 µA | 8.819 µA | 6.77 | 6.66 | 0.9242 | 0.9251 | 0.2050 | 0.2029 |
| M43 | 8.813 µA | 8.819 µA | 18.41 | 18.28 | 0.6476 | 0.6469 | 0.4425 | 0.4436 |
| M44 | 8.813 µA | 8.819 µA | 18.18 | 18.00 | 0.6098 | 0.6097 | 0.1672 | 0.1661 |
| M45 | 9.841 µA | 9.843 µA | 5.21 | 5.12 | 0.9100 | 0.9106 | 0.9100 | 0.9102 |
| M46 | 9.875 µA | 9.877 µA | 10.72 | 10.56 | 0.7228 | 0.7226 | 0.4126 | 0.4125 |
| M47 | 9.875 µA | 9.877 µA | 10.72 | 10.56 | 0.7228 | 0.7226 | 0.4126 | 0.4125 |
| M48 | 1.978 µA | 1.977 µA | 16.78 | 16.95 | 0.9628 | 0.9627 | 0.9628 | 0.9626 |
| M49 | 15.794 µA | 15.799 µA | 11.50 | 11.34 | 1.1065 | 1.1061 | 1.1065 | 1.1057 |
| M50 | 10.000 µA | 10.000 µA | 10.70 | 10.53 | 0.7228 | 0.7226 | 0.7228 | 0.7225 |
| M56 | 15.818 µA | 15.824 µA | 11.50 | 11.34 | 1.1065 | 1.1061 | 1.1578 | 1.1570 |
| M57 | 1.978 µA | 1.977 µA | 16.78 | 16.95 | 0.9628 | 0.9627 | 0.9628 | 0.9626 |
| M1 | 9.843 µA | 9.845 µA | 3.26 | 3.19 | 0.9296 | 0.9288 | 0.1221 | 0.1217 |
| M5 | 15.726 µA | 15.732 µA | 15.82 | 15.66 | 0.6422 | 0.6420 | 0.5268 | 0.5266 |
| M8 | 12.428 µA | 12.428 µA | 22.34 | 21.84 | 0.5542 | 0.5541 | 1.1385 | 1.1386 |
| M3 | 8.813 µA | 8.819 µA | 5.00 | 4.84 | 1.3357 | 1.3351 | 0.1593 | 0.1577 |
| M2 | 8.813 µA | 8.819 µA | 3.21 | 3.13 | 0.9296 | 0.9288 | 0.1068 | 0.1063 |
| M6 | 9.841 µA | 9.843 µA | 3.26 | 3.19 | 0.9296 | 0.9288 | 0.1221 | 0.1217 |
| M4 | 9.843 µA | 9.845 µA | 6.91 | 6.84 | 1.3203 | 1.3196 | 0.8075 | 0.8063 |
| M13 | 9.841 µA | 9.843 µA | 6.91 | 6.83 | 1.3203 | 1.3196 | 0.7679 | 0.7662 |
| M7 | 9.130 µA | 9.125 µA | 18.17 | 18.00 | 0.6098 | 0.6097 | 0.5268 | 0.5267 |
| M10 | 8.817 µA | 8.822 µA | 18.18 | 18.00 | 0.6098 | 0.6097 | 0.1686 | 0.1674 |
| M14 | 8.817 µA | 8.822 µA | 18.18 | 18.00 | 0.6098 | 0.6097 | 0.1686 | 0.1674 |
| M11 | 8.817 µA | 8.822 µA | 18.36 | 18.24 | 0.6462 | 0.6455 | 0.9124 | 0.9133 |
| M16 | 8.817 µA | 8.822 µA | 18.36 | 18.24 | 0.6462 | 0.6455 | 0.9124 | 0.9133 |
| M12 | 8.817 µA | 8.822 µA | 7.27 | 7.19 | 1.3078 | 1.3072 | 0.5843 | 0.5840 |
| M17 | 8.817 µA | 8.822 µA | 7.27 | 7.19 | 1.3078 | 1.3072 | 0.5843 | 0.5840 |
| M15 | 21.245 µA | 21.251 µA | 3.31 | 3.24 | 0.9296 | 0.9288 | 0.1347 | 0.1341 |
| M18 | 21.245 µA | 21.251 µA | 3.31 | 3.24 | 0.9296 | 0.9288 | 0.1347 | 0.1341 |
| M19 | 15.818 µA | 15.824 µA | 15.80 | 15.63 | 0.6422 | 0.6420 | 0.6422 | 0.6420 |
| M20 | 7.897 µA | 7.900 µA | 15.37 | 14.76 | 0.6684 | 0.6679 | 0.2808 | 0.2801 |
| M21 | 1.978 µA | 1.977 µA | 21.05 | 20.49 | 0.5874 | 0.5872 | 0.4245 | 0.4244 |
| M22 | 7.897 µA | 7.900 µA | 15.37 | 14.76 | 0.6684 | 0.6679 | 0.2808 | 0.2801 |
| M23 | 1.978 µA | 1.977 µA | 21.05 | 20.49 | 0.5874 | 0.5872 | 0.4245 | 0.4244 |
| M9 | 12.428 µA | 12.428 µA | 22.34 | 21.84 | 0.5542 | 0.5541 | 1.1385 | 1.1386 |
| M26 | 9.843 µA | 9.845 µA | 10.72 | 10.55 | 0.7228 | 0.7226 | 0.3575 | 0.3577 |
| M27 | 9.843 µA | 9.845 µA | 21.79 | 22.01 | 0.5129 | 0.5130 | 0.5129 | 0.5130 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge. Every width is a finger's — ngspice bins a multi-finger transistor by W/nf — and the same transistor drawn as three fingers gives the share of Cdd and Css one diffusion strip carries, which a plan's shared strips save (JD, JS).

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor | JD strip share | JS strip share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nfet_01v8 | 22 × 5 × 3 × 8 × 5 | -21.3 … +64.2 | 0.78 … 3.26 | 0.88 … 1.03 | 0.79 … 1.51 | 0.82 … 1.38 | 0.03 … 0.53 | 0.02 … 0.18 |
| nfet_01v8_lvt | 19 × 9 × 3 × 8 × 5 | -15.1 … +68.9 | 0.73 … 1.91 | 0.80 … 1.05 | 0.83 … 1.47 | 0.87 … 1.37 | 0.02 … 0.56 | 0.02 … 0.27 |
| pfet_01v8 | 22 × 5 × 4 × 8 × 5 | -300.0 … +62.7 | 0.56 … 8.10 | 0.91 … 1.13 | 0.35 … 1.65 | 0.91 … 1.45 | 0.02 … 0.78 | 0.02 … 0.20 |
| pfet_01v8_lvt | 22 × 1 × 4 × 8 × 5 | -30.3 … +50.0 | 0.76 … 1.96 | 0.92 … 1.98 | 0.78 … 6.16 | 0.79 … 2.21 | 0.02 … 0.87 | 0.02 … 0.25 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | isup_ua (%) | power_uw (%) | vocm_v (V) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.344**<br><sub>tables 4.155 · widths 0.344</sub> | **2.586**<br><sub>tables 45.616 · widths 2.586</sub> | **3.080** ✗<br><sub>tables 3.600 · widths 3.080</sub> | **0.799**<br><sub>tables 14.027 · widths 0.799</sub> | **0.799**<br><sub>tables 14.027 · widths 0.799</sub> | **0.007** ✗<br><sub>tables 0.279 · widths 0.007</sub> | **4.405**<br><sub>tables 105.290 · widths 4.405</sub> |
| 1 | 30 | **0.222**<br><sub>tables 5.085 · widths 0.317</sub> | **1.445**<br><sub>tables 35.232 · widths 1.609</sub> | **1.032** ✗<br><sub>tables 2.794 · widths 3.018</sub> | **0.204**<br><sub>tables 12.237 · widths 0.496</sub> | **0.204**<br><sub>tables 12.237 · widths 0.496</sub> | **0.001**<br><sub>tables 0.131 · widths 0.006</sub> | **1.974**<br><sub>tables 85.708 · widths 2.595</sub> |
| 2 | 30 | **0.218**<br><sub>tables 4.111 · widths 0.276</sub> | **1.655**<br><sub>tables 33.867 · widths 2.420</sub> | **1.361** ✗<br><sub>tables 3.740 · widths 4.314</sub> | **0.372**<br><sub>tables 12.206 · widths 0.726</sub> | **0.371**<br><sub>tables 12.205 · widths 0.726</sub> | **0.002**<br><sub>tables 0.089 · widths 0.005</sub> | **1.732**<br><sub>tables 52.749 · widths 4.139</sub> |
| 3 | 30 | **0.279**<br><sub>tables 3.579 · widths 0.390</sub> | **1.100**<br><sub>tables 26.035 · widths 2.098</sub> | **1.324** ✗<br><sub>tables 2.836 · widths 2.997</sub> | **0.192**<br><sub>tables 9.000 · widths 0.600</sub> | **0.192**<br><sub>tables 9.000 · widths 0.600</sub> | **0.002**<br><sub>tables 0.078 · widths 0.005</sub> | **1.316**<br><sub>tables 40.712 · widths 4.299</sub> |
| 4 | 30 | **0.217**<br><sub>tables 4.058 · widths 0.377</sub> | **1.378**<br><sub>tables 33.801 · widths 2.222</sub> | **1.076** ✗<br><sub>tables 3.646 · widths 2.442</sub> | **0.308**<br><sub>tables 10.521 · widths 0.884</sub> | **0.307**<br><sub>tables 10.521 · widths 0.884</sub> | **0.002**<br><sub>tables 0.125 · widths 0.007</sub> | **2.074**<br><sub>tables 59.453 · widths 5.202</sub> |
| 5 | 30 | **0.276**<br><sub>tables 3.935 · widths 0.352</sub> | **1.850**<br><sub>tables 56.690 · widths 2.327</sub> | **0.988**<br><sub>tables 2.614 · widths 2.617</sub> | **0.417**<br><sub>tables 17.544 · widths 0.726</sub> | **0.418**<br><sub>tables 17.544 · widths 0.726</sub> | **0.003**<br><sub>tables 0.218 · widths 0.005</sub> | **2.317**<br><sub>tables 146.728 · widths 4.179</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 3.000 | 3.000 | 0.005 | 5.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 900 candidates, 68 were realisable; rejected — no DC solution: KCL VDD: 233, no DC solution: pair gm/ID: 182, no DC solution: KCL x1.xdut.TAIL: 163, M7 not saturated: 45, no DC solution: KCL x1.xdut.CASCNM: 42, M10 not saturated: 41, at ff: M7 not saturated: 36, no DC solution: KCL x1.xdut.CASCNP: 29, M14 not saturated: 26, M26 not saturated: 13, at ss: M26 not saturated: 7, M20 not saturated: 4, at ss: M20 not saturated: 2, width out of range: 2, at ss: M22 not saturated: 1, no DC solution: KCL x1.xdut.VB1: 1, a metric is undefined: 1, at ff: M19 not saturated: 1, at ff: M14 not saturated: 1, M22 not saturated: 1, at ff: M10 not saturated: 1.
2. **Simulate.** 60 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 4.155 | 0.344 | **0.344** ✓ | -0.173 | 0.548 | 0.500 |
   | gbw_mhz (%) | 45.616 | 2.586 | **2.586** ✓ | -0.268 | 3.779 | 3.000 |
   | pm_deg (deg) | 3.600 | 3.080 | **3.080** ✗ | 1.602 | 4.676 | 1.000 |
   | isup_ua (%) | 14.027 | 0.799 | **0.799** ✓ | -0.216 | 1.396 | 3.000 |
   | power_uw (%) | 14.027 | 0.799 | **0.799** ✓ | -0.216 | 1.396 | 3.000 |
   | vocm_v (V) | 0.279 | 0.007 | **0.007** ✗ | -0.002 | 0.014 | 0.005 |
   | vnoise_nv_rthz (%) | 105.290 | 4.405 | **4.405** ✓ | 1.368 | 7.110 | 5.000 |

4. **Refit tier 2** on all 60 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `power_uw` linear, `vocm_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | ncasc.gm_id | pcasc.gm_id | sink.gm_id | pair.L | ncasc.L | pcasc.L | sink.L | I_B | K_s | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 3 | 22.1 | 16.4 | 8.81 | 11.4 | 1.2 | 2 | 4.8 | 2 | 6.81 | 1.13 | pm_deg | +4.676 deg |
   | 17 | 25.1 | 20.4 | 5.98 | 14.8 | 1.2 | 3 | 3 | 4 | 12.5 | 0.903 | pm_deg | +4.621 deg |
   | 6 | 18.9 | 18.7 | 8.44 | 18.1 | 2 | 4.8 | 3 | 4 | 11.3 | 1.61 | pm_deg | +4.441 deg |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 0. Of 360 candidates, 34 were realisable; rejected — no DC solution: pair gm/ID: 81, no DC solution: KCL VDD: 80, no DC solution: KCL x1.xdut.TAIL: 74, no DC solution: KCL x1.xdut.CASCNM: 15, M14 not saturated: 14, no DC solution: KCL x1.xdut.CASCNP: 13, M7 not saturated: 12, at ff: M7 not saturated: 11, M10 not saturated: 8, at ss: M26 not saturated: 5, M26 not saturated: 3, M20 not saturated: 3, at ss: M22 not saturated: 2, a metric is undefined: 2, M22 not saturated: 1, no DC solution: KCL x1.xdut.N1: 1, at ff: M19 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 5.085 | 0.317 | **0.222** ✓ | 0.022 | 0.412 | 0.500 |
   | gbw_mhz (%) | 35.232 | 1.609 | **1.445** ✓ | 0.034 | 1.819 | 3.000 |
   | pm_deg (deg) | 2.794 | 3.018 | **1.032** ✗ | 0.041 | 3.012 | 1.000 |
   | isup_ua (%) | 12.237 | 0.496 | **0.204** ✓ | 0.028 | 0.291 | 3.000 |
   | power_uw (%) | 12.237 | 0.496 | **0.204** ✓ | 0.028 | 0.292 | 3.000 |
   | vocm_v (V) | 0.131 | 0.006 | **0.001** ✓ | 0.000 | 0.002 | 0.005 |
   | vnoise_nv_rthz (%) | 85.708 | 2.595 | **1.974** ✓ | -0.286 | 2.315 | 5.000 |

4. **Refit tier 2** on all 90 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `power_uw` linear, `vocm_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | ncasc.gm_id | pcasc.gm_id | sink.gm_id | pair.L | ncasc.L | pcasc.L | sink.L | I_B | K_s | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 2 | 22.7 | 15.5 | 6.61 | 17.5 | 0.6 | 2 | 4.8 | 3 | 12.2 | 1.15 | pm_deg | +3.012 deg |
   | 25 | 25.2 | 21.8 | 8.97 | 19.3 | 0.8 | 2 | 3 | 2 | 9 | 1.36 | pm_deg | +1.155 deg |
   | 18 | 21.8 | 19.6 | 6.27 | 19.5 | 2 | 1 | 3 | 2 | 8.55 | 0.549 | pm_deg | -1.141 deg |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 1. Of 450 candidates, 33 were realisable; rejected — no DC solution: KCL VDD: 104, no DC solution: pair gm/ID: 93, no DC solution: KCL x1.xdut.TAIL: 86, no DC solution: KCL x1.xdut.CASCNM: 31, M7 not saturated: 23, M14 not saturated: 16, M10 not saturated: 14, no DC solution: KCL x1.xdut.CASCNP: 14, at ff: M7 not saturated: 14, M26 not saturated: 7, at ss: M26 not saturated: 5, M20 not saturated: 3, width out of range: 3, at ss: M20 not saturated: 1, M22 not saturated: 1, at ff: M14 not saturated: 1, no DC solution: KCL x1.xdut.N1: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 4.111 | 0.276 | **0.218** ✓ | 0.040 | 0.375 | 0.500 |
   | gbw_mhz (%) | 33.867 | 2.420 | **1.655** ✓ | 0.114 | 4.193 | 3.000 |
   | pm_deg (deg) | 3.740 | 4.314 | **1.361** ✗ | 0.242 | 3.186 | 1.000 |
   | isup_ua (%) | 12.206 | 0.726 | **0.372** ✓ | -0.010 | 0.636 | 3.000 |
   | power_uw (%) | 12.205 | 0.726 | **0.371** ✓ | -0.010 | 0.636 | 3.000 |
   | vocm_v (V) | 0.089 | 0.005 | **0.002** ✓ | -0.000 | 0.004 | 0.005 |
   | vnoise_nv_rthz (%) | 52.749 | 4.139 | **1.732** ✓ | 0.238 | 2.078 | 5.000 |

4. **Refit tier 2** on all 120 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `power_uw` linear, `vocm_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | ncasc.gm_id | pcasc.gm_id | sink.gm_id | pair.L | ncasc.L | pcasc.L | sink.L | I_B | K_s | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 26 | 19.1 | 14.9 | 7.74 | 13.2 | 2 | 4 | 4.8 | 2 | 11 | 1.55 | pm_deg | +3.186 deg |
   | 20 | 23.9 | 16.5 | 9.96 | 16.4 | 2 | 1 | 3 | 2 | 7.08 | 1.44 | pm_deg | +3.041 deg |
   | 28 | 18.1 | 21.3 | 9.98 | 13 | 0.6 | 1 | 4.8 | 4 | 6.34 | 1.35 | pm_deg | +2.268 deg |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 2. Of 360 candidates, 36 were realisable; rejected — no DC solution: KCL VDD: 85, no DC solution: KCL x1.xdut.TAIL: 73, no DC solution: pair gm/ID: 70, no DC solution: KCL x1.xdut.CASCNM: 19, M10 not saturated: 14, at ff: M7 not saturated: 13, no DC solution: KCL x1.xdut.CASCNP: 13, M7 not saturated: 12, M14 not saturated: 12, at ss: M26 not saturated: 5, M26 not saturated: 5, M22 not saturated: 1, M20 not saturated: 1, width out of range: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 3.579 | 0.390 | **0.279** ✓ | -0.040 | 0.475 | 0.500 |
   | gbw_mhz (%) | 26.035 | 2.098 | **1.100** ✓ | 0.061 | 1.534 | 3.000 |
   | pm_deg (deg) | 2.836 | 2.997 | **1.324** ✗ | 0.042 | 1.562 | 1.000 |
   | isup_ua (%) | 9.000 | 0.600 | **0.192** ✓ | -0.011 | 0.374 | 3.000 |
   | power_uw (%) | 9.000 | 0.600 | **0.192** ✓ | -0.011 | 0.373 | 3.000 |
   | vocm_v (V) | 0.078 | 0.005 | **0.002** ✓ | -0.000 | 0.002 | 0.005 |
   | vnoise_nv_rthz (%) | 40.712 | 4.299 | **1.316** ✓ | -0.033 | 1.949 | 5.000 |

4. **Refit tier 2** on all 150 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `power_uw` linear, `vocm_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | ncasc.gm_id | pcasc.gm_id | sink.gm_id | pair.L | ncasc.L | pcasc.L | sink.L | I_B | K_s | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 4 | 15.6 | 14.6 | 5.47 | 15.6 | 0.5 | 2 | 1 | 3 | 11.1 | 1.03 | pm_deg | +1.562 deg |
   | 8 | 23.9 | 15.9 | 4.69 | 14.6 | 0.8 | 4 | 3 | 2 | 14.8 | 0.67 | pm_deg | -1.508 deg |
   | 17 | 16.5 | 19.7 | 8.52 | 10.7 | 0.5 | 2 | 1 | 2 | 5.25 | 1.5 | pm_deg | +1.384 deg |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 3. Of 450 candidates, 33 were realisable; rejected — no DC solution: KCL VDD: 114, no DC solution: pair gm/ID: 96, no DC solution: KCL x1.xdut.TAIL: 87, no DC solution: KCL x1.xdut.CASCNM: 27, M7 not saturated: 25, M10 not saturated: 19, M14 not saturated: 14, no DC solution: KCL x1.xdut.CASCNP: 13, at ff: M7 not saturated: 10, M26 not saturated: 3, M20 not saturated: 3, at ss: M26 not saturated: 3, at ss: M22 not saturated: 2, at ff: M19 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 4.058 | 0.377 | **0.217** ✓ | -0.049 | 0.395 | 0.500 |
   | gbw_mhz (%) | 33.801 | 2.222 | **1.378** ✓ | -0.353 | 3.322 | 3.000 |
   | pm_deg (deg) | 3.646 | 2.442 | **1.076** ✗ | 0.034 | 5.911 | 1.000 |
   | isup_ua (%) | 10.521 | 0.884 | **0.308** ✓ | -0.054 | 1.086 | 3.000 |
   | power_uw (%) | 10.521 | 0.884 | **0.307** ✓ | -0.054 | 1.086 | 3.000 |
   | vocm_v (V) | 0.125 | 0.007 | **0.002** ✓ | -0.000 | 0.006 | 0.005 |
   | vnoise_nv_rthz (%) | 59.453 | 5.202 | **2.074** ✓ | 0.296 | 4.785 | 5.000 |

4. **Refit tier 2** on all 180 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `power_uw` linear, `vocm_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | ncasc.gm_id | pcasc.gm_id | sink.gm_id | pair.L | ncasc.L | pcasc.L | sink.L | I_B | K_s | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 9 | 24.1 | 16.2 | 8.45 | 13.7 | 1.2 | 2 | 4.8 | 4 | 10.7 | 1.83 | pm_deg | +5.911 deg |
   | 2 | 23 | 15.9 | 8.99 | 13.7 | 0.6 | 2 | 4.8 | 2 | 7.05 | 1.27 | pm_deg | +1.808 deg |
   | 14 | 18.9 | 14.7 | 4.15 | 12.4 | 1.2 | 4 | 1 | 3 | 13.2 | 0.713 | vocm_v | -0.006 V |

![Pass 4: error distributions](plots/pass-4.png)

### Pass 5

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 4. Of 360 candidates, 38 were realisable; rejected — no DC solution: KCL VDD: 78, no DC solution: pair gm/ID: 72, no DC solution: KCL x1.xdut.TAIL: 72, no DC solution: KCL x1.xdut.CASCNM: 21, M10 not saturated: 18, M7 not saturated: 12, no DC solution: KCL x1.xdut.CASCNP: 12, M14 not saturated: 10, at ff: M7 not saturated: 9, M26 not saturated: 8, M20 not saturated: 4, at ss: M26 not saturated: 4, at ff: M14 not saturated: 1, width out of range: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 3.935 | 0.352 | **0.276** ✓ | -0.037 | 0.389 | 0.500 |
   | gbw_mhz (%) | 56.690 | 2.327 | **1.850** ✓ | 0.013 | 2.685 | 3.000 |
   | pm_deg (deg) | 2.614 | 2.617 | **0.988** ✓ | -0.262 | 1.714 | 1.000 |
   | isup_ua (%) | 17.544 | 0.726 | **0.417** ✓ | 0.036 | 0.548 | 3.000 |
   | power_uw (%) | 17.544 | 0.726 | **0.418** ✓ | 0.036 | 0.548 | 3.000 |
   | vocm_v (V) | 0.218 | 0.005 | **0.003** ✓ | 0.001 | 0.004 | 0.005 |
   | vnoise_nv_rthz (%) | 146.728 | 4.179 | **2.317** ✓ | -0.217 | 3.507 | 5.000 |

4. **Refit tier 2** on all 210 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `power_uw` linear, `vocm_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | ncasc.gm_id | pcasc.gm_id | sink.gm_id | pair.L | ncasc.L | pcasc.L | sink.L | I_B | K_s | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 18 | 18.4 | 15.2 | 8.13 | 13.9 | 0.7 | 4 | 4.8 | 4.8 | 8.51 | 1.07 | pm_deg | +1.714 deg |
   | 25 | 24.8 | 13.8 | 6.89 | 18.6 | 0.5 | 4 | 2 | 4 | 11.1 | 1.62 | pm_deg | -1.297 deg |
   | 1 | 24.5 | 20.5 | 7.48 | 15.8 | 1.2 | 2 | 3 | 4.8 | 11.7 | 1.64 | pm_deg | +1.263 deg |

![Pass 5: error distributions](plots/pass-5.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | offset | 0.1430 | 0.000 | 0.247 | 0.453 | 210 |
| gbw_mhz (%) | linear | 0.0107 (ln) | 0.004 | 1.324 | 3.643 | 210 |
| pm_deg (deg) | linear | 0.8335 | -0.000 | 0.995 | 5.611 | 210 |
| isup_ua (%) | linear | 0.0020 (ln) | 0.000 | 0.274 | 0.968 | 210 |
| power_uw (%) | linear | 0.0020 (ln) | 0.000 | 0.274 | 0.968 | 210 |
| vocm_v (V) | linear | 0.0015 | -0.000 | 0.002 | 0.005 | 210 |
| vnoise_nv_rthz (%) | linear | 0.0119 (ln) | 0.006 | 1.672 | 4.324 | 210 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | M8.W | -0.21 | 0.352 | 0.276 | yes |
| gbw_mhz (%) | sink.gm_id | +0.48 | 2.327 | 1.850 | yes |
| pm_deg (deg) | M12.W | +0.59 | 2.617 | 0.988 | yes |
| isup_ua (%) | sink.gm_id | +0.57 | 0.726 | 0.417 | yes |
| power_uw (%) | sink.gm_id | +0.57 | 0.726 | 0.418 | yes |
| vocm_v (V) | sink.gm_id | +0.64 | 0.005 | 0.003 | yes |
| vnoise_nv_rthz (%) | sink.gm_id | -0.69 | 4.179 | 2.317 | yes |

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
| gain_db | 62.31 | 62.5 | 62.83 | 62.91 | 61.23 | 61.46 |
| gbw_mhz | 8.132 | 8.111 | 9.911 | 9.991 | 6.803 | 6.793 |
| pm_deg | 86.8 | 80.17 | 84.88 | 76.66 | 88.79 | 83.21 |
| isup_ua | 116.6 | 116.6 | 118.3 | 118.6 | 113.7 | 113.8 |
| power_uw | 209.8 | 209.9 | 213 | 213.5 | 204.6 | 204.8 |
| vocm_v | 1.081 | 1.081 | 1.131 | 1.134 | 1.043 | 1.044 |
| vnoise_nv_rthz | 127.7 | 127.2 | 100.9 | 100 | 158.6 | 157.2 |

**p90 |error| on the last pass's fresh points** (surrogate):

| metric | tolerance | tt | ss | ff |
| --- | ---: | ---: | ---: | ---: |
| gain_db (dB) | 0.5 | 0.276 | 0.617 | 0.269 |
| gbw_mhz (%) | 3 | 1.85 | 1.34 | 1.87 |
| pm_deg (deg) | 1 | 0.988 | 1.22 | 0.9 |
| isup_ua (%) | 3 | 0.417 | 0.253 | 0.476 |
| power_uw (%) | 3 | 0.418 | 0.253 | 0.476 |
| vocm_v (V) | 0.005 | 0.00255 | 0.00735 | 0.00851 |
| vnoise_nv_rthz (%) | 5 | 2.32 | 2.05 | 2.78 |
