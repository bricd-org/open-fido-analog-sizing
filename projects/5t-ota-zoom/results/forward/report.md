# Forward model — 5t-ota-zoom

Generated 2026-12-07 18:37 by `asz forward 5t-ota-zoom`. Topology `ota_5t`; testbenches `diso_amp_AC`, `diso_amp_OP`, `diso_amp_NOISE`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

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
| 0 | 3764 | 462 | power_uw 20.8 | 112 | 49% | 135 |
| 1 | 3764 | 711 | power_uw 20.44 | 24 | 30% | 135 |
| 2 | 3764 | 620 | power_uw 20.44 | 0 | 18% | 140 |

The last pass drew in, and the inverse flow searches: pair.gm_id 22–25 S/A, load.gm_id 9.48–13.4 S/A, tail.gm_id 18.4–22.4 S/A, pair.L 0.2–0.6 µm, load.L 0.35–0.7 µm, tail.L 0.16–0.2 µm, I_tail 6.1–21.1 µA.

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| M3 | 1 × 1 of 4 | 2 × 1 (1–28 × 1–3) | 2.08 (0.442–19.9) | 2.07 × 2.08 |
| M4 | 1 × 1 of 4 | 2 × 1 (1–28 × 1–3) | 2.08 (0.442–19.9) | 2.07 × 2.08 |
| M1 | 1 × 1 of 4 | 6 × 1 (1–42 × 1–3) | 5.01 (0.995–19.7) | 5.02 × 5.01 |
| M2 | 1 × 1 of 4 | 6 × 1 (1–42 × 1–3) | 5.01 (0.995–19.7) | 5.02 × 5.01 |
| M5 | 1 × 1 of 4 | 4 × 1 (1–26 × 1–5) | 4.11 (0.851–19.9) | 4.13 × 4.11 |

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
| 0 | 40 | **0.456**<br><sub>tables 2.450 · widths 0.456</sub> | **36.231** ✗<br><sub>tables 33.886 · widths 36.231</sub> | **49.417** ✗<br><sub>tables 49.345 · widths 49.417</sub> | **0.452**<br><sub>tables 13.643 · widths 0.452</sub> | **0.001**<br><sub>tables 0.040 · widths 0.001</sub> | **6.021** ✗<br><sub>tables 6.521 · widths 6.021</sub> |
| 1 | 24 | **0.349**<br><sub>tables 1.068 · widths 0.349</sub> | **1.534**<br><sub>tables 7.665 · widths 1.534</sub> | **17.921** ✗<br><sub>tables 4.344 · widths 4.918</sub> | **0.372**<br><sub>tables 5.731 · widths 0.372</sub> | **0.001**<br><sub>tables 0.042 · widths 0.001</sub> | **3.905** ✗<br><sub>tables 6.481 · widths 5.527</sub> |
| 2 | 24 | **0.172**<br><sub>tables 1.352 · widths 0.153</sub> | **2.625**<br><sub>tables 14.976 · widths 2.228</sub> | **1.916** ✗<br><sub>tables 2.240 · widths 2.942</sub> | **2.189**<br><sub>tables 18.327 · widths 2.189</sub> | **0.002**<br><sub>tables 0.053 · widths 0.002</sub> | **2.484**<br><sub>tables 2.793 · widths 1.863</sub> |
| 3 | 24 | **0.054**<br><sub>tables 1.465 · widths 0.093</sub> | **2.025**<br><sub>tables 9.396 · widths 2.025</sub> | **0.862**<br><sub>tables 1.178 · widths 1.627</sub> | **2.203**<br><sub>tables 10.997 · widths 2.203</sub> | **0.002**<br><sub>tables 0.045 · widths 0.002</sub> | **1.602**<br><sub>tables 2.061 · widths 2.254</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 3.000 | 0.015 | 3.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 40 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 360 candidates, 53 were realisable; rejected — width out of range: 172, M5 not saturated: 63, no DC solution: KCL x1.xdut.net1: 36, no DC solution: I_tail: 17, load gm/ID above its peak at this L: 4, no DC solution: pair gm/ID: 3, no DC solution: branch vinp: 3, no DC solution: KCL x1.xdut.net3: 2, M1 not saturated: 2, no DC solution: KCL VDD: 2, no DC solution: KCL OUT: 2, M2 not saturated: 1.
2. **Simulate.** 40 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 2.450 | 0.456 | **0.456** ✓ | 0.003 | 2.822 | 0.500 |
   | gbw_mhz (%) | 33.886 | 36.231 | **36.231** ✗ | -8.457 | 97.872 | 3.000 |
   | pm_deg (deg) | 49.345 | 49.417 | **49.417** ✗ | 18.115 | 110.407 | 1.000 |
   | isup_ua (%) | 13.643 | 0.452 | **0.452** ✓ | -0.066 | 2.148 | 3.000 |
   | vout_v (V) | 0.040 | 0.001 | **0.001** ✓ | -0.000 | 0.004 | 0.015 |
   | vnoise_nv_rthz (%) | 6.521 | 6.021 | **6.021** ✗ | 1.634 | 21.702 | 3.000 |

