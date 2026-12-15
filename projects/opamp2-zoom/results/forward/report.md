# Forward model — opamp2-zoom

Generated 2026-12-12 04:57 by `asz forward opamp2-zoom`. Topology `opamp2`; testbenches `diso_opamp_OP`, `diso_opamp_AC`, `diso_opamp_TRAN`, `diso_opamp_SWING`, `diso_opamp_RULES`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 8 passes.** Inside tolerance on fresh points: gain_db, isup_ua, power_uw, vos_mv. Still outside: gbw_mhz, pm_deg, cmrr_db — see [where the error is left](#7--where-the-error-is-left).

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
| bias | MB, MT, M7 | 3 – 25 | 0.15 – 8 |
| pair | M1, M2 | 3 – 25 | 0.15 – 8 |
| load | M3, M4 | 3 – 25 | 0.15 – 20 |
| stage2 | M6 | 3 – 25 | 0.15 – 20 |

- `I_B`: 1 – 1e+03 µA (IB's value)

- `K_tail`: 0.1 – 10 (the width ratio MT/MB)

- `K_2`: 0.1 – 10 (the width ratio M7/MB)

- `R_z`: 1 – 1e+03 kΩ (RZ's resistance)

- `C_c`: 0.1 – 10 pF (CC's capacitance)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### Zoom — the region the specs point to

After each pass the project's specs were searched on the surrogate so far, over the whole declared space (no SPICE), and the next pass drew only inside a trust region: a box centred on the best design, 25% of each range to either side after the first pass, shrinking by 0.6 per pass down to 5%.

| after pass | designs searched | meet every spec | best objective | of them in the region | region / declared range (mean) | search [s] |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 5366 | 0 | none feasible | 0 | 45% | 1357 |
| 1 | 5396 | 0 | none feasible | 0 | 29% | 430 |
| 2 | 5396 | 4 | power_uw 103.1 | 1 | 19% | 910 |
| 3 | 5396 | 16 | power_uw 85.29 | 2 | 12% | 373 |
| 4 | 5396 | 98 | power_uw 61.91 | 2 | 11% | 364 |
| 5 | 5396 | 271 | power_uw 47.25 | 3 | 11% | 359 |
| 6 | 5396 | 308 | power_uw 44.89 | 1 | 11% | 332 |

The last pass drew in, and the inverse flow searches: bias.gm_id 6.98–9.18 S/A, pair.gm_id 13.3–15.5 S/A, load.gm_id 9.99–12.2 S/A, stage2.gm_id 11.7–13.9 S/A, bias.L 0.7–0.9 µm, pair.L 0.18–0.2 µm, load.L 0.5–0.9 µm, stage2.L 0.2–0.6 µm, I_B 2.63–5.25 µA, K_tail 1.46–2.31, K_2 3.09–4.9, R_z 51.4–103 kΩ, C_c 0.122–0.193 pF.

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| MB | 1 × 1 of 4 | 2 × 1 (1–40 × 1–4) | 5.66 (0.703–19.7) | 4.87 × 5.66 |
| MT | 1 × 1 of 8 | 4 × 1 (1–28 × 1–7) | 5.32 (0.549–22) | 9.63 × 7.75 |
| M7 | 1 × 1 of 16 | 5 × 1 (1–33 × 1–5) | 5.46 (0.456–25.3) | 9.96 × 7.52 |
| M1 | 1 × 1 of 10 | 2 × 1 (1–48 × 1–3) | 1.7 (0.429–19.4) | 1.27 × 1.7 |
| M2 | 1 × 1 of 10 | 2 × 1 (1–48 × 1–3) | 1.7 (0.429–19.4) | 1.27 × 1.7 |
| M3 | 1 × 1 of 4 | 1 × 1 (1–38 × 1–5) | 3.42 (0.421–19.8) | 4.58 × 3.42 |
| M4 | 1 × 1 of 4 | 1 × 1 (1–38 × 1–5) | 3.42 (0.421–19.8) | 4.58 × 3.42 |
| M6 | 1 × 1 of 20 | 2 × 1 (1–26 × 1–7) | 1.67 (0.54–20) | 1.67 × 1.67 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

> The drawn sizes are **outside the model's valid region** (MT not saturated): the comparison below is shown for completeness, not as a measure of the model. The passes are the measure.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| gain_db | 72.9 | 73.01 | -0.107 dB |
| gbw_mhz | 29.76 | 29.96 | -0.649 % |
| pm_deg | 74.29 | 73.21 | +1.080 deg |
| cmrr_db | 50.68 | 50.92 | -0.244 dB |
| isup_ua | 57.99 | 58.06 | -0.114 % |
| power_uw | 104.4 | 104.5 | -0.114 % |
| vos_mv | -0.02279 | -0.02635 | +0.004 mV |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MB | 10.000 µA | 10.000 µA | 9.64 | 9.58 | 1.1404 | 1.1393 | 1.1404 | 1.1381 |
| MT | 12.936 µA | 13.000 µA | 8.07 | 8.18 | 1.1404 | 1.1397 | 0.1115 | 0.1102 |
| M7 | 35.054 µA | 35.057 µA | 10.15 | 10.22 | 1.1404 | 1.1394 | 1.1800 | 1.1781 |
| M1 | 6.469 µA | 6.501 µA | 14.49 | 14.62 | 1.0685 | 1.0681 | 1.0110 | 1.0100 |
| M2 | 6.467 µA | 6.499 µA | 14.50 | 14.62 | 1.0685 | 1.0681 | 1.0124 | 1.0116 |
| M3 | 6.469 µA | 6.501 µA | 17.43 | 17.36 | 0.6775 | 0.6776 | 0.6775 | 0.6774 |
| M4 | 6.467 µA | 6.499 µA | 17.43 | 17.36 | 0.6775 | 0.6776 | 0.6761 | 0.6758 |
| M6 | 35.054 µA | 35.057 µA | 17.10 | 17.39 | 0.6761 | 0.6760 | 0.6200 | 0.6195 |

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

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | cmrr_db (dB) | isup_ua (%) | power_uw (%) | vos_mv (mV) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.801** ✗<br><sub>tables 3.527 · widths 0.801</sub> | **22.964** ✗<br><sub>tables 34.316 · widths 22.964</sub> | **36.748** ✗<br><sub>tables 35.050 · widths 36.748</sub> | **2.861** ✗<br><sub>tables 14.376 · widths 2.861</sub> | **0.163**<br><sub>tables 3.291 · widths 0.163</sub> | **0.163**<br><sub>tables 3.291 · widths 0.163</sub> | **0.278** ✗<br><sub>tables 2.734 · widths 0.278</sub> |
| 1 | 30 | **0.222**<br><sub>tables 2.986 · widths 0.222</sub> | **16.235** ✗<br><sub>tables 21.568 · widths 16.235</sub> | **14.400** ✗<br><sub>tables 8.742 · widths 14.537</sub> | **1.624** ✗<br><sub>tables 14.235 · widths 1.624</sub> | **0.324**<br><sub>tables 7.333 · widths 0.324</sub> | **0.324**<br><sub>tables 7.333 · widths 0.324</sub> | **0.239** ✗<br><sub>tables 2.555 · widths 0.239</sub> |
| 2 | 30 | **1.081** ✗<br><sub>tables 3.924 · widths 1.081</sub> | **15.150** ✗<br><sub>tables 22.414 · widths 22.101</sub> | **8.914** ✗<br><sub>tables 11.668 · widths 12.212</sub> | **1.815** ✗<br><sub>tables 10.888 · widths 1.815</sub> | **0.138**<br><sub>tables 3.184 · widths 0.138</sub> | **0.138**<br><sub>tables 3.184 · widths 0.138</sub> | **0.205** ✗<br><sub>tables 1.688 · widths 0.205</sub> |
| 3 | 30 | **0.958** ✗<br><sub>tables 3.217 · widths 1.189</sub> | **10.501** ✗<br><sub>tables 12.542 · widths 11.533</sub> | **4.357** ✗<br><sub>tables 9.456 · widths 9.664</sub> | **10.306** ✗<br><sub>tables 16.458 · widths 10.306</sub> | **0.068**<br><sub>tables 2.900 · widths 0.068</sub> | **0.068**<br><sub>tables 2.900 · widths 0.068</sub> | **0.103**<br><sub>tables 1.437 · widths 0.103</sub> |
| 4 | 30 | **0.311**<br><sub>tables 3.493 · widths 0.110</sub> | **7.462** ✗<br><sub>tables 17.064 · widths 11.530</sub> | **4.146** ✗<br><sub>tables 5.837 · widths 9.235</sub> | **1.828** ✗<br><sub>tables 10.914 · widths 1.828</sub> | **0.185**<br><sub>tables 5.219 · widths 0.185</sub> | **0.185**<br><sub>tables 5.219 · widths 0.185</sub> | **0.091**<br><sub>tables 2.025 · widths 0.091</sub> |
| 5 | 30 | **0.137**<br><sub>tables 2.080 · widths 0.081</sub> | **4.376** ✗<br><sub>tables 13.554 · widths 4.439</sub> | **4.970** ✗<br><sub>tables 4.653 · widths 4.950</sub> | **2.171** ✗<br><sub>tables 18.240 · widths 2.576</sub> | **0.172**<br><sub>tables 7.802 · widths 0.172</sub> | **0.172**<br><sub>tables 7.802 · widths 0.172</sub> | **0.075**<br><sub>tables 1.167 · widths 0.075</sub> |
| 6 | 30 | **0.071**<br><sub>tables 3.343 · widths 0.071</sub> | **4.778** ✗<br><sub>tables 16.249 · widths 7.110</sub> | **6.565** ✗<br><sub>tables 6.471 · widths 9.837</sub> | **1.115** ✗<br><sub>tables 4.105 · widths 0.699</sub> | **0.126**<br><sub>tables 7.091 · widths 0.158</sub> | **0.126**<br><sub>tables 7.091 · widths 0.158</sub> | **0.122**<br><sub>tables 2.157 · widths 0.122</sub> |
| 7 | 30 | **0.158**<br><sub>tables 1.967 · widths 0.113</sub> | **3.549** ✗<br><sub>tables 22.632 · widths 7.114</sub> | **4.613** ✗<br><sub>tables 8.081 · widths 9.842</sub> | **1.354** ✗<br><sub>tables 9.123 · widths 1.623</sub> | **0.101**<br><sub>tables 5.568 · widths 0.124</sub> | **0.101**<br><sub>tables 5.568 · widths 0.124</sub> | **0.124**<br><sub>tables 0.827 · widths 0.085</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 1.000 | 3.000 | 3.000 | 0.200 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 5040 candidates, 60 were realisable; rejected — width out of range: 4056, MT not saturated: 315, pair gm/ID above its peak at this L: 205, no DC solution on a testbench: 157, bias gm/ID above its peak at this L: 81, no DC solution: KCL x1.xdut.TAIL: 66, no DC solution: KCL OUT: 54, no DC solution: KCL VDD: 23, no DC solution: pair gm/ID: 12, no DC solution: load gm/ID: 7, no DC solution: KCL x1.xdut.NB: 1, no DC solution: KCL x1.xdut.N2: 1, M6 not saturated: 1, load gm/ID above its peak at this L: 1.
2. **Simulate.** 60 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 3.527 | 0.801 | **0.801** ✗ | 0.017 | 3.000 | 0.500 |
   | gbw_mhz (%) | 34.316 | 22.964 | **22.964** ✗ | -2.148 | 108.572 | 3.000 |
   | pm_deg (deg) | 35.050 | 36.748 | **36.748** ✗ | 15.333 | 106.590 | 1.000 |
   | cmrr_db (dB) | 14.376 | 2.861 | **2.861** ✗ | -0.354 | 29.297 | 1.000 |
   | isup_ua (%) | 3.291 | 0.163 | **0.163** ✓ | 0.035 | 1.001 | 3.000 |
   | power_uw (%) | 3.291 | 0.163 | **0.163** ✓ | 0.035 | 1.002 | 3.000 |
   | vos_mv (mV) | 2.734 | 0.278 | **0.278** ✗ | 0.058 | 2.884 | 0.200 |

4. **Refit tier 2** on all 60 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` none, `pm_deg` offset, `cmrr_db` none, `isup_ua` none, `power_uw` none, `vos_mv` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | bias.L | pair.L | load.L | stage2.L | I_B | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 28 | 16.7 | 19.2 | 20.4 | 19.9 | 4.8 | 4.8 | 5 | 0.5 | 1.23 | 0.382 | 0.533 | 118 | 0.116 | pm_deg | +106.590 deg |
   | 36 | 11.3 | 16 | 22 | 20.5 | 0.9 | 0.19 | 1 | 13.1 | 53.6 | 3.87 | 0.167 | 59.4 | 3.8 | pm_deg | +104.825 deg |
   | 33 | 11.1 | 15.2 | 10.9 | 17.2 | 3 | 0.2 | 0.3 | 20 | 24 | 6.73 | 1.81 | 4.51 | 0.564 | pm_deg | +81.468 deg |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 0. Of 180 candidates, 30 were realisable; rejected — width out of range: 104, no DC solution on a testbench: 18, MT not saturated: 16, no DC solution: KCL VDD: 4, no DC solution: KCL OUT: 3, no DC solution: KCL x1.xdut.TAIL: 3, bias gm/ID above its peak at this L: 1, no DC solution: pair gm/ID: 1.
2. **Simulate.** 30 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 2.986 | 0.222 | **0.222** ✓ | 0.050 | 1.120 | 0.500 |
   | gbw_mhz (%) | 21.568 | 16.235 | **16.235** ✗ | 6.493 | 48.612 | 3.000 |
   | pm_deg (deg) | 8.742 | 14.537 | **14.400** ✗ | -8.508 | 14.685 | 1.000 |
   | cmrr_db (dB) | 14.235 | 1.624 | **1.624** ✗ | -0.353 | 3.684 | 1.000 |
   | isup_ua (%) | 7.333 | 0.324 | **0.324** ✓ | 0.003 | 0.537 | 3.000 |
   | power_uw (%) | 7.333 | 0.324 | **0.324** ✓ | 0.003 | 0.536 | 3.000 |
   | vos_mv (mV) | 2.555 | 0.239 | **0.239** ✗ | -0.051 | 0.404 | 0.200 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` offset, `pm_deg` offset, `cmrr_db` none, `isup_ua` none, `power_uw` none, `vos_mv` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | bias.L | pair.L | load.L | stage2.L | I_B | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 10 | 15.2 | 8.33 | 13.2 | 14.5 | 4.8 | 0.17 | 0.7 | 0.3 | 5.84 | 5.06 | 2.57 | 350 | 0.132 | gbw_mhz | +48.612 % |
   | 16 | 13.4 | 12 | 15.2 | 21.7 | 4.8 | 0.2 | 2 | 0.7 | 1.3 | 2.56 | 8.33 | 38.2 | 0.223 | pm_deg | -14.685 deg |
   | 2 | 14.5 | 10.8 | 11.7 | 14.4 | 8 | 0.2 | 1 | 0.3 | 2.69 | 3.92 | 9.69 | 23.1 | 0.439 | pm_deg | -14.573 deg |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 1. Of 180 candidates, 54 were realisable; rejected — no DC solution on a testbench: 57, width out of range: 38, MT not saturated: 31.
2. **Simulate.** 30 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 3.924 | 1.081 | **1.081** ✗ | 0.231 | 1.744 | 0.500 |
   | gbw_mhz (%) | 22.414 | 22.101 | **15.150** ✗ | 4.779 | 51.331 | 3.000 |
   | pm_deg (deg) | 11.668 | 12.212 | **8.914** ✗ | -1.517 | 16.009 | 1.000 |
   | cmrr_db (dB) | 10.888 | 1.815 | **1.815** ✗ | -0.255 | 2.834 | 1.000 |
   | isup_ua (%) | 3.184 | 0.138 | **0.138** ✓ | 0.005 | 0.231 | 3.000 |
   | power_uw (%) | 3.184 | 0.138 | **0.138** ✓ | 0.005 | 0.231 | 3.000 |
   | vos_mv (mV) | 1.688 | 0.205 | **0.205** ✗ | -0.015 | 0.327 | 0.200 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `cmrr_db` none, `isup_ua` none, `power_uw` none, `vos_mv` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | bias.L | pair.L | load.L | stage2.L | I_B | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 22 | 14.4 | 12.9 | 7.75 | 9.88 | 0.9 | 0.17 | 20 | 0.8 | 6.42 | 5.71 | 5 | 16.7 | 1.15 | gbw_mhz | +51.331 % |
   | 4 | 11 | 11.7 | 8.58 | 13.8 | 1 | 0.17 | 20 | 0.3 | 9.14 | 5.68 | 2.25 | 42.3 | 0.357 | pm_deg | -10.906 deg |
   | 17 | 13.5 | 15 | 3.53 | 9.13 | 8 | 0.2 | 20 | 0.3 | 6.54 | 5.52 | 6.1 | 41.5 | 0.318 | pm_deg | +10.386 deg |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 2. Of 90 candidates, 46 were realisable; rejected — width out of range: 40, no DC solution on a testbench: 4.
2. **Simulate.** 30 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 3.217 | 1.189 | **0.958** ✗ | 0.062 | 1.219 | 0.500 |
   | gbw_mhz (%) | 12.542 | 11.533 | **10.501** ✗ | -5.750 | 11.071 | 3.000 |
   | pm_deg (deg) | 9.456 | 9.664 | **4.357** ✗ | 2.100 | 9.712 | 1.000 |
   | cmrr_db (dB) | 16.458 | 10.306 | **10.306** ✗ | 3.718 | 52.020 | 1.000 |
   | isup_ua (%) | 2.900 | 0.068 | **0.068** ✓ | -0.007 | 0.160 | 3.000 |
   | power_uw (%) | 2.900 | 0.068 | **0.068** ✓ | -0.007 | 0.160 | 3.000 |
   | vos_mv (mV) | 1.437 | 0.103 | **0.103** ✓ | -0.014 | 0.160 | 0.200 |

4. **Refit tier 2** on all 31 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `cmrr_db` none, `isup_ua` none, `power_uw` none, `vos_mv` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | bias.L | pair.L | load.L | stage2.L | I_B | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 8 | 11.4 | 14.4 | 6.82 | 8.21 | 8 | 0.2 | 8 | 0.5 | 8.84 | 2.98 | 4.37 | 34.3 | 0.268 | cmrr_db | +52.020 dB |
   | 17 | 11.8 | 14.5 | 7.57 | 8.93 | 8 | 0.2 | 8 | 0.6 | 3.76 | 3.73 | 4.92 | 32.9 | 0.297 | cmrr_db | +31.174 dB |
   | 5 | 12.7 | 14.7 | 6.51 | 8.84 | 4.8 | 0.2 | 10 | 0.4 | 3.57 | 4.32 | 3.49 | 25.2 | 0.377 | cmrr_db | +15.496 dB |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 3. Of 90 candidates, 33 were realisable; rejected — width out of range: 49, MT not saturated: 8.
2. **Simulate.** 30 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 3.493 | 0.110 | **0.311** ✓ | -0.268 | 0.329 | 0.500 |
   | gbw_mhz (%) | 17.064 | 11.530 | **7.462** ✗ | 1.200 | 14.983 | 3.000 |
   | pm_deg (deg) | 5.837 | 9.235 | **4.146** ✗ | -0.907 | 5.075 | 1.000 |
   | cmrr_db (dB) | 10.914 | 1.828 | **1.828** ✗ | -0.721 | 2.470 | 1.000 |
   | isup_ua (%) | 5.219 | 0.185 | **0.185** ✓ | -0.029 | 0.260 | 3.000 |
   | power_uw (%) | 5.219 | 0.185 | **0.185** ✓ | -0.029 | 0.260 | 3.000 |
   | vos_mv (mV) | 2.025 | 0.091 | **0.091** ✓ | 0.003 | 0.146 | 0.200 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `cmrr_db` offset, `isup_ua` none, `power_uw` none, `vos_mv` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | bias.L | pair.L | load.L | stage2.L | I_B | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 14 | 9.54 | 12.3 | 6.77 | 9.1 | 3 | 0.18 | 4 | 0.4 | 6.76 | 2.56 | 2.69 | 26.3 | 0.257 | pm_deg | -5.075 deg |
   | 17 | 10.1 | 10.9 | 7.68 | 9.9 | 2 | 0.18 | 8 | 0.6 | 9.65 | 2.65 | 3.76 | 37.9 | 0.214 | gbw_mhz | +14.983 % |
   | 26 | 9.42 | 11.8 | 8.86 | 11.2 | 3 | 0.19 | 8 | 0.5 | 7.1 | 2.23 | 3.66 | 49.6 | 0.218 | gbw_mhz | +14.503 % |

![Pass 4: error distributions](plots/pass-4.png)

### Pass 5

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 4. Of 90 candidates, 61 were realisable; rejected — width out of range: 26, MT not saturated: 3.
2. **Simulate.** 30 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 2.080 | 0.081 | **0.137** ✓ | -0.086 | 0.380 | 0.500 |
   | gbw_mhz (%) | 13.554 | 4.439 | **4.376** ✗ | -2.557 | 5.507 | 3.000 |
   | pm_deg (deg) | 4.653 | 4.950 | **4.970** ✗ | -3.400 | 5.499 | 1.000 |
   | cmrr_db (dB) | 18.240 | 2.576 | **2.171** ✗ | -0.342 | 10.416 | 1.000 |
   | isup_ua (%) | 7.802 | 0.172 | **0.172** ✓ | -0.051 | 0.338 | 3.000 |
   | power_uw (%) | 7.802 | 0.172 | **0.172** ✓ | -0.051 | 0.338 | 3.000 |
   | vos_mv (mV) | 1.167 | 0.075 | **0.075** ✓ | -0.003 | 0.175 | 0.200 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` offset, `pm_deg` offset, `cmrr_db` offset, `isup_ua` offset, `power_uw` offset, `vos_mv` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | bias.L | pair.L | load.L | stage2.L | I_B | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 3 | 9.93 | 14.1 | 9.52 | 10.3 | 1 | 0.19 | 2 | 0.3 | 4.51 | 1.63 | 2.82 | 46.7 | 0.18 | cmrr_db | -10.416 dB |
   | 13 | 8.59 | 13.7 | 10.2 | 10.9 | 2 | 0.19 | 0.9 | 0.6 | 4.41 | 1.94 | 3.04 | 30.4 | 0.203 | pm_deg | -5.499 deg |
   | 2 | 8.25 | 14.5 | 8.61 | 12 | 2 | 0.18 | 1 | 0.3 | 5.03 | 2.15 | 2.39 | 29 | 0.249 | pm_deg | -5.254 deg |

![Pass 5: error distributions](plots/pass-5.png)

### Pass 6

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 5. Of 90 candidates, 65 were realisable; rejected — width out of range: 14, MT not saturated: 11.
2. **Simulate.** 30 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 3.343 | 0.071 | **0.071** ✓ | 0.045 | 0.100 | 0.500 |
   | gbw_mhz (%) | 16.249 | 7.110 | **4.778** ✗ | 1.624 | 6.542 | 3.000 |
   | pm_deg (deg) | 6.471 | 9.837 | **6.565** ✗ | 3.381 | 11.124 | 1.000 |
   | cmrr_db (dB) | 4.105 | 0.699 | **1.115** ✗ | 0.794 | 1.276 | 1.000 |
   | isup_ua (%) | 7.091 | 0.158 | **0.126** ✓ | -0.014 | 0.203 | 3.000 |
   | power_uw (%) | 7.091 | 0.158 | **0.126** ✓ | -0.014 | 0.203 | 3.000 |
   | vos_mv (mV) | 2.157 | 0.122 | **0.122** ✓ | 0.042 | 0.203 | 0.200 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `cmrr_db` offset, `isup_ua` offset, `power_uw` offset, `vos_mv` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | bias.L | pair.L | load.L | stage2.L | I_B | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 25 | 7.94 | 12.3 | 8.77 | 9.98 | 0.8 | 0.17 | 3 | 0.6 | 5.14 | 3.54 | 2.88 | 129 | 0.214 | pm_deg | +11.124 deg |
   | 8 | 7.53 | 12.5 | 9.7 | 10.7 | 0.8 | 0.17 | 3 | 0.8 | 4.24 | 3.81 | 3.96 | 122 | 0.298 | pm_deg | +7.499 deg |
   | 19 | 8.64 | 12.9 | 9.51 | 10.4 | 0.7 | 0.17 | 2 | 0.4 | 4.35 | 3.17 | 3.13 | 104 | 0.308 | pm_deg | +6.856 deg |

![Pass 6: error distributions](plots/pass-6.png)

### Pass 7

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 6. Of 90 candidates, 35 were realisable; rejected — width out of range: 52, MT not saturated: 3.
2. **Simulate.** 30 points × 2 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.967 | 0.113 | **0.158** ✓ | -0.078 | 0.238 | 0.500 |
   | gbw_mhz (%) | 22.632 | 7.114 | **3.549** ✗ | -0.144 | 8.539 | 3.000 |
   | pm_deg (deg) | 8.081 | 9.842 | **4.613** ✗ | -0.462 | 4.804 | 1.000 |
   | cmrr_db (dB) | 9.123 | 1.623 | **1.354** ✗ | -0.330 | 3.014 | 1.000 |
   | isup_ua (%) | 5.568 | 0.124 | **0.101** ✓ | 0.023 | 0.162 | 3.000 |
   | power_uw (%) | 5.568 | 0.124 | **0.101** ✓ | 0.023 | 0.162 | 3.000 |
   | vos_mv (mV) | 0.827 | 0.085 | **0.124** ✓ | -0.047 | 0.236 | 0.200 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `cmrr_db` offset, `isup_ua` offset, `power_uw` offset, `vos_mv` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | bias.L | pair.L | load.L | stage2.L | I_B | K_tail | K_2 | R_z | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 12 | 8.43 | 14.6 | 11.5 | 11.8 | 0.8 | 0.18 | 0.6 | 0.3 | 4.12 | 2.21 | 4.34 | 95.4 | 0.159 | pm_deg | +4.804 deg |
   | 18 | 9.16 | 13.9 | 11 | 11.9 | 0.7 | 0.19 | 0.7 | 0.3 | 5.1 | 1.64 | 4.74 | 93.9 | 0.15 | pm_deg | +4.775 deg |
   | 20 | 8.76 | 13.7 | 10.7 | 13.8 | 0.8 | 0.19 | 0.6 | 0.6 | 2.78 | 2.06 | 3.86 | 53.6 | 0.152 | pm_deg | -4.635 deg |

![Pass 7: error distributions](plots/pass-7.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | offset | 0.0697 | 0.109 | 0.312 | 3.034 | 270 |
| gbw_mhz (%) | offset | 0.0254 (ln) | -0.092 | 11.798 | 101.155 | 270 |
| pm_deg (deg) | offset | 2.7838 | 1.919 | 8.126 | 100.399 | 270 |
| cmrr_db (dB) | offset | 0.8883 | 0.571 | 2.078 | 52.619 | 270 |
| isup_ua (%) | offset | 0.0007 (ln) | 0.029 | 0.143 | 1.043 | 270 |
| power_uw (%) | offset | 0.0007 (ln) | 0.029 | 0.143 | 1.043 | 270 |
| vos_mv (mV) | none | 0.0597 | 0.008 | 0.176 | 2.884 | 270 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | bias.L | +0.48 | 0.113 | 0.158 | yes |
| gbw_mhz (%) | stage2.L | -0.44 | 7.114 | 3.549 | no |
| pm_deg (deg) | stage2.L | +0.44 | 9.842 | 4.613 | no |
| cmrr_db (dB) | bias.L | +0.18 | 1.623 | 1.354 | no |
| isup_ua (%) | MB.W | +0.45 | 0.124 | 0.101 | yes |
| power_uw (%) | MB.W | +0.45 | 0.124 | 0.101 | yes |
| vos_mv (mV) | load.gm_id | +0.22 | 0.085 | 0.124 | yes |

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
