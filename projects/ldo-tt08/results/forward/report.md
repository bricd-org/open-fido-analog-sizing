# Forward model — ldo-tt08

Generated 2026-11-26 22:12 by `asz forward ldo-tt08`. Topology `ldo_tt08`; testbenches `siso_ldo_OP`, `siso_ldo_REG`, `siso_ldo_LOOP`, `siso_ldo_PSRR`, `siso_ldo_NOISE`, `siso_ldo_TRAN`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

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
| **+ widths** | + tier 1: each transistor's measured VGS shift, gm, gmb, gds and capacitance factors at its own W, L, VDS, VSB |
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

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| vout_v | 1.773 | 1.772 | +0.001 V |
| isup_ua | 139.7 | 139.9 | -0.170 % |
| iq_ua | 89.64 | 89.88 | -0.266 % |
| load_reg_mv_per_ma | 2.434 | 2.334 | +2.509 % |
| line_reg_mv_per_v | 4.323 | 4.318 | +0.084 % |
| psrr_db | 47.31 | 47.43 | -0.126 dB |
| lg_db | 77 | 77.11 | -0.114 dB |
| ugf_khz | 3809 | 3846 | -0.979 % |
| pm_deg | 72.81 | 71.64 | +1.169 deg |
| pm_max_deg | 92.97 | 91.67 | +1.297 deg |
| vnoise_nv_rthz | 69.83 | 68.88 | +1.370 % |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MMIRL1 | 4.960 µA | 4.960 µA | 10.84 | 10.90 | 1.1520 | 1.1519 | 2.4369 | 2.4371 |
| MMIRL | 4.645 µA | 4.644 µA | 11.06 | 11.12 | 1.1520 | 1.1519 | 1.1520 | 1.1518 |
| MMIRR | 5.122 µA | 5.122 µA | 10.68 | 10.74 | 1.1607 | 1.1608 | 1.1607 | 1.1607 |
| MO | 25.088 µA | 25.081 µA | 10.75 | 10.81 | 1.1607 | 1.1609 | 0.9484 | 0.9508 |
| MOT | 99.863 µA | 99.867 µA | 16.39 | 16.83 | 0.9484 | 0.9509 | 1.5275 | 1.5275 |
| MDL | 4.645 µA | 4.644 µA | 18.24 | 19.37 | 0.8871 | 0.8878 | 1.8351 | 1.8357 |
| MDR | 5.122 µA | 5.122 µA | 18.19 | 19.30 | 0.8923 | 0.8928 | 1.8264 | 1.8268 |
| MMIR1 | 10.000 µA | 10.000 µA | 12.12 | 12.06 | 0.9149 | 0.9147 | 0.9149 | 0.9146 |
| MMIR2 | 9.767 µA | 9.766 µA | 12.05 | 12.00 | 0.9149 | 0.9147 | 0.3129 | 0.3121 |
| MOB | 40.268 µA | 40.266 µA | 12.12 | 12.07 | 0.9149 | 0.9147 | 1.7725 | 1.7721 |
| MMIRL2 | 4.960 µA | 4.960 µA | 14.91 | 14.91 | 0.8631 | 0.8627 | 0.8631 | 0.8627 |
| MMIR3 | 25.088 µA | 25.080 µA | 14.90 | 14.90 | 0.8631 | 0.8627 | 2.3516 | 2.3489 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge.

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor |
| --- | --- | --- | --- | --- | --- | --- |
| nfet_g5v0d10v5 | 28 × 11 × 3 × 9 × 2 | -51.1 … +38.4 | 0.80 … 3.50 | 0.93 … 1.06 | 0.82 … 1.25 | 0.91 … 1.19 |
| pfet_g5v0d10v5 | 25 × 11 × 3 × 9 × 2 | -102.0 … +24.3 | 0.51 … 2.46 | 0.94 … 1.08 | 0.73 … 1.42 | 0.85 … 1.30 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | vout_v (V) | isup_ua (%) | iq_ua (%) | load_reg_mv_per_ma (%) | line_reg_mv_per_v (%) | psrr_db (dB) | lg_db (dB) | ugf_khz (%) | pm_deg (deg) | pm_max_deg (deg) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.001**<br><sub>tables 0.012 · widths 0.001</sub> | **0.127**<br><sub>tables 2.966 · widths 0.127</sub> | **0.200**<br><sub>tables 3.877 · widths 0.200</sub> | **4.620**<br><sub>tables 11.331 · widths 4.620</sub> | **4.916**<br><sub>tables 11.075 · widths 4.916</sub> | **0.143**<br><sub>tables 1.036 · widths 0.143</sub> | **0.159**<br><sub>tables 0.993 · widths 0.159</sub> | **1.733**<br><sub>tables 8.521 · widths 1.733</sub> | **0.798**<br><sub>tables 1.062 · widths 0.798</sub> | **1.189**<br><sub>tables 1.769 · widths 1.189</sub> | **1.684**<br><sub>tables 7.127 · widths 1.684</sub> |
| tolerance | | 0.003 | 3.000 | 3.000 | 5.000 | 5.000 | 1.000 | 1.000 | 5.000 | 2.000 | 2.000 | 5.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 180 candidates, 148 were realisable; rejected — MMIR2 not saturated: 21, width out of range: 11.
2. **Simulate.** 60 points × 5 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.012 | 0.001 | **0.001** ✓ | 0.000 | 0.002 | 0.003 |
   | isup_ua (%) | 2.966 | 0.127 | **0.127** ✓ | -0.015 | 0.250 | 3.000 |
   | iq_ua (%) | 3.877 | 0.200 | **0.200** ✓ | -0.021 | 0.382 | 3.000 |
   | load_reg_mv_per_ma (%) | 11.331 | 4.620 | **4.620** ✓ | 0.648 | 5.878 | 5.000 |
   | line_reg_mv_per_v (%) | 11.075 | 4.916 | **4.916** ✓ | -0.327 | 12.079 | 5.000 |
   | psrr_db (dB) | 1.036 | 0.143 | **0.143** ✓ | 0.001 | 1.150 | 1.000 |
   | lg_db (dB) | 0.993 | 0.159 | **0.159** ✓ | 0.019 | 0.228 | 1.000 |
   | ugf_khz (%) | 8.521 | 1.733 | **1.733** ✓ | 0.425 | 3.206 | 5.000 |
   | pm_deg (deg) | 1.062 | 0.798 | **0.798** ✓ | 0.505 | 1.463 | 2.000 |
   | pm_max_deg (deg) | 1.769 | 1.189 | **1.189** ✓ | 0.662 | 2.795 | 2.000 |
   | vnoise_nv_rthz (%) | 7.127 | 1.684 | **1.684** ✓ | -0.128 | 2.727 | 5.000 |

