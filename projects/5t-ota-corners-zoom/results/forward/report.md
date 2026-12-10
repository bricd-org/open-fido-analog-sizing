# Forward model — 5t-ota-corners-zoom

Generated 2026-12-10 07:57 by `asz forward 5t-ota-corners-zoom`. Topology `ota_5t`; testbenches `diso_amp_AC`, `diso_amp_OP`, `diso_amp_NOISE`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 8 passes.** Inside tolerance on fresh points at every corner: gain_db, gbw_mhz, isup_ua, vout_v, vnoise_nv_rthz. Still outside: pm_deg (at tt, ss, ff) — see [where the error is left](#7--where-the-error-is-left).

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
| pair | M1, M2 | 3 – 25 | 0.15 – 20 |
| load | M3, M4 | 3 – 25 | 0.15 – 8 |
| tail | M5 | 3 – 25 | 0.15 – 20 |

- `I_tail`: 1 – 1e+03 µA (M5's drain current, solved through V1)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### Zoom — the region the specs point to

After each pass the project's specs were searched on the surrogate so far, over the whole declared space (no SPICE), and the next pass drew only inside a trust region: a box centred on the best design, 25% of each range to either side after the first pass, shrinking by 0.6 per pass down to 5%.

| after pass | designs searched | meet every spec | best objective | of them in the region | region / declared range (mean) | search [s] |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 3764 | 355 | power_uw 25.55 | 76 | 49% | 148 |
| 1 | 3764 | 237 | power_uw 21.64 | 33 | 32% | 143 |
| 2 | 3764 | 480 | power_uw 26.91 | 4 | 18% | 150 |
| 3 | 3764 | 164 | power_uw 19.87 | 2 | 13% | 138 |
| 4 | 3764 | 568 | power_uw 24.62 | 2 | 12% | 144 |
| 5 | 3764 | 583 | power_uw 24.62 | 0 | 12% | 153 |
| 6 | 3764 | 273 | power_uw 24.62 | 0 | 12% | 141 |

The last pass drew in, and the inverse flow searches: pair.gm_id 20.9–23.1 S/A, load.gm_id 7.36–9.56 S/A, tail.gm_id 6.67–8.87 S/A, pair.L 0.7–2 µm, load.L 0.6–0.8 µm, tail.L 4.8–13.1 µm, I_tail 9.68–19.3 µA.

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| M3 | 1 × 1 of 4 | 2 × 1 (1–46 × 1–3) | 1.9 (0.442–19.9) | 2.27 × 1.9 |
| M4 | 1 × 1 of 4 | 2 × 1 (1–46 × 1–3) | 1.9 (0.442–19.9) | 2.27 × 1.9 |
| M1 | 1 × 1 of 4 | 6 × 1 (1–42 × 1–3) | 9.09 (0.995–19.9) | 8.61 × 9.09 |
| M2 | 1 × 1 of 4 | 6 × 1 (1–42 × 1–3) | 9.09 (0.995–19.9) | 8.61 × 9.09 |
| M5 | 1 × 1 of 4 | 2 × 1 (1–26 × 1–5) | 5.96 (0.436–20) | 5.58 × 5.96 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

> The drawn sizes are **outside the model's valid region** (M5 not saturated): the comparison below is shown for completeness, not as a measure of the model. The passes are the measure.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| gain_db | 38.31 | 38.35 | -0.038 dB |
| gbw_mhz | 17.67 | 17.66 | +0.095 % |
| pm_deg | 88.06 | 87.87 | +0.196 deg |
| isup_ua | 13.04 | 13.05 | -0.031 % |
| vout_v | 0.5958 | 0.596 | -0.000 V |
| vnoise_nv_rthz | 861.8 | 858.8 | +0.351 % |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M3 | 6.521 µA | 6.523 µA | 8.75 | 8.73 | 1.2042 | 1.2032 | 1.2042 | 1.2025 |
| M4 | 6.521 µA | 6.523 µA | 8.75 | 8.73 | 1.2042 | 1.2032 | 1.2042 | 1.2025 |
| M1 | 6.521 µA | 6.523 µA | 17.40 | 17.41 | 0.7186 | 0.7182 | 0.4144 | 0.4140 |
| M2 | 6.521 µA | 6.523 µA | 17.40 | 17.41 | 0.7186 | 0.7182 | 0.4144 | 0.4140 |
| M5 | 13.042 µA | 13.046 µA | 10.59 | 10.50 | 0.7500 | 0.7496 | 0.1814 | 0.1807 |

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

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | isup_ua (%) | vout_v (V) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 40 | **0.456**<br><sub>tables 2.450 · widths 0.456</sub> | **36.231** ✗<br><sub>tables 33.886 · widths 36.231</sub> | **49.417** ✗<br><sub>tables 49.345 · widths 49.417</sub> | **0.436**<br><sub>tables 11.747 · widths 0.436</sub> | **0.001**<br><sub>tables 0.040 · widths 0.001</sub> | **6.021** ✗<br><sub>tables 6.521 · widths 6.021</sub> |
| 1 | 24 | **0.118**<br><sub>tables 1.240 · widths 0.118</sub> | **41.450** ✗<br><sub>tables 40.314 · widths 41.450</sub> | **43.180** ✗<br><sub>tables 60.301 · widths 61.231</sub> | **0.386**<br><sub>tables 17.084 · widths 0.386</sub> | **0.001**<br><sub>tables 0.029 · widths 0.001</sub> | **3.788** ✗<br><sub>tables 5.471 · widths 5.372</sub> |
| 2 | 24 | **0.158**<br><sub>tables 1.575 · widths 0.217</sub> | **16.488** ✗<br><sub>tables 8.934 · widths 4.124</sub> | **20.846** ✗<br><sub>tables 13.178 · widths 14.300</sub> | **0.419**<br><sub>tables 9.433 · widths 0.534</sub> | **0.001**<br><sub>tables 0.057 · widths 0.001</sub> | **8.732** ✗<br><sub>tables 10.595 · widths 10.497</sub> |
| 3 | 24 | **0.705** ✗<br><sub>tables 1.540 · widths 0.545</sub> | **25.133** ✗<br><sub>tables 26.812 · widths 25.133</sub> | **37.502** ✗<br><sub>tables 43.118 · widths 43.035</sub> | **0.415**<br><sub>tables 9.347 · widths 0.492</sub> | **0.002**<br><sub>tables 0.023 · widths 0.002</sub> | **4.722** ✗<br><sub>tables 5.745 · widths 6.253</sub> |
| 4 | 24 | **0.259**<br><sub>tables 1.365 · widths 0.113</sub> | **25.038** ✗<br><sub>tables 6.777 · widths 0.956</sub> | **23.096** ✗<br><sub>tables 4.814 · widths 5.617</sub> | **0.570**<br><sub>tables 8.625 · widths 0.570</sub> | **0.001**<br><sub>tables 0.052 · widths 0.001</sub> | **4.291** ✗<br><sub>tables 6.470 · widths 6.177</sub> |
| 5 | 24 | **0.052**<br><sub>tables 1.165 · widths 0.128</sub> | **2.182**<br><sub>tables 7.658 · widths 2.541</sub> | **7.140** ✗<br><sub>tables 10.262 · widths 11.034</sub> | **0.281**<br><sub>tables 4.264 · widths 0.281</sub> | **0.000**<br><sub>tables 0.034 · widths 0.000</sub> | **2.890**<br><sub>tables 3.670 · widths 2.932</sub> |
| 6 | 24 | **0.050**<br><sub>tables 1.247 · widths 0.118</sub> | **1.160**<br><sub>tables 7.507 · widths 2.123</sub> | **4.651** ✗<br><sub>tables 9.451 · widths 10.064</sub> | **0.247**<br><sub>tables 4.348 · widths 0.388</sub> | **0.000**<br><sub>tables 0.032 · widths 0.001</sub> | **1.119**<br><sub>tables 3.546 · widths 2.683</sub> |
| 7 | 24 | **0.051**<br><sub>tables 1.186 · widths 0.114</sub> | **0.951**<br><sub>tables 7.856 · widths 2.188</sub> | **2.613** ✗<br><sub>tables 10.141 · widths 10.801</sub> | **0.702**<br><sub>tables 4.336 · widths 0.410</sub> | **0.001**<br><sub>tables 0.034 · widths 0.000</sub> | **1.307**<br><sub>tables 3.626 · widths 2.777</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 3.000 | 0.015 | 3.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 40 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 360 candidates, 51 were realisable; rejected — width out of range: 172, M5 not saturated: 63, no DC solution: KCL x1.xdut.net1: 36, no DC solution: I_tail: 17, load gm/ID above its peak at this L: 4, no DC solution: pair gm/ID: 3, no DC solution: branch vinp: 3, no DC solution: KCL x1.xdut.net3: 2, M1 not saturated: 2, no DC solution: KCL VDD: 2, no DC solution: KCL OUT: 2, M2 not saturated: 1, at ff: M5 not saturated: 1, at ff: M2 not saturated: 1.
2. **Simulate.** 40 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 2.450 | 0.456 | **0.456** ✓ | -0.003 | 2.822 | 0.500 |
   | gbw_mhz (%) | 33.886 | 36.231 | **36.231** ✗ | -8.573 | 97.872 | 3.000 |
   | pm_deg (deg) | 49.345 | 49.417 | **49.417** ✗ | 18.051 | 110.407 | 1.000 |
   | isup_ua (%) | 11.747 | 0.436 | **0.436** ✓ | -0.039 | 2.148 | 3.000 |
   | vout_v (V) | 0.040 | 0.001 | **0.001** ✓ | -0.000 | 0.004 | 0.015 |
   | vnoise_nv_rthz (%) | 6.521 | 6.021 | **6.021** ✗ | 1.601 | 21.702 | 3.000 |

4. **Refit tier 2** on all 40 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` none, `pm_deg` offset, `isup_ua` none, `vout_v` none, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 11 | 10.4 | 11.8 | 18 | 20 | 0.3 | 13.1 | 18.6 | pm_deg | +110.407 deg |
   | 9 | 18.1 | 7.56 | 10.6 | 13.1 | 1 | 4 | 8.81 | pm_deg | +94.981 deg |
   | 6 | 24.7 | 12.4 | 14.7 | 4.8 | 0.7 | 0.9 | 2.95 | pm_deg | +67.815 deg |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 24 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 0. Of 72 candidates, 32 were realisable; rejected — M5 not saturated: 27, width out of range: 11, at ff: M5 not saturated: 2.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.240 | 0.118 | **0.118** ✓ | -0.059 | 0.210 | 0.500 |
   | gbw_mhz (%) | 40.314 | 41.450 | **41.450** ✗ | -10.363 | 74.088 | 3.000 |
   | pm_deg (deg) | 60.301 | 61.231 | **43.180** ✗ | 1.918 | 66.438 | 1.000 |
   | isup_ua (%) | 17.084 | 0.386 | **0.386** ✓ | -0.131 | 0.927 | 3.000 |
   | vout_v (V) | 0.029 | 0.001 | **0.001** ✓ | 0.000 | 0.001 | 0.015 |
   | vnoise_nv_rthz (%) | 5.471 | 5.372 | **3.788** ✗ | 0.157 | 8.466 | 3.000 |

4. **Refit tier 2** on all 26 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` offset, `vout_v` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 0 | 23.5 | 15.3 | 11.3 | 3 | 0.5 | 0.2 | 31.1 | pm_deg | +66.438 deg |
   | 3 | 23.1 | 9.45 | 8.54 | 4.8 | 2 | 2 | 10.5 | pm_deg | +45.604 deg |
   | 19 | 24.1 | 10.8 | 9.85 | 3 | 0.9 | 0.6 | 14.1 | pm_deg | +45.305 deg |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 24 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 1. Of 72 candidates, 41 were realisable; rejected — M5 not saturated: 24, at ff: M5 not saturated: 5, width out of range: 2.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.575 | 0.217 | **0.158** ✓ | -0.102 | 0.390 | 0.500 |
   | gbw_mhz (%) | 8.934 | 4.124 | **16.488** ✗ | 13.787 | 21.355 | 3.000 |
   | pm_deg (deg) | 13.178 | 14.300 | **20.846** ✗ | -15.485 | 28.265 | 1.000 |
   | isup_ua (%) | 9.433 | 0.534 | **0.419** ✓ | 0.037 | 0.498 | 3.000 |
   | vout_v (V) | 0.057 | 0.001 | **0.001** ✓ | -0.000 | 0.002 | 0.015 |
   | vnoise_nv_rthz (%) | 10.595 | 10.497 | **8.732** ✗ | 3.326 | 13.024 | 3.000 |

4. **Refit tier 2** on all 25 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` none, `pm_deg` offset, `isup_ua` offset, `vout_v` none, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 13 | 24.2 | 11.2 | 7.08 | 2 | 0.2 | 5 | 22.7 | pm_deg | +28.265 deg |
   | 20 | 19.9 | 9.26 | 10.5 | 0.5 | 0.5 | 3 | 7.08 | pm_deg | -20.984 deg |
   | 9 | 20.3 | 10.9 | 11.1 | 0.5 | 0.3 | 1 | 8.75 | pm_deg | -20.902 deg |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 24 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 2. Of 72 candidates, 53 were realisable; rejected — width out of range: 10, at ff: M5 not saturated: 6, M5 not saturated: 3.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.540 | 0.545 | **0.705** ✗ | 0.305 | 0.733 | 0.500 |
   | gbw_mhz (%) | 26.812 | 25.133 | **25.133** ✗ | -13.932 | 85.792 | 3.000 |
   | pm_deg (deg) | 43.118 | 43.035 | **37.502** ✗ | 19.859 | 87.651 | 1.000 |
   | isup_ua (%) | 9.347 | 0.492 | **0.415** ✓ | 0.060 | 0.531 | 3.000 |
   | vout_v (V) | 0.023 | 0.002 | **0.002** ✓ | -0.000 | 0.003 | 0.015 |
   | vnoise_nv_rthz (%) | 5.745 | 6.253 | **4.722** ✗ | -2.810 | 4.971 | 3.000 |

4. **Refit tier 2** on all 24 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` none, `vout_v` none, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 21 | 23.8 | 15 | 10.2 | 4 | 0.3 | 0.8 | 14.6 | pm_deg | +87.651 deg |
   | 23 | 24.8 | 14.6 | 9.28 | 3 | 0.35 | 1 | 12.1 | pm_deg | +80.759 deg |
   | 15 | 23.3 | 17.9 | 7.67 | 4 | 0.3 | 3 | 12.2 | pm_deg | +37.635 deg |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 24 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 3. Of 72 candidates, 69 were realisable; rejected — at ff: M5 not saturated: 3.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.365 | 0.113 | **0.259** ✓ | -0.221 | 0.315 | 0.500 |
   | gbw_mhz (%) | 6.777 | 0.956 | **25.038** ✗ | 24.310 | 25.336 | 3.000 |
   | pm_deg (deg) | 4.814 | 5.617 | **23.096** ✗ | -21.497 | 23.430 | 1.000 |
   | isup_ua (%) | 8.625 | 0.570 | **0.570** ✓ | -0.125 | 0.856 | 3.000 |
   | vout_v (V) | 0.052 | 0.001 | **0.001** ✓ | 0.000 | 0.001 | 0.015 |
   | vnoise_nv_rthz (%) | 6.470 | 6.177 | **4.291** ✗ | 1.926 | 4.805 | 3.000 |

4. **Refit tier 2** on all 24 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` none, `vout_v` none, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 1 | 22.4 | 8.84 | 9.57 | 0.7 | 0.5 | 1 | 14.7 | pm_deg | -23.430 deg |
   | 18 | 23.2 | 9.23 | 7.5 | 0.8 | 0.4 | 1 | 8.06 | pm_deg | -23.349 deg |
   | 0 | 23.5 | 9.18 | 9.37 | 0.7 | 0.4 | 3 | 8.96 | pm_deg | -23.137 deg |

![Pass 4: error distributions](plots/pass-4.png)

### Pass 5

1. **Draw.** 24 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 4. Of 72 candidates, 38 were realisable; rejected — M5 not saturated: 29, at ff: M5 not saturated: 5.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.165 | 0.128 | **0.052** ✓ | -0.022 | 0.066 | 0.500 |
   | gbw_mhz (%) | 7.658 | 2.541 | **2.182** ✓ | -0.680 | 3.343 | 3.000 |
   | pm_deg (deg) | 10.262 | 11.034 | **7.140** ✗ | 1.518 | 9.941 | 1.000 |
   | isup_ua (%) | 4.264 | 0.281 | **0.281** ✓ | 0.140 | 0.430 | 3.000 |
   | vout_v (V) | 0.034 | 0.000 | **0.000** ✓ | -0.000 | 0.000 | 0.015 |
   | vnoise_nv_rthz (%) | 3.670 | 2.932 | **2.890** ✓ | -2.085 | 3.115 | 3.000 |

4. **Refit tier 2** on all 24 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` offset, `vout_v` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 13 | 22.5 | 8.79 | 7.39 | 2 | 0.7 | 5 | 18.5 | pm_deg | +9.941 deg |
   | 4 | 22.8 | 8.87 | 8.66 | 2 | 0.7 | 10 | 13.3 | pm_deg | +7.931 deg |
   | 14 | 22.2 | 7.39 | 8.01 | 2 | 0.6 | 5 | 16.5 | pm_deg | +7.278 deg |

![Pass 5: error distributions](plots/pass-5.png)

### Pass 6

1. **Draw.** 24 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 5. Of 72 candidates, 39 were realisable; rejected — M5 not saturated: 24, at ff: M5 not saturated: 9.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.247 | 0.118 | **0.050** ✓ | 0.012 | 0.056 | 0.500 |
   | gbw_mhz (%) | 7.507 | 2.123 | **1.160** ✓ | 0.146 | 2.397 | 3.000 |
   | pm_deg (deg) | 9.451 | 10.064 | **4.651** ✗ | -0.220 | 8.281 | 1.000 |
   | isup_ua (%) | 4.348 | 0.388 | **0.247** ✓ | 0.031 | 0.269 | 3.000 |
   | vout_v (V) | 0.032 | 0.001 | **0.000** ✓ | -0.000 | 0.001 | 0.015 |
   | vnoise_nv_rthz (%) | 3.546 | 2.683 | **1.119** ✓ | -0.011 | 1.718 | 3.000 |

4. **Refit tier 2** on all 45 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `vout_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 3 | 22.5 | 9.43 | 8.58 | 2 | 0.7 | 10 | 18.2 | pm_deg | +8.281 deg |
   | 2 | 22.9 | 8.13 | 8.35 | 2 | 0.8 | 8 | 14.3 | pm_deg | +7.788 deg |
   | 6 | 22.5 | 9.07 | 8.06 | 2 | 0.7 | 4.8 | 13.1 | pm_deg | +4.711 deg |

![Pass 6: error distributions](plots/pass-6.png)

### Pass 7

1. **Draw.** 24 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 6. Of 72 candidates, 43 were realisable; rejected — M5 not saturated: 27, at ff: M5 not saturated: 2.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.186 | 0.114 | **0.051** ✓ | 0.007 | 0.065 | 0.500 |
   | gbw_mhz (%) | 7.856 | 2.188 | **0.951** ✓ | 0.102 | 2.737 | 3.000 |
   | pm_deg (deg) | 10.141 | 10.801 | **2.613** ✗ | -0.151 | 8.084 | 1.000 |
   | isup_ua (%) | 4.336 | 0.410 | **0.702** ✓ | -0.027 | 1.360 | 3.000 |
   | vout_v (V) | 0.034 | 0.000 | **0.001** ✓ | 0.000 | 0.002 | 0.015 |
   | vnoise_nv_rthz (%) | 3.626 | 2.777 | **1.307** ✓ | -0.047 | 2.259 | 3.000 |

4. **Refit tier 2** on all 70 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `vout_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 14 | 22.2 | 9.44 | 7.79 | 2 | 0.7 | 5 | 10.2 | pm_deg | -8.084 deg |
   | 6 | 22.6 | 8.45 | 7.86 | 1 | 0.7 | 5 | 10 | pm_deg | -6.166 deg |
   | 8 | 21 | 8.77 | 8.27 | 1 | 0.7 | 13.1 | 16.4 | pm_deg | +2.673 deg |

![Pass 7: error distributions](plots/pass-7.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | linear | 0.0255 | 0.037 | 0.178 | 2.958 | 208 |
| gbw_mhz (%) | linear | 0.0043 (ln) | -5.561 | 41.916 | 111.507 | 206 |
| pm_deg (deg) | linear | 0.8941 | 15.294 | 95.727 | 177.741 | 206 |
| isup_ua (%) | linear | 0.0012 (ln) | -0.066 | 0.583 | 1.445 | 208 |
| vout_v (V) | linear | 0.0002 | -0.001 | 0.010 | 0.020 | 208 |
| vnoise_nv_rthz (%) | linear | 0.0033 (ln) | 1.089 | 14.455 | 33.874 | 208 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | M3.W | +0.48 | 0.114 | 0.051 | yes |
| gbw_mhz (%) | pair.L | -0.53 | 2.188 | 0.951 | yes |
| pm_deg (deg) | pair.L | +0.60 | 10.801 | 2.613 | no |
| isup_ua (%) | tail.L | +0.49 | 0.410 | 0.702 | yes |
| vout_v (V) | M3.W | +0.27 | 0.000 | 0.001 | yes |
| vnoise_nv_rthz (%) | load.L | -0.50 | 2.777 | 1.307 | yes |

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
| gain_db | 38.31 | 38.35 | 39.13 | 39.17 | 37.38 | 37.4 |
| gbw_mhz | 17.67 | 17.66 | 15 | 15 | 20.57 | 20.5 |
| pm_deg | 88.06 | 87.87 | 88.1 | 87.9 | 88.06 | 87.86 |
| isup_ua | 13.04 | 13.05 | 10.67 | 10.67 | 15.74 | 15.73 |
| vout_v | 0.5958 | 0.596 | 0.6037 | 0.6036 | 0.5883 | 0.5886 |
| vnoise_nv_rthz | 861.8 | 858.8 | 862.7 | 859.9 | 860.3 | 858.6 |

**p90 |error| on the last pass's fresh points** (surrogate):

| metric | tolerance | tt | ss | ff |
| --- | ---: | ---: | ---: | ---: |
| gain_db (dB) | 0.5 | 0.0509 | 0.0425 | 0.0459 |
| gbw_mhz (%) | 3 | 0.951 | 0.864 | 1.22 |
| pm_deg (deg) | 1 | 2.61 | 2.25 | 3.75 |
| isup_ua (%) | 3 | 0.702 | 0.256 | 0.619 |
| vout_v (V) | 0.015 | 0.000975 | 0.000754 | 0.00387 |
| vnoise_nv_rthz (%) | 3 | 1.31 | 2.46 | 1.35 |