4. **Refit tier 2** on all 40 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` none, `pm_deg` offset, `isup_ua` none, `vout_v` none, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 11 | 10.4 | 11.8 | 18 | 20 | 0.3 | 13.1 | 18.6 | pm_deg | +110.407 deg |
   | 9 | 18.1 | 7.56 | 10.6 | 13.1 | 1 | 4 | 8.81 | pm_deg | +94.981 deg |
   | 6 | 24.7 | 12.4 | 14.7 | 4.8 | 0.7 | 0.9 | 2.95 | pm_deg | +67.815 deg |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 24 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 0. Of 72 candidates, 27 were realisable; rejected — M5 not saturated: 33, width out of range: 12.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.068 | 0.349 | **0.349** ✓ | -0.112 | 0.443 | 0.500 |
   | gbw_mhz (%) | 7.665 | 1.534 | **1.534** ✓ | -0.401 | 2.229 | 3.000 |
   | pm_deg (deg) | 4.344 | 4.918 | **17.921** ✗ | -16.055 | 18.126 | 1.000 |
   | isup_ua (%) | 5.731 | 0.372 | **0.372** ✓ | 0.036 | 0.503 | 3.000 |
   | vout_v (V) | 0.042 | 0.001 | **0.001** ✓ | -0.000 | 0.003 | 0.015 |
   | vnoise_nv_rthz (%) | 6.481 | 5.527 | **3.905** ✗ | 0.704 | 6.489 | 3.000 |

4. **Refit tier 2** on all 25 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` none, `vout_v` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 5 | 21.4 | 14.2 | 10.4 | 0.2 | 0.35 | 5 | 3.21 | pm_deg | -18.126 deg |
   | 4 | 18.9 | 11.7 | 10.6 | 0.5 | 0.7 | 13.1 | 2.52 | pm_deg | -18.057 deg |
   | 11 | 21.9 | 10.1 | 12.6 | 0.3 | 0.7 | 4 | 9.16 | pm_deg | -17.925 deg |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 24 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 1. Of 72 candidates, 72 were realisable; rejected — none.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.352 | 0.153 | **0.172** ✓ | 0.080 | 0.197 | 0.500 |
   | gbw_mhz (%) | 14.976 | 2.228 | **2.625** ✓ | 0.557 | 8.699 | 3.000 |
   | pm_deg (deg) | 2.240 | 2.942 | **1.916** ✗ | -0.950 | 3.334 | 1.000 |
   | isup_ua (%) | 18.327 | 2.189 | **2.189** ✓ | 0.276 | 8.831 | 3.000 |
   | vout_v (V) | 0.053 | 0.002 | **0.002** ✓ | 0.000 | 0.008 | 0.015 |
   | vnoise_nv_rthz (%) | 2.793 | 1.863 | **2.484** ✓ | -1.651 | 3.097 | 3.000 |

4. **Refit tier 2** on all 24 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` none, `pm_deg` offset, `isup_ua` none, `vout_v` none, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 18 | 23.8 | 13.5 | 17.6 | 0.5 | 0.8 | 0.3 | 30.9 | pm_deg | +3.334 deg |
   | 17 | 21.9 | 12.4 | 23.1 | 0.2 | 0.35 | 0.16 | 8.27 | isup_ua | +8.831 % |
   | 2 | 21.1 | 12.1 | 20.8 | 0.3 | 0.4 | 0.16 | 5.16 | pm_deg | -1.938 deg |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 24 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 2. Of 72 candidates, 72 were realisable; rejected — none.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.465 | 0.093 | **0.054** ✓ | -0.001 | 0.063 | 0.500 |
   | gbw_mhz (%) | 9.396 | 2.025 | **2.025** ✓ | -0.993 | 3.246 | 3.000 |
   | pm_deg (deg) | 1.178 | 1.627 | **0.862** ✓ | -0.050 | 5.287 | 1.000 |
   | isup_ua (%) | 10.997 | 2.203 | **2.203** ✓ | -0.966 | 2.655 | 3.000 |
   | vout_v (V) | 0.045 | 0.002 | **0.002** ✓ | 0.001 | 0.002 | 0.015 |
   | vnoise_nv_rthz (%) | 2.061 | 2.254 | **1.602** ✓ | 0.225 | 2.259 | 3.000 |

4. **Refit tier 2** on all 25 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `isup_ua` offset, `vout_v` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 13 | 24.9 | 11.8 | 21.4 | 0.6 | 0.4 | 0.18 | 13.6 | pm_deg | +5.287 deg |
   | 11 | 22.8 | 12.6 | 21 | 0.2 | 0.4 | 0.18 | 7.37 | gbw_mhz | -3.246 % |
   | 0 | 23.7 | 11 | 21.6 | 0.3 | 0.5 | 0.18 | 8.84 | isup_ua | -2.655 % |

![Pass 3: error distributions](plots/pass-3.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | offset | 0.0331 | 0.003 | 0.270 | 2.868 | 112 |
| gbw_mhz (%) | offset | 0.0106 (ln) | -2.236 | 10.161 | 97.850 | 111 |
| pm_deg (deg) | offset | 1.2543 | 6.287 | 15.714 | 109.441 | 111 |
| isup_ua (%) | offset | 0.0105 (ln) | 0.848 | 1.511 | 9.934 | 112 |
| vout_v (V) | offset | 0.0010 | -0.001 | 0.002 | 0.009 | 112 |
| vnoise_nv_rthz (%) | offset | 0.0083 (ln) | 0.525 | 3.636 | 20.657 | 112 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | M3.W | +0.35 | 0.093 | 0.054 | yes |
| gbw_mhz (%) | pair.L | -0.52 | 2.025 | 2.025 | yes |
| pm_deg (deg) | pair.L | +0.64 | 1.627 | 0.862 | yes |
| isup_ua (%) | M5.W | +0.46 | 2.203 | 2.203 | yes |
| vout_v (V) | M5.W | -0.35 | 0.002 | 0.002 | yes |
| vnoise_nv_rthz (%) | M3.W | -0.41 | 2.254 | 1.602 | yes |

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
