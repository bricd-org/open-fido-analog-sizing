# Forward model — ldo-tt08

Generated 2026-11-29 23:10 by `asz forward ldo-tt08`. Topology `ldo_tt08`; testbenches `siso_ldo_OP`, `siso_ldo_REG`, `siso_ldo_LOOP`, `siso_ldo_PSRR`, `siso_ldo_NOISE`, `siso_ldo_TRAN`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Converged at pass 0.** Every metric's 90th-percentile error on fresh points is inside its tolerance.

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
| pair | MDL, MDR | ID/W 0.005 – 1 µA/µm | 0.5 – 4 |
| pload | MMIRL, MMIRR, MMIRL1, MO | 5 – 18 | 0.5 – 4 |
| nmir | MMIRL2, MMIR3 | ID/W 0.03 – 3 µA/µm | 0.5 – 4 |
| bias | MMIR1, MMIR2, MOB | ID/W 0.05 – 5 µA/µm | 0.5 – 4 |
| pass | MOT | 8 – 20 | 0.5 – 1 |

- `B`: 2 – 8 (the width ratio MO/MMIRR)

- `K_tail`: 0.5 – 3 (the width ratio MMIR2/MMIR1)

- `K_out`: 1 – 10 (the width ratio MOB/MMIR1)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| MMIRL1 | 1 × 1 of 20 | 2 × 1 (1–10 × 1–1) | 5.97 (0.995–19) | 5.87 × 5.97 |
| MMIRL | 1 × 1 of 20 | 2 × 1 (1–10 × 1–1) | 5.97 (0.995–19) | 5.87 × 5.97 |
| MMIRR | 1 × 1 of 20 | 2 × 1 (1–10 × 1–1) | 5.97 (0.995–19) | 5.87 × 5.97 |
| MO | 1 × 5 of 20 | 6 × 2 (2–26 × 1–3) | 5.49 (0.837–18.1) | 14 × 7.51 |
| MOT | 1 × 20 of 20 | 18 × 1 (6–74 × 1–4) | 17 (5.7–19.9) | 18.1 × 17 |
| MDL | 1 × 5 of 20 | 8 × 1 (2–38 × 1–3) | 13.6 (2.16–21.2) | 17.2 × 13.6 |
| MDR | 1 × 5 of 20 | 8 × 1 (2–38 × 1–3) | 13.6 (2.16–21.2) | 17.2 × 13.6 |
| MMIR1 | 1 × 1 of 20 | 4 × 1 (1–14 × 1–1) | 7.57 (1.32–18.7) | 7.83 × 7.57 |
| MMIR2 | 1 × 1 of 20 | 4 × 1 (1–22 × 1–2) | 7.45 (0.772–19.3) | 8.11 × 7.82 |
| MOB | 1 × 4 of 20 | 7 × 2 (1–43 × 1–4) | 7.54 (1.09–18.3) | 15.5 × 9.48 |
| MMIRL2 | 1 × 1 of 20 | 4 × 1 (1–18 × 1–2) | 5.6 (0.459–19.8) | 6.05 × 5.6 |
| MMIR3 | 1 × 5 of 20 | 8 × 2 (1–32 × 1–8) | 4.82 (0.437–20) | 13.8 × 8.81 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| vout_v | 1.772 | 1.772 | +0.000 V |
| isup_ua | 139.9 | 139.9 | -0.005 % |
| iq_ua | 89.87 | 89.88 | -0.009 % |
| load_reg_mv_per_ma | 2.43 | 2.334 | +2.417 % |
| line_reg_mv_per_v | 4.383 | 4.318 | +1.086 % |
| psrr_db | 47.3 | 47.43 | -0.130 dB |
| lg_db | 76.99 | 77.11 | -0.126 dB |
| ugf_khz | 3821 | 3846 | -0.650 % |
| pm_deg | 72.77 | 71.64 | +1.127 deg |
| pm_max_deg | 92.88 | 91.67 | +1.212 deg |
| vnoise_nv_rthz | 69.85 | 68.88 | +1.412 % |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MMIRL1 | 4.974 µA | 4.974 µA | 10.83 | 10.89 | 1.1523 | 1.1522 | 2.4368 | 2.4369 |
| MMIRL | 4.658 µA | 4.658 µA | 11.05 | 11.11 | 1.1523 | 1.1522 | 1.1523 | 1.1521 |
| MMIRR | 5.109 µA | 5.109 µA | 10.69 | 10.75 | 1.1605 | 1.1606 | 1.1605 | 1.1605 |
| MO | 25.229 µA | 25.230 µA | 10.72 | 10.78 | 1.1605 | 1.1606 | 0.9474 | 0.9499 |
| MOT | 99.940 µA | 99.946 µA | 16.39 | 16.83 | 0.9474 | 0.9500 | 1.5279 | 1.5280 |
| MDL | 4.658 µA | 4.658 µA | 18.24 | 19.37 | 0.8870 | 0.8877 | 1.8348 | 1.8354 |
| MDR | 5.109 µA | 5.109 µA | 18.20 | 19.30 | 0.8919 | 0.8925 | 1.8266 | 1.8269 |
| MMIR1 | 10.000 µA | 10.000 µA | 12.12 | 12.06 | 0.9149 | 0.9147 | 0.9149 | 0.9146 |
| MMIR2 | 9.767 µA | 9.767 µA | 12.05 | 12.00 | 0.9149 | 0.9147 | 0.3130 | 0.3122 |
| MOB | 40.348 µA | 40.347 µA | 12.11 | 12.05 | 0.9149 | 0.9147 | 1.7721 | 1.7717 |
| MMIRL2 | 4.974 µA | 4.974 µA | 14.90 | 14.90 | 0.8632 | 0.8629 | 0.8632 | 0.8628 |
| MMIR3 | 25.228 µA | 25.229 µA | 14.88 | 14.88 | 0.8632 | 0.8629 | 2.3526 | 2.3498 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge. Every width is a finger's — ngspice bins a multi-finger transistor by W/nf — and the same transistor drawn as three fingers gives the share of Cdd and Css one diffusion strip carries, which a plan's shared strips save (JD, JS).

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor | JD strip share | JS strip share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nfet_g5v0d10v5 | 28 × 11 × 3 × 9 × 2 | -51.1 … +38.4 | 0.80 … 3.50 | 0.93 … 1.06 | 0.82 … 1.25 | 0.91 … 1.19 | 0.07 … 0.66 | 0.06 … 0.44 |
| pfet_g5v0d10v5 | 25 × 11 × 3 × 9 × 2 | -102.0 … +24.3 | 0.51 … 2.46 | 0.94 … 1.08 | 0.73 … 1.42 | 0.85 … 1.30 | 0.09 … 0.65 | 0.07 … 0.47 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | vout_v (V) | isup_ua (%) | iq_ua (%) | load_reg_mv_per_ma (%) | line_reg_mv_per_v (%) | psrr_db (dB) | lg_db (dB) | ugf_khz (%) | pm_deg (deg) | pm_max_deg (deg) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.001**<br><sub>tables 0.009 · widths 0.001</sub> | **0.111**<br><sub>tables 1.524 · widths 0.111</sub> | **0.156**<br><sub>tables 2.178 · widths 0.156</sub> | **4.566**<br><sub>tables 16.716 · widths 4.566</sub> | **3.660**<br><sub>tables 19.114 · widths 3.660</sub> | **0.179**<br><sub>tables 2.424 · widths 0.179</sub> | **0.165**<br><sub>tables 2.015 · widths 0.165</sub> | **1.671**<br><sub>tables 7.012 · widths 1.671</sub> | **0.782**<br><sub>tables 1.669 · widths 0.782</sub> | **1.156**<br><sub>tables 1.878 · widths 1.156</sub> | **1.564**<br><sub>tables 6.819 · widths 1.564</sub> |
| tolerance | | 0.003 | 3.000 | 3.000 | 5.000 | 5.000 | 1.000 | 1.000 | 5.000 | 2.000 | 2.000 | 5.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 180 candidates, 149 were realisable; rejected — MMIR2 not saturated: 20, width out of range: 11.
2. **Simulate.** 60 points × 5 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.009 | 0.001 | **0.001** ✓ | 0.000 | 0.002 | 0.003 |
   | isup_ua (%) | 1.524 | 0.111 | **0.111** ✓ | -0.024 | 0.192 | 3.000 |
   | iq_ua (%) | 2.178 | 0.156 | **0.156** ✓ | -0.036 | 0.285 | 3.000 |
   | load_reg_mv_per_ma (%) | 16.716 | 4.566 | **4.566** ✓ | 0.803 | 10.078 | 5.000 |
   | line_reg_mv_per_v (%) | 19.114 | 3.660 | **3.660** ✓ | 0.399 | 7.967 | 5.000 |
   | psrr_db (dB) | 2.424 | 0.179 | **0.179** ✓ | -0.024 | 0.380 | 1.000 |
   | lg_db (dB) | 2.015 | 0.165 | **0.165** ✓ | 0.011 | 0.303 | 1.000 |
   | ugf_khz (%) | 7.012 | 1.671 | **1.671** ✓ | 0.444 | 4.067 | 5.000 |
   | pm_deg (deg) | 1.669 | 0.782 | **0.782** ✓ | 0.502 | 1.466 | 2.000 |
   | pm_max_deg (deg) | 1.878 | 1.156 | **1.156** ✓ | 0.663 | 2.783 | 2.000 |
   | vnoise_nv_rthz (%) | 6.819 | 1.564 | **1.564** ✓ | 0.010 | 2.143 | 5.000 |