4. **Refit tier 2** on all 60 SPICE points so far — the form cross-validation chose: `vout_v` linear, `isup_ua` none, `iq_ua` none, `load_reg_mv_per_ma` linear, `line_reg_mv_per_v` none, `psrr_db` none, `lg_db` linear, `ugf_khz` linear, `pm_deg` linear, `pm_max_deg` linear, `vnoise_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.id_w | pload.gm_id | nmir.id_w | bias.id_w | pass.gm_id | pair.L | pload.L | nmir.L | bias.L | pass.L | B | K_tail | K_out | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 45 | 0.489 | 6.85 | 0.0731 | 2.1 | 13.1 | 0.5 | 0.7 | 1.2 | 0.8 | 0.8 | 3.37 | 0.637 | 2.9 | line_reg_mv_per_v | -12.079 % |
   | 24 | 0.616 | 16.9 | 1.38 | 0.44 | 11.7 | 0.6 | 1 | 4 | 2 | 0.6 | 5.4 | 1.12 | 3.26 | line_reg_mv_per_v | -10.657 % |
   | 13 | 0.141 | 16.7 | 0.187 | 0.439 | 18.6 | 2 | 0.7 | 2 | 2 | 0.5 | 6.31 | 2.78 | 3.4 | pm_max_deg | +2.795 deg |

![Pass 0: error distributions](plots/pass-0.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| vout_v (V) | linear | 0.0007 | -0.000 | 0.001 | 0.002 | 60 |
| isup_ua (%) | none | 0.0008 (ln) | -0.015 | 0.127 | 0.250 | 60 |
| iq_ua (%) | none | 0.0011 (ln) | -0.021 | 0.200 | 0.382 | 60 |
| load_reg_mv_per_ma (%) | linear | 0.0152 (ln) | -0.011 | 2.654 | 5.160 | 60 |
| line_reg_mv_per_v (%) | none | 0.0206 (ln) | -0.327 | 4.916 | 12.079 | 60 |
| psrr_db (dB) | none | 0.1813 | 0.001 | 0.143 | 1.150 | 60 |
| lg_db (dB) | linear | 0.0903 | -0.000 | 0.105 | 0.189 | 60 |
| ugf_khz (%) | linear | 0.0082 (ln) | 0.002 | 1.089 | 1.525 | 60 |
| pm_deg (deg) | linear | 0.2350 | -0.000 | 0.273 | 0.619 | 60 |
| pm_max_deg (deg) | linear | 0.3974 | -0.000 | 0.344 | 1.121 | 60 |
| vnoise_nv_rthz (%) | none | 0.0115 (ln) | -0.128 | 1.684 | 2.727 | 60 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| vout_v (V) | MMIRL2.W | +0.39 | 0.001 | 0.001 | yes |
| isup_ua (%) | pair.id_w | -0.26 | 0.127 | 0.127 | yes |
| iq_ua (%) | pair.id_w | -0.27 | 0.200 | 0.200 | yes |
| load_reg_mv_per_ma (%) | pair.id_w | +0.41 | 4.620 | 4.620 | yes |
| line_reg_mv_per_v (%) | pair.L | +0.34 | 4.916 | 4.916 | yes |
| psrr_db (dB) | bias.L | -0.20 | 0.143 | 0.143 | yes |
| lg_db (dB) | MDL.W | +0.52 | 0.159 | 0.159 | yes |
| ugf_khz (%) | MDL.W | +0.55 | 1.733 | 1.733 | yes |
| pm_deg (deg) | K_tail | +0.46 | 0.798 | 0.798 | yes |
| pm_max_deg (deg) | K_tail | +0.61 | 1.189 | 1.189 | yes |
| vnoise_nv_rthz (%) | pair.id_w | +0.46 | 1.684 | 1.684 | yes |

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
