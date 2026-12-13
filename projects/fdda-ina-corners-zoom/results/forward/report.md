# Forward model — fdda-ina-corners-zoom

Generated 2026-12-10 13:32 by `asz forward fdda-ina-corners-zoom`. Topology `fdda_cmfb`; testbenches `dido_fdda_AC`, `dido_fdda_OP`, `dido_fdda_CMRR`, `dido_fdda_PSRR`, `dido_fdda_NOISE`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 8 passes.** Inside tolerance on fresh points at every corner: gain_db, gbw_mhz, power_uw, vocm_v. Still outside: pm_deg (at tt, ss, ff), vnoise_nv_rthz (at ss) — see [where the error is left](#7--where-the-error-is-left).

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
| 0 | 7160 | 1 | power_uw 28.42 | 1 | 48% | 2753 |
| 1 | 7160 | 24 | power_uw 20.6 | 1 | 28% | 1259 |
| 2 | 7160 | 317 | power_uw 17.25 | 1 | 18% | 1092 |
| 3 | 7160 | 268 | power_uw 16.43 | 1 | 11% | 1263 |
| 4 | 7160 | 312 | power_uw 16.68 | 1 | 11% | 1253 |
| 5 | 7160 | 378 | power_uw 16.23 | 1 | 11% | 1292 |
| 6 | 7160 | 403 | power_uw 15.68 | 1 | 10% | 1278 |

The last pass drew in, and the inverse flow searches: pair.gm_id 23.6–25 S/A, tail.gm_id 8.2–10.4 S/A, sink.gm_id 9.74–11.9 S/A, ncasc.gm_id 16.1–18.3 S/A, pcasc.gm_id 14.6–16.8 S/A, pload.gm_id 14–16.2 S/A, cmfb_pair.gm_id 14.5–16.7 S/A, cmfb_load.gm_id 11.9–14.1 S/A, pair.L 0.4–0.6 µm, tail.L 4.8–8 µm, sink.L 8–20 µm, ncasc.L 3–8 µm, pcasc.L 0.2–0.35 µm, pload.L 2–4.8 µm, cmfb_pair.L 0.8–3 µm, cmfb_load.L 0.9–2 µm, I_tail 1–1.7 µA, I_casc 1–1.43 µA, V_fold 0.219–0.379 V, V_load 1.09–1.25 V.

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| MP11 | 1 × 1 of 3.17 | 2 × 1 (1–46 × 1–3) | 7.74 (0.579–19.9) | 7.81 × 7.74 |
| MP1 | 1 × 1 of 285 | 30 × 1 (1–50 × 1–1) | 18.9 (0.538–301) | 20.8 × 18.9 |
| MP2 | 1 × 1 of 285 | 30 × 1 (1–50 × 1–1) | 18.9 (0.538–301) | 20.8 × 18.9 |
| MP12 | 1 × 1 of 3.17 | 2 × 1 (1–46 × 1–3) | 7.74 (0.579–19.9) | 7.81 × 7.74 |
| MP3 | 1 × 1 of 285 | 30 × 1 (1–50 × 1–1) | 18.9 (0.538–301) | 20.8 × 18.9 |
| MP4 | 1 × 1 of 285 | 30 × 1 (1–50 × 1–1) | 18.9 (0.538–301) | 20.8 × 18.9 |
| MP5 | 1 × 1 of 9.45 | 1 × 1 (1–44 × 1–2) | 6.81 (0.442–20.2) | 4.8 × 6.81 |
| MP7 | 1 × 1 of 0.81 | 2 × 1 (1–50 × 1–2) | 3.3 (0.504–333) | 2.87 × 3.3 |
| MN3 | 1 × 1 of 1.14 | 1 × 1 (1–28 × 1–3) | 5.26 (0.5–287) | 5.38 × 5.26 |
| MN9 | 1 × 1 of 3.53 | 1 × 1 (1–14 × 1–5) | 10 (0.877–40.3) | 13.7 × 10 |
| MP6 | 1 × 1 of 9.45 | 1 × 1 (1–44 × 1–2) | 6.81 (0.442–20.2) | 4.8 × 6.81 |
| MP8 | 1 × 1 of 0.81 | 2 × 1 (1–50 × 1–2) | 3.3 (0.504–333) | 2.87 × 3.3 |
| MN4 | 1 × 1 of 1.14 | 1 × 1 (1–28 × 1–3) | 5.26 (0.5–287) | 5.38 × 5.26 |
| MN10 | 1 × 1 of 3.53 | 1 × 1 (1–14 × 1–5) | 10 (0.877–40.3) | 13.7 × 10 |
| MP9 | 1 × 1 of 23.2 | 4 × 1 (1–50 × 1–4) | 6.31 (0.439–27.6) | 6.87 × 6.31 |
| MN1 | 1 × 1 of 49.5 | 1 × 1 (1–22 × 1–6) | 2 (0.443–19.8) | 2.58 × 2 |
| MP13 | 1 × 1 of 46.5 | 2 × 1 (1–50 × 1–2) | 7.23 (0.807–19.9) | 6.87 × 7.23 |
| MN2 | 1 × 1 of 49.5 | 1 × 1 (1–22 × 1–6) | 2 (0.443–19.8) | 2.58 × 2 |
| MN7 | 1 × 1 of 3.53 | 1 × 1 (1–14 × 1–5) | 10 (0.877–40.3) | 13.7 × 10 |
| MN5 | 1 × 1 of 49.5 | 1 × 1 (1–22 × 1–6) | 2 (0.443–19.8) | 2.58 × 2 |
| MP10 | 1 × 1 of 23.2 | 4 × 1 (1–50 × 1–4) | 6.31 (0.439–27.6) | 6.87 × 6.31 |
| MN6 | 1 × 1 of 49.5 | 1 × 1 (1–22 × 1–6) | 2 (0.443–19.8) | 2.58 × 2 |
| MN8 | 1 × 1 of 3.53 | 1 × 1 (1–14 × 1–5) | 10 (0.877–40.3) | 13.7 × 10 |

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
| 0 | 60 | **0.661** ✗<br><sub>tables 4.508 · widths 0.661</sub> | **3.276** ✗<br><sub>tables 31.919 · widths 3.276</sub> | **2.266** ✗<br><sub>tables 1.884 · widths 2.266</sub> | **0.447**<br><sub>tables 9.704 · widths 0.447</sub> | **0.001**<br><sub>tables 0.017 · widths 0.001</sub> | **7.034** ✗<br><sub>tables 36.956 · widths 7.034</sub> |
| 1 | 30 | **3.796** ✗<br><sub>tables 15.037 · widths 3.796</sub> | **8.437** ✗<br><sub>tables 50.041 · widths 8.437</sub> | **9.660** ✗<br><sub>tables 16.080 · widths 10.475</sub> | **0.583**<br><sub>tables 7.707 · widths 0.583</sub> | **0.006**<br><sub>tables 0.091 · widths 0.006</sub> | **5.909** ✗<br><sub>tables 179.065 · widths 5.909</sub> |
| 2 | 30 | **1.382** ✗<br><sub>tables 12.593 · widths 0.921</sub> | **6.709** ✗<br><sub>tables 71.872 · widths 6.709</sub> | **4.767** ✗<br><sub>tables 22.150 · widths 7.397</sub> | **0.296**<br><sub>tables 7.572 · widths 0.296</sub> | **0.003**<br><sub>tables 0.119 · widths 0.003</sub> | **5.486** ✗<br><sub>tables 355.793 · widths 5.486</sub> |
| 3 | 30 | **0.497**<br><sub>tables 2.334 · widths 0.497</sub> | **4.737** ✗<br><sub>tables 20.541 · widths 2.327</sub> | **3.253** ✗<br><sub>tables 4.283 · widths 4.310</sub> | **0.300**<br><sub>tables 5.015 · widths 0.300</sub> | **0.004**<br><sub>tables 0.041 · widths 0.002</sub> | **3.786** ✗<br><sub>tables 21.737 · widths 1.623</sub> |
| 4 | 30 | **0.153**<br><sub>tables 3.505 · widths 0.153</sub> | **2.448**<br><sub>tables 13.842 · widths 1.115</sub> | **1.218** ✗<br><sub>tables 3.291 · widths 2.746</sub> | **0.181**<br><sub>tables 5.277 · widths 0.301</sub> | **0.002**<br><sub>tables 0.048 · widths 0.003</sub> | **2.105**<br><sub>tables 23.382 · widths 2.105</sub> |
| 5 | 30 | **0.274**<br><sub>tables 3.973 · widths 0.274</sub> | **1.377**<br><sub>tables 15.138 · widths 1.377</sub> | **1.531** ✗<br><sub>tables 2.632 · widths 3.823</sub> | **0.170**<br><sub>tables 4.628 · widths 0.275</sub> | **0.003**<br><sub>tables 0.050 · widths 0.004</sub> | **1.824**<br><sub>tables 18.688 · widths 2.383</sub> |
| 6 | 30 | **0.492**<br><sub>tables 2.412 · widths 0.492</sub> | **2.442**<br><sub>tables 38.639 · widths 2.442</sub> | **2.197** ✗<br><sub>tables 7.699 · widths 4.953</sub> | **0.290**<br><sub>tables 5.782 · widths 0.293</sub> | **0.003**<br><sub>tables 0.033 · widths 0.001</sub> | **3.126** ✗<br><sub>tables 74.621 · widths 1.782</sub> |
| 7 | 30 | **0.489**<br><sub>tables 2.714 · widths 0.374</sub> | **0.978**<br><sub>tables 5.015 · widths 1.960</sub> | **1.489** ✗<br><sub>tables 2.240 · widths 4.101</sub> | **0.282**<br><sub>tables 4.675 · widths 0.282</sub> | **0.001**<br><sub>tables 0.023 · widths 0.001</sub> | **0.840**<br><sub>tables 11.259 · widths 1.240</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 3.000 | 0.015 | 3.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 900 candidates, 0 were realisable; rejected — no DC solution: KCL VDD: 131, no DC solution: I_casc: 128, no DC solution: I_tail: 59, tail gm/ID above its peak at this L: 53, pair gm/ID above its peak at this L: 51, no DC solution: KCL ON: 44, pcasc gm/ID above its peak at this L: 43, no DC solution: KCL x1.xdut.f_net5: 42, no DC solution: KCL x1.xdut.f_net1: 41, pload gm/ID above its peak at this L: 41, no DC solution: KCL x1.xdut.c_net3: 37, width out of range: 36, no DC solution: KCL x1.xdut.f_net3: 33, no DC solution: KCL x1.xdut.f_net6: 33, cmfb_load gm/ID above its peak at this L: 31, no DC solution: KCL x1.xdut.c_net4: 16, no DC solution: KCL x1.xdut.c_net2: 16, no DC solution: KCL x1.xdut.f_net2: 15, no DC solution: KCL OP: 13, no DC solution: KCL x1.xdut.f_net4: 12, no DC solution: pcasc gm/ID: 7, no DC solution: KCL x1.xdut.V_CMFB: 5, no DC solution: KCL NN: 4, no DC solution: KCL x1.xdut.c_net1: 3, no DC solution: ncasc gm/ID: 2, no DC solution: cmfb_pair gm/ID: 2, ncasc gm/ID above its peak at this L: 1, no DC solution: tail gm/ID: 1. Random draws found too few, so the model alone was searched for buildable designs (no SPICE): 3400 designs in 33 generations, 186 buildable, 60 of them, spread apart, complete the pass.
2. **Simulate.** 60 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 4.508 | 0.661 | **0.661** ✗ | 0.083 | 2.278 | 0.500 |
   | gbw_mhz (%) | 31.919 | 3.276 | **3.276** ✗ | -0.286 | 5.714 | 3.000 |
   | pm_deg (deg) | 1.884 | 2.266 | **2.266** ✗ | 0.815 | 6.314 | 1.000 |
   | power_uw (%) | 9.704 | 0.447 | **0.447** ✓ | 0.005 | 1.466 | 3.000 |
   | vocm_v (V) | 0.017 | 0.001 | **0.001** ✓ | 0.000 | 0.002 | 0.015 |
   | vnoise_nv_rthz (%) | 36.956 | 7.034 | **7.034** ✗ | 1.405 | 13.224 | 3.000 |

4. **Refit tier 2** on all 60 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` none, `pm_deg` offset, `power_uw` none, `vocm_v` none, `vnoise_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 50 | 20.8 | 15.7 | 17.2 | 12.7 | 17.3 | 14.1 | 22 | 11.6 | 0.9 | 2 | 2 | 0.6 | 0.3 | 3 | 0.2 | 2 | 3.34 | 8.71 | 0.101 | 1.05 | pm_deg | +6.314 deg |
   | 12 | 17.9 | 19.3 | 18.5 | 7.27 | 12.1 | 17.4 | 20.2 | 10.6 | 0.4 | 0.3 | 8 | 3 | 2 | 0.4 | 2 | 3 | 1.39 | 11 | 0.564 | 1.36 | gain_db | +2.278 dB |
   | 34 | 14.6 | 17.6 | 23.5 | 10.5 | 12.1 | 14.8 | 24.9 | 18.6 | 0.16 | 0.5 | 4.8 | 2 | 1 | 2 | 13.1 | 2 | 1.45 | 2.02 | 0.685 | 1.37 | vnoise_nv_rthz | +13.224 % |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 0. Of 1440 candidates, 30 were realisable; rejected — width out of range: 519, no DC solution: KCL VDD: 298, no DC solution: KCL x1.xdut.c_net3: 99, no DC solution: KCL x1.xdut.c_net2: 75, no DC solution: KCL x1.xdut.c_net4: 61, no DC solution: I_casc: 56, no DC solution: pcasc gm/ID: 45, no DC solution: KCL x1.xdut.f_net6: 42, no DC solution: KCL x1.xdut.f_net5: 39, no DC solution: KCL x1.xdut.V_CMFB: 31, no DC solution: KCL ON: 23, no DC solution: KCL NN: 16, MP11 not saturated: 16, no DC solution: KCL x1.xdut.f_net1: 15, no DC solution: KCL x1.xdut.f_net2: 15, pair gm/ID above its peak at this L: 13, MP5 not saturated: 10, pcasc gm/ID above its peak at this L: 5, MN8 not saturated: 3, at ff: MP11 not saturated: 3, MP7 not saturated: 3, MP12 not saturated: 2, no DC solution: KCL OP: 2, MN3 not saturated: 2, at ss: MP5 not saturated: 2, at ff: MP5 not saturated: 1, no DC solution: tail gm/ID: 1, MP8 not saturated: 1, at ff: MP8 not saturated: 1, no DC solution: pair gm/ID: 1, at ff: no DC solution: KCL x1.xdut.c_net1: 1, MN2 not saturated: 1, MN4 not saturated: 1, MP6 not saturated: 1, no DC solution: KCL x1.xdut.f_net3: 1, no DC solution: ncasc gm/ID: 1, at ff: MN4 not saturated: 1, at ff: MP7 not saturated: 1, at ff: MP6 not saturated: 1, at ff: MN8 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 15.037 | 3.796 | **3.796** ✗ | 0.839 | 6.238 | 0.500 |
   | gbw_mhz (%) | 50.041 | 8.437 | **8.437** ✗ | -2.245 | 35.787 | 3.000 |
   | pm_deg (deg) | 16.080 | 10.475 | **9.660** ✗ | 4.924 | 55.736 | 1.000 |
   | power_uw (%) | 7.707 | 0.583 | **0.583** ✓ | 0.099 | 0.631 | 3.000 |
   | vocm_v (V) | 0.091 | 0.006 | **0.006** ✓ | 0.001 | 0.015 | 0.015 |
   | vnoise_nv_rthz (%) | 179.065 | 5.909 | **5.909** ✗ | 0.474 | 10.957 | 3.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` none, `pm_deg` offset, `power_uw` none, `vocm_v` none, `vnoise_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 3 | 17.2 | 15.7 | 17.6 | 21.9 | 18.3 | 7.65 | 11.6 | 9.77 | 0.3 | 0.4 | 4 | 20 | 0.4 | 2 | 0.5 | 1 | 5.48 | 4.03 | 0.41 | 1.52 | pm_deg | +55.736 deg |
   | 21 | 19.4 | 16.9 | 21.3 | 21.9 | 18.7 | 9.3 | 18.3 | 12.1 | 0.4 | 0.3 | 5 | 13.1 | 0.5 | 1 | 1 | 0.3 | 3.39 | 1.38 | 0.445 | 1.27 | pm_deg | +22.464 deg |
   | 15 | 22.1 | 11.4 | 16.1 | 17.9 | 18.4 | 10.9 | 15.2 | 17.8 | 0.5 | 0.4 | 13.1 | 10 | 0.7 | 8 | 1 | 2 | 3.28 | 1.22 | 0.737 | 1.53 | gain_db | +6.238 dB |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 1. Of 180 candidates, 44 were realisable; rejected — width out of range: 54, no DC solution: pcasc gm/ID: 36, no DC solution: KCL x1.xdut.c_net4: 16, MP7 not saturated: 7, pair gm/ID above its peak at this L: 6, no DC solution: KCL VDD: 5, cmfb_pair gm/ID above its peak at this L: 5, no DC solution: I_casc: 1, at ff: MP11 not saturated: 1, at ff: MP7 not saturated: 1, no DC solution: KCL x1.xdut.c_net3: 1, at ss: MP12 not saturated: 1, at ff: MP8 not saturated: 1, MP8 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 12.593 | 0.921 | **1.382** ✗ | -1.024 | 2.517 | 0.500 |
   | gbw_mhz (%) | 71.872 | 6.709 | **6.709** ✗ | -4.404 | 14.399 | 3.000 |
   | pm_deg (deg) | 22.150 | 7.397 | **4.767** ✗ | -1.052 | 21.150 | 1.000 |
   | power_uw (%) | 7.572 | 0.296 | **0.296** ✓ | -0.005 | 0.380 | 3.000 |
   | vocm_v (V) | 0.119 | 0.003 | **0.003** ✓ | -0.001 | 0.004 | 0.015 |
   | vnoise_nv_rthz (%) | 355.793 | 5.486 | **5.486** ✗ | 2.911 | 6.721 | 3.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` offset, `pm_deg` offset, `power_uw` none, `vocm_v` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 17 | 20.6 | 14.7 | 19.7 | 15.7 | 19 | 8.02 | 23.4 | 13.8 | 0.5 | 0.35 | 13.1 | 20 | 0.5 | 1 | 0.17 | 4.8 | 4.58 | 1.54 | 0.52 | 1.16 | pm_deg | +21.150 deg |
   | 6 | 19.8 | 10.2 | 15 | 13.3 | 19.3 | 8.12 | 19.9 | 18.8 | 0.35 | 0.9 | 5 | 8 | 0.3 | 2 | 0.17 | 1 | 3.26 | 2.06 | 0.326 | 0.979 | gain_db | -2.517 dB |
   | 15 | 20.5 | 12.3 | 17.9 | 12.3 | 15.2 | 9.02 | 22.1 | 13.9 | 0.3 | 0.35 | 10 | 5 | 0.35 | 4.8 | 0.2 | 4.8 | 1.3 | 1.56 | 0.239 | 1.19 | pm_deg | -4.930 deg |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 2. Of 90 candidates, 51 were realisable; rejected — width out of range: 27, MP5 not saturated: 5, MN8 not saturated: 2, at ff: MP5 not saturated: 2, at ff: MN7 not saturated: 1, MN7 not saturated: 1, MP6 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 2.334 | 0.497 | **0.497** ✓ | 0.040 | 0.837 | 0.500 |
   | gbw_mhz (%) | 20.541 | 2.327 | **4.737** ✗ | 3.292 | 6.136 | 3.000 |
   | pm_deg (deg) | 4.283 | 4.310 | **3.253** ✗ | -1.749 | 3.513 | 1.000 |
   | power_uw (%) | 5.015 | 0.300 | **0.300** ✓ | 0.129 | 0.440 | 3.000 |
   | vocm_v (V) | 0.041 | 0.002 | **0.004** ✓ | 0.002 | 0.006 | 0.015 |
   | vnoise_nv_rthz (%) | 21.737 | 1.623 | **3.786** ✗ | -2.687 | 5.403 | 3.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` offset, `pm_deg` offset, `power_uw` offset, `vocm_v` offset, `vnoise_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 15 | 22.6 | 15.6 | 11 | 17.3 | 15.1 | 8.19 | 16.2 | 14 | 0.3 | 1 | 13.1 | 4.8 | 3 | 3 | 4 | 0.16 | 1.17 | 1.34 | 0.468 | 1.44 | pm_deg | -3.513 deg |
   | 3 | 22 | 17.6 | 10.8 | 15.6 | 12.4 | 8.38 | 18.9 | 15.5 | 0.35 | 3 | 13.1 | 5 | 3 | 3 | 2 | 0.19 | 1.22 | 1.7 | 0.424 | 1.48 | pm_deg | -3.503 deg |
   | 20 | 22.1 | 16.5 | 10.2 | 17.6 | 12.1 | 9.83 | 18 | 12.9 | 0.3 | 4.8 | 10 | 5 | 3 | 3 | 3 | 0.16 | 1.28 | 1.12 | 0.317 | 1.53 | pm_deg | -3.491 deg |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 3. Of 90 candidates, 63 were realisable; rejected — width out of range: 27.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 3.505 | 0.153 | **0.153** ✓ | -0.005 | 0.224 | 0.500 |
   | gbw_mhz (%) | 13.842 | 1.115 | **2.448** ✓ | 1.438 | 2.954 | 3.000 |
   | pm_deg (deg) | 3.291 | 2.746 | **1.218** ✗ | -0.647 | 1.580 | 1.000 |
   | power_uw (%) | 5.277 | 0.301 | **0.181** ✓ | -0.025 | 0.243 | 3.000 |
   | vocm_v (V) | 0.048 | 0.003 | **0.002** ✓ | 0.000 | 0.002 | 0.015 |
   | vnoise_nv_rthz (%) | 23.382 | 2.105 | **2.105** ✓ | -0.562 | 2.782 | 3.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` none, `pm_deg` offset, `power_uw` offset, `vocm_v` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 15 | 23.8 | 16.9 | 13.5 | 15.9 | 10.4 | 16.4 | 16.3 | 18.7 | 0.35 | 4.8 | 20 | 2 | 0.8 | 2 | 0.8 | 0.19 | 1.21 | 1.32 | 0.321 | 1.38 | pm_deg | -1.580 deg |
   | 27 | 24 | 15.4 | 12.2 | 15.5 | 10.7 | 16.5 | 17 | 17.6 | 0.4 | 4.8 | 10 | 2 | 0.7 | 1 | 0.8 | 0.19 | 1.01 | 1.29 | 0.352 | 1.4 | pm_deg | -1.422 deg |
   | 10 | 24.2 | 15.2 | 13.9 | 17 | 10.3 | 15.3 | 15.5 | 19.2 | 0.4 | 4.8 | 10 | 0.9 | 0.7 | 3 | 0.6 | 0.19 | 1.06 | 1.15 | 0.335 | 1.43 | pm_deg | -1.250 deg |

![Pass 4: error distributions](plots/pass-4.png)

### Pass 5

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 4. Of 90 candidates, 64 were realisable; rejected — width out of range: 22, no DC solution: pcasc gm/ID: 4.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 3.973 | 0.274 | **0.274** ✓ | -0.020 | 0.389 | 0.500 |
   | gbw_mhz (%) | 15.138 | 1.377 | **1.377** ✓ | 0.473 | 4.520 | 3.000 |
   | pm_deg (deg) | 2.632 | 3.823 | **1.531** ✗ | 0.464 | 2.148 | 1.000 |
   | power_uw (%) | 4.628 | 0.275 | **0.170** ✓ | 0.035 | 0.317 | 3.000 |
   | vocm_v (V) | 0.050 | 0.004 | **0.003** ✓ | 0.000 | 0.006 | 0.015 |
   | vnoise_nv_rthz (%) | 18.688 | 2.383 | **1.824** ✓ | -0.728 | 5.634 | 3.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` none, `pm_deg` offset, `power_uw` offset, `vocm_v` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 0 | 24.7 | 15.9 | 11.5 | 18.5 | 16.2 | 14.2 | 18.7 | 15.3 | 0.6 | 8 | 13.1 | 1 | 2 | 4.8 | 1 | 1 | 1.15 | 1.15 | 0.375 | 1.5 | pm_deg | +2.148 deg |
   | 17 | 23.6 | 17.1 | 11.6 | 17.4 | 15.6 | 13 | 18.1 | 15.5 | 0.6 | 3 | 10 | 3 | 2 | 3 | 3 | 2 | 1.56 | 1.11 | 0.421 | 1.53 | pm_deg | +2.118 deg |
   | 26 | 24.6 | 16.4 | 10 | 17 | 15.5 | 13.9 | 16.5 | 16.2 | 0.6 | 4.8 | 20 | 3 | 1 | 4.8 | 4 | 1 | 1.13 | 1.26 | 0.361 | 1.39 | pm_deg | +1.905 deg |

![Pass 5: error distributions](plots/pass-5.png)

### Pass 6

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 5. Of 90 candidates, 61 were realisable; rejected — width out of range: 25, MN7 not saturated: 2, at ss: MN8 not saturated: 1, at ss: MN7 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 2.412 | 0.492 | **0.492** ✓ | 0.132 | 0.790 | 0.500 |
   | gbw_mhz (%) | 38.639 | 2.442 | **2.442** ✓ | -1.837 | 3.306 | 3.000 |
   | pm_deg (deg) | 7.699 | 4.953 | **2.197** ✗ | 0.961 | 3.188 | 1.000 |
   | power_uw (%) | 5.782 | 0.293 | **0.290** ✓ | -0.129 | 0.429 | 3.000 |
   | vocm_v (V) | 0.033 | 0.001 | **0.003** ✓ | -0.002 | 0.004 | 0.015 |
   | vnoise_nv_rthz (%) | 74.621 | 1.782 | **3.126** ✗ | 2.343 | 3.855 | 3.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `power_uw` none, `vocm_v` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 2 | 23.9 | 11.2 | 11 | 18.4 | 17.8 | 15.1 | 17.8 | 17.9 | 0.4 | 1 | 20 | 10 | 0.8 | 2 | 0.6 | 0.9 | 1.76 | 1.33 | 0.593 | 1.45 | pm_deg | +3.188 deg |
   | 5 | 23.9 | 12.1 | 11.7 | 17.5 | 17.6 | 14.9 | 17.5 | 17.6 | 0.4 | 1 | 8 | 10 | 0.8 | 4.8 | 0.3 | 0.8 | 1.73 | 1.23 | 0.548 | 1.39 | pm_deg | +2.374 deg |
   | 25 | 23.8 | 12.7 | 12.1 | 17.4 | 16.2 | 15.1 | 18.1 | 16.9 | 0.5 | 1 | 5 | 8 | 0.9 | 4.8 | 0.4 | 1 | 1.67 | 1.42 | 0.457 | 1.36 | pm_deg | +2.299 deg |

![Pass 6: error distributions](plots/pass-6.png)

### Pass 7

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 6. Of 90 candidates, 36 were realisable; rejected — width out of range: 16, MP11 not saturated: 12, no DC solution: pcasc gm/ID: 10, MN7 not saturated: 5, MP12 not saturated: 4, MN8 not saturated: 3, at ss: MP11 not saturated: 2, at ff: MN7 not saturated: 1, at ss: MP12 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 2.714 | 0.374 | **0.489** ✓ | -0.302 | 0.568 | 0.500 |
   | gbw_mhz (%) | 5.015 | 1.960 | **0.978** ✓ | 0.391 | 1.016 | 3.000 |
   | pm_deg (deg) | 2.240 | 4.101 | **1.489** ✗ | -0.469 | 2.019 | 1.000 |
   | power_uw (%) | 4.675 | 0.282 | **0.282** ✓ | 0.084 | 0.405 | 3.000 |
   | vocm_v (V) | 0.023 | 0.001 | **0.001** ✓ | -0.000 | 0.001 | 0.015 |
   | vnoise_nv_rthz (%) | 11.259 | 1.240 | **0.840** ✓ | -0.306 | 1.214 | 3.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `power_uw` offset, `vocm_v` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 21 | 23.9 | 8.88 | 10.6 | 16.8 | 15 | 14.1 | 15.3 | 13.4 | 0.4 | 8 | 10 | 3 | 0.2 | 2 | 1 | 2 | 1.07 | 1.18 | 0.376 | 1.13 | pm_deg | -2.019 deg |
   | 1 | 24.3 | 8.68 | 10.8 | 17.2 | 16.1 | 15.5 | 16.1 | 13.2 | 0.4 | 4.8 | 8 | 4 | 0.2 | 3 | 2 | 1 | 1.07 | 1.27 | 0.32 | 1.17 | pm_deg | -1.716 deg |
   | 9 | 23.8 | 8.85 | 11.6 | 17.1 | 15.9 | 15.1 | 14.7 | 12.5 | 0.4 | 4.8 | 8 | 5 | 0.3 | 2 | 2 | 1 | 1.19 | 1.16 | 0.334 | 1.2 | pm_deg | -1.593 deg |

![Pass 7: error distributions](plots/pass-7.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | offset | 0.2077 | 0.259 | 0.799 | 6.408 | 270 |
| gbw_mhz (%) | offset | 0.0042 (ln) | 0.212 | 3.804 | 34.839 | 270 |
| pm_deg (deg) | offset | 0.8439 | -0.247 | 3.059 | 53.303 | 270 |
| power_uw (%) | offset | 0.0015 (ln) | -0.021 | 0.317 | 1.380 | 270 |
| vocm_v (V) | offset | 0.0004 | 0.001 | 0.003 | 0.015 | 270 |
| vnoise_nv_rthz (%) | offset | 0.0048 (ln) | -0.011 | 4.059 | 12.440 | 270 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | V_fold | +0.36 | 0.374 | 0.489 | yes |
| gbw_mhz (%) | MP11.W | +0.44 | 1.960 | 0.978 | yes |
| pm_deg (deg) | ncasc.L | +0.40 | 4.101 | 1.489 | no |
| power_uw (%) | sink.L | +0.31 | 0.282 | 0.282 | yes |
| vocm_v (V) | MP11.W | +0.64 | 0.001 | 0.001 | yes |
| vnoise_nv_rthz (%) | MP11.W | -0.53 | 1.240 | 0.840 | yes |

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
| gain_db | 74.5 | 74.53 | 75 | 75.05 | 73.91 | 73.95 |
| gbw_mhz | 2.139 | 2.146 | 1.722 | 1.743 | 2.537 | 2.561 |
| pm_deg | 74.48 | 73.42 | 73.47 | 72.59 | 75.17 | 74.11 |
| power_uw | 37.8 | 37.79 | 30.15 | 30.26 | 46.41 | 46.47 |
| vocm_v | 0.9476 | 0.9497 | 0.9524 | 0.9528 | 0.948 | 0.9495 |
| vnoise_nv_rthz | 792.7 | 777 | 852.8 | 831.5 | 757.3 | 738.2 |

**p90 |error| on the last pass's fresh points** (surrogate):

| metric | tolerance | tt | ss | ff |
| --- | ---: | ---: | ---: | ---: |
| gain_db (dB) | 0.5 | 0.489 | 0.381 | 0.482 |
| gbw_mhz (%) | 3 | 0.978 | 1.78 | 1.06 |
| pm_deg (deg) | 1 | 1.49 | 1.75 | 1.48 |
| power_uw (%) | 3 | 0.282 | 2.96 | 0.262 |
| vocm_v (V) | 0.015 | 0.000634 | 0.00476 | 0.000355 |
| vnoise_nv_rthz (%) | 3 | 0.84 | 3.08 | 0.972 |