4. **Refit tier 2** on all 60 SPICE points so far — the form cross-validation chose: `vout_v` offset, `isup_ua` offset, `iq_ua` offset, `load_reg_mv_per_ma` linear, `line_reg_mv_per_v` linear, `psrr_db` none, `lg_db` none, `ugf_khz` linear, `pm_deg` offset, `pm_max_deg` linear, `vnoise_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.id_w | pload.gm_id | nmir.id_w | bias.id_w | pass.gm_id | pair.L | pload.L | nmir.L | bias.L | pass.L | B | K_tail | K_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 23 | 0.0629 | 9.21 | 0.0529 | 1.41 | 18.3 | 4 | 1.2 | 3 | 0.6 | 0.6 | 5.21 | 0.666 | 1.58 | load_reg_mv_per_ma | +10.078 % |
   | 28 | 0.07 | 11.9 | 0.664 | 0.54 | 17.9 | 1.2 | 0.8 | 2.5 | 3 | 0.8 | 2.77 | 0.752 | 4.42 | load_reg_mv_per_ma | +7.254 % |
   | 13 | 0.141 | 16.7 | 0.187 | 0.439 | 18.6 | 2 | 0.7 | 2 | 2 | 0.5 | 6.31 | 2.78 | 3.4 | pm_max_deg | +2.783 deg |

![Pass 0: error distributions](plots/pass-0.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| vout_v (V) | offset | 0.0005 | -0.000 | 0.001 | 0.002 | 60 |
| isup_ua (%) | offset | 0.0006 (ln) | 0.000 | 0.091 | 0.168 | 60 |
| iq_ua (%) | offset | 0.0008 (ln) | 0.000 | 0.125 | 0.249 | 60 |
| load_reg_mv_per_ma (%) | linear | 0.0170 (ln) | 0.033 | 3.359 | 5.499 | 60 |
| line_reg_mv_per_v (%) | linear | 0.0157 (ln) | 0.014 | 2.977 | 3.942 | 60 |
| psrr_db (dB) | none | 0.1104 | -0.024 | 0.179 | 0.380 | 60 |
| lg_db (dB) | none | 0.1013 | 0.011 | 0.165 | 0.303 | 60 |
| ugf_khz (%) | linear | 0.0090 (ln) | 0.002 | 1.101 | 2.006 | 60 |
| pm_deg (deg) | offset | 0.2951 | 0.000 | 0.332 | 1.377 | 60 |
| pm_max_deg (deg) | linear | 0.4105 | 0.000 | 0.363 | 1.085 | 60 |
| vnoise_nv_rthz (%) | none | 0.0104 (ln) | 0.010 | 1.564 | 2.143 | 60 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| vout_v (V) | pair.id_w | +0.34 | 0.001 | 0.001 | yes |
| isup_ua (%) | pair.id_w | -0.39 | 0.111 | 0.111 | yes |
| iq_ua (%) | pair.id_w | -0.39 | 0.156 | 0.156 | yes |
| load_reg_mv_per_ma (%) | MDL.W | -0.35 | 4.566 | 4.566 | yes |
| line_reg_mv_per_v (%) | MDL.W | -0.33 | 3.660 | 3.660 | yes |
| psrr_db (dB) | MDL.W | +0.42 | 0.179 | 0.179 | yes |
| lg_db (dB) | MDL.W | +0.46 | 0.165 | 0.165 | yes |
| ugf_khz (%) | MDL.W | +0.52 | 1.671 | 1.671 | yes |
| pm_deg (deg) | B | +0.45 | 0.782 | 0.782 | yes |
| pm_max_deg (deg) | K_tail | +0.60 | 1.156 | 1.156 | yes |
| vnoise_nv_rthz (%) | pair.L | +0.34 | 1.564 | 1.564 | yes |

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
