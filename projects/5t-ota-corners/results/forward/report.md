# Forward model — 5t-ota-corners

Generated 2026-11-28 04:55 by `asz forward 5t-ota-corners`. Topology `ota_5t`; testbenches `diso_amp_AC`, `diso_amp_OP`, `diso_amp_NOISE`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 5 passes.** Inside tolerance on fresh points: gain_db, gbw_mhz, pm_deg, isup_ua, vout_v, vnoise_nv_rthz. Still outside:  — see [where the error is left](#7--where-the-error-is-left).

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
| pair | M1, M2 | 10 – 22 | 0.15 – 1 |
| load | M3, M4 | 5 – 12 | 0.15 – 1 |
| tail | M5 | 10 – 20 | 0.15 – 1 |

- `I_tail`: 5 – 100 µA (M5's drain current, solved through V1)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| M3 | 1 × 1 of 4 | 2 × 1 (1–6 × 1–1) | 1.56 (0.432–9.47) | 1.47 × 1.56 |
| M4 | 1 × 1 of 4 | 2 × 1 (1–6 × 1–1) | 1.56 (0.432–9.47) | 1.47 × 1.56 |
| M1 | 1 × 1 of 4 | 4 × 1 (1–10 × 1–1) | 2.42 (0.535–10.8) | 3.05 × 2.42 |
| M2 | 1 × 1 of 4 | 4 × 1 (1–10 × 1–1) | 2.42 (0.535–10.8) | 3.05 × 2.42 |
| M5 | 1 × 1 of 4 | 4 × 1 (1–12 × 1–1) | 2.64 (0.775–11.4) | 2.93 × 2.64 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

> The drawn sizes are **outside the model's valid region** (M5 not saturated): the comparison below is shown for completeness, not as a measure of the model. The passes are the measure.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| gain_db | 38.33 | 38.35 | -0.019 dB |
| gbw_mhz | 17.7 | 17.66 | +0.237 % |
| pm_deg | 88.06 | 87.87 | +0.191 deg |
| isup_ua | 13.04 | 13.05 | -0.021 % |
| vout_v | 0.5958 | 0.596 | -0.000 V |
| vnoise_nv_rthz | 860.6 | 858.8 | +0.211 % |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M3 | 6.522 µA | 6.523 µA | 8.75 | 8.73 | 1.2042 | 1.2032 | 1.2042 | 1.2025 |
| M4 | 6.522 µA | 6.523 µA | 8.75 | 8.73 | 1.2042 | 1.2032 | 1.2042 | 1.2025 |
| M1 | 6.522 µA | 6.523 µA | 17.40 | 17.41 | 0.7185 | 0.7182 | 0.4143 | 0.4140 |
| M2 | 6.522 µA | 6.523 µA | 17.40 | 17.41 | 0.7185 | 0.7182 | 0.4143 | 0.4140 |
| M5 | 13.044 µA | 13.046 µA | 10.59 | 10.50 | 0.7500 | 0.7496 | 0.1815 | 0.1807 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge. Every width is a finger's — ngspice bins a multi-finger transistor by W/nf — and the same transistor drawn as three fingers gives the share of Cdd and Css one diffusion strip carries, which a plan's shared strips save (JD, JS).

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor | JD strip share | JS strip share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nfet_01v8 | 22 × 14 × 3 × 7 × 2 | -42.7 … +68.1 | 0.69 … 1.79 | 0.86 … 1.04 | 0.87 … 1.44 | 0.89 … 1.22 | 0.11 … 0.54 | 0.10 … 0.44 |
| pfet_01v8 | 22 × 14 × 3 × 7 × 2 | -124.7 … +44.7 | 0.39 … 4.09 | 0.89 … 1.08 | 0.01 … 13.33 | 0.94 … 1.32 | 0.11 … 0.82 | 0.09 … 0.47 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | isup_ua (%) | vout_v (V) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 40 | **0.388**<br><sub>tables 1.553 · widths 0.388</sub> | **1.662**<br><sub>tables 17.949 · widths 1.662</sub> | **1.237** ✗<br><sub>tables 1.020 · widths 1.237</sub> | **0.890**<br><sub>tables 18.318 · widths 0.890</sub> | **0.001**<br><sub>tables 0.072 · widths 0.001</sub> | **3.459** ✗<br><sub>tables 5.726 · widths 3.459</sub> |
| 1 | 24 | **0.245**<br><sub>tables 1.708 · widths 0.466</sub> | **1.803**<br><sub>tables 15.940 · widths 2.323</sub> | **0.972**<br><sub>tables 1.572 · widths 1.728</sub> | **0.473**<br><sub>tables 13.120 · widths 1.107</sub> | **0.001**<br><sub>tables 0.051 · widths 0.002</sub> | **2.372**<br><sub>tables 10.367 · widths 3.868</sub> |
| 2 | 24 | **0.213**<br><sub>tables 1.695 · widths 0.266</sub> | **0.955**<br><sub>tables 18.316 · widths 1.949</sub> | **0.953**<br><sub>tables 1.856 · widths 2.019</sub> | **0.500**<br><sub>tables 21.293 · widths 0.850</sub> | **0.001**<br><sub>tables 0.059 · widths 0.001</sub> | **1.637**<br><sub>tables 5.935 · widths 2.608</sub> |
| 3 | 24 | **0.191**<br><sub>tables 1.974 · widths 0.287</sub> | **1.092**<br><sub>tables 16.288 · widths 1.331</sub> | **1.841** ✗<br><sub>tables 0.954 · widths 1.141</sub> | **0.365**<br><sub>tables 17.361 · widths 0.965</sub> | **0.001**<br><sub>tables 0.062 · widths 0.001</sub> | **1.908**<br><sub>tables 7.121 · widths 3.042</sub> |
| 4 | 24 | **0.187**<br><sub>tables 1.697 · widths 0.340</sub> | **1.036**<br><sub>tables 25.835 · widths 1.634</sub> | **0.756**<br><sub>tables 1.228 · widths 1.244</sub> | **0.706**<br><sub>tables 20.817 · widths 1.243</sub> | **0.001**<br><sub>tables 0.088 · widths 0.002</sub> | **1.417**<br><sub>tables 9.273 · widths 3.432</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 3.000 | 0.015 | 3.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 40 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 120 candidates, 61 were realisable; rejected — M5 not saturated: 41, width out of range: 12, at ff: M5 not saturated: 6.
2. **Simulate.** 40 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.553 | 0.388 | **0.388** ✓ | -0.057 | 0.642 | 0.500 |
   | gbw_mhz (%) | 17.949 | 1.662 | **1.662** ✓ | 0.290 | 3.763 | 3.000 |
   | pm_deg (deg) | 1.020 | 1.237 | **1.237** ✗ | 0.758 | 7.736 | 1.000 |
   | isup_ua (%) | 18.318 | 0.890 | **0.890** ✓ | -0.432 | 1.226 | 3.000 |
   | vout_v (V) | 0.072 | 0.001 | **0.001** ✓ | 0.001 | 0.002 | 0.015 |
   | vnoise_nv_rthz (%) | 5.726 | 3.459 | **3.459** ✗ | 0.464 | 4.742 | 3.000 |

4. **Refit tier 2** on all 40 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `vout_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 33 | 19.6 | 11.3 | 19.6 | 1 | 0.9 | 0.15 | 83.3 | pm_deg | +7.736 deg |
   | 27 | 19.3 | 6.83 | 14.2 | 0.7 | 0.17 | 0.6 | 77.2 | pm_deg | +3.242 deg |
   | 9 | 20 | 6.74 | 11.2 | 0.5 | 0.5 | 0.7 | 95.2 | pm_deg | +2.663 deg |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 24 fresh points from a Latin hypercube, sized by the surrogate of pass 0. Of 72 candidates, 34 were realisable; rejected — M5 not saturated: 26, width out of range: 8, at ff: M5 not saturated: 3, at ss: M5 not saturated: 1.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.708 | 0.466 | **0.245** ✓ | 0.036 | 0.372 | 0.500 |
   | gbw_mhz (%) | 15.940 | 2.323 | **1.803** ✓ | 0.271 | 2.495 | 3.000 |
   | pm_deg (deg) | 1.572 | 1.728 | **0.972** ✓ | -0.174 | 1.859 | 1.000 |
   | isup_ua (%) | 13.120 | 1.107 | **0.473** ✓ | -0.082 | 0.758 | 3.000 |
   | vout_v (V) | 0.051 | 0.002 | **0.001** ✓ | -0.000 | 0.003 | 0.015 |
   | vnoise_nv_rthz (%) | 10.367 | 3.868 | **2.372** ✓ | -0.034 | 4.174 | 3.000 |

4. **Refit tier 2** on all 64 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `vout_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 0 | 19.6 | 11.1 | 18 | 0.7 | 0.2 | 0.15 | 44.2 | pm_deg | -1.859 deg |
   | 8 | 21.8 | 11.9 | 19.9 | 0.7 | 1 | 0.2 | 12.1 | pm_deg | -1.561 deg |
   | 11 | 16 | 12 | 17.9 | 0.3 | 1 | 0.2 | 79.7 | vnoise_nv_rthz | +4.174 % |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 24 fresh points from a Latin hypercube, sized by the surrogate of pass 1. Of 72 candidates, 30 were realisable; rejected — M5 not saturated: 26, width out of range: 9, at ff: M5 not saturated: 7.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.695 | 0.266 | **0.213** ✓ | -0.001 | 0.371 | 0.500 |
   | gbw_mhz (%) | 18.316 | 1.949 | **0.955** ✓ | -0.063 | 1.820 | 3.000 |
   | pm_deg (deg) | 1.856 | 2.019 | **0.953** ✓ | -0.067 | 2.133 | 1.000 |
   | isup_ua (%) | 21.293 | 0.850 | **0.500** ✓ | 0.040 | 1.569 | 3.000 |
   | vout_v (V) | 0.059 | 0.001 | **0.001** ✓ | -0.000 | 0.001 | 0.015 |
   | vnoise_nv_rthz (%) | 5.935 | 2.608 | **1.637** ✓ | 0.181 | 2.210 | 3.000 |

4. **Refit tier 2** on all 88 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `vout_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 22 | 21.7 | 10.4 | 18.7 | 0.4 | 0.6 | 0.15 | 6.81 | pm_deg | -2.133 deg |
   | 19 | 13.6 | 5.72 | 18.9 | 0.3 | 0.9 | 0.8 | 8.04 | pm_deg | +1.054 deg |
   | 10 | 20.5 | 9.88 | 12.9 | 0.7 | 0.17 | 0.6 | 56 | pm_deg | +0.988 deg |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 24 fresh points from a Latin hypercube, sized by the surrogate of pass 2. Of 72 candidates, 36 were realisable; rejected — M5 not saturated: 24, width out of range: 10, no DC solution: KCL x1.xdut.net1: 1, at ff: M5 not saturated: 1.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.974 | 0.287 | **0.191** ✓ | -0.011 | 0.342 | 0.500 |
   | gbw_mhz (%) | 16.288 | 1.331 | **1.092** ✓ | -0.178 | 1.748 | 3.000 |
   | pm_deg (deg) | 0.954 | 1.141 | **1.841** ✗ | -0.019 | 3.433 | 1.000 |
   | isup_ua (%) | 17.361 | 0.965 | **0.365** ✓ | 0.037 | 0.451 | 3.000 |
   | vout_v (V) | 0.062 | 0.001 | **0.001** ✓ | -0.000 | 0.001 | 0.015 |
   | vnoise_nv_rthz (%) | 7.121 | 3.042 | **1.908** ✓ | 0.553 | 2.849 | 3.000 |

4. **Refit tier 2** on all 112 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `vout_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 7 | 21.8 | 9.09 | 17.5 | 0.9 | 0.3 | 0.3 | 34.4 | pm_deg | +3.433 deg |
   | 15 | 17.2 | 5.93 | 19.6 | 0.9 | 0.3 | 0.15 | 21.2 | pm_deg | -2.211 deg |
   | 22 | 19 | 9.07 | 20 | 0.4 | 0.2 | 0.16 | 43.8 | pm_deg | -2.146 deg |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 24 fresh points from a Latin hypercube, sized by the surrogate of pass 3. Of 72 candidates, 35 were realisable; rejected — M5 not saturated: 25, at ff: M5 not saturated: 8, width out of range: 4.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.697 | 0.340 | **0.187** ✓ | -0.006 | 0.255 | 0.500 |
   | gbw_mhz (%) | 25.835 | 1.634 | **1.036** ✓ | 0.058 | 1.614 | 3.000 |
   | pm_deg (deg) | 1.228 | 1.244 | **0.756** ✓ | 0.159 | 1.717 | 1.000 |
   | isup_ua (%) | 20.817 | 1.243 | **0.706** ✓ | 0.064 | 0.932 | 3.000 |
   | vout_v (V) | 0.088 | 0.002 | **0.001** ✓ | -0.000 | 0.002 | 0.015 |
   | vnoise_nv_rthz (%) | 9.273 | 3.432 | **1.417** ✓ | -0.130 | 1.836 | 3.000 |

4. **Refit tier 2** on all 136 SPICE points so far — the form cross-validation chose: `gain_db` quadratic, `gbw_mhz` quadratic, `pm_deg` quadratic, `isup_ua` linear, `vout_v` linear, `vnoise_nv_rthz` quadratic.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 17 | 17.2 | 7.54 | 16.7 | 0.2 | 0.4 | 0.19 | 5.15 | pm_deg | +1.717 deg |
   | 14 | 20.5 | 10.5 | 12.9 | 0.7 | 1 | 0.5 | 52.6 | pm_deg | +1.181 deg |
   | 19 | 21.5 | 5.47 | 17.5 | 0.16 | 0.8 | 1 | 6 | pm_deg | +0.787 deg |

![Pass 4: error distributions](plots/pass-4.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | quadratic | 0.1180 | -0.000 | 0.110 | 0.286 | 136 |
| gbw_mhz (%) | quadratic | 0.0061 (ln) | 0.001 | 0.591 | 1.051 | 136 |
| pm_deg (deg) | quadratic | 0.4725 | 0.000 | 0.293 | 1.434 | 136 |
| isup_ua (%) | linear | 0.0035 (ln) | 0.000 | 0.497 | 1.310 | 136 |
| vout_v (V) | linear | 0.0006 | -0.000 | 0.001 | 0.002 | 136 |
| vnoise_nv_rthz (%) | quadratic | 0.0119 (ln) | 0.002 | 1.034 | 2.005 | 136 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | pair.L | -0.54 | 0.340 | 0.187 | yes |
| gbw_mhz (%) | pair.L | -0.60 | 1.634 | 1.036 | yes |
| pm_deg (deg) | M1.W | +0.70 | 1.244 | 0.756 | yes |
| isup_ua (%) | tail.L | +0.56 | 1.243 | 0.706 | yes |
| vout_v (V) | tail.L | -0.51 | 0.002 | 0.001 | yes |
| vnoise_nv_rthz (%) | pair.L | +0.58 | 3.432 | 1.417 | yes |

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
| gain_db | 38.33 | 38.35 | 39.15 | 39.17 | 37.4 | 37.4 |
| gbw_mhz | 17.7 | 17.66 | 15.02 | 15 | 20.6 | 20.5 |
| pm_deg | 88.06 | 87.87 | 88.09 | 87.9 | 88.05 | 87.86 |
| isup_ua | 13.04 | 13.05 | 10.67 | 10.67 | 15.74 | 15.73 |
| vout_v | 0.5958 | 0.596 | 0.6037 | 0.6036 | 0.5883 | 0.5886 |
| vnoise_nv_rthz | 860.6 | 858.8 | 861.5 | 859.9 | 859 | 858.6 |

**p90 |error| on the last pass's fresh points** (surrogate):

| metric | tolerance | tt | ss | ff |
| --- | ---: | ---: | ---: | ---: |
| gain_db (dB) | 0.5 | 0.187 | 0.168 | 0.25 |
| gbw_mhz (%) | 3 | 1.04 | 3.78 | 2.32 |
| pm_deg (deg) | 1 | 0.756 | 0.811 | 0.71 |
| isup_ua (%) | 3 | 0.706 | 4.63 | 2.9 |
| vout_v (V) | 0.015 | 0.0011 | 0.0067 | 0.00589 |
| vnoise_nv_rthz (%) | 3 | 1.42 | 1.55 | 1.93 |
