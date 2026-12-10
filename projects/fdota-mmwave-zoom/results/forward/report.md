# Forward model — fdota-mmwave-zoom

Generated 2026-12-09 22:39 by `asz forward fdota-mmwave-zoom`. Topology `fdota_mmwave`; testbenches `dido_fdota_OP`, `dido_fdota_AC`, `dido_fdota_NOISE`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 8 passes.** Inside tolerance on fresh points at every corner: gain_db, isup_ua, power_uw, vocm_v, vnoise_nv_rthz. Still outside: gbw_mhz (at tt, ss, ff), pm_deg (at tt, ss, ff) — see [where the error is left](#7--where-the-error-is-left).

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
| pair | M8, M9 | 3 – 25 | 0.15 – 8 |
| ncasc | M11, M16 | 3 – 25 | 0.15 – 20 |
| pcasc | M12, M17 | 3 – 25 | 0.15 – 8 |
| sink | M44, M10, M14, M7 | 3 – 25 | 0.15 – 20 |

- `I_B`: 1 – 1e+03 µA (IB's value)

- `K_s`: 0.1 – 10 (the width ratio M10/M44)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### Zoom — the region the specs point to

After each pass the project's specs were searched on the surrogate so far, over the whole declared space (no SPICE), and the next pass drew only inside a trust region: a box centred on the best design, 25% of each range to either side after the first pass, shrinking by 0.6 per pass down to 5%.

| after pass | designs searched | meet every spec | best objective | of them in the region | region / declared range (mean) | search [s] |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 4635 | 4 | power_uw 254.3 | 3 | 48% | 2565 |
| 1 | 4640 | 88 | power_uw 126.7 | 26 | 29% | 1085 |
| 2 | 4640 | 364 | power_uw 118.3 | 27 | 18% | 1090 |
| 3 | 4640 | 402 | power_uw 112.8 | 3 | 13% | 1063 |
| 4 | 4640 | 319 | power_uw 95.81 | 6 | 11% | 1051 |
| 5 | 4640 | 94 | power_uw 96.57 | 14 | 11% | 1028 |
| 6 | 4640 | 400 | power_uw 91.66 | 25 | 11% | 1062 |

The last pass drew in, and the inverse flow searches: pair.gm_id 23.8–25 S/A, ncasc.gm_id 19.6–21.8 S/A, pcasc.gm_id 11.5–13.7 S/A, sink.gm_id 10.6–12.8 S/A, pair.L 2–4 µm, ncasc.L 2–5 µm, pcasc.L 2–4.8 µm, sink.L 4.8–13.1 µm, I_B 2.96–5.9 µA, K_s 1.22–1.93.

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1; fixed: M1 1x6, M2 1x6, M3 1x6, M4 1x6, M5 1x18, M6 1x6, M13 1x6, M15 1x12, M18 1x12, M19 1x18, M20 1x4, M21 1x4, M22 1x4, M23 1x4, M26 1x4, M27 1x56, M41 1x50, M42 1x2, M43 1x18, M45 1x1, M46 1x4, M47 1x4, M48 1x8, M49 1x8, M50 1x4, M56 1x8, M57 1x8. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| M41 | 1 × 50 of 3 | 1 × 50 (1–1 × 1–50) | 3 (3–150) | 5.38 × 150 |
| M42 | 1 × 2 of 3 | 1 × 2 (1–1 × 1–2) | 3 (3–6) | 5.38 × 6 |
| M43 | 1 × 18 of 3 | 1 × 18 (1–1 × 1–18) | 3 (3–54) | 5.38 × 54 |
| M44 | 1 × 18 of 3 | 2 × 1 (1–14 × 1–5) | 10.7 (0.47–19.9) | 10.9 × 11.2 |
| M45 | 1 × 1 of 3 | 1 × 1 (1–1 × 1–1) | 3 (3–3) | 5.38 × 3 |
| M46 | 1 × 4 of 3 | 1 × 4 (1–1 × 1–4) | 3 (3–12) | 5.38 × 12 |
| M47 | 1 × 4 of 3 | 1 × 4 (1–1 × 1–4) | 3 (3–12) | 5.38 × 12 |
| M48 | 1 × 8 of 2 | 1 × 8 (1–1 × 1–8) | 2 (2–16) | 1.38 × 16 |
| M49 | 1 × 8 of 2 | 1 × 8 (1–1 × 1–8) | 2 (2–16) | 1.38 × 16 |
| M50 | 1 × 4 of 3 | 1 × 4 (1–1 × 1–4) | 3 (3–12) | 5.38 × 12 |
| M56 | 1 × 8 of 2 | 1 × 8 (1–1 × 1–8) | 2 (2–16) | 1.38 × 16 |
| M57 | 1 × 8 of 2 | 1 × 8 (1–1 × 1–8) | 2 (2–16) | 1.38 × 16 |
| M1 | 1 × 6 of 3 | 1 × 6 (1–1 × 1–6) | 3 (3–18) | 5.38 × 18 |
| M5 | 1 × 18 of 3 | 1 × 18 (1–1 × 1–18) | 3 (3–54) | 5.38 × 54 |
| M8 | 1 × 18 of 3 | 4 × 1 (1–10 × 1–1) | 5 (0.497–46.7) | 5.38 × 5 |
| M3 | 1 × 6 of 3 | 1 × 6 (1–1 × 1–6) | 3 (3–18) | 5.38 × 18 |
| M2 | 1 × 6 of 3 | 1 × 6 (1–1 × 1–6) | 3 (3–18) | 5.38 × 18 |
| M6 | 1 × 6 of 3 | 1 × 6 (1–1 × 1–6) | 3 (3–18) | 5.38 × 18 |
| M4 | 1 × 6 of 3 | 1 × 6 (1–1 × 1–6) | 3 (3–18) | 5.38 × 18 |
| M13 | 1 × 6 of 3 | 1 × 6 (1–1 × 1–6) | 3 (3–18) | 5.38 × 18 |
| M7 | 1 × 18 of 3 | 2 × 1 (1–14 × 1–5) | 10.7 (0.47–19.9) | 10.9 × 11.2 |
| M10 | 1 × 18 of 3 | 4 × 1 (1–21 × 1–8) | 9.47 (0.492–20.6) | 20.9 × 12.9 |
| M14 | 1 × 18 of 3 | 4 × 1 (1–21 × 1–8) | 9.47 (0.492–20.6) | 20.9 × 12.9 |
| M11 | 1 × 18 of 3 | 5 × 1 (1–20 × 1–3) | 7.41 (1.4–68.7) | 8.03 × 7.41 |
| M16 | 1 × 18 of 3 | 5 × 1 (1–20 × 1–3) | 7.41 (1.4–68.7) | 8.03 × 7.41 |
| M12 | 1 × 6 of 3 | 4 × 1 (1–10 × 1–3) | 7.88 (0.553–23.3) | 9.45 × 7.88 |
| M17 | 1 × 6 of 3 | 4 × 1 (1–10 × 1–3) | 7.88 (0.553–23.3) | 9.45 × 7.88 |
| M15 | 1 × 12 of 3 | 1 × 12 (1–1 × 1–12) | 3 (3–36) | 5.38 × 36 |
| M18 | 1 × 12 of 3 | 1 × 12 (1–1 × 1–12) | 3 (3–36) | 5.38 × 36 |
| M19 | 1 × 18 of 3 | 1 × 18 (1–1 × 1–18) | 3 (3–54) | 5.38 × 54 |
| M20 | 1 × 4 of 1 | 1 × 4 (1–1 × 1–4) | 1 (1–4) | 1.38 × 4 |
| M21 | 1 × 4 of 1 | 1 × 4 (1–1 × 1–4) | 1 (1–4) | 1.38 × 4 |
| M22 | 1 × 4 of 1 | 1 × 4 (1–1 × 1–4) | 1 (1–4) | 1.38 × 4 |
| M23 | 1 × 4 of 1 | 1 × 4 (1–1 × 1–4) | 1 (1–4) | 1.38 × 4 |
| M9 | 1 × 18 of 3 | 4 × 1 (1–10 × 1–1) | 5 (0.497–46.7) | 5.38 × 5 |
| M26 | 1 × 4 of 3 | 1 × 4 (1–1 × 1–4) | 3 (3–12) | 5.38 × 12 |
| M27 | 1 × 56 of 3 | 1 × 56 (1–1 × 1–56) | 3 (3–168) | 5.38 × 168 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| gain_db | 62.31 | 62.5 | -0.188 dB |
| gbw_mhz | 8.133 | 8.111 | +0.261 % |
| pm_deg | 86.8 | 80.17 | +6.628 deg |
| isup_ua | 116.6 | 116.6 | -0.025 % |
| power_uw | 209.8 | 209.9 | -0.025 % |
| vocm_v | 1.081 | 1.081 | +0.000 V |
| vnoise_nv_rthz | 127.7 | 127.2 | +0.432 % |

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
| nfet_01v8 | 22 × 23 × 3 × 8 × 5 | -48.6 … +88.6 | 0.27 … 3.97 | 0.81 … 1.05 | 0.79 … 1.80 | 0.82 … 1.73 | 0.01 … 0.54 | 0.01 … 0.46 |
| nfet_01v8_lvt | 19 × 21 × 3 × 8 × 5 | -30.9 … +84.2 | 0.60 … 1.91 | 0.80 … 1.08 | 0.78 … 1.51 | 0.87 … 1.44 | 0.01 … 0.57 | 0.01 … 0.44 |
| pfet_01v8 | 22 × 19 × 4 × 8 × 5 | -300.0 … +62.7 | 0.39 … 13.95 | 0.84 … 1.13 | 0.00 … 7568.27 | 0.91 … 1.52 | 0.01 … 0.83 | 0.01 … 0.50 |
| pfet_01v8_lvt | 22 × 1 × 4 × 8 × 5 | -30.3 … +50.0 | 0.76 … 1.96 | 0.92 … 1.98 | 0.78 … 6.16 | 0.79 … 2.21 | 0.02 … 0.87 | 0.02 … 0.25 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | isup_ua (%) | power_uw (%) | vocm_v (V) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.553** ✗<br><sub>tables 10.922 · widths 0.553</sub> | **4.577** ✗<br><sub>tables 63.408 · widths 4.577</sub> | **6.083** ✗<br><sub>tables 6.929 · widths 6.083</sub> | **1.241**<br><sub>tables 13.718 · widths 1.241</sub> | **1.241**<br><sub>tables 13.718 · widths 1.241</sub> | **0.017** ✗<br><sub>tables 0.477 · widths 0.017</sub> | **10.285** ✗<br><sub>tables 293.776 · widths 10.285</sub> |
| 1 | 30 | **0.312**<br><sub>tables 6.315 · widths 0.550</sub> | **8.028** ✗<br><sub>tables 26.435 · widths 8.028</sub> | **8.366** ✗<br><sub>tables 9.290 · widths 10.928</sub> | **0.823**<br><sub>tables 10.485 · widths 0.430</sub> | **0.823**<br><sub>tables 10.485 · widths 0.431</sub> | **0.011** ✗<br><sub>tables 0.095 · widths 0.005</sub> | **5.887** ✗<br><sub>tables 22.692 · widths 2.991</sub> |
| 2 | 30 | **0.617** ✗<br><sub>tables 8.282 · widths 0.617</sub> | **8.795** ✗<br><sub>tables 43.233 · widths 8.795</sub> | **9.467** ✗<br><sub>tables 11.500 · widths 13.854</sub> | **0.377**<br><sub>tables 14.600 · widths 0.377</sub> | **0.377**<br><sub>tables 14.600 · widths 0.377</sub> | **0.004**<br><sub>tables 0.106 · widths 0.004</sub> | **1.986**<br><sub>tables 24.824 · widths 1.986</sub> |
| 3 | 30 | **4.112** ✗<br><sub>tables 14.603 · widths 4.112</sub> | **8.286** ✗<br><sub>tables 47.817 · widths 11.843</sub> | **13.065** ✗<br><sub>tables 14.425 · widths 19.385</sub> | **0.342**<br><sub>tables 14.901 · widths 0.342</sub> | **0.342**<br><sub>tables 14.901 · widths 0.342</sub> | **0.003**<br><sub>tables 0.122 · widths 0.003</sub> | **1.708**<br><sub>tables 21.176 · widths 1.708</sub> |
| 4 | 30 | **1.416** ✗<br><sub>tables 9.441 · widths 0.480</sub> | **3.665** ✗<br><sub>tables 55.072 · widths 3.198</sub> | **5.017** ✗<br><sub>tables 2.221 · widths 5.993</sub> | **0.259**<br><sub>tables 15.272 · widths 0.259</sub> | **0.259**<br><sub>tables 15.272 · widths 0.259</sub> | **0.002**<br><sub>tables 0.125 · widths 0.002</sub> | **1.166**<br><sub>tables 27.860 · widths 1.561</sub> |
| 5 | 30 | **0.118**<br><sub>tables 9.242 · widths 0.377</sub> | **21.943** ✗<br><sub>tables 69.486 · widths 20.274</sub> | **15.110** ✗<br><sub>tables 10.611 · widths 17.995</sub> | **0.331**<br><sub>tables 17.028 · widths 0.331</sub> | **0.331**<br><sub>tables 17.028 · widths 0.331</sub> | **0.003**<br><sub>tables 0.108 · widths 0.003</sub> | **1.376**<br><sub>tables 33.766 · widths 1.425</sub> |
| 6 | 30 | **0.179**<br><sub>tables 9.279 · widths 0.407</sub> | **17.295** ✗<br><sub>tables 66.212 · widths 29.190</sub> | **7.899** ✗<br><sub>tables 12.471 · widths 16.852</sub> | **0.321**<br><sub>tables 18.503 · widths 0.321</sub> | **0.321**<br><sub>tables 18.503 · widths 0.321</sub> | **0.002**<br><sub>tables 0.113 · widths 0.002</sub> | **1.542**<br><sub>tables 35.840 · widths 1.542</sub> |
| 7 | 30 | **0.267**<br><sub>tables 8.686 · widths 0.223</sub> | **11.295** ✗<br><sub>tables 60.326 · widths 15.614</sub> | **8.154** ✗<br><sub>tables 9.524 · widths 14.913</sub> | **0.273**<br><sub>tables 17.310 · widths 0.273</sub> | **0.274**<br><sub>tables 17.310 · widths 0.274</sub> | **0.002**<br><sub>tables 0.111 · widths 0.002</sub> | **1.784**<br><sub>tables 33.788 · widths 1.784</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 3.000 | 3.000 | 0.005 | 5.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 900 candidates, 1 were realisable; rejected — no DC solution: KCL VDD: 246, no DC solution: KCL x1.xdut.TAIL: 191, no DC solution: KCL x1.xdut.CASCNP: 117, no DC solution: pair gm/ID: 116, no DC solution: KCL x1.xdut.CASCNM: 101, pcasc gm/ID above its peak at this L: 42, no DC solution: ncasc gm/ID: 31, width out of range: 29, M26 not saturated: 15, M7 not saturated: 2, M22 not saturated: 2, no DC solution: KCL x1.xdut.FOLDP: 2, no DC solution: KCL x1.xdut.N1: 2, M10 not saturated: 1, at ss: M26 not saturated: 1, M14 not saturated: 1. Random draws found too few, so the model alone was searched for buildable designs (no SPICE): 2300 designs in 45 generations, 184 buildable, 59 of them, spread apart, complete the pass.
2. **Simulate.** 60 points × 3 testbenches in SPICE. **0 did not converge in SPICE and 1 settled on a bias far from the circuit's** (a probed transistor's current more than 3× off) — excluded from scoring and fitting; SPICE's numbers there are not the circuit's.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 10.922 | 0.553 | **0.553** ✗ | -0.281 | 0.893 | 0.500 |
   | gbw_mhz (%) | 63.408 | 4.577 | **4.577** ✗ | 1.922 | 136.673 | 3.000 |
   | pm_deg (deg) | 6.929 | 6.083 | **6.083** ✗ | 2.563 | 27.367 | 1.000 |
   | isup_ua (%) | 13.718 | 1.241 | **1.241** ✓ | -0.540 | 2.578 | 3.000 |
   | power_uw (%) | 13.718 | 1.241 | **1.241** ✓ | -0.540 | 2.578 | 3.000 |
   | vocm_v (V) | 0.477 | 0.017 | **0.017** ✗ | -0.008 | 0.027 | 0.005 |
   | vnoise_nv_rthz (%) | 293.776 | 10.285 | **10.285** ✗ | 4.695 | 16.214 | 5.000 |

4. **Refit tier 2** on all 59 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` none, `pm_deg` offset, `isup_ua` offset, `power_uw` offset, `vocm_v` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | ncasc.gm_id | pcasc.gm_id | sink.gm_id | pair.L | ncasc.L | pcasc.L | sink.L | I_B | K_s | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 39 | 13.6 | 18.3 | 8.42 | 9.22 | 8 | 0.3 | 0.7 | 0.7 | 12 | 4.46 | gbw_mhz | +136.673 % |
   | 17 | 12 | 14.2 | 6.35 | 18.3 | 8 | 5 | 0.2 | 0.8 | 12.8 | 3.59 | pm_deg | +10.695 deg |
   | 38 | 11 | 14.4 | 13.1 | 19.5 | 8 | 2 | 0.3 | 0.18 | 11.5 | 4.69 | pm_deg | +9.150 deg |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 0. Of 720 candidates, 31 were realisable; rejected — no DC solution: KCL x1.xdut.CASCNM: 225, no DC solution: KCL x1.xdut.TAIL: 129, no DC solution: KCL x1.xdut.CASCNP: 105, no DC solution: KCL VDD: 82, width out of range: 48, M26 not saturated: 28, M7 not saturated: 25, no DC solution: pair gm/ID: 17, no DC solution: ncasc gm/ID: 11, M20 not saturated: 6, at ss: M7 not saturated: 5, M10 not saturated: 3, M22 not saturated: 2, at ss: M26 not saturated: 2, M14 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE. **0 did not converge in SPICE and 1 settled on a bias far from the circuit's** (a probed transistor's current more than 3× off) — excluded from scoring and fitting; SPICE's numbers there are not the circuit's.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 6.315 | 0.550 | **0.312** ✓ | 0.312 | 4.036 | 0.500 |
   | gbw_mhz (%) | 26.435 | 8.028 | **8.028** ✗ | -2.633 | 27.252 | 3.000 |
   | pm_deg (deg) | 9.290 | 10.928 | **8.366** ✗ | 1.969 | 38.213 | 1.000 |
   | isup_ua (%) | 10.485 | 0.430 | **0.823** ✓ | 0.540 | 1.067 | 3.000 |
   | power_uw (%) | 10.485 | 0.431 | **0.823** ✓ | 0.540 | 1.067 | 3.000 |
   | vocm_v (V) | 0.095 | 0.005 | **0.011** ✗ | 0.008 | 0.013 | 0.005 |
   | vnoise_nv_rthz (%) | 22.692 | 2.991 | **5.887** ✗ | -4.230 | 8.081 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` none, `pm_deg` offset, `isup_ua` none, `power_uw` none, `vocm_v` none, `vnoise_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | ncasc.gm_id | pcasc.gm_id | sink.gm_id | pair.L | ncasc.L | pcasc.L | sink.L | I_B | K_s | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 26 | 16.1 | 19.4 | 14.5 | 13.3 | 0.3 | 1 | 8 | 13.1 | 7.56 | 2.35 | pm_deg | +38.213 deg |
   | 24 | 23.7 | 20.9 | 10.9 | 21.6 | 0.8 | 8 | 8 | 0.8 | 7.37 | 1.57 | pm_deg | +22.901 deg |
   | 7 | 20 | 18 | 14.5 | 13.2 | 0.8 | 1 | 4.8 | 2 | 8.92 | 3.01 | pm_deg | +19.119 deg |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 1. Of 270 candidates, 33 were realisable; rejected — no DC solution: KCL VDD: 79, no DC solution: KCL x1.xdut.TAIL: 37, no DC solution: KCL x1.xdut.CASCNM: 34, no DC solution: KCL x1.xdut.CASCNP: 28, M7 not saturated: 23, no DC solution: ncasc gm/ID: 14, M10 not saturated: 8, at ss: M7 not saturated: 8, at ff: M7 not saturated: 2, at ss: M26 not saturated: 2, at ff: M22 not saturated: 1, width out of range: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 8.282 | 0.617 | **0.617** ✗ | -0.062 | 3.082 | 0.500 |
   | gbw_mhz (%) | 43.233 | 8.795 | **8.795** ✗ | -3.610 | 26.944 | 3.000 |
   | pm_deg (deg) | 11.500 | 13.854 | **9.467** ✗ | 1.933 | 37.676 | 1.000 |
   | isup_ua (%) | 14.600 | 0.377 | **0.377** ✓ | -0.011 | 0.466 | 3.000 |
   | power_uw (%) | 14.600 | 0.377 | **0.377** ✓ | -0.011 | 0.466 | 3.000 |
   | vocm_v (V) | 0.106 | 0.004 | **0.004** ✓ | -0.000 | 0.010 | 0.005 |
   | vnoise_nv_rthz (%) | 24.824 | 1.986 | **1.986** ✓ | 0.242 | 3.941 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` none, `power_uw` none, `vocm_v` none, `vnoise_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | ncasc.gm_id | pcasc.gm_id | sink.gm_id | pair.L | ncasc.L | pcasc.L | sink.L | I_B | K_s | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 18 | 22.2 | 21 | 10.8 | 13.2 | 0.7 | 0.2 | 8 | 20 | 11.2 | 2.45 | pm_deg | +37.676 deg |
   | 6 | 24.5 | 21.9 | 12.9 | 14.3 | 0.35 | 0.3 | 8 | 8 | 8.62 | 2.63 | pm_deg | +32.958 deg |
   | 8 | 20.7 | 21.3 | 11.6 | 17.7 | 0.5 | 0.18 | 4.8 | 10 | 13.6 | 2.75 | pm_deg | +12.504 deg |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 2. Of 180 candidates, 48 were realisable; rejected — no DC solution: KCL x1.xdut.TAIL: 37, no DC solution: KCL x1.xdut.CASCNM: 30, M7 not saturated: 24, no DC solution: KCL x1.xdut.CASCNP: 17, no DC solution: KCL VDD: 10, at ss: M7 not saturated: 5, no DC solution: ncasc gm/ID: 4, M14 not saturated: 1, M10 not saturated: 1, at ff: M22 not saturated: 1, at ff: M7 not saturated: 1, width out of range: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 14.603 | 4.112 | **4.112** ✗ | 0.936 | 5.972 | 0.500 |
   | gbw_mhz (%) | 47.817 | 11.843 | **8.286** ✗ | 0.331 | 13.282 | 3.000 |
   | pm_deg (deg) | 14.425 | 19.385 | **13.065** ✗ | -0.298 | 18.361 | 1.000 |
   | isup_ua (%) | 14.901 | 0.342 | **0.342** ✓ | 0.013 | 0.395 | 3.000 |
   | power_uw (%) | 14.901 | 0.342 | **0.342** ✓ | 0.013 | 0.395 | 3.000 |
   | vocm_v (V) | 0.122 | 0.003 | **0.003** ✓ | 0.000 | 0.008 | 0.005 |
   | vnoise_nv_rthz (%) | 21.176 | 1.708 | **1.708** ✓ | 0.770 | 5.201 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` none, `power_uw` none, `vocm_v` none, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | ncasc.gm_id | pcasc.gm_id | sink.gm_id | pair.L | ncasc.L | pcasc.L | sink.L | I_B | K_s | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 28 | 24.4 | 23.7 | 11 | 17.5 | 0.3 | 0.4 | 8 | 8 | 7.23 | 1.71 | pm_deg | +18.361 deg |
   | 6 | 23 | 22.3 | 13.3 | 19.8 | 0.4 | 0.4 | 8 | 8 | 5.17 | 1.95 | pm_deg | +18.245 deg |
   | 22 | 22.7 | 22.2 | 12.5 | 18.6 | 0.35 | 0.4 | 8 | 10 | 4.71 | 1.51 | pm_deg | +14.664 deg |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 3. Of 90 candidates, 38 were realisable; rejected — no DC solution: KCL VDD: 42, at ss: M7 not saturated: 5, M10 not saturated: 2, M14 not saturated: 1, no DC solution: ncasc gm/ID: 1, M7 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 9.441 | 0.480 | **1.416** ✗ | -1.218 | 1.530 | 0.500 |
   | gbw_mhz (%) | 55.072 | 3.198 | **3.665** ✗ | 2.412 | 4.228 | 3.000 |
   | pm_deg (deg) | 2.221 | 5.993 | **5.017** ✗ | -3.137 | 5.404 | 1.000 |
   | isup_ua (%) | 15.272 | 0.259 | **0.259** ✓ | 0.042 | 0.408 | 3.000 |
   | power_uw (%) | 15.272 | 0.259 | **0.259** ✓ | 0.042 | 0.408 | 3.000 |
   | vocm_v (V) | 0.125 | 0.002 | **0.002** ✓ | 0.001 | 0.006 | 0.005 |
   | vnoise_nv_rthz (%) | 27.860 | 1.561 | **1.166** ✓ | -0.282 | 1.469 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` none, `power_uw` none, `vocm_v` none, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | ncasc.gm_id | pcasc.gm_id | sink.gm_id | pair.L | ncasc.L | pcasc.L | sink.L | I_B | K_s | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 1 | 23.6 | 21.5 | 11.2 | 14.4 | 0.3 | 0.6 | 2 | 8 | 3.71 | 1.25 | pm_deg | -5.404 deg |
   | 17 | 24.6 | 21.6 | 12 | 14 | 0.3 | 0.4 | 2 | 8 | 4.08 | 1.8 | pm_deg | -5.221 deg |
   | 11 | 23.6 | 21.6 | 12.1 | 15.3 | 0.4 | 0.5 | 2 | 5 | 4.47 | 1.77 | pm_deg | -5.063 deg |

![Pass 4: error distributions](plots/pass-4.png)

### Pass 5

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 4. Of 90 candidates, 37 were realisable; rejected — no DC solution: KCL VDD: 16, at ss: M7 not saturated: 10, a metric is undefined: 8, M7 not saturated: 7, no DC solution: pair gm/ID: 7, M19 not saturated: 3, no DC solution: KCL x1.xdut.CASCNM: 2.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 9.242 | 0.377 | **0.118** ✓ | 0.004 | 0.148 | 0.500 |
   | gbw_mhz (%) | 69.486 | 20.274 | **21.943** ✗ | 12.093 | 47.212 | 3.000 |
   | pm_deg (deg) | 10.611 | 17.995 | **15.110** ✗ | 7.543 | 24.151 | 1.000 |
   | isup_ua (%) | 17.028 | 0.331 | **0.331** ✓ | 0.030 | 0.436 | 3.000 |
   | power_uw (%) | 17.028 | 0.331 | **0.331** ✓ | 0.030 | 0.436 | 3.000 |
   | vocm_v (V) | 0.108 | 0.003 | **0.003** ✓ | 0.000 | 0.004 | 0.005 |
   | vnoise_nv_rthz (%) | 33.766 | 1.425 | **1.376** ✓ | -0.189 | 1.945 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` none, `power_uw` none, `vocm_v` none, `vnoise_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | ncasc.gm_id | pcasc.gm_id | sink.gm_id | pair.L | ncasc.L | pcasc.L | sink.L | I_B | K_s | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 9 | 24.7 | 21.3 | 13.4 | 15.8 | 3 | 1 | 4.8 | 13.1 | 5.88 | 1.99 | pm_deg | +24.151 deg |
   | 27 | 24.3 | 21.5 | 12.5 | 15.6 | 3 | 1 | 4.8 | 20 | 5.9 | 1.93 | pm_deg | +16.052 deg |
   | 24 | 24.6 | 23 | 12 | 15.5 | 3 | 0.8 | 2 | 10 | 6.07 | 2.03 | gbw_mhz | +47.212 % |

![Pass 5: error distributions](plots/pass-5.png)

### Pass 6

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 5. Of 90 candidates, 31 were realisable; rejected — no DC solution: KCL VDD: 29, no DC solution: pair gm/ID: 15, M7 not saturated: 5, at ss: M7 not saturated: 4, a metric is undefined: 3, M19 not saturated: 2, no DC solution: KCL x1.xdut.CASCNP: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 9.279 | 0.407 | **0.179** ✓ | -0.001 | 0.300 | 0.500 |
   | gbw_mhz (%) | 66.212 | 29.190 | **17.295** ✗ | 1.991 | 33.922 | 3.000 |
   | pm_deg (deg) | 12.471 | 16.852 | **7.899** ✗ | -0.397 | 15.993 | 1.000 |
   | isup_ua (%) | 18.503 | 0.321 | **0.321** ✓ | -0.011 | 0.372 | 3.000 |
   | power_uw (%) | 18.503 | 0.321 | **0.321** ✓ | -0.011 | 0.372 | 3.000 |
   | vocm_v (V) | 0.113 | 0.002 | **0.002** ✓ | 0.000 | 0.003 | 0.005 |
   | vnoise_nv_rthz (%) | 35.840 | 1.542 | **1.542** ✓ | 0.047 | 1.774 | 5.000 |

4. **Refit tier 2** on all 41 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` none, `power_uw` none, `vocm_v` none, `vnoise_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | ncasc.gm_id | pcasc.gm_id | sink.gm_id | pair.L | ncasc.L | pcasc.L | sink.L | I_B | K_s | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 29 | 24.9 | 22.2 | 13.8 | 15.8 | 3 | 4 | 4.8 | 13.1 | 5.27 | 1.93 | pm_deg | +15.993 deg |
   | 11 | 24 | 20.2 | 12.3 | 14.5 | 4 | 2 | 4.8 | 10 | 4.22 | 1.59 | gbw_mhz | +33.922 % |
   | 3 | 24.8 | 20.3 | 12 | 15.8 | 3 | 3 | 3 | 8 | 5.38 | 1.77 | gbw_mhz | +25.560 % |

![Pass 6: error distributions](plots/pass-6.png)

### Pass 7

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 6. Of 90 candidates, 33 were realisable; rejected — no DC solution: KCL VDD: 32, no DC solution: pair gm/ID: 10, a metric is undefined: 5, M7 not saturated: 5, at ss: M7 not saturated: 3, at ff: M7 not saturated: 1, at ff: a metric is undefined: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 8.686 | 0.223 | **0.267** ✓ | 0.166 | 0.395 | 0.500 |
   | gbw_mhz (%) | 60.326 | 15.614 | **11.295** ✗ | -2.328 | 81.106 | 3.000 |
   | pm_deg (deg) | 9.524 | 14.913 | **8.154** ✗ | -2.171 | 14.898 | 1.000 |
   | isup_ua (%) | 17.310 | 0.273 | **0.273** ✓ | -0.040 | 0.381 | 3.000 |
   | power_uw (%) | 17.310 | 0.274 | **0.274** ✓ | -0.040 | 0.381 | 3.000 |
   | vocm_v (V) | 0.111 | 0.002 | **0.002** ✓ | 0.000 | 0.005 | 0.005 |
   | vnoise_nv_rthz (%) | 33.788 | 1.784 | **1.784** ✓ | 0.805 | 3.026 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` none, `power_uw` none, `vocm_v` none, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | ncasc.gm_id | pcasc.gm_id | sink.gm_id | pair.L | ncasc.L | pcasc.L | sink.L | I_B | K_s | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 5 | 24.8 | 20.3 | 12.3 | 11.7 | 3 | 3 | 2 | 8 | 5.38 | 1.84 | gbw_mhz | +81.106 % |
   | 17 | 24.9 | 21.3 | 12.7 | 11.9 | 3 | 4 | 4.8 | 10 | 5.49 | 1.88 | pm_deg | +14.167 deg |
   | 26 | 24.5 | 21.2 | 11.6 | 11.7 | 2 | 3 | 2 | 8 | 3.08 | 1.42 | pm_deg | -9.165 deg |

![Pass 7: error distributions](plots/pass-7.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | offset | 0.1013 | 0.050 | 0.419 | 6.090 | 268 |
| gbw_mhz (%) | offset | 0.1360 (ln) | -5.205 | 13.903 | 118.196 | 268 |
| pm_deg (deg) | offset | 6.0461 | -2.390 | 8.246 | 33.685 | 268 |
| isup_ua (%) | none | 0.0017 (ln) | -0.117 | 0.654 | 2.578 | 268 |
| power_uw (%) | none | 0.0017 (ln) | -0.117 | 0.654 | 2.578 | 268 |
| vocm_v (V) | none | 0.0016 | -0.002 | 0.010 | 0.027 | 268 |
| vnoise_nv_rthz (%) | offset | 0.0088 (ln) | 0.543 | 4.158 | 15.290 | 268 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | pcasc.L | +0.33 | 0.223 | 0.267 | yes |
| gbw_mhz (%) | pair.L | +0.41 | 15.614 | 11.295 | no |
| pm_deg (deg) | M12.W | +0.58 | 14.913 | 8.154 | no |
| isup_ua (%) | K_s | -0.60 | 0.273 | 0.273 | yes |
| power_uw (%) | K_s | -0.60 | 0.274 | 0.274 | yes |
| vocm_v (V) | K_s | -0.70 | 0.002 | 0.002 | yes |
| vnoise_nv_rthz (%) | M44.W | -0.60 | 1.784 | 1.784 | yes |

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
| gbw_mhz | 8.133 | 8.111 | 9.911 | 9.991 | 6.803 | 6.793 |
| pm_deg | 86.8 | 80.17 | 84.88 | 76.66 | 88.79 | 83.21 |
| isup_ua | 116.6 | 116.6 | 118.3 | 118.6 | 113.7 | 113.8 |
| power_uw | 209.8 | 209.9 | 213 | 213.5 | 204.6 | 204.8 |
| vocm_v | 1.081 | 1.081 | 1.131 | 1.134 | 1.043 | 1.044 |
| vnoise_nv_rthz | 127.7 | 127.2 | 100.9 | 100 | 158.6 | 157.2 |

**p90 |error| on the last pass's fresh points** (surrogate):

| metric | tolerance | tt | ss | ff |
| --- | ---: | ---: | ---: | ---: |
| gain_db (dB) | 0.5 | 0.267 | 0.377 | 0.285 |
| gbw_mhz (%) | 3 | 11.3 | 12.1 | 12.9 |
| pm_deg (deg) | 1 | 8.15 | 8.55 | 7.73 |
| isup_ua (%) | 3 | 0.273 | 0.328 | 0.354 |
| power_uw (%) | 3 | 0.274 | 0.328 | 0.354 |
| vocm_v (V) | 0.005 | 0.00201 | 0.0035 | 0.00286 |
| vnoise_nv_rthz (%) | 5 | 1.78 | 1.38 | 2.94 |
