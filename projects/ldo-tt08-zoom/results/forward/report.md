# Forward model — ldo-tt08-zoom

Generated 2026-12-07 21:31 by `asz forward ldo-tt08-zoom`. Topology `ldo_tt08`; testbenches `siso_ldo_OP`, `siso_ldo_REG`, `siso_ldo_LOOP`, `siso_ldo_PSRR`, `siso_ldo_NOISE`, `siso_ldo_TRAN`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 8 passes.** Inside tolerance on fresh points: vout_v, isup_ua, iq_ua, load_reg_mv_per_ma, lg_db, ugf_khz, pm_deg, pm_max_deg, vnoise_nv_rthz. Still outside: line_reg_mv_per_v, psrr_db — see [where the error is left](#7--where-the-error-is-left).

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
| pair | MDL, MDR | ID/W 0.01 – 10 µA/µm | 0.5 – 5 |
| pload | MMIRL, MMIRR, MMIRL1, MO | 3 – 25 | 0.5 – 10 |
| nmir | MMIRL2, MMIR3 | ID/W 0.01 – 10 µA/µm | 0.5 – 5 |
| bias | MMIR1, MMIR2, MOB | ID/W 0.01 – 10 µA/µm | 0.5 – 5 |
| pass | MOT | 3 – 25 | 0.5 – 10 |

- `B`: 0.1 – 10 (the width ratio MO/MMIRR)

- `K_tail`: 0.1 – 10 (the width ratio MMIR2/MMIR1)

- `K_out`: 0.1 – 10 (the width ratio MOB/MMIR1)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### Zoom — the region the specs point to

After each pass the project's specs were searched on the surrogate so far, over the whole declared space (no SPICE), and the next pass drew only inside a trust region: a box centred on the best design, 25% of each range to either side after the first pass, shrinking by 0.6 per pass down to 5%.

| after pass | designs searched | meet every spec | best objective | of them in the region | region / declared range (mean) | search [s] |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 5276 | 280 | area_um2 129.4 | 6 | 46% | 378 |
| 1 | 5276 | 520 | area_um2 97.21 | 1 | 29% | 424 |
| 2 | 5276 | 389 | area_um2 97.21 | 0 | 19% | 397 |
| 3 | 5276 | 462 | area_um2 97.21 | 0 | 13% | 358 |
| 4 | 5276 | 333 | area_um2 97.21 | 0 | 13% | 438 |
| 5 | 5276 | 613 | area_um2 97.21 | 0 | 13% | 355 |
| 6 | 5276 | 359 | area_um2 97.21 | 0 | 13% | 431 |

The last pass drew in, and the inverse flow searches: pair.id_w 0.695–1.39 µA/µm, pload.gm_id 5.93–8.13 S/A, nmir.id_w 5.4–10 µA/µm, bias.id_w 1.14–2.27 µA/µm, pass.gm_id 8.5–10.7 S/A, pair.L 0.6–0.8 µm, pload.L 1–1.5 µm, nmir.L 1.5–2.5 µm, bias.L 0.5–0.7 µm, pass.L 0.5–0.7 µm, B 3.2–5.07, K_tail 1.32–2.1, K_out 0.724–1.15.

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| MMIRL1 | 1 × 1 of 20 | 2 × 1 (1–24 × 1–5) | 2.83 (0.583–19.9) | 3.27 × 2.83 |
| MMIRL | 1 × 1 of 20 | 2 × 1 (1–24 × 1–5) | 2.83 (0.583–19.9) | 3.27 × 2.83 |
| MMIRR | 1 × 1 of 20 | 2 × 1 (1–24 × 1–5) | 2.83 (0.583–19.9) | 3.27 × 2.83 |
| MO | 1 × 5 of 20 | 4 × 2 (1–22 × 1–6) | 2.52 (0.427–24.6) | 6.87 × 4.53 |
| MOT | 1 × 20 of 20 | 6 × 1 (4–32 × 1–4) | 6.73 (3.6–19.9) | 6.61 × 6.73 |
| MDL | 1 × 5 of 20 | 2 × 1 (1–40 × 1–3) | 3.14 (0.518–19.9) | 2.47 × 3.14 |
| MDR | 1 × 5 of 20 | 2 × 1 (1–40 × 1–3) | 3.14 (0.518–19.9) | 2.47 × 3.14 |
| MMIR1 | 1 × 1 of 20 | 2 × 1 (1–26 × 1–4) | 3 (1.16–19.7) | 2.27 × 3 |
| MMIR2 | 1 × 1 of 20 | 4 × 1 (1–29 × 1–3) | 3.01 (0.821–20) | 3.85 × 3.14 |
| MOB | 1 × 4 of 20 | 2 × 1 (1–22 × 1–3) | 2.85 (0.658–20.2) | 2.27 × 2.94 |
| MMIRL2 | 1 × 1 of 20 | 1 × 1 (1–24 × 1–3) | 1.09 (0.438–19.8) | 2.58 × 1.09 |
| MMIR3 | 1 × 5 of 20 | 2 × 3 (1–40 × 1–5) | 0.853 (0.422–19.8) | 4.58 × 2.67 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| vout_v | 1.772 | 1.772 | +0.001 V |
| isup_ua | 139.9 | 139.9 | -0.010 % |
| iq_ua | 89.87 | 89.88 | -0.017 % |
| load_reg_mv_per_ma | 2.526 | 2.334 | +4.799 % |
| line_reg_mv_per_v | 4.554 | 4.318 | +3.937 % |
| psrr_db | 46.93 | 47.43 | -0.506 dB |
| lg_db | 76.61 | 77.11 | -0.507 dB |
| ugf_khz | 3657 | 3846 | -4.918 % |
| pm_deg | 73.46 | 71.64 | +1.822 deg |
| pm_max_deg | 93.95 | 91.67 | +2.275 deg |
| vnoise_nv_rthz | 72.56 | 68.88 | +5.338 % |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MMIRL1 | 4.973 µA | 4.974 µA | 10.83 | 10.89 | 1.1522 | 1.1522 | 2.4368 | 2.4369 |
| MMIRL | 4.657 µA | 4.658 µA | 11.05 | 11.11 | 1.1522 | 1.1522 | 1.1522 | 1.1521 |
| MMIRR | 5.108 µA | 5.109 µA | 10.69 | 10.75 | 1.1605 | 1.1606 | 1.1605 | 1.1605 |
| MO | 25.223 µA | 25.230 µA | 10.72 | 10.78 | 1.1605 | 1.1606 | 0.9475 | 0.9499 |
| MOT | 99.942 µA | 99.946 µA | 16.39 | 16.83 | 0.9475 | 0.9500 | 1.5276 | 1.5280 |
| MDL | 4.657 µA | 4.658 µA | 18.22 | 19.37 | 0.8889 | 0.8877 | 1.8367 | 1.8354 |
| MDR | 5.108 µA | 5.109 µA | 18.17 | 19.30 | 0.8940 | 0.8925 | 1.8284 | 1.8269 |
| MMIR1 | 10.000 µA | 10.000 µA | 12.12 | 12.06 | 0.9149 | 0.9147 | 0.9149 | 0.9146 |
| MMIR2 | 9.765 µA | 9.767 µA | 12.05 | 12.00 | 0.9149 | 0.9147 | 0.3111 | 0.3122 |
| MOB | 40.348 µA | 40.347 µA | 12.11 | 12.05 | 0.9149 | 0.9147 | 1.7724 | 1.7717 |
| MMIRL2 | 4.973 µA | 4.974 µA | 14.91 | 14.90 | 0.8632 | 0.8629 | 0.8632 | 0.8628 |
| MMIR3 | 25.222 µA | 25.229 µA | 14.88 | 14.88 | 0.8632 | 0.8629 | 2.3525 | 2.3498 |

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

| pass | points | vout_v (V) | isup_ua (%) | iq_ua (%) | load_reg_mv_per_ma (%) | line_reg_mv_per_v (%) | psrr_db (dB) | lg_db (dB) | ugf_khz (%) | pm_deg (deg) | pm_max_deg (deg) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.002**<br><sub>tables 0.021 · widths 0.002</sub> | **0.172**<br><sub>tables 1.387 · widths 0.172</sub> | **0.327**<br><sub>tables 2.889 · widths 0.327</sub> | **6.645** ✗<br><sub>tables 26.614 · widths 6.645</sub> | **7.588** ✗<br><sub>tables 20.767 · widths 7.588</sub> | **0.579**<br><sub>tables 2.808 · widths 0.579</sub> | **0.517**<br><sub>tables 2.451 · widths 0.517</sub> | **5.232** ✗<br><sub>tables 8.702 · widths 5.232</sub> | **1.309**<br><sub>tables 0.952 · widths 1.309</sub> | **1.465**<br><sub>tables 1.086 · widths 1.465</sub> | **6.276** ✗<br><sub>tables 6.465 · widths 6.276</sub> |
| 1 | 30 | **0.001**<br><sub>tables 0.010 · widths 0.001</sub> | **0.109**<br><sub>tables 1.615 · widths 0.109</sub> | **0.264**<br><sub>tables 2.598 · widths 0.264</sub> | **5.690** ✗<br><sub>tables 28.009 · widths 5.690</sub> | **3.678**<br><sub>tables 19.587 · widths 3.678</sub> | **0.344**<br><sub>tables 3.274 · widths 0.344</sub> | **0.336**<br><sub>tables 2.904 · widths 0.336</sub> | **2.921**<br><sub>tables 5.686 · widths 3.061</sub> | **0.679**<br><sub>tables 0.936 · widths 1.323</sub> | **1.072**<br><sub>tables 0.984 · widths 1.704</sub> | **2.888**<br><sub>tables 6.414 · widths 4.573</sub> |
| 2 | 30 | **0.001**<br><sub>tables 0.012 · widths 0.001</sub> | **0.417**<br><sub>tables 1.642 · widths 0.472</sub> | **0.626**<br><sub>tables 2.827 · widths 0.741</sub> | **6.714** ✗<br><sub>tables 28.313 · widths 6.714</sub> | **7.612** ✗<br><sub>tables 29.888 · widths 7.612</sub> | **0.429**<br><sub>tables 3.013 · widths 0.601</sub> | **0.392**<br><sub>tables 3.183 · widths 0.392</sub> | **1.735**<br><sub>tables 4.689 · widths 2.794</sub> | **0.489**<br><sub>tables 1.338 · widths 1.296</sub> | **0.662**<br><sub>tables 1.585 · widths 1.540</sub> | **2.437**<br><sub>tables 3.807 · widths 4.607</sub> |
| 3 | 30 | **0.001**<br><sub>tables 0.007 · widths 0.001</sub> | **0.237**<br><sub>tables 2.306 · widths 0.336</sub> | **0.352**<br><sub>tables 4.652 · widths 0.590</sub> | **5.755** ✗<br><sub>tables 21.418 · widths 5.755</sub> | **8.944** ✗<br><sub>tables 29.166 · widths 8.944</sub> | **0.176**<br><sub>tables 2.508 · widths 0.450</sub> | **0.233**<br><sub>tables 2.249 · widths 0.383</sub> | **1.595**<br><sub>tables 5.091 · widths 2.824</sub> | **0.368**<br><sub>tables 1.075 · widths 1.191</sub> | **0.452**<br><sub>tables 1.177 · widths 1.383</sub> | **2.027**<br><sub>tables 3.773 · widths 4.161</sub> |
| 4 | 30 | **0.002**<br><sub>tables 0.007 · widths 0.002</sub> | **0.258**<br><sub>tables 2.181 · widths 0.427</sub> | **0.445**<br><sub>tables 3.855 · widths 0.725</sub> | **6.539** ✗<br><sub>tables 16.666 · widths 6.539</sub> | **6.018** ✗<br><sub>tables 18.168 · widths 6.018</sub> | **0.539**<br><sub>tables 1.585 · widths 0.539</sub> | **0.133**<br><sub>tables 1.633 · widths 0.324</sub> | **0.872**<br><sub>tables 4.077 · widths 2.837</sub> | **0.308**<br><sub>tables 1.162 · widths 1.258</sub> | **0.398**<br><sub>tables 1.215 · widths 1.436</sub> | **1.054**<br><sub>tables 2.629 · widths 3.877</sub> |
| 5 | 30 | **0.002**<br><sub>tables 0.008 · widths 0.002</sub> | **0.199**<br><sub>tables 1.985 · widths 0.391</sub> | **0.337**<br><sub>tables 3.348 · widths 0.683</sub> | **4.757**<br><sub>tables 16.756 · widths 7.945</sub> | **8.167** ✗<br><sub>tables 16.731 · widths 8.417</sub> | **0.242**<br><sub>tables 1.623 · widths 0.515</sub> | **0.130**<br><sub>tables 1.649 · widths 0.370</sub> | **0.943**<br><sub>tables 3.495 · widths 2.961</sub> | **0.214**<br><sub>tables 0.864 · widths 1.185</sub> | **0.339**<br><sub>tables 1.114 · widths 1.349</sub> | **1.116**<br><sub>tables 2.575 · widths 4.043</sub> |
| 6 | 30 | **0.001**<br><sub>tables 0.008 · widths 0.002</sub> | **0.210**<br><sub>tables 2.120 · widths 0.432</sub> | **0.333**<br><sub>tables 3.601 · widths 0.736</sub> | **6.860** ✗<br><sub>tables 20.514 · widths 7.003</sub> | **9.456** ✗<br><sub>tables 25.328 · widths 8.546</sub> | **0.184**<br><sub>tables 2.108 · widths 0.494</sub> | **0.105**<br><sub>tables 2.033 · widths 0.327</sub> | **0.716**<br><sub>tables 3.313 · widths 2.858</sub> | **0.156**<br><sub>tables 0.944 · widths 1.217</sub> | **0.253**<br><sub>tables 1.044 · widths 1.354</sub> | **0.998**<br><sub>tables 2.283 · widths 3.844</sub> |
| 7 | 30 | **0.001**<br><sub>tables 0.007 · widths 0.002</sub> | **0.161**<br><sub>tables 2.130 · widths 0.402</sub> | **0.279**<br><sub>tables 3.567 · widths 0.653</sub> | **4.600**<br><sub>tables 19.980 · widths 7.522</sub> | **9.850** ✗<br><sub>tables 20.473 · widths 9.850</sub> | **1.171** ✗<br><sub>tables 1.756 · widths 0.617</sub> | **0.132**<br><sub>tables 1.910 · widths 0.350</sub> | **1.702**<br><sub>tables 3.344 · widths 2.813</sub> | **0.120**<br><sub>tables 1.010 · widths 1.157</sub> | **0.185**<br><sub>tables 1.126 · widths 1.337</sub> | **0.764**<br><sub>tables 2.480 · widths 4.084</sub> |
| tolerance | | 0.003 | 3.000 | 3.000 | 5.000 | 5.000 | 1.000 | 1.000 | 5.000 | 2.000 | 2.000 | 5.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 720 candidates, 76 were realisable; rejected — width out of range: 380, pload gm/ID above its peak at this L: 100, pass gm/ID above its peak at this L: 76, MMIR2 not saturated: 43, no DC solution: KCL VIN: 36, no DC solution: KCL x1.xdut.TAIL: 4, no DC solution: branch vref: 4, no DC solution: KCL OUT: 1.
2. **Simulate.** 60 points × 5 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.021 | 0.002 | **0.002** ✓ | -0.001 | 0.091 | 0.003 |
   | isup_ua (%) | 1.387 | 0.172 | **0.172** ✓ | -0.086 | 2.253 | 3.000 |
   | iq_ua (%) | 2.889 | 0.327 | **0.327** ✓ | -0.207 | 7.178 | 3.000 |
   | load_reg_mv_per_ma (%) | 26.614 | 6.645 | **6.645** ✗ | 1.119 | 62.653 | 5.000 |
   | line_reg_mv_per_v (%) | 20.767 | 7.588 | **7.588** ✗ | 0.599 | 89.007 | 5.000 |
   | psrr_db (dB) | 2.808 | 0.579 | **0.579** ✓ | 0.007 | 18.657 | 1.000 |
   | lg_db (dB) | 2.451 | 0.517 | **0.517** ✓ | -0.108 | 6.667 | 1.000 |
   | ugf_khz (%) | 8.702 | 5.232 | **5.232** ✗ | -2.705 | 27.213 | 5.000 |
   | pm_deg (deg) | 0.952 | 1.309 | **1.309** ✓ | 0.644 | 5.058 | 2.000 |
   | pm_max_deg (deg) | 1.086 | 1.465 | **1.465** ✓ | 0.632 | 2.944 | 2.000 |
   | vnoise_nv_rthz (%) | 6.465 | 6.276 | **6.276** ✗ | 3.082 | 8.206 | 5.000 |

4. **Refit tier 2** on all 60 SPICE points so far — the form cross-validation chose: `vout_v` none, `isup_ua` none, `iq_ua` none, `load_reg_mv_per_ma` none, `line_reg_mv_per_v` none, `psrr_db` none, `lg_db` none, `ugf_khz` offset, `pm_deg` offset, `pm_max_deg` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.id_w | pload.gm_id | nmir.id_w | bias.id_w | pass.gm_id | pair.L | pload.L | nmir.L | bias.L | pass.L | B | K_tail | K_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 37 | 0.142 | 10.3 | 0.0182 | 0.0383 | 7.82 | 1.5 | 2 | 1 | 1.5 | 7 | 2.19 | 0.18 | 0.655 | vout_v | -0.091 V |
   | 39 | 0.778 | 12.7 | 0.0946 | 1.18 | 6.45 | 1.2 | 2 | 0.8 | 0.6 | 0.5 | 0.593 | 0.204 | 2.93 | load_reg_mv_per_ma | -62.653 % |
   | 17 | 0.517 | 5.94 | 0.103 | 0.0229 | 4.74 | 1.5 | 2.5 | 3 | 2.5 | 2.5 | 1.13 | 0.174 | 0.131 | line_reg_mv_per_v | +18.669 % |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 0. Of 90 candidates, 53 were realisable; rejected — MMIR2 not saturated: 23, width out of range: 14.
2. **Simulate.** 30 points × 5 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.010 | 0.001 | **0.001** ✓ | 0.000 | 0.001 | 0.003 |
   | isup_ua (%) | 1.615 | 0.109 | **0.109** ✓ | -0.055 | 0.187 | 3.000 |
   | iq_ua (%) | 2.598 | 0.264 | **0.264** ✓ | -0.115 | 0.363 | 3.000 |
   | load_reg_mv_per_ma (%) | 28.009 | 5.690 | **5.690** ✗ | -1.355 | 66.323 | 5.000 |
   | line_reg_mv_per_v (%) | 19.587 | 3.678 | **3.678** ✓ | -0.082 | 7.132 | 5.000 |
   | psrr_db (dB) | 3.274 | 0.344 | **0.344** ✓ | -0.172 | 0.405 | 1.000 |
   | lg_db (dB) | 2.904 | 0.336 | **0.336** ✓ | 0.138 | 8.791 | 1.000 |
   | ugf_khz (%) | 5.686 | 3.061 | **2.921** ✓ | 1.276 | 3.336 | 5.000 |
   | pm_deg (deg) | 0.936 | 1.323 | **0.679** ✓ | 0.164 | 0.764 | 2.000 |
   | pm_max_deg (deg) | 0.984 | 1.704 | **1.072** ✓ | 0.303 | 1.335 | 2.000 |
   | vnoise_nv_rthz (%) | 6.414 | 4.573 | **2.888** ✓ | -0.887 | 5.642 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `vout_v` offset, `isup_ua` offset, `iq_ua` offset, `load_reg_mv_per_ma` none, `line_reg_mv_per_v` none, `psrr_db` offset, `lg_db` none, `ugf_khz` offset, `pm_deg` offset, `pm_max_deg` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.id_w | pload.gm_id | nmir.id_w | bias.id_w | pass.gm_id | pair.L | pload.L | nmir.L | bias.L | pass.L | B | K_tail | K_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 8 | 0.256 | 7.35 | 2.08 | 1.03 | 15.5 | 0.7 | 2 | 2.5 | 0.8 | 0.7 | 9.69 | 0.49 | 1.51 | load_reg_mv_per_ma | -66.323 % |
   | 25 | 1.22 | 6.54 | 6.54 | 1.59 | 12.6 | 0.5 | 3 | 3 | 1 | 0.6 | 2.25 | 1.71 | 0.236 | load_reg_mv_per_ma | -10.097 % |
   | 26 | 0.123 | 5.73 | 1.09 | 1.71 | 6.2 | 0.7 | 0.8 | 4 | 1.5 | 0.8 | 5.74 | 1.55 | 1.23 | load_reg_mv_per_ma | +6.797 % |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 1. Of 90 candidates, 84 were realisable; rejected — width out of range: 4, MMIR2 not saturated: 2.
2. **Simulate.** 30 points × 5 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.012 | 0.001 | **0.001** ✓ | -0.000 | 0.003 | 0.003 |
   | isup_ua (%) | 1.642 | 0.472 | **0.417** ✓ | -0.167 | 0.472 | 3.000 |
   | iq_ua (%) | 2.827 | 0.741 | **0.626** ✓ | -0.252 | 0.717 | 3.000 |
   | load_reg_mv_per_ma (%) | 28.313 | 6.714 | **6.714** ✗ | -0.470 | 12.734 | 5.000 |
   | line_reg_mv_per_v (%) | 29.888 | 7.612 | **7.612** ✗ | -1.501 | 15.272 | 5.000 |
   | psrr_db (dB) | 3.013 | 0.601 | **0.429** ✓ | -0.124 | 1.065 | 1.000 |
   | lg_db (dB) | 3.183 | 0.392 | **0.392** ✓ | -0.151 | 0.467 | 1.000 |
   | ugf_khz (%) | 4.689 | 2.794 | **1.735** ✓ | 0.180 | 2.148 | 5.000 |
   | pm_deg (deg) | 1.338 | 1.296 | **0.489** ✓ | 0.157 | 0.646 | 2.000 |
   | pm_max_deg (deg) | 1.585 | 1.540 | **0.662** ✓ | 0.207 | 0.770 | 2.000 |
   | vnoise_nv_rthz (%) | 3.807 | 4.607 | **2.437** ✓ | -0.012 | 3.131 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `vout_v` none, `isup_ua` offset, `iq_ua` offset, `load_reg_mv_per_ma` none, `line_reg_mv_per_v` none, `psrr_db` offset, `lg_db` offset, `ugf_khz` offset, `pm_deg` offset, `pm_max_deg` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.id_w | pload.gm_id | nmir.id_w | bias.id_w | pass.gm_id | pair.L | pload.L | nmir.L | bias.L | pass.L | B | K_tail | K_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 20 | 0.846 | 6.31 | 8.06 | 4.35 | 7.02 | 0.5 | 2 | 1.5 | 0.7 | 0.6 | 2.94 | 2.6 | 0.542 | line_reg_mv_per_v | -15.272 % |
   | 5 | 0.984 | 3.81 | 3.95 | 4.07 | 11.6 | 0.8 | 2 | 1.5 | 0.6 | 0.7 | 5.83 | 2.14 | 0.776 | load_reg_mv_per_ma | -12.734 % |
   | 1 | 0.753 | 5.11 | 4.62 | 4 | 8.52 | 0.5 | 1.5 | 2.5 | 0.6 | 0.8 | 3.6 | 2.78 | 0.942 | line_reg_mv_per_v | -9.653 % |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 2. Of 90 candidates, 88 were realisable; rejected — width out of range: 2.
2. **Simulate.** 30 points × 5 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.007 | 0.001 | **0.001** ✓ | -0.002 | 0.037 | 0.003 |
   | isup_ua (%) | 2.306 | 0.336 | **0.237** ✓ | -0.107 | 3.570 | 3.000 |
   | iq_ua (%) | 4.652 | 0.590 | **0.352** ✓ | -0.212 | 6.225 | 3.000 |
   | load_reg_mv_per_ma (%) | 21.418 | 5.755 | **5.755** ✗ | -0.176 | 12.000 | 5.000 |
   | line_reg_mv_per_v (%) | 29.166 | 8.944 | **8.944** ✗ | -5.461 | 93.425 | 5.000 |
   | psrr_db (dB) | 2.508 | 0.450 | **0.176** ✓ | 0.826 | 25.379 | 1.000 |
   | lg_db (dB) | 2.249 | 0.383 | **0.233** ✓ | -0.040 | 1.541 | 1.000 |
   | ugf_khz (%) | 5.091 | 2.824 | **1.595** ✓ | -0.598 | 3.843 | 5.000 |
   | pm_deg (deg) | 1.075 | 1.191 | **0.368** ✓ | -0.015 | 1.072 | 2.000 |
   | pm_max_deg (deg) | 1.177 | 1.383 | **0.452** ✓ | -0.105 | 0.782 | 2.000 |
   | vnoise_nv_rthz (%) | 3.773 | 4.161 | **2.027** ✓ | 0.693 | 3.246 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `vout_v` none, `isup_ua` offset, `iq_ua` offset, `load_reg_mv_per_ma` none, `line_reg_mv_per_v` none, `psrr_db` none, `lg_db` offset, `ugf_khz` offset, `pm_deg` offset, `pm_max_deg` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.id_w | pload.gm_id | nmir.id_w | bias.id_w | pass.gm_id | pair.L | pload.L | nmir.L | bias.L | pass.L | B | K_tail | K_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 6 | 1.45 | 5.76 | 9.68 | 1.34 | 8.35 | 0.7 | 2 | 2 | 0.5 | 0.7 | 3.99 | 1.71 | 1.02 | psrr_db | +25.379 dB |
   | 19 | 1.65 | 5.48 | 7.21 | 1.4 | 11.4 | 0.7 | 1.2 | 1.5 | 0.5 | 0.7 | 4.18 | 1.96 | 1.31 | line_reg_mv_per_v | -13.944 % |
   | 1 | 1.73 | 7.57 | 9.81 | 1.02 | 11.4 | 0.7 | 2 | 2 | 0.7 | 0.5 | 2.96 | 1.18 | 1.23 | line_reg_mv_per_v | -9.375 % |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 3. Of 90 candidates, 86 were realisable; rejected — width out of range: 4.
2. **Simulate.** 30 points × 5 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.007 | 0.002 | **0.002** ✓ | -0.001 | 0.003 | 0.003 |
   | isup_ua (%) | 2.181 | 0.427 | **0.258** ✓ | 0.089 | 0.306 | 3.000 |
   | iq_ua (%) | 3.855 | 0.725 | **0.445** ✓ | 0.168 | 0.540 | 3.000 |
   | load_reg_mv_per_ma (%) | 16.666 | 6.539 | **6.539** ✗ | 3.106 | 7.309 | 5.000 |
   | line_reg_mv_per_v (%) | 18.168 | 6.018 | **6.018** ✗ | 1.691 | 8.359 | 5.000 |
   | psrr_db (dB) | 1.585 | 0.539 | **0.539** ✓ | -0.405 | 1.394 | 1.000 |
   | lg_db (dB) | 1.633 | 0.324 | **0.133** ✓ | -0.073 | 0.209 | 1.000 |
   | ugf_khz (%) | 4.077 | 2.837 | **0.872** ✓ | -0.270 | 1.383 | 5.000 |
   | pm_deg (deg) | 1.162 | 1.258 | **0.308** ✓ | 0.152 | 0.315 | 2.000 |
   | pm_max_deg (deg) | 1.215 | 1.436 | **0.398** ✓ | 0.181 | 0.455 | 2.000 |
   | vnoise_nv_rthz (%) | 2.629 | 3.877 | **1.054** ✓ | 0.204 | 1.455 | 5.000 |

4. **Refit tier 2** on all 32 SPICE points so far — the form cross-validation chose: `vout_v` offset, `isup_ua` offset, `iq_ua` offset, `load_reg_mv_per_ma` offset, `line_reg_mv_per_v` offset, `psrr_db` offset, `lg_db` offset, `ugf_khz` offset, `pm_deg` offset, `pm_max_deg` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.id_w | pload.gm_id | nmir.id_w | bias.id_w | pass.gm_id | pair.L | pload.L | nmir.L | bias.L | pass.L | B | K_tail | K_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 27 | 1.21 | 6.96 | 5.97 | 1.73 | 10 | 0.6 | 1.2 | 2.5 | 0.7 | 0.7 | 4.03 | 1.39 | 0.723 | line_reg_mv_per_v | +8.359 % |
   | 7 | 1.26 | 7.95 | 7.42 | 1.5 | 10.7 | 0.6 | 1.2 | 2 | 0.7 | 0.6 | 4.33 | 1.95 | 0.821 | load_reg_mv_per_ma | +7.309 % |
   | 18 | 1.34 | 6.71 | 5.44 | 2.1 | 9.27 | 0.7 | 1.2 | 2 | 0.7 | 0.6 | 4.64 | 1.4 | 1.09 | load_reg_mv_per_ma | +7.127 % |

![Pass 4: error distributions](plots/pass-4.png)

### Pass 5

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 4. Of 90 candidates, 84 were realisable; rejected — width out of range: 6.
2. **Simulate.** 30 points × 5 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.008 | 0.002 | **0.002** ✓ | 0.000 | 0.003 | 0.003 |
   | isup_ua (%) | 1.985 | 0.391 | **0.199** ✓ | 0.018 | 0.285 | 3.000 |
   | iq_ua (%) | 3.348 | 0.683 | **0.337** ✓ | 0.028 | 0.423 | 3.000 |
   | load_reg_mv_per_ma (%) | 16.756 | 7.945 | **4.757** ✓ | 0.620 | 5.993 | 5.000 |
   | line_reg_mv_per_v (%) | 16.731 | 8.417 | **8.167** ✗ | 0.187 | 12.973 | 5.000 |
   | psrr_db (dB) | 1.623 | 0.515 | **0.242** ✓ | 0.029 | 0.491 | 1.000 |
   | lg_db (dB) | 1.649 | 0.370 | **0.130** ✓ | -0.006 | 0.178 | 1.000 |
   | ugf_khz (%) | 3.495 | 2.961 | **0.943** ✓ | -0.029 | 1.021 | 5.000 |
   | pm_deg (deg) | 0.864 | 1.185 | **0.214** ✓ | -0.020 | 0.338 | 2.000 |
   | pm_max_deg (deg) | 1.114 | 1.349 | **0.339** ✓ | -0.044 | 0.465 | 2.000 |
   | vnoise_nv_rthz (%) | 2.575 | 4.043 | **1.116** ✓ | -0.049 | 1.542 | 5.000 |

4. **Refit tier 2** on all 58 SPICE points so far — the form cross-validation chose: `vout_v` offset, `isup_ua` offset, `iq_ua` offset, `load_reg_mv_per_ma` offset, `line_reg_mv_per_v` offset, `psrr_db` offset, `lg_db` offset, `ugf_khz` offset, `pm_deg` offset, `pm_max_deg` offset, `vnoise_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.id_w | pload.gm_id | nmir.id_w | bias.id_w | pass.gm_id | pair.L | pload.L | nmir.L | bias.L | pass.L | B | K_tail | K_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 23 | 1.07 | 6.9 | 5.87 | 1.51 | 8.71 | 0.7 | 1.2 | 1.5 | 0.6 | 0.5 | 3.56 | 2.09 | 0.748 | line_reg_mv_per_v | -12.973 % |
   | 8 | 1.06 | 8.08 | 7.08 | 1.68 | 8.65 | 0.7 | 1.5 | 1.5 | 0.5 | 0.7 | 4.11 | 1.54 | 0.834 | line_reg_mv_per_v | -9.903 % |
   | 13 | 0.804 | 6.73 | 7.58 | 2.14 | 9.24 | 0.8 | 1.5 | 2.5 | 0.6 | 0.7 | 3.83 | 1.35 | 0.878 | line_reg_mv_per_v | +9.865 % |

![Pass 5: error distributions](plots/pass-5.png)

### Pass 6

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 5. Of 90 candidates, 84 were realisable; rejected — width out of range: 6.
2. **Simulate.** 30 points × 5 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.008 | 0.002 | **0.001** ✓ | 0.000 | 0.002 | 0.003 |
   | isup_ua (%) | 2.120 | 0.432 | **0.210** ✓ | -0.016 | 0.216 | 3.000 |
   | iq_ua (%) | 3.601 | 0.736 | **0.333** ✓ | -0.032 | 0.416 | 3.000 |
   | load_reg_mv_per_ma (%) | 20.514 | 7.003 | **6.860** ✗ | -1.584 | 9.799 | 5.000 |
   | line_reg_mv_per_v (%) | 25.328 | 8.546 | **9.456** ✗ | -2.896 | 11.723 | 5.000 |
   | psrr_db (dB) | 2.108 | 0.494 | **0.184** ✓ | -0.001 | 0.670 | 1.000 |
   | lg_db (dB) | 2.033 | 0.327 | **0.105** ✓ | 0.001 | 0.191 | 1.000 |
   | ugf_khz (%) | 3.313 | 2.858 | **0.716** ✓ | -0.011 | 1.172 | 5.000 |
   | pm_deg (deg) | 0.944 | 1.217 | **0.156** ✓ | -0.020 | 0.263 | 2.000 |
   | pm_max_deg (deg) | 1.044 | 1.354 | **0.253** ✓ | -0.024 | 0.414 | 2.000 |
   | vnoise_nv_rthz (%) | 2.283 | 3.844 | **0.998** ✓ | 0.135 | 1.503 | 5.000 |

4. **Refit tier 2** on all 78 SPICE points so far — the form cross-validation chose: `vout_v` offset, `isup_ua` linear, `iq_ua` linear, `load_reg_mv_per_ma` offset, `line_reg_mv_per_v` none, `psrr_db` linear, `lg_db` linear, `ugf_khz` linear, `pm_deg` linear, `pm_max_deg` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.id_w | pload.gm_id | nmir.id_w | bias.id_w | pass.gm_id | pair.L | pload.L | nmir.L | bias.L | pass.L | B | K_tail | K_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 27 | 1.25 | 7.5 | 9.27 | 1.77 | 8.83 | 0.8 | 1.2 | 1.5 | 0.6 | 0.6 | 3.79 | 1.8 | 1.07 | line_reg_mv_per_v | -11.723 % |
   | 0 | 1.07 | 7.99 | 7.13 | 1.55 | 8.6 | 0.7 | 1.2 | 2 | 0.6 | 0.5 | 3.37 | 1.68 | 0.77 | line_reg_mv_per_v | -10.727 % |
   | 21 | 0.995 | 6.86 | 8.83 | 1.39 | 9.79 | 0.7 | 1.5 | 2 | 0.7 | 0.5 | 4.2 | 1.97 | 0.818 | line_reg_mv_per_v | -10.137 % |

![Pass 6: error distributions](plots/pass-6.png)

### Pass 7

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 6. Of 90 candidates, 85 were realisable; rejected — width out of range: 5.
2. **Simulate.** 30 points × 5 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.007 | 0.002 | **0.001** ✓ | 0.000 | 0.003 | 0.003 |
   | isup_ua (%) | 2.130 | 0.402 | **0.161** ✓ | 0.033 | 0.337 | 3.000 |
   | iq_ua (%) | 3.567 | 0.653 | **0.279** ✓ | 0.056 | 0.581 | 3.000 |
   | load_reg_mv_per_ma (%) | 19.980 | 7.522 | **4.600** ✓ | -0.494 | 6.955 | 5.000 |
   | line_reg_mv_per_v (%) | 20.473 | 9.850 | **9.850** ✗ | 1.206 | 14.851 | 5.000 |
   | psrr_db (dB) | 1.756 | 0.617 | **1.171** ✗ | -0.331 | 3.896 | 1.000 |
   | lg_db (dB) | 1.910 | 0.350 | **0.132** ✓ | -0.015 | 0.406 | 1.000 |
   | ugf_khz (%) | 3.344 | 2.813 | **1.702** ✓ | 0.382 | 6.232 | 5.000 |
   | pm_deg (deg) | 1.010 | 1.157 | **0.120** ✓ | -0.037 | 0.208 | 2.000 |
   | pm_max_deg (deg) | 1.126 | 1.337 | **0.185** ✓ | -0.043 | 0.555 | 2.000 |
   | vnoise_nv_rthz (%) | 2.480 | 4.084 | **0.764** ✓ | -0.029 | 0.983 | 5.000 |

4. **Refit tier 2** on all 119 SPICE points so far — the form cross-validation chose: `vout_v` offset, `isup_ua` linear, `iq_ua` linear, `load_reg_mv_per_ma` linear, `line_reg_mv_per_v` linear, `psrr_db` linear, `lg_db` linear, `ugf_khz` linear, `pm_deg` linear, `pm_max_deg` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.id_w | pload.gm_id | nmir.id_w | bias.id_w | pass.gm_id | pair.L | pload.L | nmir.L | bias.L | pass.L | B | K_tail | K_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 10 | 0.71 | 6.09 | 6.83 | 1.54 | 9.68 | 0.7 | 1 | 2 | 0.6 | 0.6 | 3.88 | 1.34 | 0.761 | psrr_db | -3.896 dB |
   | 0 | 1.08 | 7.16 | 9.17 | 1.97 | 8.83 | 0.6 | 1.2 | 1.5 | 0.6 | 0.6 | 4.12 | 1.91 | 0.729 | line_reg_mv_per_v | -14.851 % |
   | 18 | 1.29 | 6.58 | 6.36 | 1.25 | 9.04 | 0.8 | 1.2 | 1.5 | 0.7 | 0.6 | 3.39 | 1.82 | 0.869 | line_reg_mv_per_v | -13.816 % |

![Pass 7: error distributions](plots/pass-7.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| vout_v (V) | offset | 0.0011 | -0.000 | 0.002 | 0.091 | 270 |
| isup_ua (%) | linear | 0.0012 (ln) | 0.690 | 3.136 | 11.067 | 270 |
| iq_ua (%) | linear | 0.0020 (ln) | 1.175 | 4.786 | 19.232 | 270 |
| load_reg_mv_per_ma (%) | linear | 0.0226 (ln) | -1.047 | 7.655 | 70.532 | 270 |
| line_reg_mv_per_v (%) | linear | 0.0264 (ln) | -7.031 | 30.089 | 96.283 | 270 |
| psrr_db (dB) | linear | 0.1714 | 2.531 | 8.168 | 40.040 | 270 |
| lg_db (dB) | linear | 0.0473 | 0.109 | 0.289 | 9.132 | 270 |
| ugf_khz (%) | linear | 0.0039 (ln) | 3.675 | 11.915 | 57.868 | 270 |
| pm_deg (deg) | linear | 0.0714 | -0.455 | 1.566 | 4.660 | 270 |
| pm_max_deg (deg) | linear | 0.0495 | -0.304 | 1.238 | 3.237 | 270 |
| vnoise_nv_rthz (%) | linear | 0.0042 (ln) | -1.273 | 4.745 | 13.922 | 270 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| vout_v (V) | pass.L | -0.19 | 0.002 | 0.001 | yes |
| isup_ua (%) | pair.id_w | -0.26 | 0.402 | 0.161 | yes |
| iq_ua (%) | pair.id_w | -0.19 | 0.653 | 0.279 | yes |
| load_reg_mv_per_ma (%) | K_tail | +0.12 | 7.522 | 4.600 | yes |
| line_reg_mv_per_v (%) | MDL.W | +0.11 | 9.850 | 9.850 | no |
| psrr_db (dB) | pass.L | +0.14 | 0.617 | 1.171 | no |
| lg_db (dB) | K_tail | -0.21 | 0.350 | 0.132 | yes |
| ugf_khz (%) | MOT.W | -0.26 | 2.813 | 1.702 | yes |
| pm_deg (deg) | B | +0.41 | 1.157 | 0.120 | yes |
| pm_max_deg (deg) | B | +0.56 | 1.337 | 0.185 | yes |
| vnoise_nv_rthz (%) | pair.L | +0.32 | 4.084 | 0.764 | yes |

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
