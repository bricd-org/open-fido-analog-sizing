# Forward model — ldo-zoom

Generated 2026-12-14 21:42 by `asz forward ldo-zoom`. Topology `ldo`; testbenches `siso_ldo_OP`, `siso_ldo_REG`, `siso_ldo_LOOP`, `siso_ldo_PSRR`, `siso_ldo_DROPOUT`, `siso_ldo_TRAN`, `siso_ldo_RULES`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 8 passes.** Inside tolerance on fresh points: vout_v, iq_ua, load_reg_pct, line_reg_pct, eff_pct, psrr_l1_db, psrr_l2_db, psrr_l3_db. Still outside: pm_l1_deg, pm_l2_deg, pm_l3_deg — see [where the error is left](#7--where-the-error-is-left).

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
| pass | MP | 3 – 25 | 0.15 – 8 |

- `I_B`: 1 – 1e+03 µA (IB's value)

- `K_tail`: 0.1 – 10 (the width ratio MT/MB)

- `K_2`: 0.1 – 10 (the width ratio M7/MB)

- `R_z`: 1 – 1e+03 kΩ (RZ's resistance)

- `R_2`: 1 – 212 kΩ (R2's resistance)

- `C_c`: 0.1 – 10 pF (CC's capacitance)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### Zoom — the region the specs point to

After each pass the project's specs were searched on the surrogate so far, over the whole declared space (no SPICE), and the next pass drew only inside a trust region: a box centred on the best design, 25% of each range to either side after the first pass, shrinking by 0.6 per pass down to 5%.

| after pass | designs searched | meet every spec | best objective | of them in the region | region / declared range (mean) | search [s] |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 25332 | 0 | none feasible | 0 | 45% | 5803 |
| 1 | 25352 | 49 | iq_ua 37.63 | 15 | 29% | 2637 |
| 2 | 25352 | 277 | iq_ua 25.48 | 11 | 17% | 2296 |
| 3 | 25352 | 534 | iq_ua 24.1 | 1 | 10% | 2175 |
| 4 | 25352 | 443 | iq_ua 21.84 | 8 | 11% | 2188 |
| 5 | 25352 | 420 | iq_ua 19.75 | 24 | 11% | 2426 |
| 6 | 25352 | 376 | iq_ua 18.75 | 17 | 10% | 2432 |

The last pass drew in, and the inverse flow searches: bias.gm_id 12.4–14.6 S/A, pair.gm_id 14.8–17 S/A, load.gm_id 12.9–15.1 S/A, stage2.gm_id 12.8–15 S/A, pass.gm_id 9.21–11.4 S/A, bias.L 0.15–0.16 µm, pair.L 0.5–0.7 µm, load.L 0.4–0.8 µm, stage2.L 0.15–0.18 µm, pass.L 0.15–0.16 µm, I_B 1–2 µA, K_tail 3–4.76, K_2 2.69–4.27, R_z 172–344 kΩ, R_2 28.3–48.4 kΩ, C_c 5.91–9.36 pF.

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| MB | 1 × 1 of 4 | 1 × 1 (1–40 × 1–3) | 1.34 (0.491–19.7) | 0.745 × 1.34 |
| MT | 1 × 1 of 8 | 3 × 1 (1–58 × 1–4) | 1.29 (0.42–22) | 1.64 × 1.31 |
| M7 | 1 × 1 of 8 | 3 × 1 (1–62 × 1–3) | 1.31 (0.488–20.3) | 1.96 × 1.36 |
| M1 | 1 × 1 of 10 | 2 × 1 (1–30 × 1–3) | 1.98 (0.423–19.9) | 1.87 × 1.98 |
| M2 | 1 × 1 of 10 | 2 × 1 (1–30 × 1–3) | 1.98 (0.423–19.9) | 1.87 × 1.98 |
| M3 | 1 × 1 of 4 | 1 × 1 (1–30 × 1–5) | 0.995 (0.43–19.8) | 1.38 × 0.995 |
| M4 | 1 × 1 of 4 | 1 × 1 (1–30 × 1–5) | 0.995 (0.43–19.8) | 1.38 × 0.995 |
| M6 | 1 × 1 of 8 | 1 × 1 (1–20 × 1–5) | 0.943 (0.42–18.8) | 0.76 × 0.943 |
| MP | 1 × 1 of 200 | 26 × 1 (16–50 × 1–1) | 12.3 (7.44–20) | 12.2 × 12.3 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

> The drawn sizes are **outside the model's valid region** (MP not saturated): the comparison below is shown for completeness, not as a measure of the model. The passes are the measure.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| vout_v | 1.598 | 1.598 | +0.001 V |
| iq_ua | 47.16 | 47.16 | +0.008 % |
| load_reg_pct | 0.00513 | 0.005433 | -0.076 % |
| line_reg_pct | 0.02622 | 0.0263 | -0.019 % |
| eff_pct | 81.17 | 81.12 | +0.047  |
| pm_l1_deg | -152.2 | -152.4 | +0.192 deg |
| pm_l2_deg | -155.5 | -155.6 | +0.130 deg |
| pm_l3_deg | -157.2 | -157.3 | +0.115 deg |
| psrr_l1_db | 54.68 | 54.86 | -0.189 dB |
| psrr_l2_db | 54.48 | 54.66 | -0.178 dB |
| psrr_l3_db | 54.24 | 54.42 | -0.185 dB |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MB | 10.000 µA | 10.000 µA | 9.64 | 9.58 | 1.1404 | 1.1393 | 1.1404 | 1.1381 |
| MT | 16.690 µA | 16.686 µA | 10.07 | 10.14 | 1.1404 | 1.1395 | 0.3717 | 0.3701 |
| M7 | 17.782 µA | 17.782 µA | 10.05 | 10.12 | 1.1404 | 1.1394 | 0.9369 | 0.9348 |
| M1 | 8.347 µA | 8.345 µA | 13.87 | 13.95 | 1.1483 | 1.1476 | 0.7355 | 0.7347 |
| M2 | 8.343 µA | 8.341 µA | 13.88 | 13.95 | 1.1482 | 1.1476 | 0.7395 | 0.7383 |
| M3 | 8.347 µA | 8.345 µA | 16.43 | 16.40 | 0.6928 | 0.6923 | 0.6928 | 0.6920 |
| M4 | 8.343 µA | 8.341 µA | 16.43 | 16.40 | 0.6928 | 0.6923 | 0.6888 | 0.6884 |
| M6 | 17.782 µA | 17.782 µA | 16.20 | 16.49 | 0.6888 | 0.6886 | 0.8631 | 0.8626 |
| MP | 1002.688 µA | 1002.690 µA | 9.24 | 9.43 | 0.9369 | 0.9346 | 0.2015 | 0.1981 |
## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge. Every width is a finger's — ngspice bins a multi-finger transistor by W/nf — and the same transistor drawn as three fingers gives the share of Cdd and Css one diffusion strip carries, which a plan's shared strips save (JD, JS).

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor | JD strip share | JS strip share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nfet_01v8 | 22 × 23 × 3 × 7 × 3 | -44.5 … +88.0 | 0.27 … 3.97 | 0.81 … 1.05 | 0.83 … 1.80 | 0.86 … 1.73 | 0.01 … 0.54 | 0.01 … 0.46 |
| pfet_01v8 | 22 × 19 × 3 × 7 × 3 | -145.9 … +62.7 | 0.39 … 13.95 | 0.88 … 1.08 | 0.01 … 156.34 | 0.92 … 1.51 | 0.02 … 0.83 | 0.01 … 0.48 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | vout_v (V) | iq_ua (%) | load_reg_pct (%) | line_reg_pct (%) | eff_pct () | pm_l1_deg (deg) | pm_l2_deg (deg) | pm_l3_deg (deg) | psrr_l1_db (dB) | psrr_l2_db (dB) | psrr_l3_db (dB) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.003** ✗<br><sub>tables 0.006 · widths 0.003</sub> | **0.207**<br><sub>tables 1.543 · widths 0.207</sub> | **0.556**<br><sub>tables 1.392 · widths 0.556</sub> | **15.457** ✗<br><sub>tables 21.011 · widths 15.457</sub> | **0.130**<br><sub>tables 0.341 · widths 0.130</sub> | **10.695** ✗<br><sub>tables 13.785 · widths 10.695</sub> | **11.740** ✗<br><sub>tables 14.532 · widths 11.740</sub> | **12.594** ✗<br><sub>tables 14.943 · widths 12.594</sub> | **2.694** ✗<br><sub>tables 18.808 · widths 2.694</sub> | **2.683** ✗<br><sub>tables 19.403 · widths 2.683</sub> | **2.666** ✗<br><sub>tables 20.069 · widths 2.666</sub> |
| 1 | 30 | **0.001**<br><sub>tables 0.011 · widths 0.001</sub> | **0.150**<br><sub>tables 4.694 · widths 0.212</sub> | **1.386**<br><sub>tables 8.745 · widths 1.386</sub> | **16.496** ✗<br><sub>tables 24.788 · widths 16.496</sub> | **0.079**<br><sub>tables 0.914 · widths 0.081</sub> | **6.469** ✗<br><sub>tables 13.747 · widths 4.964</sub> | **7.127** ✗<br><sub>tables 14.143 · widths 4.580</sub> | **7.642** ✗<br><sub>tables 13.811 · widths 4.345</sub> | **1.642** ✗<br><sub>tables 5.504 · widths 1.642</sub> | **1.621** ✗<br><sub>tables 5.451 · widths 1.621</sub> | **1.598** ✗<br><sub>tables 5.343 · widths 1.598</sub> |
| 2 | 30 | **0.001**<br><sub>tables 0.005 · widths 0.001</sub> | **0.511**<br><sub>tables 5.834 · widths 0.625</sub> | **1.013**<br><sub>tables 5.359 · widths 1.013</sub> | **11.383** ✗<br><sub>tables 17.344 · widths 11.383</sub> | **0.042**<br><sub>tables 0.599 · widths 0.081</sub> | **1.472** ✗<br><sub>tables 10.335 · widths 1.472</sub> | **1.520** ✗<br><sub>tables 9.877 · widths 1.520</sub> | **1.700** ✗<br><sub>tables 9.518 · widths 1.700</sub> | **0.556**<br><sub>tables 5.761 · widths 0.556</sub> | **0.544**<br><sub>tables 6.036 · widths 0.544</sub> | **0.557**<br><sub>tables 6.185 · widths 0.557</sub> |
| 3 | 30 | **0.001**<br><sub>tables 0.004 · widths 0.001</sub> | **0.396**<br><sub>tables 4.844 · widths 0.508</sub> | **0.716**<br><sub>tables 5.547 · widths 0.716</sub> | **7.024** ✗<br><sub>tables 11.665 · widths 7.024</sub> | **0.048**<br><sub>tables 0.394 · widths 0.065</sub> | **1.940** ✗<br><sub>tables 12.855 · widths 1.940</sub> | **2.231** ✗<br><sub>tables 13.341 · widths 2.231</sub> | **2.392** ✗<br><sub>tables 13.504 · widths 2.392</sub> | **0.607**<br><sub>tables 2.680 · widths 0.607</sub> | **0.659**<br><sub>tables 2.572 · widths 0.659</sub> | **0.700**<br><sub>tables 2.475 · widths 0.700</sub> |
| 4 | 30 | **0.000**<br><sub>tables 0.004 · widths 0.001</sub> | **0.329**<br><sub>tables 5.612 · widths 0.463</sub> | **1.172**<br><sub>tables 7.490 · widths 1.172</sub> | **4.683**<br><sub>tables 19.573 · widths 4.683</sub> | **0.028**<br><sub>tables 0.359 · widths 0.057</sub> | **5.173** ✗<br><sub>tables 25.819 · widths 5.173</sub> | **4.660** ✗<br><sub>tables 26.105 · widths 4.660</sub> | **4.746** ✗<br><sub>tables 26.284 · widths 4.746</sub> | **0.314**<br><sub>tables 3.919 · widths 0.314</sub> | **0.343**<br><sub>tables 3.853 · widths 0.343</sub> | **0.358**<br><sub>tables 3.799 · widths 0.358</sub> |
| 5 | 30 | **0.001**<br><sub>tables 0.004 · widths 0.001</sub> | **0.434**<br><sub>tables 5.279 · widths 0.557</sub> | **1.123**<br><sub>tables 5.127 · widths 1.123</sub> | **10.381** ✗<br><sub>tables 13.199 · widths 10.381</sub> | **0.049**<br><sub>tables 0.396 · widths 0.089</sub> | **4.389** ✗<br><sub>tables 23.589 · widths 4.389</sub> | **4.463** ✗<br><sub>tables 23.294 · widths 4.463</sub> | **4.697** ✗<br><sub>tables 25.045 · widths 4.697</sub> | **0.252**<br><sub>tables 2.091 · widths 0.283</sub> | **0.274**<br><sub>tables 2.085 · widths 0.281</sub> | **0.296**<br><sub>tables 2.041 · widths 0.252</sub> |
| 6 | 30 | **0.000**<br><sub>tables 0.005 · widths 0.001</sub> | **0.539**<br><sub>tables 5.320 · widths 0.722</sub> | **1.254**<br><sub>tables 8.689 · widths 1.254</sub> | **5.228** ✗<br><sub>tables 12.139 · widths 5.228</sub> | **0.024**<br><sub>tables 0.354 · widths 0.077</sub> | **2.182** ✗<br><sub>tables 57.577 · widths 2.182</sub> | **2.467** ✗<br><sub>tables 64.003 · widths 2.467</sub> | **2.581** ✗<br><sub>tables 68.172 · widths 2.581</sub> | **0.402**<br><sub>tables 2.295 · widths 0.402</sub> | **0.390**<br><sub>tables 2.281 · widths 0.390</sub> | **0.371**<br><sub>tables 2.268 · widths 0.371</sub> |
| 7 | 30 | **0.001**<br><sub>tables 0.006 · widths 0.001</sub> | **0.426**<br><sub>tables 4.592 · widths 0.658</sub> | **1.130**<br><sub>tables 10.428 · widths 1.130</sub> | **4.742**<br><sub>tables 18.652 · widths 4.742</sub> | **0.035**<br><sub>tables 0.361 · widths 0.067</sub> | **2.996** ✗<br><sub>tables 28.265 · widths 2.996</sub> | **3.348** ✗<br><sub>tables 28.212 · widths 3.348</sub> | **3.456** ✗<br><sub>tables 28.422 · widths 3.456</sub> | **0.598**<br><sub>tables 4.310 · widths 0.598</sub> | **0.578**<br><sub>tables 4.125 · widths 0.578</sub> | **0.558**<br><sub>tables 3.986 · widths 0.558</sub> |
| tolerance | | 0.003 | 3.000 | 5.000 | 5.000 | 0.500 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 900 candidates, 7 were realisable; rejected — width out of range: 692, no DC solution: KCL LD: 32, no DC solution: KCL VIN: 25, MP not saturated: 23, pass gm/ID above its peak at this L: 17, no DC solution: KCL OUT: 16, bias gm/ID above its peak at this L: 15, no DC solution: KCL EA: 14, pair gm/ID above its peak at this L: 13, MT not saturated: 12, no DC solution on a testbench: 8, no DC solution: pass gm/ID: 7, no DC solution: KCL x1.xdut.TAIL: 6, no DC solution: pair gm/ID: 4, no DC solution: KCL x1.xdut.N2: 3, no DC solution: KCL x1.xdut.NZ: 3, no DC solution: KCL x1.xdut.NB: 1, no DC solution: branch vref: 1, no DC solution: stage2 gm/ID: 1. Random draws found too few, so the model alone was searched for buildable designs (no SPICE): 1280 designs in 15 generations, 187 buildable, 53 of them, spread apart, complete the pass.
2. **Simulate.** 60 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.006 | 0.003 | **0.003** ✗ | 0.001 | 0.006 | 0.003 |
   | iq_ua (%) | 1.543 | 0.207 | **0.207** ✓ | -0.065 | 0.433 | 3.000 |
   | load_reg_pct (%) | 1.392 | 0.556 | **0.556** ✓ | 0.008 | 3.098 | 5.000 |
   | line_reg_pct (%) | 21.011 | 15.457 | **15.457** ✗ | 3.175 | 58.311 | 5.000 |
   | eff_pct () | 0.341 | 0.130 | **0.130** ✓ | 0.063 | 0.242 | 0.500 |
   | pm_l1_deg (deg) | 13.785 | 10.695 | **10.695** ✗ | 5.432 | 63.121 | 1.000 |
   | pm_l2_deg (deg) | 14.532 | 11.740 | **11.740** ✗ | 5.748 | 64.414 | 1.000 |
   | pm_l3_deg (deg) | 14.943 | 12.594 | **12.594** ✗ | 5.978 | 65.258 | 1.000 |
   | psrr_l1_db (dB) | 18.808 | 2.694 | **2.694** ✗ | -0.343 | 8.059 | 1.000 |
   | psrr_l2_db (dB) | 19.403 | 2.683 | **2.683** ✗ | -0.365 | 7.376 | 1.000 |
   | psrr_l3_db (dB) | 20.069 | 2.666 | **2.666** ✗ | -0.392 | 7.471 | 1.000 |

4. **Refit tier 2** on all 60 SPICE points so far — the form cross-validation chose: `vout_v` offset, `iq_ua` offset, `load_reg_pct` none, `line_reg_pct` none, `eff_pct` offset, `pm_l1_deg` offset, `pm_l2_deg` offset, `pm_l3_deg` offset, `psrr_l1_db` none, `psrr_l2_db` none, `psrr_l3_db` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | pass.gm_id | bias.L | pair.L | load.L | stage2.L | pass.L | I_B | K_tail | K_2 | R_z | R_2 | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 24 | 14.9 | 11.4 | 10.9 | 14.8 | 11.2 | 0.5 | 8 | 5 | 0.8 | 0.2 | 40.6 | 0.849 | 1.37 | 839 | 8.59 | 0.679 | pm_l3_deg | +65.258 deg |
   | 19 | 16 | 15.1 | 5.21 | 19.6 | 11.2 | 0.7 | 0.6 | 13.1 | 13.1 | 0.18 | 45.4 | 1.22 | 0.523 | 1 | 69.2 | 0.204 | pm_l3_deg | +45.554 deg |
   | 8 | 15.9 | 17.1 | 18.1 | 17.3 | 14.2 | 0.8 | 4.8 | 8 | 0.3 | 0.2 | 2.79 | 9.23 | 0.442 | 198 | 5.36 | 3.66 | pm_l3_deg | +29.118 deg |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 0. Of 180 candidates, 44 were realisable; rejected — width out of range: 105, MP not saturated: 20, MT not saturated: 5, no DC solution: KCL VIN: 4, no DC solution: pass gm/ID: 1, no DC solution: KCL OUT: 1.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.011 | 0.001 | **0.001** ✓ | -0.001 | 0.002 | 0.003 |
   | iq_ua (%) | 4.694 | 0.212 | **0.150** ✓ | -0.049 | 1.212 | 3.000 |
   | load_reg_pct (%) | 8.745 | 1.386 | **1.386** ✓ | -0.104 | 1.638 | 5.000 |
   | line_reg_pct (%) | 24.788 | 16.496 | **16.496** ✗ | -0.971 | 38.164 | 5.000 |
   | eff_pct () | 0.914 | 0.081 | **0.079** ✓ | -0.018 | 0.110 | 0.500 |
   | pm_l1_deg (deg) | 13.747 | 4.964 | **6.469** ✗ | -3.857 | 12.272 | 1.000 |
   | pm_l2_deg (deg) | 14.143 | 4.580 | **7.127** ✗ | -4.092 | 13.186 | 1.000 |
   | pm_l3_deg (deg) | 13.811 | 4.345 | **7.642** ✗ | -4.270 | 13.544 | 1.000 |
   | psrr_l1_db (dB) | 5.504 | 1.642 | **1.642** ✗ | -0.217 | 4.495 | 1.000 |
   | psrr_l2_db (dB) | 5.451 | 1.621 | **1.621** ✗ | -0.232 | 5.060 | 1.000 |
   | psrr_l3_db (dB) | 5.343 | 1.598 | **1.598** ✗ | -0.268 | 6.023 | 1.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `vout_v` offset, `iq_ua` offset, `load_reg_pct` none, `line_reg_pct` none, `eff_pct` offset, `pm_l1_deg` none, `pm_l2_deg` none, `pm_l3_deg` none, `psrr_l1_db` none, `psrr_l2_db` none, `psrr_l3_db` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | pass.gm_id | bias.L | pair.L | load.L | stage2.L | pass.L | I_B | K_tail | K_2 | R_z | R_2 | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 17 | 7.98 | 9.26 | 16.4 | 9.95 | 9.96 | 0.18 | 0.2 | 2 | 0.17 | 0.3 | 22.1 | 0.603 | 7.19 | 154 | 7.82 | 6.3 | pm_l3_deg | +13.544 deg |
   | 5 | 10.1 | 16.1 | 18.6 | 10.2 | 13.3 | 0.17 | 0.9 | 0.3 | 0.3 | 0.2 | 9 | 0.874 | 4.27 | 97.2 | 5.68 | 6.08 | pm_l3_deg | -8.882 deg |
   | 29 | 14.4 | 9.56 | 18.2 | 15.1 | 10.6 | 0.18 | 0.9 | 2 | 0.3 | 0.16 | 7.43 | 0.82 | 3.27 | 362 | 20.4 | 8.07 | pm_l3_deg | -8.486 deg |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 1. Of 90 candidates, 50 were realisable; rejected — width out of range: 21, MP not saturated: 19.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.005 | 0.001 | **0.001** ✓ | -0.000 | 0.001 | 0.003 |
   | iq_ua (%) | 5.834 | 0.625 | **0.511** ✓ | -0.088 | 0.844 | 3.000 |
   | load_reg_pct (%) | 5.359 | 1.013 | **1.013** ✓ | 0.106 | 1.117 | 5.000 |
   | line_reg_pct (%) | 17.344 | 11.383 | **11.383** ✗ | 0.735 | 17.343 | 5.000 |
   | eff_pct () | 0.599 | 0.081 | **0.042** ✓ | 0.004 | 0.097 | 0.500 |
   | pm_l1_deg (deg) | 10.335 | 1.472 | **1.472** ✗ | 0.497 | 5.453 | 1.000 |
   | pm_l2_deg (deg) | 9.877 | 1.520 | **1.520** ✗ | 0.393 | 5.740 | 1.000 |
   | pm_l3_deg (deg) | 9.518 | 1.700 | **1.700** ✗ | 0.316 | 5.894 | 1.000 |
   | psrr_l1_db (dB) | 5.761 | 0.556 | **0.556** ✓ | 0.172 | 3.139 | 1.000 |
   | psrr_l2_db (dB) | 6.036 | 0.544 | **0.544** ✓ | 0.193 | 3.160 | 1.000 |
   | psrr_l3_db (dB) | 6.185 | 0.557 | **0.557** ✓ | 0.199 | 3.127 | 1.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `vout_v` offset, `iq_ua` offset, `load_reg_pct` none, `line_reg_pct` none, `eff_pct` offset, `pm_l1_deg` none, `pm_l2_deg` none, `pm_l3_deg` none, `psrr_l1_db` none, `psrr_l2_db` none, `psrr_l3_db` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | pass.gm_id | bias.L | pair.L | load.L | stage2.L | pass.L | I_B | K_tail | K_2 | R_z | R_2 | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 6 | 11.2 | 15.1 | 18.3 | 11.6 | 10.9 | 0.16 | 0.6 | 0.4 | 0.3 | 0.19 | 4.57 | 1.28 | 1.08 | 242 | 25 | 5.9 | pm_l3_deg | +5.894 deg |
   | 9 | 12 | 12.7 | 16.5 | 12.5 | 13 | 0.15 | 0.7 | 0.8 | 0.19 | 0.18 | 8.71 | 0.639 | 2.97 | 308 | 28.1 | 6.64 | pm_l1_deg | +3.567 deg |
   | 3 | 12.3 | 15 | 18.6 | 11.8 | 9.99 | 0.16 | 0.5 | 1 | 0.3 | 0.17 | 16.4 | 0.763 | 1.85 | 127 | 49.1 | 4.32 | line_reg_pct | +17.343 % |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 2. Of 90 candidates, 71 were realisable; rejected — width out of range: 10, MP not saturated: 9.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.004 | 0.001 | **0.001** ✓ | -0.000 | 0.001 | 0.003 |
   | iq_ua (%) | 4.844 | 0.508 | **0.396** ✓ | 0.032 | 0.709 | 3.000 |
   | load_reg_pct (%) | 5.547 | 0.716 | **0.716** ✓ | -0.068 | 0.987 | 5.000 |
   | line_reg_pct (%) | 11.665 | 7.024 | **7.024** ✗ | -0.675 | 9.490 | 5.000 |
   | eff_pct () | 0.394 | 0.065 | **0.048** ✓ | -0.009 | 0.071 | 0.500 |
   | pm_l1_deg (deg) | 12.855 | 1.940 | **1.940** ✗ | -0.186 | 5.143 | 1.000 |
   | pm_l2_deg (deg) | 13.341 | 2.231 | **2.231** ✗ | -0.209 | 5.248 | 1.000 |
   | pm_l3_deg (deg) | 13.504 | 2.392 | **2.392** ✗ | -0.235 | 5.187 | 1.000 |
   | psrr_l1_db (dB) | 2.680 | 0.607 | **0.607** ✓ | 0.309 | 4.667 | 1.000 |
   | psrr_l2_db (dB) | 2.572 | 0.659 | **0.659** ✓ | 0.338 | 5.152 | 1.000 |
   | psrr_l3_db (dB) | 2.475 | 0.700 | **0.700** ✓ | 0.356 | 5.351 | 1.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `vout_v` offset, `iq_ua` offset, `load_reg_pct` none, `line_reg_pct` none, `eff_pct` offset, `pm_l1_deg` none, `pm_l2_deg` none, `pm_l3_deg` none, `psrr_l1_db` none, `psrr_l2_db` none, `psrr_l3_db` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | pass.gm_id | bias.L | pair.L | load.L | stage2.L | pass.L | I_B | K_tail | K_2 | R_z | R_2 | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 5 | 12.7 | 14.3 | 15.5 | 14.3 | 10.2 | 0.17 | 0.6 | 2 | 0.17 | 0.15 | 4.76 | 1.95 | 1.38 | 196 | 39.9 | 8.64 | psrr_l3_db | +5.351 dB |
   | 8 | 12.6 | 12.4 | 12.4 | 16 | 11.3 | 0.15 | 0.7 | 1 | 0.15 | 0.16 | 4.38 | 2.23 | 1.37 | 202 | 38.2 | 9.45 | pm_l2_deg | +5.248 deg |
   | 3 | 13.2 | 15.1 | 15.1 | 15 | 12.9 | 0.17 | 0.7 | 0.9 | 0.17 | 0.17 | 5.89 | 1.21 | 1.71 | 194 | 40.6 | 6.37 | pm_l1_deg | +4.876 deg |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 3. Of 90 candidates, 77 were realisable; rejected — MP not saturated: 12, width out of range: 1.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.004 | 0.001 | **0.000** ✓ | -0.000 | 0.001 | 0.003 |
   | iq_ua (%) | 5.612 | 0.463 | **0.329** ✓ | 0.007 | 0.578 | 3.000 |
   | load_reg_pct (%) | 7.490 | 1.172 | **1.172** ✓ | 0.109 | 2.531 | 5.000 |
   | line_reg_pct (%) | 19.573 | 4.683 | **4.683** ✓ | -0.234 | 6.056 | 5.000 |
   | eff_pct () | 0.359 | 0.057 | **0.028** ✓ | -0.000 | 0.052 | 0.500 |
   | pm_l1_deg (deg) | 25.819 | 5.173 | **5.173** ✗ | 0.676 | 6.216 | 1.000 |
   | pm_l2_deg (deg) | 26.105 | 4.660 | **4.660** ✗ | 0.520 | 7.014 | 1.000 |
   | pm_l3_deg (deg) | 26.284 | 4.746 | **4.746** ✗ | 0.428 | 7.639 | 1.000 |
   | psrr_l1_db (dB) | 3.919 | 0.314 | **0.314** ✓ | 0.134 | 0.325 | 1.000 |
   | psrr_l2_db (dB) | 3.853 | 0.343 | **0.343** ✓ | 0.149 | 0.361 | 1.000 |
   | psrr_l3_db (dB) | 3.799 | 0.358 | **0.358** ✓ | 0.156 | 0.387 | 1.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `vout_v` offset, `iq_ua` offset, `load_reg_pct` none, `line_reg_pct` none, `eff_pct` offset, `pm_l1_deg` none, `pm_l2_deg` none, `pm_l3_deg` none, `psrr_l1_db` offset, `psrr_l2_db` offset, `psrr_l3_db` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | pass.gm_id | bias.L | pair.L | load.L | stage2.L | pass.L | I_B | K_tail | K_2 | R_z | R_2 | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 28 | 13.7 | 13.3 | 15.9 | 15.5 | 11 | 0.15 | 0.6 | 0.6 | 0.16 | 0.16 | 2.92 | 2.4 | 3.06 | 239 | 25.5 | 8.7 | pm_l3_deg | +7.639 deg |
   | 24 | 12.2 | 14.2 | 15.3 | 14.2 | 11.7 | 0.15 | 0.6 | 0.5 | 0.17 | 0.16 | 2.27 | 3.1 | 2.5 | 184 | 25.9 | 8.38 | pm_l3_deg | +7.203 deg |
   | 12 | 12.8 | 14.3 | 13.9 | 14.5 | 9.87 | 0.15 | 0.6 | 0.7 | 0.17 | 0.16 | 2.34 | 3.25 | 2.22 | 203 | 29.4 | 8.05 | pm_l3_deg | +5.555 deg |

![Pass 4: error distributions](plots/pass-4.png)

### Pass 5

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 4. Of 90 candidates, 54 were realisable; rejected — width out of range: 29, MP not saturated: 7.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.004 | 0.001 | **0.001** ✓ | 0.000 | 0.001 | 0.003 |
   | iq_ua (%) | 5.279 | 0.557 | **0.434** ✓ | -0.087 | 0.516 | 3.000 |
   | load_reg_pct (%) | 5.127 | 1.123 | **1.123** ✓ | -0.124 | 1.329 | 5.000 |
   | line_reg_pct (%) | 13.199 | 10.381 | **10.381** ✗ | -1.386 | 14.263 | 5.000 |
   | eff_pct () | 0.396 | 0.089 | **0.049** ✓ | 0.022 | 0.056 | 0.500 |
   | pm_l1_deg (deg) | 23.589 | 4.389 | **4.389** ✗ | 0.799 | 9.108 | 1.000 |
   | pm_l2_deg (deg) | 23.294 | 4.463 | **4.463** ✗ | 0.609 | 8.815 | 1.000 |
   | pm_l3_deg (deg) | 25.045 | 4.697 | **4.697** ✗ | 0.487 | 8.401 | 1.000 |
   | psrr_l1_db (dB) | 2.091 | 0.283 | **0.252** ✓ | -0.089 | 0.415 | 1.000 |
   | psrr_l2_db (dB) | 2.085 | 0.281 | **0.274** ✓ | -0.114 | 0.447 | 1.000 |
   | psrr_l3_db (dB) | 2.041 | 0.252 | **0.296** ✓ | -0.130 | 0.444 | 1.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `vout_v` offset, `iq_ua` offset, `load_reg_pct` none, `line_reg_pct` none, `eff_pct` offset, `pm_l1_deg` none, `pm_l2_deg` none, `pm_l3_deg` none, `psrr_l1_db` none, `psrr_l2_db` none, `psrr_l3_db` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | pass.gm_id | bias.L | pair.L | load.L | stage2.L | pass.L | I_B | K_tail | K_2 | R_z | R_2 | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 27 | 12.6 | 14.1 | 15.3 | 12.5 | 9.38 | 0.16 | 0.35 | 0.5 | 0.17 | 0.16 | 2.06 | 2.39 | 3.37 | 289 | 40.8 | 6.5 | pm_l1_deg | +9.108 deg |
   | 10 | 11.9 | 13.7 | 14.4 | 11.5 | 11.2 | 0.15 | 0.35 | 0.4 | 0.18 | 0.15 | 3.36 | 2.09 | 2.52 | 206 | 36.9 | 6.01 | pm_l3_deg | +5.673 deg |
   | 23 | 11.8 | 14.2 | 15.5 | 13 | 9.36 | 0.16 | 0.5 | 0.4 | 0.15 | 0.16 | 2.16 | 2.41 | 2.5 | 251 | 47.8 | 5.99 | pm_l3_deg | +5.518 deg |

![Pass 5: error distributions](plots/pass-5.png)

### Pass 6

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 5. Of 90 candidates, 52 were realisable; rejected — width out of range: 31, MP not saturated: 7.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.005 | 0.001 | **0.000** ✓ | -0.000 | 0.001 | 0.003 |
   | iq_ua (%) | 5.320 | 0.722 | **0.539** ✓ | -0.080 | 0.726 | 3.000 |
   | load_reg_pct (%) | 8.689 | 1.254 | **1.254** ✓ | -0.161 | 1.892 | 5.000 |
   | line_reg_pct (%) | 12.139 | 5.228 | **5.228** ✗ | -0.256 | 8.359 | 5.000 |
   | eff_pct () | 0.354 | 0.077 | **0.024** ✓ | -0.003 | 0.038 | 0.500 |
   | pm_l1_deg (deg) | 57.577 | 2.182 | **2.182** ✗ | -0.131 | 5.515 | 1.000 |
   | pm_l2_deg (deg) | 64.003 | 2.467 | **2.467** ✗ | -0.173 | 6.389 | 1.000 |
   | pm_l3_deg (deg) | 68.172 | 2.581 | **2.581** ✗ | -0.171 | 7.124 | 1.000 |
   | psrr_l1_db (dB) | 2.295 | 0.402 | **0.402** ✓ | 0.063 | 0.497 | 1.000 |
   | psrr_l2_db (dB) | 2.281 | 0.390 | **0.390** ✓ | 0.068 | 0.507 | 1.000 |
   | psrr_l3_db (dB) | 2.268 | 0.371 | **0.371** ✓ | 0.068 | 0.507 | 1.000 |

4. **Refit tier 2** on all 31 SPICE points so far — the form cross-validation chose: `vout_v` offset, `iq_ua` offset, `load_reg_pct` none, `line_reg_pct` none, `eff_pct` offset, `pm_l1_deg` none, `pm_l2_deg` none, `pm_l3_deg` none, `psrr_l1_db` none, `psrr_l2_db` none, `psrr_l3_db` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | pass.gm_id | bias.L | pair.L | load.L | stage2.L | pass.L | I_B | K_tail | K_2 | R_z | R_2 | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 17 | 12.4 | 15 | 15.2 | 12.2 | 9.75 | 0.15 | 0.5 | 0.6 | 0.2 | 0.16 | 1.6 | 3.1 | 3.36 | 226 | 48.4 | 9.48 | pm_l3_deg | +7.124 deg |
   | 11 | 12.6 | 14.9 | 14.1 | 12.7 | 10.6 | 0.16 | 0.4 | 0.7 | 0.18 | 0.15 | 2.41 | 3.16 | 3.61 | 171 | 44.9 | 6.49 | pm_l3_deg | +3.207 deg |
   | 15 | 13.8 | 14.8 | 15.4 | 12.8 | 10.7 | 0.16 | 0.5 | 0.6 | 0.18 | 0.15 | 1.82 | 2.98 | 2.88 | 237 | 55.2 | 8.87 | pm_l1_deg | +2.982 deg |

![Pass 6: error distributions](plots/pass-6.png)

### Pass 7

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 6. Of 90 candidates, 37 were realisable; rejected — width out of range: 42, MP not saturated: 11.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.006 | 0.001 | **0.001** ✓ | -0.000 | 0.001 | 0.003 |
   | iq_ua (%) | 4.592 | 0.658 | **0.426** ✓ | -0.007 | 0.514 | 3.000 |
   | load_reg_pct (%) | 10.428 | 1.130 | **1.130** ✓ | 0.162 | 1.899 | 5.000 |
   | line_reg_pct (%) | 18.652 | 4.742 | **4.742** ✓ | -0.738 | 7.289 | 5.000 |
   | eff_pct () | 0.361 | 0.067 | **0.035** ✓ | -0.011 | 0.042 | 0.500 |
   | pm_l1_deg (deg) | 28.265 | 2.996 | **2.996** ✗ | 0.234 | 8.704 | 1.000 |
   | pm_l2_deg (deg) | 28.212 | 3.348 | **3.348** ✗ | 0.140 | 9.933 | 1.000 |
   | pm_l3_deg (deg) | 28.422 | 3.456 | **3.456** ✗ | 0.127 | 10.894 | 1.000 |
   | psrr_l1_db (dB) | 4.310 | 0.598 | **0.598** ✓ | 0.212 | 0.706 | 1.000 |
   | psrr_l2_db (dB) | 4.125 | 0.578 | **0.578** ✓ | 0.206 | 0.731 | 1.000 |
   | psrr_l3_db (dB) | 3.986 | 0.558 | **0.558** ✓ | 0.201 | 0.743 | 1.000 |

4. **Refit tier 2** on all 32 SPICE points so far — the form cross-validation chose: `vout_v` offset, `iq_ua` offset, `load_reg_pct` none, `line_reg_pct` none, `eff_pct` offset, `pm_l1_deg` none, `pm_l2_deg` none, `pm_l3_deg` none, `psrr_l1_db` offset, `psrr_l2_db` offset, `psrr_l3_db` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | bias.gm_id | pair.gm_id | load.gm_id | stage2.gm_id | pass.gm_id | bias.L | pair.L | load.L | stage2.L | pass.L | I_B | K_tail | K_2 | R_z | R_2 | C_c | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 9 | 13.3 | 15 | 14.4 | 15 | 10.8 | 0.15 | 0.6 | 0.6 | 0.15 | 0.15 | 1.21 | 4.18 | 2.9 | 219 | 36.1 | 9.1 | pm_l3_deg | +10.894 deg |
   | 4 | 14.5 | 16.2 | 15.1 | 14.5 | 10.6 | 0.16 | 0.5 | 0.8 | 0.16 | 0.15 | 1.44 | 3.38 | 3.24 | 253 | 30.9 | 7.19 | pm_l1_deg | +6.162 deg |
   | 26 | 14.5 | 16.8 | 14.3 | 13.4 | 10.8 | 0.16 | 0.6 | 0.5 | 0.16 | 0.16 | 1.23 | 4.22 | 3.69 | 203 | 45.5 | 7.48 | pm_l3_deg | +5.702 deg |

![Pass 7: error distributions](plots/pass-7.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| vout_v (V) | offset | 0.0004 | 0.000 | 0.001 | 0.005 | 270 |
| iq_ua (%) | offset | 0.0027 (ln) | 0.153 | 0.447 | 0.938 | 270 |
| load_reg_pct (%) | none | 0.0070 (ln) | -0.007 | 1.104 | 3.098 | 270 |
| line_reg_pct (%) | none | 0.0215 (ln) | 0.314 | 10.653 | 58.311 | 270 |
| eff_pct () | offset | 0.0186 | 0.003 | 0.045 | 0.193 | 270 |
| pm_l1_deg (deg) | none | 2.3248 | 1.592 | 5.724 | 63.121 | 270 |
| pm_l2_deg (deg) | none | 2.5061 | 1.604 | 5.805 | 64.414 | 270 |
| pm_l3_deg (deg) | none | 2.6380 | 1.624 | 5.990 | 65.258 | 270 |
| psrr_l1_db (dB) | offset | 0.2937 | -0.197 | 0.952 | 7.859 | 270 |
| psrr_l2_db (dB) | offset | 0.2911 | -0.190 | 0.955 | 7.569 | 270 |
| psrr_l3_db (dB) | offset | 0.2874 | -0.192 | 1.018 | 7.658 | 270 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| vout_v (V) | R_2 | -0.46 | 0.001 | 0.001 | yes |
| iq_ua (%) | I_B | +0.31 | 0.658 | 0.426 | yes |
| load_reg_pct (%) | stage2.gm_id | +0.11 | 1.130 | 1.130 | yes |
| line_reg_pct (%) | stage2.gm_id | -0.27 | 4.742 | 4.742 | yes |
| eff_pct () | R_2 | -0.36 | 0.067 | 0.035 | yes |
| pm_l1_deg (deg) | stage2.L | +0.40 | 2.996 | 2.996 | no |
| pm_l2_deg (deg) | stage2.L | +0.42 | 3.348 | 3.348 | no |
| pm_l3_deg (deg) | stage2.L | +0.43 | 3.456 | 3.456 | no |
| psrr_l1_db (dB) | M6.W | -0.30 | 0.598 | 0.598 | yes |
| psrr_l2_db (dB) | M6.W | -0.31 | 0.578 | 0.578 | yes |
| psrr_l3_db (dB) | M6.W | -0.31 | 0.558 | 0.558 | yes |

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
