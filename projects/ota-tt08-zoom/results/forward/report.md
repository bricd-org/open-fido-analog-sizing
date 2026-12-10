# Forward model — ota-tt08-zoom

Generated 2026-12-08 15:35 by `asz forward ota-tt08-zoom`. Topology `ota_tt08`; testbenches `diso_ota_OP`, `diso_ota_AC`, `diso_ota_NOISE`, `diso_ota_TRAN`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 8 passes.** Inside tolerance on fresh points: gain_db, isup_ua, power_uw, vnoise_nv_rthz. Still outside: gbw_mhz, pm_deg — see [where the error is left](#7--where-the-error-is-left).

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
| pair | MDL, MDR | 3 – 25 | 0.5 – 10 |
| load | MMIRL, MMIRR | ID/W 0.01 – 10 µA/µm | 0.5 – 5 |
| stage2 | MO | ID/W 0.01 – 10 µA/µm | 0.5 – 5 |
| bias | MMIR1, MMIR2, MMIR3 | 3 – 25 | 0.5 – 10 |

- `K_tail`: 0.1 – 10 (the width ratio MMIR2/MMIR1)

- `K_2`: 0.1 – 10 (the width ratio MMIR3/MMIR1)

- `R_z`: 1 – 1e+03 kΩ (R1's resistance)

- `C_c`: 0.1 – 10 pF (C1's capacitance)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### Zoom — the region the specs point to

After each pass the project's specs were searched on the surrogate so far, over the whole declared space (no SPICE), and the next pass drew only inside a trust region: a box centred on the best design, 25% of each range to either side after the first pass, shrinking by 0.6 per pass down to 5%.

| after pass | designs searched | meet every spec | best objective | of them in the region | region / declared range (mean) | search [s] |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 5024 | 15 | power_uw 70.63 | 3 | 48% | 408 |
| 1 | 5024 | 24 | power_uw 61.76 | 1 | 29% | 235 |
| 2 | 5024 | 20 | power_uw 61.7 | 0 | 19% | 206 |
| 3 | 5024 | 33 | power_uw 61.67 | 0 | 12% | 210 |
| 4 | 5024 | 6 | power_uw 61.49 | 0 | 12% | 214 |
| 5 | 5024 | 23 | power_uw 61.52 | 0 | 12% | 214 |
| 6 | 5024 | 13 | power_uw 61.35 | 0 | 12% | 210 |

The last pass drew in, and the inverse flow searches: pair.gm_id 17.7–19.9 S/A, load.id_w 0.0257–0.0514 µA/µm, stage2.id_w 0.687–1.37 µA/µm, bias.gm_id 3–4.18 S/A, pair.L 1–1.5 µm, load.L 3–5 µm, stage2.L 1.2–2 µm, bias.L 3–5 µm, K_tail 0.265–0.42, K_2 0.394–0.625, R_z 58.9–118 kΩ, C_c 0.704–1.12 pF.

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| MMIR1 | 1 × 1 of 5 | 2 × 1 (1–18 × 1–4) | 6.73 (1.41–19.8) | 6.87 × 6.73 |
| MMIR2 | 1 × 2 of 5 | 1 × 1 (1–16 × 1–5) | 3.32 (0.515–20.8) | 4.58 × 3.35 |
| MMIR3 | 1 × 3 of 5 | 1 × 1 (1–20 × 1–4) | 4.72 (0.509–19.5) | 4.58 × 4.74 |
| MDL | 1 × 8 of 20 | 4 × 1 (1–22 × 1–2) | 6.84 (0.575–19.9) | 6.54 × 6.84 |
| MDR | 1 × 8 of 20 | 4 × 1 (1–22 × 1–2) | 6.84 (0.575–19.9) | 6.54 × 6.84 |
| MMIRL | 1 × 4 of 5 | 4 × 1 (1–24 × 1–2) | 11.4 (0.465–19.9) | 13.4 × 11.4 |
| MMIRR | 1 × 4 of 5 | 4 × 1 (1–24 × 1–2) | 11.4 (0.465–19.9) | 13.4 × 11.4 |
| MO | 1 × 4 of 5 | 2 × 1 (1–24 × 1–3) | 3.19 (0.664–19.9) | 3.87 × 3.19 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| gain_db | 89.6 | 89.68 | -0.076 dB |
| gbw_mhz | 77.19 | 78.01 | -1.052 % |
| pm_deg | 79.28 | 78.46 | +0.815 deg |
| isup_ua | 59.69 | 59.69 | -0.000 % |
| power_uw | 197 | 197 | -0.000 % |
| vnoise_nv_rthz | 988.9 | 980.9 | +0.820 % |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MMIR1 | 10.000 µA | 10.000 µA | 4.00 | 4.00 | 1.4683 | 1.4673 | 1.4683 | 1.4665 |
| MMIR2 | 19.855 µA | 19.855 µA | 4.00 | 4.00 | 1.4683 | 1.4674 | 1.2507 | 1.2494 |
| MMIR3 | 29.833 µA | 29.833 µA | 4.00 | 4.00 | 1.4683 | 1.4674 | 1.2993 | 1.2975 |
| MDL | 9.920 µA | 9.920 µA | 20.12 | 20.64 | 1.3486 | 1.3481 | 1.1334 | 1.1330 |
| MDR | 9.935 µA | 9.935 µA | 20.11 | 20.64 | 1.3493 | 1.3488 | 1.0207 | 1.0203 |
| MMIRL | 9.920 µA | 9.920 µA | 12.15 | 12.15 | 0.9158 | 0.9157 | 0.9158 | 0.9156 |
| MMIRR | 9.935 µA | 9.936 µA | 12.15 | 12.15 | 0.9158 | 0.9157 | 1.0285 | 1.0284 |
| MO | 29.833 µA | 29.833 µA | 7.69 | 7.69 | 1.0285 | 1.0283 | 2.0007 | 2.0003 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge. Every width is a finger's — ngspice bins a multi-finger transistor by W/nf — and the same transistor drawn as three fingers gives the share of Cdd and Css one diffusion strip carries, which a plan's shared strips save (JD, JS).

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor | JD strip share | JS strip share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nfet_g5v0d10v5 | 28 × 12 × 3 × 9 × 5 | -60.1 … +128.1 | 0.80 … 493.38 | 0.69 … 2.02 | 0.65 … 7672.41 | 0.76 … 2571.75 | 0.06 … 0.66 | 0.05 … 0.47 |
| pfet_g5v0d10v5 | 25 × 14 × 3 × 9 × 5 | -120.7 … +34.8 | 0.48 … 2.46 | 0.74 … 1.31 | 0.70 … 1.52 | 0.86 … 1.35 | 0.04 … 0.65 | 0.03 … 0.53 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | isup_ua (%) | power_uw (%) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.280**<br><sub>tables 3.236 · widths 0.280</sub> | **23.726** ✗<br><sub>tables 25.643 · widths 23.726</sub> | **4.049** ✗<br><sub>tables 10.910 · widths 4.049</sub> | **0.063**<br><sub>tables 1.920 · widths 0.063</sub> | **0.063**<br><sub>tables 1.920 · widths 0.063</sub> | **2.202**<br><sub>tables 3.032 · widths 2.202</sub> |
| 1 | 30 | **0.216**<br><sub>tables 6.468 · widths 0.216</sub> | **11.824** ✗<br><sub>tables 17.298 · widths 20.016</sub> | **4.147** ✗<br><sub>tables 12.073 · widths 4.147</sub> | **0.353**<br><sub>tables 1.778 · widths 0.353</sub> | **0.353**<br><sub>tables 1.779 · widths 0.353</sub> | **1.925**<br><sub>tables 3.028 · widths 1.925</sub> |
| 2 | 30 | **0.153**<br><sub>tables 4.623 · widths 0.153</sub> | **7.093** ✗<br><sub>tables 16.776 · widths 9.111</sub> | **2.181** ✗<br><sub>tables 5.490 · widths 2.181</sub> | **0.269**<br><sub>tables 1.903 · widths 0.269</sub> | **0.269**<br><sub>tables 1.903 · widths 0.269</sub> | **1.005**<br><sub>tables 1.529 · widths 1.005</sub> |
| 3 | 30 | **0.142**<br><sub>tables 4.382 · widths 0.142</sub> | **5.027** ✗<br><sub>tables 11.702 · widths 7.938</sub> | **2.280** ✗<br><sub>tables 3.998 · widths 3.188</sub> | **0.338**<br><sub>tables 1.356 · widths 0.427</sub> | **0.338**<br><sub>tables 1.356 · widths 0.427</sub> | **0.634**<br><sub>tables 1.410 · widths 1.264</sub> |
| 4 | 30 | **0.114**<br><sub>tables 4.946 · widths 0.114</sub> | **4.769** ✗<br><sub>tables 27.961 · widths 6.724</sub> | **2.808** ✗<br><sub>tables 5.770 · widths 3.831</sub> | **0.529**<br><sub>tables 2.707 · widths 0.670</sub> | **0.529**<br><sub>tables 2.707 · widths 0.670</sub> | **0.535**<br><sub>tables 1.335 · widths 1.339</sub> |
| 5 | 30 | **0.109**<br><sub>tables 4.490 · widths 0.121</sub> | **5.255** ✗<br><sub>tables 26.314 · widths 7.122</sub> | **2.793** ✗<br><sub>tables 9.791 · widths 4.551</sub> | **0.369**<br><sub>tables 2.577 · widths 0.621</sub> | **0.368**<br><sub>tables 2.577 · widths 0.621</sub> | **0.419**<br><sub>tables 1.446 · widths 1.322</sub> |
| 6 | 30 | **0.056**<br><sub>tables 4.640 · widths 0.077</sub> | **5.004** ✗<br><sub>tables 17.103 · widths 7.308</sub> | **1.904** ✗<br><sub>tables 6.027 · widths 2.817</sub> | **0.399**<br><sub>tables 1.990 · widths 0.714</sub> | **0.399**<br><sub>tables 1.990 · widths 0.714</sub> | **0.278**<br><sub>tables 1.339 · widths 1.095</sub> |
| 7 | 30 | **0.038**<br><sub>tables 4.666 · widths 0.082</sub> | **4.407** ✗<br><sub>tables 26.757 · widths 7.855</sub> | **2.451** ✗<br><sub>tables 12.994 · widths 4.773</sub> | **0.139**<br><sub>tables 2.176 · widths 0.776</sub> | **0.139**<br><sub>tables 2.176 · widths 0.776</sub> | **0.201**<br><sub>tables 1.395 · widths 1.051</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 3.000 | 3.000 | 5.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 180 candidates, 67 were realisable; rejected — width out of range: 69, pair gm/ID above its peak at this L: 23, bias gm/ID above its peak at this L: 21.
2. **Simulate.** 60 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 3.236 | 0.280 | **0.280** ✓ | 0.050 | 1.851 | 0.500 |
   | gbw_mhz (%) | 25.643 | 23.726 | **23.726** ✗ | 8.134 | 77.436 | 3.000 |
   | pm_deg (deg) | 10.910 | 4.049 | **4.049** ✗ | -1.057 | 17.594 | 1.000 |
   | isup_ua (%) | 1.920 | 0.063 | **0.063** ✓ | -0.004 | 0.536 | 3.000 |
   | power_uw (%) | 1.920 | 0.063 | **0.063** ✓ | -0.004 | 0.536 | 3.000 |
   | vnoise_nv_rthz (%) | 3.032 | 2.202 | **2.202** ✓ | 0.020 | 4.015 | 5.000 |

4. **Refit tier 2** on all 60 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` offset, `pm_deg` none, `isup_ua` none, `power_uw` none, `vnoise_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 28 | 6.33 | 6.43 | 6.64 | 3.74 | 2 | 3 | 0.6 | 10 | 6.88 | 3.45 | 962 | 5.9 | gbw_mhz | +77.436 % |
   | 40 | 6.59 | 0.518 | 0.13 | 17.8 | 5 | 1.5 | 1 | 1.2 | 0.11 | 0.27 | 818 | 0.716 | gbw_mhz | +49.015 % |
   | 43 | 17.9 | 0.548 | 0.0696 | 17.7 | 0.6 | 2 | 1.5 | 2 | 0.905 | 0.109 | 958 | 0.131 | gbw_mhz | +45.186 % |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 0. Of 90 candidates, 81 were realisable; rejected — pair gm/ID above its peak at this L: 8, width out of range: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 6.468 | 0.216 | **0.216** ✓ | 0.584 | 15.364 | 0.500 |
   | gbw_mhz (%) | 17.298 | 20.016 | **11.824** ✗ | -0.539 | 43.633 | 3.000 |
   | pm_deg (deg) | 12.073 | 4.147 | **4.147** ✗ | -0.012 | 11.872 | 1.000 |
   | isup_ua (%) | 1.778 | 0.353 | **0.353** ✓ | 0.031 | 0.850 | 3.000 |
   | power_uw (%) | 1.779 | 0.353 | **0.353** ✓ | 0.031 | 0.850 | 3.000 |
   | vnoise_nv_rthz (%) | 3.028 | 1.925 | **1.925** ✓ | 0.523 | 2.610 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` offset, `pm_deg` none, `isup_ua` none, `power_uw` none, `vnoise_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 21 | 21 | 1.54 | 0.546 | 4.07 | 1 | 1 | 1.5 | 2 | 0.155 | 1.12 | 71.3 | 0.13 | gain_db | +15.364 dB |
   | 23 | 14.1 | 0.384 | 6.14 | 3.94 | 1 | 1.5 | 2 | 7 | 0.163 | 0.673 | 296 | 0.442 | gbw_mhz | +43.633 % |
   | 2 | 19.4 | 0.881 | 6.01 | 3.6 | 2.5 | 1.2 | 0.8 | 10 | 0.391 | 0.902 | 326 | 0.109 | pm_deg | -6.068 deg |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 1. Of 90 candidates, 90 were realisable; rejected — none.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 4.623 | 0.153 | **0.153** ✓ | 0.023 | 0.206 | 0.500 |
   | gbw_mhz (%) | 16.776 | 9.111 | **7.093** ✗ | -3.175 | 10.259 | 3.000 |
   | pm_deg (deg) | 5.490 | 2.181 | **2.181** ✗ | 1.073 | 6.558 | 1.000 |
   | isup_ua (%) | 1.903 | 0.269 | **0.269** ✓ | 0.089 | 0.728 | 3.000 |
   | power_uw (%) | 1.903 | 0.269 | **0.269** ✓ | 0.089 | 0.728 | 3.000 |
   | vnoise_nv_rthz (%) | 1.529 | 1.005 | **1.005** ✓ | 0.626 | 1.668 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 7 | 19.3 | 0.0566 | 0.62 | 6.26 | 1 | 3 | 1.2 | 3 | 0.209 | 0.309 | 155 | 1.18 | pm_deg | +6.558 deg |
   | 2 | 16 | 0.0215 | 2.27 | 4.98 | 1.5 | 4 | 1.2 | 2.5 | 0.366 | 0.519 | 109 | 0.49 | pm_deg | +4.252 deg |
   | 14 | 18.7 | 0.0998 | 0.609 | 4.62 | 1.5 | 3 | 2 | 4 | 0.17 | 0.314 | 87.8 | 1.62 | gbw_mhz | -10.259 % |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 2. Of 90 candidates, 90 were realisable; rejected — none.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 4.382 | 0.142 | **0.142** ✓ | 0.003 | 0.342 | 0.500 |
   | gbw_mhz (%) | 11.702 | 7.938 | **5.027** ✗ | -0.598 | 6.538 | 3.000 |
   | pm_deg (deg) | 3.998 | 3.188 | **2.280** ✗ | -0.050 | 5.176 | 1.000 |
   | isup_ua (%) | 1.356 | 0.427 | **0.338** ✓ | 0.056 | 0.583 | 3.000 |
   | power_uw (%) | 1.356 | 0.427 | **0.338** ✓ | 0.056 | 0.583 | 3.000 |
   | vnoise_nv_rthz (%) | 1.410 | 1.264 | **0.634** ✓ | 0.183 | 0.944 | 5.000 |

4. **Refit tier 2** on all 31 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 6 | 17.4 | 0.0604 | 0.793 | 3.81 | 1.5 | 5 | 1.5 | 4 | 0.333 | 0.436 | 91.2 | 0.672 | pm_deg | +5.176 deg |
   | 12 | 19.8 | 0.0562 | 1.24 | 4.22 | 1 | 5 | 1.5 | 3 | 0.278 | 0.429 | 123 | 0.64 | pm_deg | +4.139 deg |
   | 23 | 20.4 | 0.0329 | 0.994 | 3.08 | 1.5 | 3 | 2 | 7 | 0.24 | 0.741 | 97.8 | 0.836 | pm_deg | -3.573 deg |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 3. Of 90 candidates, 90 were realisable; rejected — none.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 4.946 | 0.114 | **0.114** ✓ | -0.051 | 0.156 | 0.500 |
   | gbw_mhz (%) | 27.961 | 6.724 | **4.769** ✗ | 0.064 | 7.323 | 3.000 |
   | pm_deg (deg) | 5.770 | 3.831 | **2.808** ✗ | 0.687 | 7.737 | 1.000 |
   | isup_ua (%) | 2.707 | 0.670 | **0.529** ✓ | 0.299 | 0.649 | 3.000 |
   | power_uw (%) | 2.707 | 0.670 | **0.529** ✓ | 0.299 | 0.649 | 3.000 |
   | vnoise_nv_rthz (%) | 1.335 | 1.339 | **0.535** ✓ | 0.106 | 0.706 | 5.000 |

4. **Refit tier 2** on all 31 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 4 | 19.1 | 0.0394 | 1.14 | 4.11 | 1.2 | 5 | 2 | 4 | 0.305 | 0.593 | 90.3 | 1.05 | pm_deg | +7.737 deg |
   | 17 | 19.3 | 0.0416 | 1.12 | 4.25 | 1.2 | 4 | 1.5 | 4 | 0.314 | 0.516 | 91.6 | 0.89 | pm_deg | +4.331 deg |
   | 1 | 18.1 | 0.0481 | 1.3 | 3.73 | 1 | 4 | 1.5 | 3 | 0.324 | 0.451 | 107 | 0.768 | pm_deg | +3.130 deg |

![Pass 4: error distributions](plots/pass-4.png)

### Pass 5

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 4. Of 90 candidates, 90 were realisable; rejected — none.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 4.490 | 0.121 | **0.109** ✓ | 0.010 | 0.140 | 0.500 |
   | gbw_mhz (%) | 26.314 | 7.122 | **5.255** ✗ | 0.600 | 8.132 | 3.000 |
   | pm_deg (deg) | 9.791 | 4.551 | **2.793** ✗ | 0.259 | 5.053 | 1.000 |
   | isup_ua (%) | 2.577 | 0.621 | **0.369** ✓ | -0.085 | 0.425 | 3.000 |
   | power_uw (%) | 2.577 | 0.621 | **0.368** ✓ | -0.085 | 0.425 | 3.000 |
   | vnoise_nv_rthz (%) | 1.446 | 1.322 | **0.419** ✓ | -0.024 | 0.630 | 5.000 |

4. **Refit tier 2** on all 58 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 7 | 18.4 | 0.0464 | 1.25 | 3.56 | 1 | 3 | 1.2 | 4 | 0.271 | 0.418 | 108 | 0.868 | pm_deg | +5.053 deg |
   | 19 | 17.9 | 0.0513 | 1.07 | 3.81 | 1.2 | 4 | 2 | 4 | 0.295 | 0.428 | 108 | 0.787 | pm_deg | +3.754 deg |
   | 18 | 18.9 | 0.0467 | 1.21 | 4.09 | 1.2 | 3 | 2 | 4 | 0.376 | 0.531 | 79.3 | 0.808 | pm_deg | +2.804 deg |

![Pass 5: error distributions](plots/pass-5.png)

### Pass 6

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 5. Of 90 candidates, 90 were realisable; rejected — none.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 4.640 | 0.077 | **0.056** ✓ | 0.008 | 0.086 | 0.500 |
   | gbw_mhz (%) | 17.103 | 7.308 | **5.004** ✗ | 0.641 | 6.394 | 3.000 |
   | pm_deg (deg) | 6.027 | 2.817 | **1.904** ✗ | -0.427 | 3.624 | 1.000 |
   | isup_ua (%) | 1.990 | 0.714 | **0.399** ✓ | -0.070 | 0.648 | 3.000 |
   | power_uw (%) | 1.990 | 0.714 | **0.399** ✓ | -0.070 | 0.648 | 3.000 |
   | vnoise_nv_rthz (%) | 1.339 | 1.095 | **0.278** ✓ | -0.011 | 0.495 | 5.000 |

4. **Refit tier 2** on all 89 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `power_uw` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 27 | 18.7 | 0.0315 | 1 | 3.85 | 1 | 3 | 2 | 4 | 0.292 | 0.518 | 96.7 | 0.754 | pm_deg | +3.624 deg |
   | 24 | 19.4 | 0.0346 | 0.963 | 3.15 | 1.5 | 3 | 1.5 | 4 | 0.415 | 0.413 | 83.1 | 0.982 | pm_deg | -2.362 deg |
   | 9 | 19.2 | 0.0261 | 1.04 | 3.7 | 1.2 | 4 | 1.2 | 4 | 0.344 | 0.441 | 78.4 | 0.862 | gbw_mhz | -6.394 % |

![Pass 6: error distributions](plots/pass-6.png)

### Pass 7

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 6. Of 90 candidates, 90 were realisable; rejected — none.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 4.666 | 0.082 | **0.038** ✓ | -0.008 | 0.084 | 0.500 |
   | gbw_mhz (%) | 26.757 | 7.855 | **4.407** ✗ | -1.378 | 20.368 | 3.000 |
   | pm_deg (deg) | 12.994 | 4.773 | **2.451** ✗ | 0.519 | 11.780 | 1.000 |
   | isup_ua (%) | 2.176 | 0.776 | **0.139** ✓ | 0.027 | 0.212 | 3.000 |
   | power_uw (%) | 2.176 | 0.776 | **0.139** ✓ | 0.027 | 0.212 | 3.000 |
   | vnoise_nv_rthz (%) | 1.395 | 1.051 | **0.201** ✓ | -0.028 | 0.611 | 5.000 |

4. **Refit tier 2** on all 95 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` offset, `isup_ua` linear, `power_uw` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 9 | 19.2 | 0.0415 | 1.32 | 3.61 | 1.2 | 5 | 1.5 | 5 | 0.279 | 0.579 | 95.7 | 0.916 | pm_deg | +11.780 deg |
   | 16 | 18 | 0.0375 | 0.905 | 4.15 | 1 | 4 | 1.5 | 3 | 0.29 | 0.494 | 93.9 | 0.94 | pm_deg | +10.747 deg |
   | 29 | 19 | 0.0397 | 0.945 | 4.01 | 1.5 | 4 | 1.2 | 4 | 0.292 | 0.408 | 95 | 1.04 | pm_deg | +3.174 deg |

![Pass 7: error distributions](plots/pass-7.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | linear | 0.0211 | 0.043 | 0.608 | 15.851 | 270 |
| gbw_mhz (%) | linear | 0.0434 (ln) | 4.824 | 17.146 | 81.647 | 270 |
| pm_deg (deg) | offset | 2.3776 | -1.087 | 3.598 | 19.510 | 270 |
| isup_ua (%) | linear | 0.0007 (ln) | 0.144 | 1.960 | 4.301 | 270 |
| power_uw (%) | linear | 0.0007 (ln) | 0.144 | 1.963 | 4.300 | 270 |
| vnoise_nv_rthz (%) | linear | 0.0012 (ln) | -0.273 | 1.268 | 4.836 | 270 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | MMIRL.W | -0.16 | 0.082 | 0.038 | yes |
| gbw_mhz (%) | R_z | +0.51 | 7.855 | 4.407 | no |
| pm_deg (deg) | load.id_w | -0.36 | 4.773 | 2.451 | no |
| isup_ua (%) | bias.gm_id | -0.47 | 0.776 | 0.139 | yes |
| power_uw (%) | bias.gm_id | -0.47 | 0.776 | 0.139 | yes |
| vnoise_nv_rthz (%) | pair.gm_id | +0.53 | 1.051 | 0.201 | yes |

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
