# Forward model — fdda-ina-zoom

Generated 2026-12-10 03:04 by `asz forward fdda-ina-zoom`. Topology `fdda_cmfb`; testbenches `dido_fdda_AC`, `dido_fdda_OP`, `dido_fdda_CMRR`, `dido_fdda_PSRR`, `dido_fdda_NOISE`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 8 passes.** Inside tolerance on fresh points: gbw_mhz, power_uw, vocm_v. Still outside: gain_db, pm_deg, vnoise_nv_rthz — see [where the error is left](#7--where-the-error-is-left).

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
| pair | MP1, MP2, MP3, MP4 | 3 – 25 | 0.15 – 8 |
| tail | MP11, MP12 | 3 – 25 | 0.15 – 8 |
| sink | MN9, MN10, MN7, MN8 | 3 – 25 | 0.15 – 20 |
| ncasc | MN3, MN4 | 3 – 25 | 0.15 – 20 |
| pcasc | MP7, MP8 | 3 – 25 | 0.15 – 8 |
| pload | MP13, MP5, MP6 | 3 – 25 | 0.15 – 8 |
| cmfb_pair | MN1, MN2, MN5, MN6 | 3 – 25 | 0.15 – 20 |
| cmfb_load | MP9, MP10 | 3 – 25 | 0.15 – 8 |

- `I_tail`: 1 – 1e+03 µA (MP11's drain current, solved through V1)

- `I_casc`: 1 – 1e+03 µA (MN3's drain current, solved through V2)

- `V_fold`: 0.1 – 1.7 V (the voltage at MN9.d, held by solving V3)

- `V_load`: 0.1 – 1.7 V (the voltage at MP5.d, held by solving V4)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### Zoom — the region the specs point to

After each pass the project's specs were searched on the surrogate so far, over the whole declared space (no SPICE), and the next pass drew only inside a trust region: a box centred on the best design, 25% of each range to either side after the first pass, shrinking by 0.6 per pass down to 5%.

| after pass | designs searched | meet every spec | best objective | of them in the region | region / declared range (mean) | search [s] |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 7160 | 4 | power_uw 19.76 | 1 | 46% | 2419 |
| 1 | 7160 | 69 | power_uw 17.5 | 1 | 29% | 1170 |
| 2 | 7160 | 250 | power_uw 15.72 | 1 | 18% | 1023 |
| 3 | 7160 | 368 | power_uw 15.69 | 2 | 11% | 1062 |
| 4 | 7160 | 457 | power_uw 15.08 | 1 | 10% | 1034 |
| 5 | 7160 | 350 | power_uw 15.09 | 2 | 10% | 1092 |
| 6 | 7160 | 362 | power_uw 14.71 | 1 | 10% | 1121 |

The last pass drew in, and the inverse flow searches: pair.gm_id 23.5–25 S/A, tail.gm_id 13.5–15.7 S/A, sink.gm_id 8–10.2 S/A, ncasc.gm_id 20.8–23 S/A, pcasc.gm_id 7.59–9.79 S/A, pload.gm_id 11.4–13.6 S/A, cmfb_pair.gm_id 20.3–22.5 S/A, cmfb_load.gm_id 13–15.2 S/A, pair.L 0.3–0.4 µm, tail.L 0.6–0.8 µm, sink.L 10–20 µm, ncasc.L 0.9–4 µm, pcasc.L 0.9–2 µm, pload.L 2–4.8 µm, cmfb_pair.L 0.18–0.4 µm, cmfb_load.L 0.8–1 µm, I_tail 1–1.54 µA, I_casc 1–1.42 µA, V_fold 0.349–0.509 V, V_load 1.1–1.26 V.

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| MP11 | 1 × 1 of 3.17 | 2 × 1 (1–42 × 1–2) | 3.22 (0.481–19.9) | 3.05 × 3.22 |
| MP1 | 1 × 1 of 285 | 28 × 1 (1–50 × 1–2) | 19 (0.605–20) | 19.9 × 19 |
| MP2 | 1 × 1 of 285 | 28 × 1 (1–50 × 1–2) | 19 (0.605–20) | 19.9 × 19 |
| MP12 | 1 × 1 of 3.17 | 2 × 1 (1–42 × 1–2) | 3.22 (0.481–19.9) | 3.05 × 3.22 |
| MP3 | 1 × 1 of 285 | 28 × 1 (1–50 × 1–2) | 19 (0.605–20) | 19.9 × 19 |
| MP4 | 1 × 1 of 285 | 28 × 1 (1–50 × 1–2) | 19 (0.605–20) | 19.9 × 19 |
| MP5 | 1 × 1 of 9.45 | 2 × 1 (1–31 × 1–3) | 6.44 (0.426–22.2) | 4.54 × 6.44 |
| MP7 | 1 × 1 of 0.81 | 2 × 1 (1–50 × 1–3) | 6.16 (0.442–19.9) | 5.45 × 6.16 |
| MN3 | 1 × 1 of 1.14 | 2 × 1 (1–50 × 1–5) | 4.03 (0.438–19.8) | 4.87 × 4.03 |
| MN9 | 1 × 1 of 3.53 | 1 × 1 (1–18 × 1–4) | 8.86 (0.886–19.9) | 13.7 × 8.86 |
| MP6 | 1 × 1 of 9.45 | 2 × 1 (1–31 × 1–3) | 6.44 (0.426–22.2) | 4.54 × 6.44 |
| MP8 | 1 × 1 of 0.81 | 2 × 1 (1–50 × 1–3) | 6.16 (0.442–19.9) | 5.45 × 6.16 |
| MN4 | 1 × 1 of 1.14 | 2 × 1 (1–50 × 1–5) | 4.03 (0.438–19.8) | 4.87 × 4.03 |
| MN10 | 1 × 1 of 3.53 | 1 × 1 (1–18 × 1–4) | 8.86 (0.886–19.9) | 13.7 × 8.86 |
| MP9 | 1 × 1 of 23.2 | 1 × 1 (1–32 × 1–2) | 1.78 (0.466–19.7) | 1.48 × 1.78 |
| MN1 | 1 × 1 of 49.5 | 2 × 1 (1–32 × 1–6) | 2.55 (0.538–19.9) | 2.58 × 2.55 |
| MP13 | 1 × 1 of 46.5 | 2 × 1 (1–32 × 1–3) | 6.68 (0.818–19.9) | 6.87 × 6.68 |
| MN2 | 1 × 1 of 49.5 | 2 × 1 (1–32 × 1–6) | 2.55 (0.538–19.9) | 2.58 × 2.55 |
| MN7 | 1 × 1 of 3.53 | 1 × 1 (1–18 × 1–4) | 8.86 (0.886–19.9) | 13.7 × 8.86 |
| MN5 | 1 × 1 of 49.5 | 2 × 1 (1–32 × 1–6) | 2.55 (0.538–19.9) | 2.58 × 2.55 |
| MP10 | 1 × 1 of 23.2 | 1 × 1 (1–32 × 1–2) | 1.78 (0.466–19.7) | 1.48 × 1.78 |
| MN6 | 1 × 1 of 49.5 | 2 × 1 (1–32 × 1–6) | 2.55 (0.538–19.9) | 2.58 × 2.55 |
| MN8 | 1 × 1 of 3.53 | 1 × 1 (1–18 × 1–4) | 8.86 (0.886–19.9) | 13.7 × 8.86 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| gain_db | 74.5 | 74.53 | -0.028 dB |
| gbw_mhz | 2.139 | 2.146 | -0.354 % |
| pm_deg | 74.48 | 73.42 | +1.057 deg |
| power_uw | 37.8 | 37.79 | +0.006 % |
| vocm_v | 0.9476 | 0.9497 | -0.002 V |
| vnoise_nv_rthz | 792.7 | 777 | +2.032 % |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MP11 | 4.683 µA | 4.703 µA | 10.15 | 10.00 | 1.1022 | 1.1015 | 0.1495 | 0.1477 |
| MP1 | 3.342 µA | 3.412 µA | 18.30 | 18.50 | 0.7505 | 0.7509 | 1.3245 | 1.3220 |
| MP2 | 1.340 µA | 1.292 µA | 20.23 | 20.73 | 0.7029 | 0.7012 | 1.3245 | 1.3220 |
| MP12 | 4.683 µA | 4.703 µA | 10.15 | 10.00 | 1.1022 | 1.1015 | 0.1495 | 0.1477 |
| MP3 | 3.342 µA | 3.412 µA | 18.30 | 18.50 | 0.7505 | 0.7509 | 1.3245 | 1.3220 |
| MP4 | 1.340 µA | 1.292 µA | 20.23 | 20.73 | 0.7029 | 0.7012 | 1.3245 | 1.3220 |
| MP5 | 0.567 µA | 0.547 µA | 16.03 | 16.19 | 1.0660 | 1.0640 | 0.3957 | 0.3979 |
| MP7 | 0.567 µA | 0.547 µA | 14.41 | 14.13 | 1.0653 | 1.0627 | 0.4567 | 0.4516 |
| MN3 | 0.567 µA | 0.547 µA | 15.80 | 15.18 | 0.7342 | 0.7312 | 0.6216 | 0.6207 |
| MN9 | 5.250 µA | 5.250 µA | 12.39 | 12.15 | 0.7133 | 0.7131 | 0.3260 | 0.3285 |
| MP6 | 0.567 µA | 0.547 µA | 16.03 | 16.19 | 1.0660 | 1.0640 | 0.3957 | 0.3979 |
| MP8 | 0.567 µA | 0.547 µA | 14.41 | 14.13 | 1.0653 | 1.0627 | 0.4567 | 0.4516 |
| MN4 | 0.567 µA | 0.547 µA | 15.80 | 15.18 | 0.7342 | 0.7312 | 0.6216 | 0.6207 |
| MN10 | 5.250 µA | 5.250 µA | 12.39 | 12.15 | 0.7133 | 0.7131 | 0.3260 | 0.3285 |
| MP9 | 3.940 µA | 3.990 µA | 13.05 | 13.07 | 1.1396 | 1.1407 | 1.1396 | 1.1406 |
| MN1 | 3.940 µA | 3.990 µA | 22.30 | 22.50 | 0.6227 | 0.6236 | 0.3355 | 0.3332 |
| MP13 | 2.618 µA | 2.517 µA | 16.19 | 16.33 | 1.0660 | 1.0640 | 1.0660 | 1.0640 |
| MN2 | 1.309 µA | 1.258 µA | 24.03 | 24.18 | 0.5751 | 0.5739 | 0.4092 | 0.4099 |
| MN7 | 5.249 µA | 5.248 µA | 12.39 | 12.15 | 0.7133 | 0.7131 | 0.3249 | 0.3256 |
| MN5 | 1.309 µA | 1.258 µA | 24.03 | 24.18 | 0.5751 | 0.5739 | 0.4092 | 0.4099 |
| MP10 | 3.940 µA | 3.990 µA | 13.05 | 13.07 | 1.1396 | 1.1407 | 1.1396 | 1.1406 |
| MN6 | 3.940 µA | 3.990 µA | 22.30 | 22.50 | 0.6227 | 0.6236 | 0.3355 | 0.3332 |
| MN8 | 5.249 µA | 5.248 µA | 12.39 | 12.15 | 0.7133 | 0.7131 | 0.3249 | 0.3256 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge. Every width is a finger's — ngspice bins a multi-finger transistor by W/nf — and the same transistor drawn as three fingers gives the share of Cdd and Css one diffusion strip carries, which a plan's shared strips save (JD, JS).

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor | JD strip share | JS strip share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nfet_01v8 | 22 × 23 × 3 × 7 × 3 | -44.5 … +88.0 | 0.27 … 3.97 | 0.81 … 1.05 | 0.83 … 1.80 | 0.86 … 1.73 | 0.01 … 0.54 | 0.01 … 0.46 |
| pfet_01v8 | 22 × 19 × 3 × 7 × 3 | -145.9 … +62.7 | 0.39 … 13.95 | 0.88 … 1.08 | 0.01 … 156.34 | 0.92 … 1.51 | 0.02 … 0.83 | 0.01 … 0.48 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | power_uw (%) | vocm_v (V) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **1.679** ✗<br><sub>tables 7.004 · widths 1.679</sub> | **3.975** ✗<br><sub>tables 35.325 · widths 3.975</sub> | **2.174** ✗<br><sub>tables 3.760 · widths 2.174</sub> | **0.466**<br><sub>tables 12.978 · widths 0.466</sub> | **0.001**<br><sub>tables 0.023 · widths 0.001</sub> | **5.694** ✗<br><sub>tables 55.757 · widths 5.694</sub> |
| 1 | 30 | **0.857** ✗<br><sub>tables 6.150 · widths 0.857</sub> | **3.217** ✗<br><sub>tables 30.556 · widths 3.217</sub> | **3.639** ✗<br><sub>tables 4.804 · widths 4.701</sub> | **0.356**<br><sub>tables 5.413 · widths 0.356</sub> | **0.004**<br><sub>tables 0.041 · widths 0.004</sub> | **4.967** ✗<br><sub>tables 38.798 · widths 4.513</sub> |
| 2 | 30 | **2.316** ✗<br><sub>tables 9.620 · widths 2.316</sub> | **6.110** ✗<br><sub>tables 44.202 · widths 6.110</sub> | **8.412** ✗<br><sub>tables 19.056 · widths 10.445</sub> | **0.256**<br><sub>tables 5.745 · widths 0.240</sub> | **0.003**<br><sub>tables 0.043 · widths 0.003</sub> | **2.420**<br><sub>tables 82.393 · widths 2.420</sub> |
| 3 | 30 | **0.359**<br><sub>tables 7.016 · widths 0.359</sub> | **4.701** ✗<br><sub>tables 62.089 · widths 3.845</sub> | **5.335** ✗<br><sub>tables 4.829 · widths 3.384</sub> | **0.321**<br><sub>tables 5.155 · widths 0.321</sub> | **0.004**<br><sub>tables 0.082 · widths 0.004</sub> | **3.478** ✗<br><sub>tables 179.181 · widths 3.478</sub> |
| 4 | 30 | **0.426**<br><sub>tables 8.278 · widths 0.426</sub> | **2.353**<br><sub>tables 61.795 · widths 3.696</sub> | **0.978**<br><sub>tables 5.353 · widths 3.133</sub> | **0.227**<br><sub>tables 5.259 · widths 0.356</sub> | **0.003**<br><sub>tables 0.071 · widths 0.004</sub> | **4.223** ✗<br><sub>tables 181.178 · widths 5.266</sub> |
| 5 | 30 | **0.489**<br><sub>tables 1.110 · widths 0.366</sub> | **1.169**<br><sub>tables 44.775 · widths 2.210</sub> | **1.858** ✗<br><sub>tables 6.201 · widths 4.121</sub> | **0.191**<br><sub>tables 5.031 · widths 0.267</sub> | **0.003**<br><sub>tables 0.031 · widths 0.001</sub> | **2.126**<br><sub>tables 89.103 · widths 1.547</sub> |
| 6 | 30 | **0.298**<br><sub>tables 0.962 · widths 0.428</sub> | **1.128**<br><sub>tables 33.936 · widths 2.331</sub> | **1.271** ✗<br><sub>tables 4.674 · widths 4.423</sub> | **0.167**<br><sub>tables 5.093 · widths 0.270</sub> | **0.001**<br><sub>tables 0.027 · widths 0.001</sub> | **1.554**<br><sub>tables 66.887 · widths 2.014</sub> |
| 7 | 30 | **0.556** ✗<br><sub>tables 3.164 · widths 0.674</sub> | **2.507**<br><sub>tables 60.313 · widths 3.966</sub> | **1.768** ✗<br><sub>tables 6.086 · widths 2.808</sub> | **0.225**<br><sub>tables 4.452 · widths 0.252</sub> | **0.002**<br><sub>tables 0.057 · widths 0.002</sub> | **3.355** ✗<br><sub>tables 195.727 · widths 4.279</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 3.000 | 0.015 | 3.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 900 candidates, 0 were realisable; rejected — no DC solution: KCL VDD: 131, no DC solution: I_casc: 128, no DC solution: I_tail: 59, tail gm/ID above its peak at this L: 53, pair gm/ID above its peak at this L: 51, no DC solution: KCL ON: 44, pcasc gm/ID above its peak at this L: 43, no DC solution: KCL x1.xdut.f_net5: 42, no DC solution: KCL x1.xdut.f_net1: 41, pload gm/ID above its peak at this L: 41, no DC solution: KCL x1.xdut.c_net3: 37, width out of range: 36, no DC solution: KCL x1.xdut.f_net3: 33, no DC solution: KCL x1.xdut.f_net6: 33, cmfb_load gm/ID above its peak at this L: 31, no DC solution: KCL x1.xdut.c_net4: 16, no DC solution: KCL x1.xdut.c_net2: 16, no DC solution: KCL x1.xdut.f_net2: 15, no DC solution: KCL OP: 13, no DC solution: KCL x1.xdut.f_net4: 12, no DC solution: pcasc gm/ID: 7, no DC solution: KCL x1.xdut.V_CMFB: 5, no DC solution: KCL NN: 4, no DC solution: KCL x1.xdut.c_net1: 3, no DC solution: ncasc gm/ID: 2, no DC solution: cmfb_pair gm/ID: 2, ncasc gm/ID above its peak at this L: 1, no DC solution: tail gm/ID: 1. Random draws found too few, so the model alone was searched for buildable designs (no SPICE): 3400 designs in 33 generations, 186 buildable, 60 of them, spread apart, complete the pass.
2. **Simulate.** 60 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 7.004 | 1.679 | **1.679** ✗ | 0.072 | 4.458 | 0.500 |
   | gbw_mhz (%) | 35.325 | 3.975 | **3.975** ✗ | -0.264 | 10.296 | 3.000 |
   | pm_deg (deg) | 3.760 | 2.174 | **2.174** ✗ | 1.063 | 15.533 | 1.000 |
   | power_uw (%) | 12.978 | 0.466 | **0.466** ✓ | -0.005 | 1.605 | 3.000 |
   | vocm_v (V) | 0.023 | 0.001 | **0.001** ✓ | 0.000 | 0.003 | 0.015 |
   | vnoise_nv_rthz (%) | 55.757 | 5.694 | **5.694** ✗ | 1.426 | 18.835 | 3.000 |

4. **Refit tier 2** on all 60 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` none, `pm_deg` offset, `power_uw` none, `vocm_v` none, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 24 | 19.8 | 16.2 | 14.5 | 20.7 | 11.4 | 14.1 | 22.7 | 6.21 | 0.5 | 0.8 | 4 | 13.1 | 0.4 | 0.5 | 2 | 0.9 | 2.55 | 1.01 | 0.217 | 1.38 | pm_deg | +15.533 deg |
   | 20 | 16.7 | 8.81 | 10.2 | 21 | 11.8 | 6.1 | 18.3 | 16.3 | 0.2 | 0.3 | 5 | 3 | 0.3 | 1 | 2 | 1 | 2.01 | 6.86 | 0.808 | 1.44 | gain_db | -4.458 dB |
   | 56 | 19.9 | 12.6 | 12.1 | 20.8 | 14.3 | 9.04 | 20.9 | 5.1 | 0.4 | 1 | 8 | 0.7 | 0.5 | 0.3 | 2 | 1 | 2.49 | 10.5 | 0.758 | 1.41 | vnoise_nv_rthz | +18.835 % |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 0. Of 990 candidates, 30 were realisable; rejected — width out of range: 480, no DC solution: KCL VDD: 174, no DC solution: KCL x1.xdut.f_net1: 63, no DC solution: KCL x1.xdut.V_CMFB: 54, no DC solution: pcasc gm/ID: 53, no DC solution: KCL x1.xdut.f_net2: 37, pcasc gm/ID above its peak at this L: 21, MN7 not saturated: 20, MN8 not saturated: 11, tail gm/ID above its peak at this L: 6, MP11 not saturated: 5, pair gm/ID above its peak at this L: 5, MP5 not saturated: 4, MN9 not saturated: 4, no DC solution: KCL x1.xdut.c_net3: 4, no DC solution: KCL x1.xdut.c_net2: 4, cmfb_pair gm/ID above its peak at this L: 3, no DC solution: KCL x1.xdut.f_net5: 3, no DC solution: I_tail: 2, MP12 not saturated: 2, no DC solution: KCL OP: 1, MN10 not saturated: 1, MP6 not saturated: 1, MP7 not saturated: 1, MP8 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 6.150 | 0.857 | **0.857** ✗ | 0.064 | 1.773 | 0.500 |
   | gbw_mhz (%) | 30.556 | 3.217 | **3.217** ✗ | -0.208 | 5.536 | 3.000 |
   | pm_deg (deg) | 4.804 | 4.701 | **3.639** ✗ | 0.971 | 5.569 | 1.000 |
   | power_uw (%) | 5.413 | 0.356 | **0.356** ✓ | 0.086 | 0.434 | 3.000 |
   | vocm_v (V) | 0.041 | 0.004 | **0.004** ✓ | 0.001 | 0.009 | 0.015 |
   | vnoise_nv_rthz (%) | 38.798 | 4.513 | **4.967** ✗ | -0.869 | 9.401 | 3.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` none, `pm_deg` offset, `power_uw` offset, `vocm_v` offset, `vnoise_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 21 | 19.5 | 17.5 | 11.9 | 15.3 | 21.5 | 7.79 | 22.3 | 8.32 | 0.8 | 0.5 | 5 | 1 | 0.4 | 3 | 0.2 | 4.8 | 7.26 | 1.23 | 0.279 | 1.33 | pm_deg | +5.569 deg |
   | 6 | 24.1 | 20.4 | 13 | 22.6 | 13.9 | 13 | 22.7 | 9.41 | 0.8 | 0.6 | 8 | 1 | 3 | 2 | 0.5 | 1 | 1.07 | 1.54 | 0.154 | 1.37 | pm_deg | +4.361 deg |
   | 19 | 22.2 | 17.6 | 9.71 | 19.1 | 16.6 | 8.67 | 17.1 | 8.24 | 0.7 | 0.6 | 8 | 0.3 | 3 | 4.8 | 0.3 | 1 | 2.15 | 1.01 | 0.291 | 1.31 | pm_deg | +3.926 deg |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 1. Of 180 candidates, 44 were realisable; rejected — width out of range: 100, MP11 not saturated: 10, no DC solution: KCL VDD: 5, no DC solution: pcasc gm/ID: 5, MN7 not saturated: 4, MN9 not saturated: 4, MP12 not saturated: 3, MN10 not saturated: 3, MP8 not saturated: 1, MN8 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 9.620 | 2.316 | **2.316** ✗ | -0.330 | 4.840 | 0.500 |
   | gbw_mhz (%) | 44.202 | 6.110 | **6.110** ✗ | -3.481 | 20.509 | 3.000 |
   | pm_deg (deg) | 19.056 | 10.445 | **8.412** ✗ | 4.483 | 28.824 | 1.000 |
   | power_uw (%) | 5.745 | 0.240 | **0.256** ✓ | -0.053 | 0.283 | 3.000 |
   | vocm_v (V) | 0.043 | 0.003 | **0.003** ✓ | -0.002 | 0.005 | 0.015 |
   | vnoise_nv_rthz (%) | 82.393 | 2.420 | **2.420** ✓ | 0.540 | 4.381 | 3.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` offset, `pm_deg` offset, `power_uw` none, `vocm_v` none, `vnoise_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 3 | 20.6 | 16.2 | 12.6 | 20.1 | 19.2 | 11.5 | 19.9 | 13.1 | 0.5 | 0.9 | 5 | 20 | 0.8 | 3 | 1 | 0.6 | 2.59 | 2.97 | 0.283 | 1.03 | pm_deg | +28.824 deg |
   | 11 | 23 | 13.5 | 9.14 | 21 | 17.9 | 16.7 | 16.6 | 15.6 | 0.4 | 0.9 | 10 | 13.1 | 0.5 | 3 | 0.8 | 3 | 2.16 | 2.25 | 0.22 | 0.995 | pm_deg | +17.206 deg |
   | 25 | 22.6 | 17.2 | 11.2 | 18.6 | 19.4 | 15.8 | 16 | 11.6 | 0.6 | 2 | 8 | 20 | 0.8 | 2 | 0.8 | 2 | 1.9 | 1.81 | 0.5 | 0.95 | pm_deg | +15.884 deg |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 2. Of 90 candidates, 41 were realisable; rejected — width out of range: 24, MP5 not saturated: 22, MP6 not saturated: 3.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 7.016 | 0.359 | **0.359** ✓ | 0.054 | 0.443 | 0.500 |
   | gbw_mhz (%) | 62.089 | 3.845 | **4.701** ✗ | 2.310 | 5.099 | 3.000 |
   | pm_deg (deg) | 4.829 | 3.384 | **5.335** ✗ | -4.362 | 5.616 | 1.000 |
   | power_uw (%) | 5.155 | 0.321 | **0.321** ✓ | 0.129 | 0.401 | 3.000 |
   | vocm_v (V) | 0.082 | 0.004 | **0.004** ✓ | -0.001 | 0.006 | 0.015 |
   | vnoise_nv_rthz (%) | 179.181 | 3.478 | **3.478** ✗ | 1.018 | 4.551 | 3.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` offset, `pm_deg` offset, `power_uw` offset, `vocm_v` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 14 | 22.1 | 16.6 | 10.5 | 21.7 | 15.1 | 10.1 | 24 | 11.5 | 0.35 | 0.6 | 10 | 0.3 | 3 | 2 | 0.6 | 0.5 | 1.23 | 1.12 | 0.336 | 1.61 | pm_deg | -5.616 deg |
   | 10 | 22.7 | 15.7 | 11.4 | 21.4 | 18.1 | 8.44 | 22.4 | 12.6 | 0.35 | 0.3 | 13.1 | 0.3 | 3 | 2 | 0.7 | 0.5 | 1.14 | 1.33 | 0.487 | 1.53 | pm_deg | -5.574 deg |
   | 3 | 22 | 17.7 | 11.1 | 19.7 | 15.4 | 8.63 | 24.8 | 14.2 | 0.4 | 0.4 | 13.1 | 0.3 | 3 | 2 | 0.4 | 0.8 | 1.18 | 1.69 | 0.442 | 1.57 | pm_deg | -5.462 deg |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 3. Of 90 candidates, 65 were realisable; rejected — MP5 not saturated: 16, width out of range: 6, MP6 not saturated: 3.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 8.278 | 0.426 | **0.426** ✓ | -0.123 | 0.828 | 0.500 |
   | gbw_mhz (%) | 61.795 | 3.696 | **2.353** ✓ | -0.748 | 2.964 | 3.000 |
   | pm_deg (deg) | 5.353 | 3.133 | **0.978** ✓ | 0.108 | 2.132 | 1.000 |
   | power_uw (%) | 5.259 | 0.356 | **0.227** ✓ | 0.036 | 0.297 | 3.000 |
   | vocm_v (V) | 0.071 | 0.004 | **0.003** ✓ | -0.001 | 0.004 | 0.015 |
   | vnoise_nv_rthz (%) | 181.178 | 5.266 | **4.223** ✗ | 1.506 | 9.250 | 3.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `power_uw` offset, `vocm_v` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 1 | 23.9 | 15.2 | 10.9 | 21.4 | 15.9 | 8.26 | 23.7 | 11.5 | 0.5 | 0.35 | 13.1 | 0.3 | 1 | 1 | 0.8 | 0.6 | 1.28 | 1.44 | 0.473 | 1.47 | vnoise_nv_rthz | +9.250 % |
   | 29 | 22.9 | 15.4 | 9.95 | 20.7 | 16.4 | 9.89 | 24.1 | 12.1 | 0.5 | 0.4 | 10 | 0.3 | 2 | 1 | 0.7 | 0.6 | 1.01 | 1.27 | 0.433 | 1.5 | vnoise_nv_rthz | +6.836 % |
   | 2 | 23.5 | 15.6 | 11 | 22.2 | 16.5 | 8.5 | 22.5 | 12.7 | 0.6 | 0.35 | 10 | 0.2 | 3 | 3 | 0.5 | 0.6 | 1.52 | 1.35 | 0.447 | 1.46 | pm_deg | +2.132 deg |

![Pass 4: error distributions](plots/pass-4.png)

### Pass 5

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 4. Of 90 candidates, 75 were realisable; rejected — width out of range: 15.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.110 | 0.366 | **0.489** ✓ | 0.253 | 0.571 | 0.500 |
   | gbw_mhz (%) | 44.775 | 2.210 | **1.169** ✓ | 0.592 | 1.641 | 3.000 |
   | pm_deg (deg) | 6.201 | 4.121 | **1.858** ✗ | 0.896 | 2.216 | 1.000 |
   | power_uw (%) | 5.031 | 0.267 | **0.191** ✓ | -0.058 | 0.273 | 3.000 |
   | vocm_v (V) | 0.031 | 0.001 | **0.003** ✓ | 0.002 | 0.003 | 0.015 |
   | vnoise_nv_rthz (%) | 89.103 | 1.547 | **2.126** ✓ | -1.604 | 3.167 | 3.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `power_uw` offset, `vocm_v` none, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 23 | 24.1 | 15.3 | 11.8 | 23.6 | 10.2 | 17.2 | 21.4 | 13.2 | 0.5 | 1 | 13.1 | 4 | 8 | 2 | 0.4 | 0.19 | 1.38 | 1.12 | 0.532 | 1.54 | pm_deg | +2.216 deg |
   | 8 | 24.1 | 14 | 10.9 | 24.5 | 10 | 18 | 21.8 | 14.4 | 0.4 | 2 | 13.1 | 4.8 | 4.8 | 1 | 0.3 | 0.18 | 1.02 | 1.33 | 0.511 | 1.4 | pm_deg | +2.035 deg |
   | 26 | 23.7 | 14.4 | 10.4 | 23.6 | 10.6 | 16.9 | 20.4 | 13.4 | 0.4 | 3 | 13.1 | 5 | 4.8 | 2 | 0.3 | 0.18 | 1.26 | 1.25 | 0.436 | 1.41 | pm_deg | +1.974 deg |

![Pass 5: error distributions](plots/pass-5.png)

### Pass 6

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 5. Of 90 candidates, 74 were realisable; rejected — width out of range: 16.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 0.962 | 0.428 | **0.298** ✓ | -0.001 | 0.514 | 0.500 |
   | gbw_mhz (%) | 33.936 | 2.331 | **1.128** ✓ | 0.069 | 1.569 | 3.000 |
   | pm_deg (deg) | 4.674 | 4.423 | **1.271** ✗ | 0.181 | 1.712 | 1.000 |
   | power_uw (%) | 5.093 | 0.270 | **0.167** ✓ | -0.015 | 0.263 | 3.000 |
   | vocm_v (V) | 0.027 | 0.001 | **0.001** ✓ | 0.000 | 0.001 | 0.015 |
   | vnoise_nv_rthz (%) | 66.887 | 2.014 | **1.554** ✓ | 0.094 | 2.679 | 3.000 |

4. **Refit tier 2** on all 58 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `power_uw` offset, `vocm_v` none, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 19 | 24.4 | 14.2 | 11.1 | 24.6 | 9.39 | 17.8 | 21.5 | 13.7 | 0.4 | 2 | 20 | 4.8 | 8 | 1 | 0.3 | 0.19 | 1.22 | 1.05 | 0.567 | 1.4 | pm_deg | +1.712 deg |
   | 24 | 23.6 | 15.8 | 10.7 | 22.7 | 8.9 | 16.4 | 21.6 | 13.2 | 0.4 | 2 | 20 | 2 | 4.8 | 1 | 0.3 | 0.19 | 1 | 1.06 | 0.424 | 1.42 | pm_deg | -1.570 deg |
   | 11 | 24.2 | 15.4 | 12 | 24.7 | 10.8 | 17.1 | 20.5 | 14.5 | 0.35 | 2 | 13.1 | 4 | 8 | 2 | 0.3 | 0.18 | 1.55 | 1.34 | 0.559 | 1.47 | pm_deg | +1.283 deg |

![Pass 6: error distributions](plots/pass-6.png)

### Pass 7

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 6. Of 90 candidates, 67 were realisable; rejected — MN7 not saturated: 14, MN8 not saturated: 7, width out of range: 2.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 3.164 | 0.674 | **0.556** ✗ | 0.095 | 0.673 | 0.500 |
   | gbw_mhz (%) | 60.313 | 3.966 | **2.507** ✓ | -1.398 | 3.195 | 3.000 |
   | pm_deg (deg) | 6.086 | 2.808 | **1.768** ✗ | -1.153 | 2.003 | 1.000 |
   | power_uw (%) | 4.452 | 0.252 | **0.225** ✓ | -0.030 | 0.258 | 3.000 |
   | vocm_v (V) | 0.057 | 0.002 | **0.002** ✓ | -0.001 | 0.003 | 0.015 |
   | vnoise_nv_rthz (%) | 195.727 | 4.279 | **3.355** ✗ | 1.888 | 4.364 | 3.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `power_uw` offset, `vocm_v` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 15 | 23.7 | 14.1 | 9.84 | 21.8 | 8.92 | 12.5 | 20.5 | 13.6 | 0.3 | 0.6 | 10 | 2 | 2 | 2 | 0.4 | 0.9 | 1.15 | 1.16 | 0.464 | 1.21 | pm_deg | -2.003 deg |
   | 1 | 24.3 | 13.9 | 9.03 | 21.9 | 9.11 | 12.9 | 21.9 | 14.3 | 0.3 | 0.7 | 10 | 2 | 0.9 | 3 | 0.3 | 0.9 | 1.06 | 1.26 | 0.449 | 1.19 | pm_deg | -1.932 deg |
   | 13 | 24.3 | 15.1 | 9.31 | 21 | 9.77 | 12.4 | 22.5 | 13.8 | 0.3 | 0.6 | 10 | 2 | 2 | 4.8 | 0.2 | 0.8 | 1.13 | 1.31 | 0.446 | 1.11 | pm_deg | -1.803 deg |

![Pass 7: error distributions](plots/pass-7.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | offset | 0.3145 | -0.189 | 0.798 | 5.062 | 270 |
| gbw_mhz (%) | offset | 0.0089 (ln) | 1.410 | 4.266 | 18.154 | 270 |
| pm_deg (deg) | offset | 0.5276 | 0.557 | 2.348 | 28.786 | 270 |
| power_uw (%) | offset | 0.0014 (ln) | 0.007 | 0.287 | 1.536 | 270 |
| vocm_v (V) | offset | 0.0007 | 0.001 | 0.003 | 0.010 | 270 |
| vnoise_nv_rthz (%) | offset | 0.0121 (ln) | -1.417 | 4.372 | 15.609 | 270 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | V_fold | +0.19 | 0.674 | 0.556 | no |
| gbw_mhz (%) | MP11.W | +0.45 | 3.966 | 2.507 | yes |
| pm_deg (deg) | ncasc.L | +0.45 | 2.808 | 1.768 | no |
| power_uw (%) | sink.L | +0.30 | 0.252 | 0.225 | yes |
| vocm_v (V) | MP11.W | +0.55 | 0.002 | 0.002 | yes |
| vnoise_nv_rthz (%) | MP11.W | -0.41 | 4.279 | 3.355 | no |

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
