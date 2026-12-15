# Forward model — foldcasc-zoom

Generated 2026-12-12 10:25 by `asz forward foldcasc-zoom`. Topology `foldcasc`; testbenches `diso_opamp_OP`, `diso_opamp_AC`, `diso_opamp_TRAN`, `diso_opamp_SWING`, `diso_opamp_RULES`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 8 passes.** Inside tolerance on fresh points: psrr_db, isup_ua, power_uw, vos_mv. Still outside: gain_db, gbw_mhz, pm_deg, cmrr_db — see [where the error is left](#7--where-the-error-is-left).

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
| pbias | MB0, MB1, MB2, MT | 3 – 25 | 0.15 – 8 |
| nbias | MN0, MN1, MSL, MSR | 3 – 25 | 0.15 – 20 |
| pstack | MPS2, MPS1 | 3 – 25 | 0.15 – 8 |
| nstack | MNS2, MNS1 | 3 – 25 | 0.15 – 20 |
| pair | M1, M2 | 3 – 25 | 0.15 – 8 |
| ncasc | MCNL, MCNR | 3 – 25 | 0.15 – 20 |
| pcasc | MCPL, MCPR | 3 – 25 | 0.15 – 8 |
| pmir | MPL, MPR | 3 – 25 | 0.15 – 8 |

- `I_B`: 1 – 1e+03 µA (IB's value)

- `K_n`: 0.1 – 10 (the width ratio MB1/MB0)

- `K_c`: 0.1 – 10 (the width ratio MB2/MB0)

- `K_tail`: 0.1 – 10 (the width ratio MT/MB0)

- `K_b`: 0.1 – 10 (the width ratio MN1/MN0)

- `K_s`: 0.1 – 10 (the width ratio MSL/MN0)

- `K_ps`: 0.1 – 10 (the width ratio MPS1/MPS2)

- `K_ns`: 0.1 – 10 (the width ratio MNS1/MNS2)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### Zoom — the region the specs point to

After each pass the project's specs were searched on the surrogate so far, over the whole declared space (no SPICE), and the next pass drew only inside a trust region: a box centred on the best design, 25% of each range to either side after the first pass, shrinking by 0.6 per pass down to 5%.

| after pass | designs searched | meet every spec | best objective | of them in the region | region / declared range (mean) | search [s] |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 8081 | 0 | none feasible | 0 | 48% | 3324 |
| 1 | 8142 | 0 | none feasible | 0 | 31% | 3277 |
| 2 | 8168 | 0 | none feasible | 0 | 19% | 1323 |
| 3 | 8168 | 0 | none feasible | 0 | 12% | 1365 |
| 4 | 8168 | 0 | none feasible | 0 | 11% | 1345 |
| 5 | 8168 | 0 | none feasible | 0 | 11% | 1354 |
| 6 | 8168 | 0 | none feasible | 0 | 11% | 1326 |

The last pass drew in, and the inverse flow searches: pbias.gm_id 7.7–9.9 S/A, nbias.gm_id 9.92–12.1 S/A, pstack.gm_id 11.1–13.3 S/A, nstack.gm_id 5.3–7.5 S/A, pair.gm_id 14.4–16.6 S/A, ncasc.gm_id 19.2–21.4 S/A, pcasc.gm_id 11.9–14.1 S/A, pmir.gm_id 15.3–17.5 S/A, pbias.L 0.7–0.9 µm, nbias.L 1–4.8 µm, pstack.L 0.3–0.4 µm, nstack.L 4.8–13.1 µm, pair.L 0.2–0.35 µm, ncasc.L 0.4–0.8 µm, pcasc.L 0.3–0.4 µm, pmir.L 0.5–0.7 µm, I_B 50.4–101 µA, K_n 0.354–0.561, K_c 0.441–0.699, K_tail 2.27–3.6, K_b 0.669–1.06, K_s 3.88–6.15, K_ps 0.164–0.26, K_ns 1.32–2.1.

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| MB0 | 1 × 1 of 4 | 4 × 1 (1–14 × 1–1) | 4.77 (0.425–17.6) | 4.65 × 4.77 |
| MB1 | 1 × 1 of 4 | 2 × 1 (1–16 × 1–3) | 4.57 (0.434–17) | 2.67 × 4.74 |
| MB2 | 1 × 1 of 4 | 3 × 1 (1–34 × 1–4) | 4.59 (0.421–18) | 3.85 × 4.91 |
| MT | 1 × 1 of 40 | 6 × 1 (1–21 × 1–2) | 4.24 (0.422–24.6) | 5.63 × 5.06 |
| MN0 | 1 × 1 of 2 | 4 × 1 (1–30 × 1–5) | 8.52 (1.15–35.3) | 8.87 × 8.52 |
| MN1 | 1 × 1 of 2 | 2 × 1 (1–17 × 1–5) | 7.99 (0.597–24.8) | 5.48 × 8.73 |
| MPS1 | 1 × 1 of 1 | 1 × 1 (1–14 × 1–3) | 2.27 (0.421–8.91) | 0.98 × 2.35 |
| MPS2 | 1 × 1 of 4 | 4 × 1 (1–8 × 1–1) | 2.68 (0.476–11) | 2.65 × 2.68 |
| MNS2 | 1 × 1 of 2 | 2 × 1 (1–14 × 1–3) | 10.1 (0.453–72.9) | 10.9 × 10.7 |
| MNS1 | 1 × 1 of 0.5 | 4 × 2 (1–40 × 1–8) | 7.78 (0.429–142) | 16.8 × 12 |
| M1 | 1 × 1 of 40 | 14 × 1 (1–50 × 1–1) | 8.66 (0.675–32.2) | 8.55 × 8.66 |
| M2 | 1 × 1 of 40 | 14 × 1 (1–50 × 1–1) | 8.66 (0.675–32.2) | 8.55 × 8.66 |
| MSL | 1 × 1 of 20 | 6 × 1 (1–17 × 1–5) | 8.1 (0.564–94.3) | 14.5 × 11.5 |
| MSR | 1 × 1 of 20 | 6 × 1 (1–17 × 1–5) | 8.1 (0.564–94.3) | 14.5 × 11.5 |
| MCNL | 1 × 1 of 10 | 6 × 1 (1–46 × 1–5) | 8.59 (0.495–19.8) | 8.57 × 8.59 |
| MCNR | 1 × 1 of 10 | 6 × 1 (1–46 × 1–5) | 8.59 (0.495–19.8) | 8.57 × 8.59 |
| MCPL | 1 × 1 of 20 | 6 × 1 (1–50 × 1–2) | 4.45 (0.441–20) | 4.43 × 4.45 |
| MCPR | 1 × 1 of 20 | 6 × 1 (1–50 × 1–2) | 4.45 (0.441–20) | 4.43 × 4.45 |
| MPL | 1 × 1 of 20 | 10 × 1 (1–50 × 1–2) | 10.7 (0.542–161) | 10.8 × 10.7 |
| MPR | 1 × 1 of 20 | 10 × 1 (1–50 × 1–2) | 10.7 (0.542–161) | 10.8 × 10.7 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

> The drawn sizes are **outside the model's valid region** (MCNR not saturated): the comparison below is shown for completeness, not as a measure of the model. The passes are the measure.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| gain_db | 21.44 | 21.5 | -0.063 dB |
| gbw_mhz | 139.6 | 137.1 | +1.775 % |
| pm_deg | 88.52 | 87.28 | +1.245 deg |
| cmrr_db | 69.79 | 70.67 | -0.876 dB |
| psrr_db | 27.47 | 26.97 | +0.499 dB |
| isup_ua | 503.6 | 503.8 | -0.031 % |
| power_uw | 906.5 | 906.8 | -0.031 % |
| vos_mv | 8.757 | 8.947 | -0.190 mV |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MB0 | 20.000 µA | 20.000 µA | 7.11 | 7.06 | 1.2252 | 1.2230 | 1.2252 | 1.2208 |
| MB1 | 19.638 µA | 19.641 µA | 7.13 | 7.08 | 1.2252 | 1.2231 | 0.9755 | 0.9712 |
| MB2 | 18.134 µA | 17.874 µA | 7.02 | 6.86 | 1.2252 | 1.2233 | 0.3309 | 0.2848 |
| MT | 163.653 µA | 163.737 µA | 7.40 | 7.46 | 1.2252 | 1.2235 | 0.3263 | 0.3227 |
| MN0 | 19.638 µA | 19.641 µA | 9.53 | 9.30 | 0.8245 | 0.8229 | 0.8245 | 0.8215 |
| MN1 | 8.634 µA | 8.676 µA | 6.69 | 6.41 | 0.8245 | 0.8237 | 0.0588 | 0.0576 |
| MPS1 | 8.634 µA | 8.676 µA | 1.92 | 1.93 | 1.7412 | 1.7366 | 0.4966 | 0.4943 |
| MPS2 | 8.634 µA | 8.676 µA | 10.35 | 10.30 | 1.2446 | 1.2366 | 1.2446 | 1.2356 |
| MNS2 | 18.134 µA | 17.874 µA | 9.95 | 9.92 | 0.9294 | 0.9241 | 0.9294 | 0.9228 |
| MNS1 | 18.134 µA | 17.874 µA | 1.57 | 1.49 | 1.4691 | 1.5047 | 0.5396 | 0.5729 |
| M1 | 85.182 µA | 85.352 µA | 12.18 | 12.21 | 1.1237 | 1.1228 | 1.0398 | 1.0286 |
| M2 | 78.471 µA | 78.385 µA | 12.49 | 12.53 | 1.1149 | 1.1139 | 1.1580 | 1.1522 |
| MSL | 221.937 µA | 222.250 µA | 8.78 | 8.91 | 0.8245 | 0.8228 | 0.4339 | 0.4404 |
| MSR | 215.278 µA | 215.338 µA | 8.71 | 8.83 | 0.8245 | 0.8229 | 0.3157 | 0.3170 |
| MCNL | 136.755 µA | 136.898 µA | 3.95 | 3.44 | 1.0351 | 1.0661 | 0.0676 | 0.0545 |
| MCNR | 136.807 µA | 136.954 µA | 2.35 | 2.12 | 1.1534 | 1.1895 | 0.0431 | 0.0355 |
| MCPL | 136.755 µA | 136.898 µA | 7.71 | 7.78 | 1.2797 | 1.2726 | 0.8371 | 0.8270 |
| MCPR | 136.807 µA | 136.954 µA | 7.76 | 7.83 | 1.2774 | 1.2701 | 0.9775 | 0.9669 |
| MPL | 136.755 µA | 136.898 µA | 5.85 | 5.89 | 1.2985 | 1.2957 | 0.4615 | 0.4597 |
| MPR | 136.807 µA | 136.954 µA | 5.85 | 5.89 | 1.2985 | 1.2957 | 0.4638 | 0.4621 |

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

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | cmrr_db (dB) | psrr_db (dB) | isup_ua (%) | power_uw (%) | vos_mv (mV) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.985** ✗<br><sub>tables 4.890 · widths 0.985</sub> | **11.837** ✗<br><sub>tables 38.002 · widths 11.837</sub> | **11.836** ✗<br><sub>tables 15.066 · widths 11.836</sub> | **125.066** ✗<br><sub>tables 128.442 · widths 125.066</sub> | **0.727**<br><sub>tables 6.172 · widths 0.727</sub> | **0.206**<br><sub>tables 11.605 · widths 0.206</sub> | **0.206**<br><sub>tables 11.605 · widths 0.206</sub> | **0.098**<br><sub>tables 0.296 · widths 0.098</sub> |
| 1 | 30 | **0.787** ✗<br><sub>tables 5.407 · widths 1.082</sub> | **9.193** ✗<br><sub>tables 29.871 · widths 9.193</sub> | **13.361** ✗<br><sub>tables 12.497 · widths 13.361</sub> | **70.661** ✗<br><sub>tables 77.959 · widths 84.438</sub> | **0.577**<br><sub>tables 5.987 · widths 0.688</sub> | **0.553**<br><sub>tables 9.668 · widths 0.553</sub> | **0.553**<br><sub>tables 9.668 · widths 0.553</sub> | **0.320** ✗<br><sub>tables 2.587 · widths 0.320</sub> |
| 2 | 30 | **0.520** ✗<br><sub>tables 3.250 · widths 0.853</sub> | **6.071** ✗<br><sub>tables 18.814 · widths 6.182</sub> | **6.091** ✗<br><sub>tables 13.529 · widths 11.500</sub> | **33.981** ✗<br><sub>tables 34.628 · widths 29.054</sub> | **0.526**<br><sub>tables 3.456 · widths 0.789</sub> | **0.261**<br><sub>tables 4.573 · widths 0.261</sub> | **0.260**<br><sub>tables 4.573 · widths 0.260</sub> | **0.063**<br><sub>tables 0.119 · widths 0.063</sub> |
| 3 | 30 | **0.399**<br><sub>tables 2.926 · widths 0.682</sub> | **11.618** ✗<br><sub>tables 15.380 · widths 9.233</sub> | **6.941** ✗<br><sub>tables 6.070 · widths 6.323</sub> | **4.229** ✗<br><sub>tables 23.290 · widths 4.229</sub> | **1.529** ✗<br><sub>tables 11.880 · widths 1.090</sub> | **0.097**<br><sub>tables 1.792 · widths 0.097</sub> | **0.097**<br><sub>tables 1.792 · widths 0.097</sub> | **0.049**<br><sub>tables 0.101 · widths 0.049</sub> |
| 4 | 30 | **0.651** ✗<br><sub>tables 2.860 · widths 1.004</sub> | **4.810** ✗<br><sub>tables 6.832 · widths 5.760</sub> | **6.391** ✗<br><sub>tables 9.167 · widths 9.956</sub> | **10.721** ✗<br><sub>tables 10.974 · widths 10.721</sub> | **0.271**<br><sub>tables 1.814 · widths 0.271</sub> | **0.133**<br><sub>tables 2.846 · widths 0.133</sub> | **0.133**<br><sub>tables 2.846 · widths 0.133</sub> | **0.028**<br><sub>tables 0.090 · widths 0.028</sub> |
| 5 | 30 | **0.420**<br><sub>tables 2.895 · widths 0.954</sub> | **3.300** ✗<br><sub>tables 3.788 · widths 5.033</sub> | **3.522** ✗<br><sub>tables 8.904 · widths 9.789</sub> | **9.688** ✗<br><sub>tables 12.697 · widths 9.688</sub> | **0.352**<br><sub>tables 2.102 · widths 0.352</sub> | **0.158**<br><sub>tables 2.476 · widths 0.158</sub> | **0.157**<br><sub>tables 2.476 · widths 0.157</sub> | **0.042**<br><sub>tables 0.092 · widths 0.042</sub> |
| 6 | 30 | **0.510** ✗<br><sub>tables 2.809 · widths 0.847</sub> | **2.585**<br><sub>tables 4.915 · widths 3.991</sub> | **2.745** ✗<br><sub>tables 9.781 · widths 10.261</sub> | **5.317** ✗<br><sub>tables 11.330 · widths 5.317</sub> | **0.323**<br><sub>tables 2.048 · widths 0.323</sub> | **0.132**<br><sub>tables 2.769 · widths 0.140</sub> | **0.132**<br><sub>tables 2.769 · widths 0.140</sub> | **0.039**<br><sub>tables 0.129 · widths 0.039</sub> |
| 7 | 30 | **0.515** ✗<br><sub>tables 3.714 · widths 0.770</sub> | **4.514** ✗<br><sub>tables 6.338 · widths 3.937</sub> | **2.421** ✗<br><sub>tables 8.759 · widths 10.182</sub> | **12.025** ✗<br><sub>tables 11.481 · widths 12.025</sub> | **0.387**<br><sub>tables 1.689 · widths 0.387</sub> | **0.140**<br><sub>tables 3.209 · widths 0.103</sub> | **0.140**<br><sub>tables 3.209 · widths 0.103</sub> | **0.048**<br><sub>tables 0.093 · widths 0.048</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 1.000 | 1.000 | 3.000 | 3.000 | 0.200 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 900 candidates, 0 were realisable; rejected — no DC solution: KCL x1.xdut.NS1: 382, no DC solution: KCL VDD: 164, width out of range: 58, pbias gm/ID above its peak at this L: 49, pair gm/ID above its peak at this L: 48, pmir gm/ID above its peak at this L: 47, pstack gm/ID above its peak at this L: 46, pcasc gm/ID above its peak at this L: 38, no DC solution: nstack gm/ID: 23, no DC solution: KCL x1.xdut.VBPC: 11, no DC solution: ncasc gm/ID: 9, no DC solution: KCL x1.xdut.FR: 8, no DC solution: pstack gm/ID: 4, no DC solution: KCL x1.xdut.TAIL: 2, no DC solution: pmir gm/ID: 2, no DC solution: KCL x1.xdut.VBN: 2, no DC solution: pcasc gm/ID: 2, no DC solution: KCL x1.xdut.FL: 1, ncasc gm/ID above its peak at this L: 1, no DC solution: KCL x1.xdut.PS1: 1, no DC solution: KCL x1.xdut.NB: 1, no DC solution: KCL x1.xdut.PR: 1. Random draws found too few, so the model alone was searched for buildable designs (no SPICE): 7320 designs in 60 generations, 75 buildable, 60 of them, spread apart, complete the pass.
2. **Simulate.** 60 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 4.890 | 0.985 | **0.985** ✗ | -0.573 | 1.421 | 0.500 |
   | gbw_mhz (%) | 38.002 | 11.837 | **11.837** ✗ | -2.522 | 50.229 | 3.000 |
   | pm_deg (deg) | 15.066 | 11.836 | **11.836** ✗ | 5.256 | 81.881 | 1.000 |
   | cmrr_db (dB) | 128.442 | 125.066 | **125.066** ✗ | 65.421 | 157.031 | 1.000 |
   | psrr_db (dB) | 6.172 | 0.727 | **0.727** ✓ | -0.262 | 1.857 | 1.000 |
   | isup_ua (%) | 11.605 | 0.206 | **0.206** ✓ | -0.026 | 0.518 | 3.000 |
   | power_uw (%) | 11.605 | 0.206 | **0.206** ✓ | -0.026 | 0.518 | 3.000 |
   | vos_mv (mV) | 0.296 | 0.098 | **0.098** ✓ | 0.007 | 0.285 | 0.200 |

4. **Refit tier 2** on all 60 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` none, `pm_deg` none, `cmrr_db` offset, `psrr_db` offset, `isup_ua` none, `power_uw` none, `vos_mv` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pbias.gm_id | nbias.gm_id | pstack.gm_id | nstack.gm_id | pair.gm_id | ncasc.gm_id | pcasc.gm_id | pmir.gm_id | pbias.L | nbias.L | pstack.L | nstack.L | pair.L | ncasc.L | pcasc.L | pmir.L | I_B | K_n | K_c | K_tail | K_b | K_s | K_ps | K_ns | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 42 | 7.88 | 18.8 | 12.5 | 14.2 | 18.4 | 21.4 | 18.3 | 14.4 | 3 | 0.8 | 0.6 | 0.4 | 0.6 | 8 | 0.3 | 1 | 14.6 | 3.36 | 2.93 | 0.175 | 0.281 | 0.176 | 2.22 | 2.21 | cmrr_db | +157.031 dB |
   | 9 | 12.6 | 17.9 | 9.98 | 13.6 | 24.3 | 16.8 | 19 | 8.71 | 1 | 5 | 0.6 | 0.5 | 0.7 | 3 | 0.5 | 0.3 | 5.53 | 2.45 | 3.37 | 0.102 | 3.51 | 0.253 | 1.69 | 0.789 | cmrr_db | +151.573 dB |
   | 12 | 12.3 | 18.1 | 5.57 | 11.2 | 20.2 | 23.4 | 22.6 | 14 | 3 | 0.3 | 0.6 | 0.5 | 0.5 | 0.3 | 0.7 | 4.8 | 8.34 | 1.6 | 2.48 | 0.16 | 0.504 | 0.125 | 2.79 | 4.58 | cmrr_db | +144.722 dB |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 0. Of 2700 candidates, 31 were realisable; rejected — no DC solution: KCL x1.xdut.NS1: 1268, width out of range: 971, no DC solution: KCL VDD: 249, no DC solution: nstack gm/ID: 78, pair gm/ID above its peak at this L: 42, no DC solution: ncasc gm/ID: 19, pcasc gm/ID above its peak at this L: 19, no DC solution: KCL OUT: 6, MSR not saturated: 4, MCNR not saturated: 4, MN1 not saturated: 4, no DC solution: KCL x1.xdut.FR: 2, MPL not saturated: 1, no DC solution: KCL x1.xdut.PR: 1, no DC solution on a testbench: 1.
2. **Simulate.** 30 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 5.407 | 1.082 | **0.787** ✗ | 0.013 | 0.964 | 0.500 |
   | gbw_mhz (%) | 29.871 | 9.193 | **9.193** ✗ | -3.768 | 19.962 | 3.000 |
   | pm_deg (deg) | 12.497 | 13.361 | **13.361** ✗ | 6.824 | 31.867 | 1.000 |
   | cmrr_db (dB) | 77.959 | 84.438 | **70.661** ✗ | -39.618 | 77.925 | 1.000 |
   | psrr_db (dB) | 5.987 | 0.688 | **0.577** ✓ | -0.001 | 0.740 | 1.000 |
   | isup_ua (%) | 9.668 | 0.553 | **0.553** ✓ | -0.044 | 1.283 | 3.000 |
   | power_uw (%) | 9.668 | 0.553 | **0.553** ✓ | -0.044 | 1.283 | 3.000 |
   | vos_mv (mV) | 2.587 | 0.320 | **0.320** ✗ | -0.007 | 0.522 | 0.200 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `cmrr_db` offset, `psrr_db` offset, `isup_ua` none, `power_uw` none, `vos_mv` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pbias.gm_id | nbias.gm_id | pstack.gm_id | nstack.gm_id | pair.gm_id | ncasc.gm_id | pcasc.gm_id | pmir.gm_id | pbias.L | nbias.L | pstack.L | nstack.L | pair.L | ncasc.L | pcasc.L | pmir.L | I_B | K_n | K_c | K_tail | K_b | K_s | K_ps | K_ns | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 28 | 10.4 | 20.2 | 14.3 | 11.7 | 20.6 | 24.9 | 21.1 | 14.1 | 0.5 | 2 | 0.5 | 0.9 | 0.5 | 4.8 | 0.5 | 0.4 | 2.5 | 0.931 | 2.52 | 0.926 | 0.52 | 1.47 | 0.741 | 9.5 | cmrr_db | -77.925 dB |
   | 26 | 9.34 | 17.8 | 6.28 | 15.2 | 20.8 | 22.4 | 13.9 | 16.3 | 0.8 | 0.6 | 0.9 | 0.18 | 0.35 | 5 | 0.19 | 0.5 | 3.39 | 1.87 | 3.93 | 0.25 | 1.29 | 4.51 | 0.643 | 3.18 | cmrr_db | -71.758 dB |
   | 6 | 8.71 | 22 | 11.4 | 17.7 | 22.8 | 24.8 | 17.1 | 13.4 | 0.9 | 8 | 0.7 | 0.3 | 0.7 | 0.7 | 0.5 | 0.2 | 3.63 | 1.43 | 1.65 | 0.293 | 0.594 | 1.84 | 0.324 | 4.15 | cmrr_db | -71.016 dB |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 1. Of 1170 candidates, 32 were realisable; rejected — no DC solution: KCL x1.xdut.NS1: 619, width out of range: 427, MSR not saturated: 27, MT not saturated: 20, no DC solution: nstack gm/ID: 15, MPL not saturated: 10, MN1 not saturated: 6, no DC solution: ncasc gm/ID: 4, no DC solution: KCL x1.xdut.PR: 3, no DC solution on a testbench: 3, no DC solution: KCL OUT: 2, MSL not saturated: 1, MCNR not saturated: 1.
2. **Simulate.** 30 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 3.250 | 0.853 | **0.520** ✗ | 0.037 | 0.937 | 0.500 |
   | gbw_mhz (%) | 18.814 | 6.182 | **6.071** ✗ | 1.894 | 6.321 | 3.000 |
   | pm_deg (deg) | 13.529 | 11.500 | **6.091** ✗ | -0.980 | 13.671 | 1.000 |
   | cmrr_db (dB) | 34.628 | 29.054 | **33.981** ✗ | -19.528 | 115.596 | 1.000 |
   | psrr_db (dB) | 3.456 | 0.789 | **0.526** ✓ | -0.177 | 0.987 | 1.000 |
   | isup_ua (%) | 4.573 | 0.261 | **0.261** ✓ | 0.029 | 0.602 | 3.000 |
   | power_uw (%) | 4.573 | 0.260 | **0.260** ✓ | 0.029 | 0.602 | 3.000 |
   | vos_mv (mV) | 0.119 | 0.063 | **0.063** ✓ | 0.001 | 0.111 | 0.200 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `cmrr_db` none, `psrr_db` offset, `isup_ua` none, `power_uw` none, `vos_mv` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pbias.gm_id | nbias.gm_id | pstack.gm_id | nstack.gm_id | pair.gm_id | ncasc.gm_id | pcasc.gm_id | pmir.gm_id | pbias.L | nbias.L | pstack.L | nstack.L | pair.L | ncasc.L | pcasc.L | pmir.L | I_B | K_n | K_c | K_tail | K_b | K_s | K_ps | K_ns | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 19 | 4.63 | 15.6 | 5.9 | 14.5 | 17 | 24.3 | 13.7 | 6.41 | 0.6 | 5 | 0.2 | 0.4 | 0.3 | 0.8 | 0.15 | 3 | 12.1 | 1.99 | 3.79 | 0.946 | 4.36 | 0.724 | 0.329 | 3.81 | cmrr_db | +115.596 dB |
   | 2 | 6.41 | 16.2 | 9.11 | 14.9 | 17.9 | 24.7 | 16.9 | 8.22 | 0.4 | 8 | 0.3 | 0.4 | 0.3 | 0.7 | 0.3 | 3 | 6.5 | 2.35 | 5.92 | 1.31 | 1.45 | 1.44 | 0.651 | 6.66 | cmrr_db | -53.034 dB |
   | 26 | 8.42 | 17.9 | 8.93 | 16.4 | 19.5 | 21.9 | 15.8 | 8.92 | 0.7 | 4 | 0.35 | 0.3 | 0.35 | 0.7 | 0.3 | 2 | 12 | 1.45 | 2.18 | 0.644 | 1.68 | 0.747 | 0.223 | 7.24 | cmrr_db | +37.657 dB |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 2. Of 360 candidates, 36 were realisable; rejected — width out of range: 147, no DC solution: KCL VDD: 94, no DC solution: KCL x1.xdut.NS1: 65, MCNR not saturated: 9, no DC solution: ncasc gm/ID: 5, MT not saturated: 2, MPL not saturated: 2.
2. **Simulate.** 30 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 2.926 | 0.682 | **0.399** ✓ | 0.171 | 0.536 | 0.500 |
   | gbw_mhz (%) | 15.380 | 9.233 | **11.618** ✗ | 6.248 | 15.208 | 3.000 |
   | pm_deg (deg) | 6.070 | 6.323 | **6.941** ✗ | -2.278 | 8.278 | 1.000 |
   | cmrr_db (dB) | 23.290 | 4.229 | **4.229** ✗ | -0.527 | 15.407 | 1.000 |
   | psrr_db (dB) | 11.880 | 1.090 | **1.529** ✗ | 0.308 | 6.581 | 1.000 |
   | isup_ua (%) | 1.792 | 0.097 | **0.097** ✓ | -0.010 | 0.237 | 3.000 |
   | power_uw (%) | 1.792 | 0.097 | **0.097** ✓ | -0.010 | 0.237 | 3.000 |
   | vos_mv (mV) | 0.101 | 0.049 | **0.049** ✓ | 0.004 | 0.066 | 0.200 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `cmrr_db` none, `psrr_db` none, `isup_ua` none, `power_uw` none, `vos_mv` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pbias.gm_id | nbias.gm_id | pstack.gm_id | nstack.gm_id | pair.gm_id | ncasc.gm_id | pcasc.gm_id | pmir.gm_id | pbias.L | nbias.L | pstack.L | nstack.L | pair.L | ncasc.L | pcasc.L | pmir.L | I_B | K_n | K_c | K_tail | K_b | K_s | K_ps | K_ns | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 6 | 6.98 | 16.5 | 10.5 | 6.31 | 15.5 | 20.7 | 11.4 | 16.7 | 0.8 | 2 | 0.4 | 13.1 | 0.2 | 0.7 | 0.3 | 0.6 | 53.1 | 0.658 | 2.52 | 1.91 | 0.31 | 2.83 | 0.4 | 1.89 | cmrr_db | -15.407 dB |
   | 28 | 5.26 | 17.4 | 13.2 | 7.08 | 16.6 | 20.3 | 10.7 | 17.2 | 0.9 | 0.9 | 0.5 | 10 | 0.2 | 0.9 | 0.19 | 0.7 | 37.2 | 0.772 | 1.17 | 2.64 | 0.292 | 2.12 | 0.407 | 1.76 | cmrr_db | +11.262 dB |
   | 12 | 8.6 | 17.1 | 12.6 | 6.63 | 17.1 | 20.6 | 10.8 | 18.4 | 0.5 | 2 | 0.4 | 13.1 | 0.35 | 0.6 | 0.3 | 0.7 | 47.9 | 0.579 | 1.24 | 2.95 | 0.255 | 2.88 | 0.368 | 2.01 | pm_deg | -8.278 deg |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 3. Of 90 candidates, 32 were realisable; rejected — MCNR not saturated: 25, width out of range: 22, MSR not saturated: 7, no DC solution: KCL x1.xdut.NS1: 2, MPL not saturated: 2.
2. **Simulate.** 30 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 2.860 | 1.004 | **0.651** ✗ | -0.181 | 0.777 | 0.500 |
   | gbw_mhz (%) | 6.832 | 5.760 | **4.810** ✗ | -2.094 | 9.574 | 3.000 |
   | pm_deg (deg) | 9.167 | 9.956 | **6.391** ✗ | 4.514 | 9.559 | 1.000 |
   | cmrr_db (dB) | 10.974 | 10.721 | **10.721** ✗ | -2.541 | 20.038 | 1.000 |
   | psrr_db (dB) | 1.814 | 0.271 | **0.271** ✓ | -0.042 | 0.680 | 1.000 |
   | isup_ua (%) | 2.846 | 0.133 | **0.133** ✓ | -0.026 | 0.259 | 3.000 |
   | power_uw (%) | 2.846 | 0.133 | **0.133** ✓ | -0.026 | 0.259 | 3.000 |
   | vos_mv (mV) | 0.090 | 0.028 | **0.028** ✓ | 0.004 | 0.054 | 0.200 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `cmrr_db` none, `psrr_db` none, `isup_ua` none, `power_uw` none, `vos_mv` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pbias.gm_id | nbias.gm_id | pstack.gm_id | nstack.gm_id | pair.gm_id | ncasc.gm_id | pcasc.gm_id | pmir.gm_id | pbias.L | nbias.L | pstack.L | nstack.L | pair.L | ncasc.L | pcasc.L | pmir.L | I_B | K_n | K_c | K_tail | K_b | K_s | K_ps | K_ns | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 16 | 9.91 | 11.8 | 13.1 | 7.19 | 14.4 | 21 | 13.9 | 16 | 0.8 | 1 | 0.35 | 5 | 0.2 | 0.7 | 0.3 | 0.7 | 58 | 0.361 | 0.438 | 3.02 | 0.798 | 5.42 | 0.238 | 1.74 | cmrr_db | -20.038 dB |
   | 23 | 9.31 | 9.94 | 11.3 | 6.91 | 15.5 | 21 | 13.7 | 15.5 | 0.8 | 3 | 0.3 | 5 | 0.2 | 0.7 | 0.4 | 0.6 | 50 | 0.376 | 0.476 | 2.44 | 0.907 | 4.4 | 0.185 | 2.12 | cmrr_db | -17.932 dB |
   | 4 | 9.58 | 10.5 | 11.5 | 7.13 | 14.6 | 20.1 | 12.2 | 15.6 | 0.8 | 1 | 0.35 | 4.8 | 0.2 | 0.7 | 0.35 | 0.6 | 84.4 | 0.384 | 0.606 | 2.5 | 1.02 | 4.01 | 0.178 | 1.38 | cmrr_db | -17.507 dB |

![Pass 4: error distributions](plots/pass-4.png)

### Pass 5

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 4. Of 90 candidates, 37 were realisable; rejected — MCNR not saturated: 31, width out of range: 17, MSR not saturated: 5.
2. **Simulate.** 30 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 2.895 | 0.954 | **0.420** ✓ | -0.039 | 0.616 | 0.500 |
   | gbw_mhz (%) | 3.788 | 5.033 | **3.300** ✗ | -0.366 | 5.520 | 3.000 |
   | pm_deg (deg) | 8.904 | 9.789 | **3.522** ✗ | -0.192 | 4.948 | 1.000 |
   | cmrr_db (dB) | 12.697 | 9.688 | **9.688** ✗ | 0.284 | 22.755 | 1.000 |
   | psrr_db (dB) | 2.102 | 0.352 | **0.352** ✓ | -0.048 | 0.621 | 1.000 |
   | isup_ua (%) | 2.476 | 0.158 | **0.158** ✓ | -0.041 | 0.294 | 3.000 |
   | power_uw (%) | 2.476 | 0.157 | **0.157** ✓ | -0.041 | 0.294 | 3.000 |
   | vos_mv (mV) | 0.092 | 0.042 | **0.042** ✓ | 0.012 | 0.072 | 0.200 |

4. **Refit tier 2** on all 54 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `cmrr_db` none, `psrr_db` none, `isup_ua` offset, `power_uw` offset, `vos_mv` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pbias.gm_id | nbias.gm_id | pstack.gm_id | nstack.gm_id | pair.gm_id | ncasc.gm_id | pcasc.gm_id | pmir.gm_id | pbias.L | nbias.L | pstack.L | nstack.L | pair.L | ncasc.L | pcasc.L | pmir.L | I_B | K_n | K_c | K_tail | K_b | K_s | K_ps | K_ns | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 8 | 9.52 | 10.3 | 12.4 | 5.94 | 15 | 19.8 | 13.3 | 15.4 | 0.9 | 4 | 0.35 | 13.1 | 0.2 | 0.4 | 0.3 | 0.7 | 94.2 | 0.363 | 0.686 | 3.47 | 0.838 | 5.16 | 0.258 | 1.55 | cmrr_db | +22.755 dB |
   | 7 | 9.76 | 11.7 | 12.7 | 6.52 | 14.4 | 19.7 | 13.7 | 17 | 0.8 | 3 | 0.35 | 10 | 0.2 | 0.7 | 0.4 | 0.6 | 51.8 | 0.436 | 0.541 | 3.19 | 0.743 | 5.63 | 0.188 | 1.83 | cmrr_db | -16.848 dB |
   | 5 | 9.73 | 10.1 | 11.6 | 6.76 | 15.3 | 21.2 | 13.2 | 17.2 | 0.9 | 2 | 0.4 | 13.1 | 0.2 | 0.6 | 0.35 | 0.6 | 59.7 | 0.486 | 0.534 | 3.02 | 0.984 | 5.77 | 0.243 | 1.93 | cmrr_db | +13.579 dB |

![Pass 5: error distributions](plots/pass-5.png)

### Pass 6

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 5. Of 90 candidates, 33 were realisable; rejected — MCNR not saturated: 33, width out of range: 18, MSR not saturated: 4, no DC solution: KCL x1.xdut.NS1: 2.
2. **Simulate.** 30 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 2.809 | 0.847 | **0.510** ✗ | 0.049 | 0.557 | 0.500 |
   | gbw_mhz (%) | 4.915 | 3.991 | **2.585** ✓ | -0.067 | 8.597 | 3.000 |
   | pm_deg (deg) | 9.781 | 10.261 | **2.745** ✗ | -0.171 | 4.658 | 1.000 |
   | cmrr_db (dB) | 11.330 | 5.317 | **5.317** ✗ | 0.744 | 21.897 | 1.000 |
   | psrr_db (dB) | 2.048 | 0.323 | **0.323** ✓ | -0.232 | 5.518 | 1.000 |
   | isup_ua (%) | 2.769 | 0.140 | **0.132** ✓ | 0.001 | 0.404 | 3.000 |
   | power_uw (%) | 2.769 | 0.140 | **0.132** ✓ | 0.001 | 0.403 | 3.000 |
   | vos_mv (mV) | 0.129 | 0.039 | **0.039** ✓ | 0.001 | 0.064 | 0.200 |

4. **Refit tier 2** on all 72 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `cmrr_db` none, `psrr_db` none, `isup_ua` offset, `power_uw` offset, `vos_mv` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pbias.gm_id | nbias.gm_id | pstack.gm_id | nstack.gm_id | pair.gm_id | ncasc.gm_id | pcasc.gm_id | pmir.gm_id | pbias.L | nbias.L | pstack.L | nstack.L | pair.L | ncasc.L | pcasc.L | pmir.L | I_B | K_n | K_c | K_tail | K_b | K_s | K_ps | K_ns | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 5 | 7.75 | 11.1 | 12.1 | 6.52 | 16.3 | 20.8 | 12.1 | 16.5 | 0.8 | 2 | 0.3 | 8 | 0.2 | 0.5 | 0.4 | 0.6 | 62.5 | 0.451 | 0.49 | 2.85 | 0.869 | 5.88 | 0.192 | 1.8 | cmrr_db | +21.897 dB |
   | 0 | 8.32 | 10.8 | 12.6 | 7.36 | 14.6 | 19.8 | 12.8 | 15.4 | 0.9 | 4 | 0.35 | 5 | 0.2 | 0.7 | 0.3 | 0.6 | 72 | 0.43 | 0.649 | 2.91 | 1 | 4.54 | 0.187 | 1.43 | cmrr_db | -8.258 dB |
   | 29 | 8.89 | 11.3 | 11.7 | 6.3 | 14.7 | 19.4 | 12 | 15.7 | 0.7 | 1 | 0.35 | 10 | 0.2 | 0.7 | 0.35 | 0.5 | 57.7 | 0.427 | 0.476 | 2.31 | 0.89 | 6.01 | 0.253 | 1.87 | cmrr_db | +7.121 dB |

![Pass 6: error distributions](plots/pass-6.png)

### Pass 7

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 6. Of 90 candidates, 40 were realisable; rejected — MCNR not saturated: 24, width out of range: 19, no DC solution: KCL x1.xdut.NS1: 3, MSR not saturated: 3, MPL not saturated: 1.
2. **Simulate.** 30 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 3.714 | 0.770 | **0.515** ✗ | 0.072 | 0.529 | 0.500 |
   | gbw_mhz (%) | 6.338 | 3.937 | **4.514** ✗ | 0.323 | 7.342 | 3.000 |
   | pm_deg (deg) | 8.759 | 10.182 | **2.421** ✗ | 0.148 | 5.626 | 1.000 |
   | cmrr_db (dB) | 11.481 | 12.025 | **12.025** ✗ | 1.628 | 29.026 | 1.000 |
   | psrr_db (dB) | 1.689 | 0.387 | **0.387** ✓ | -0.409 | 11.681 | 1.000 |
   | isup_ua (%) | 3.209 | 0.103 | **0.140** ✓ | 0.048 | 0.242 | 3.000 |
   | power_uw (%) | 3.209 | 0.103 | **0.140** ✓ | 0.048 | 0.242 | 3.000 |
   | vos_mv (mV) | 0.093 | 0.048 | **0.048** ✓ | 0.002 | 0.069 | 0.200 |

4. **Refit tier 2** on all 104 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `cmrr_db` none, `psrr_db` none, `isup_ua` none, `power_uw` none, `vos_mv` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pbias.gm_id | nbias.gm_id | pstack.gm_id | nstack.gm_id | pair.gm_id | ncasc.gm_id | pcasc.gm_id | pmir.gm_id | pbias.L | nbias.L | pstack.L | nstack.L | pair.L | ncasc.L | pcasc.L | pmir.L | I_B | K_n | K_c | K_tail | K_b | K_s | K_ps | K_ns | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 7 | 8.02 | 11.2 | 12.3 | 6.75 | 14.7 | 19.3 | 13.6 | 16.6 | 0.8 | 2 | 0.35 | 5 | 0.2 | 0.5 | 0.35 | 0.6 | 71.2 | 0.529 | 0.653 | 3.32 | 0.696 | 5.37 | 0.213 | 1.35 | cmrr_db | +29.026 dB |
   | 10 | 8.76 | 9.98 | 12.3 | 6.09 | 14.7 | 19.7 | 12 | 15.9 | 0.7 | 4 | 0.35 | 8 | 0.2 | 0.4 | 0.3 | 0.6 | 87.1 | 0.45 | 0.462 | 3.16 | 0.818 | 5.11 | 0.238 | 1.63 | cmrr_db | +28.461 dB |
   | 9 | 7.84 | 10.9 | 12.6 | 6.59 | 15.2 | 19.8 | 13.4 | 17.3 | 0.8 | 4 | 0.3 | 8 | 0.2 | 0.8 | 0.3 | 0.5 | 86.2 | 0.377 | 0.58 | 2.66 | 0.852 | 5.54 | 0.189 | 1.61 | cmrr_db | +21.547 dB |

![Pass 7: error distributions](plots/pass-7.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | offset | 0.2896 | 0.006 | 0.531 | 0.971 | 270 |
| gbw_mhz (%) | offset | 0.0230 (ln) | -1.519 | 7.718 | 50.940 | 270 |
| pm_deg (deg) | offset | 1.6639 | -1.602 | 7.213 | 76.937 | 270 |
| cmrr_db (dB) | none | 6.5772 | 18.056 | 79.815 | 157.031 | 270 |
| psrr_db (dB) | none | 1.2835 | -0.232 | 0.706 | 11.681 | 270 |
| isup_ua (%) | none | 0.0010 (ln) | -0.019 | 0.195 | 1.283 | 270 |
| power_uw (%) | none | 0.0010 (ln) | -0.019 | 0.195 | 1.283 | 270 |
| vos_mv (mV) | none | 0.0268 | 0.003 | 0.072 | 0.522 | 270 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | M1.W | -0.23 | 0.770 | 0.515 | no |
| gbw_mhz (%) | pcasc.gm_id | -0.49 | 3.937 | 4.514 | no |
| pm_deg (deg) | M1.W | +0.30 | 10.182 | 2.421 | no |
| cmrr_db (dB) | K_s | -0.73 | 12.025 | 12.025 | no |
| psrr_db (dB) | MCNL.W | +0.21 | 0.387 | 0.387 | yes |
| isup_ua (%) | MN0.W | +0.19 | 0.103 | 0.140 | yes |
| power_uw (%) | MN0.W | +0.19 | 0.103 | 0.140 | yes |
| vos_mv (mV) | MPL.W | -0.13 | 0.048 | 0.048 | yes |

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
