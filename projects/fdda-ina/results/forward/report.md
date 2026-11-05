# Forward model — fdda-ina

Generated 2026-11-05 13:34 by `asz forward fdda-ina`. Topology `fdda_cmfb`; testbenches `dido_fdda_AC`, `dido_fdda_OP`, `dido_fdda_CMRR`, `dido_fdda_PSRR`, `dido_fdda_NOISE`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Converged at pass 1.** Every metric's 90th-percentile error on fresh points is inside its tolerance.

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
| **+ widths** | + tier 1: each transistor's measured VGS shift, gds and capacitance factors at its own W, L, VDS, VSB |
| **surrogate** | + tier 2: the per-metric residual model fitted after the previous pass |

## 2 · Design space

| group | devices | gm/ID [S/A] | L [µm] |
| --- | --- | --- | --- |
| pair | MP1, MP2, MP3, MP4 | 17 – 21 | 0.3 – 0.8 |
| tail | MP11, MP12 | 11 – 16 | 0.3 – 2 |
| sink | MN9, MN10, MN7, MN8 | 9 – 15 | 0.5 – 3 |
| ncasc | MN3, MN4 | 12 – 18 | 1 – 3 |
| pcasc | MP7, MP8 | 11 – 17 | 0.3 – 2 |
| pload | MP13, MP5, MP6 | 11 – 17 | 1 – 3 |
| cmfb_pair | MN1, MN2, MN5, MN6 | 16 – 24 | 1 – 3 |
| cmfb_load | MP9, MP10 | 11 – 17 | 1 – 3 |

- `I_tail`: 2 – 10 µA (MP11's drain current, solved through V1)

- `I_casc`: 0.6 – 4 µA (MN3's drain current, solved through V2)

- `V_fold`: 0.2 – 0.45 V (the voltage at MN9.d, held by solving V3)

- `V_load`: 1.3 – 1.6 V (the voltage at MP5.d, held by solving V4)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| gain_db | 75.03 | 74.53 | +0.494 dB |
| gbw_mhz | 2.174 | 2.146 | +1.287 % |
| pm_deg | 73.93 | 73.42 | +0.510 deg |
| power_uw | 37.8 | 37.79 | +0.007 % |
| vocm_v | 0.9473 | 0.9497 | -0.002 V |
| vnoise_nv_rthz | 786.2 | 777 | +1.189 % |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MP1 | 3.337 µA | 3.412 µA | 18.31 | 18.50 | 0.7505 | 0.7509 | 1.3242 | 1.3220 |
| MP2 | 1.345 µA | 1.292 µA | 20.22 | 20.73 | 0.7032 | 0.7012 | 1.3242 | 1.3220 |
| MP3 | 3.337 µA | 3.412 µA | 18.31 | 18.50 | 0.7505 | 0.7509 | 1.3242 | 1.3220 |
| MP4 | 1.345 µA | 1.292 µA | 20.22 | 20.73 | 0.7032 | 0.7012 | 1.3242 | 1.3220 |
| MP5 | 0.568 µA | 0.547 µA | 16.03 | 16.19 | 1.0660 | 1.0640 | 0.3948 | 0.3979 |
| MP6 | 0.568 µA | 0.547 µA | 16.03 | 16.19 | 1.0660 | 1.0640 | 0.3948 | 0.3979 |
| MP7 | 0.568 µA | 0.547 µA | 14.41 | 14.13 | 1.0662 | 1.0627 | 0.4579 | 0.4516 |
| MP8 | 0.568 µA | 0.547 µA | 14.41 | 14.13 | 1.0662 | 1.0627 | 0.4579 | 0.4516 |
| MP11 | 4.682 µA | 4.703 µA | 10.15 | 10.00 | 1.1022 | 1.1015 | 0.1495 | 0.1477 |
| MP12 | 4.682 µA | 4.703 µA | 10.15 | 10.00 | 1.1022 | 1.1015 | 0.1495 | 0.1477 |
| MN3 | 0.568 µA | 0.547 µA | 15.80 | 15.18 | 0.7339 | 0.7312 | 0.6210 | 0.6207 |
| MN4 | 0.568 µA | 0.547 µA | 15.80 | 15.18 | 0.7339 | 0.7312 | 0.6210 | 0.6207 |
| MN9 | 5.250 µA | 5.250 µA | 12.39 | 12.15 | 0.7133 | 0.7131 | 0.3263 | 0.3285 |
| MN10 | 5.250 µA | 5.250 µA | 12.39 | 12.15 | 0.7133 | 0.7131 | 0.3263 | 0.3285 |
| MN1 | 3.939 µA | 3.990 µA | 22.30 | 22.50 | 0.6225 | 0.6236 | 0.3356 | 0.3332 |
| MN2 | 1.310 µA | 1.258 µA | 24.02 | 24.18 | 0.5752 | 0.5739 | 0.4092 | 0.4099 |
| MN7 | 5.249 µA | 5.248 µA | 12.39 | 12.15 | 0.7133 | 0.7131 | 0.3248 | 0.3256 |
| MN6 | 3.939 µA | 3.990 µA | 22.30 | 22.50 | 0.6225 | 0.6236 | 0.3356 | 0.3332 |
| MN5 | 1.310 µA | 1.258 µA | 24.02 | 24.18 | 0.5752 | 0.5739 | 0.4092 | 0.4099 |
| MN8 | 5.249 µA | 5.248 µA | 12.39 | 12.15 | 0.7133 | 0.7131 | 0.3248 | 0.3256 |
| MP9 | 3.939 µA | 3.990 µA | 13.05 | 13.07 | 1.1396 | 1.1407 | 1.1396 | 1.1406 |
| MP13 | 2.620 µA | 2.517 µA | 16.19 | 16.33 | 1.0660 | 1.0640 | 1.0660 | 1.0640 |
| MP10 | 3.939 µA | 3.990 µA | 13.05 | 13.07 | 1.1396 | 1.1407 | 1.1396 | 1.1406 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge.

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor |
| --- | --- | --- | --- | --- | --- | --- |
| nfet_01v8 | 22 × 8 × 3 × 7 × 2 | -15.7 … +47.1 | 0.80 … 2.59 | 0.82 … 1.03 | 0.79 … 1.44 | 0.80 … 1.23 |
| pfet_01v8 | 22 × 10 × 3 × 7 × 2 | -135.2 … +16.8 | 0.52 … 4.09 | 0.88 … 1.06 | 0.63 … 1.21 | 0.89 … 1.22 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | power_uw (%) | vocm_v (V) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.731** ✗<br><sub>tables 4.900 · widths 0.731</sub> | **1.839**<br><sub>tables 31.989 · widths 1.839</sub> | **2.080** ✗<br><sub>tables 8.353 · widths 2.080</sub> | **0.428**<br><sub>tables 15.782 · widths 0.428</sub> | **0.003**<br><sub>tables 0.084 · widths 0.003</sub> | **3.194** ✗<br><sub>tables 62.919 · widths 3.194</sub> |
| 1 | 30 | **0.275**<br><sub>tables 6.402 · widths 0.938</sub> | **1.005**<br><sub>tables 37.985 · widths 1.466</sub> | **0.735**<br><sub>tables 6.431 · widths 2.929</sub> | **0.406**<br><sub>tables 11.988 · widths 0.537</sub> | **0.002**<br><sub>tables 0.110 · widths 0.002</sub> | **1.977**<br><sub>tables 101.157 · widths 2.085</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 3.000 | 0.015 | 3.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 180 candidates, 68 were realisable; rejected — MP11 not saturated: 54, width out of range: 19, MP12 not saturated: 16, no DC solution: KCL VDD: 13, no DC solution: pcasc gm/ID: 5, no DC solution: KCL x1.xdut.f_net2: 2, no DC solution: pair gm/ID: 1, MP5 not saturated: 1, no DC solution: KCL x1.xdut.f_net3: 1.
2. **Simulate.** 60 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 4.900 | 0.731 | **0.731** ✗ | 0.403 | 1.545 | 0.500 |
   | gbw_mhz (%) | 31.989 | 1.839 | **1.839** ✓ | -0.723 | 3.692 | 3.000 |
   | pm_deg (deg) | 8.353 | 2.080 | **2.080** ✗ | 1.272 | 3.339 | 1.000 |
   | power_uw (%) | 15.782 | 0.428 | **0.428** ✓ | -0.154 | 1.098 | 3.000 |
   | vocm_v (V) | 0.084 | 0.003 | **0.003** ✓ | 0.001 | 0.006 | 0.015 |
   | vnoise_nv_rthz (%) | 62.919 | 3.194 | **3.194** ✗ | 1.168 | 5.553 | 3.000 |

4. **Refit tier 2** on all 60 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `power_uw` offset, `vocm_v` offset, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 36 | 19.7 | 15.5 | 14.7 | 12.9 | 13.6 | 14 | 18.2 | 14.2 | 0.7 | 0.4 | 1 | 3 | 0.5 | 3 | 2 | 2 | 3.8 µ | 3.65 µ | 0.321 | 1.41 | pm_deg | +3.339 deg |
   | 6 | 18.1 | 15.8 | 11 | 12.4 | 14.8 | 16.7 | 20.1 | 16.9 | 0.4 | 1 | 2 | 2 | 1 | 3 | 1 | 2 | 3.45 µ | 0.687 µ | 0.332 | 1.42 | gain_db | +1.545 dB |
   | 18 | 20.2 | 15.5 | 14.5 | 16.2 | 15.8 | 13.6 | 23.1 | 17 | 0.5 | 2 | 2 | 2 | 0.3 | 1 | 1 | 3 | 6.09 µ | 1.85 µ | 0.327 | 1.51 | pm_deg | +2.496 deg |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 0. Of 90 candidates, 33 were realisable; rejected — MP11 not saturated: 35, width out of range: 9, MP12 not saturated: 5, no DC solution: pcasc gm/ID: 4, no DC solution: KCL VDD: 4.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 6.402 | 0.938 | **0.275** ✓ | 0.038 | 0.407 | 0.500 |
   | gbw_mhz (%) | 37.985 | 1.466 | **1.005** ✓ | -0.020 | 1.232 | 3.000 |
   | pm_deg (deg) | 6.431 | 2.929 | **0.735** ✓ | 0.119 | 0.923 | 1.000 |
   | power_uw (%) | 11.988 | 0.537 | **0.406** ✓ | -0.054 | 0.587 | 3.000 |
   | vocm_v (V) | 0.110 | 0.002 | **0.002** ✓ | 0.000 | 0.006 | 0.015 |
   | vnoise_nv_rthz (%) | 101.157 | 2.085 | **1.977** ✓ | -1.044 | 2.846 | 3.000 |

4. **Refit tier 2** on all 90 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `power_uw` linear, `vocm_v` offset, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | tail.gm_id | sink.gm_id | ncasc.gm_id | pcasc.gm_id | pload.gm_id | cmfb_pair.gm_id | cmfb_load.gm_id | pair.L | tail.L | sink.L | ncasc.L | pcasc.L | pload.L | cmfb_pair.L | cmfb_load.L | I_tail | I_casc | V_fold | V_load | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 22 | 19.7 | 12.3 | 11 | 15.8 | 16.3 | 11.7 | 18.2 | 16.1 | 0.3 | 0.4 | 0.7 | 1 | 1 | 2 | 2 | 1 | 5.39 µ | 0.934 µ | 0.292 | 1.57 | vnoise_nv_rthz | -2.846 % |
   | 28 | 20.7 | 14.3 | 14.3 | 13.6 | 12.7 | 14.1 | 22.8 | 12.3 | 0.7 | 0.8 | 2 | 2 | 0.9 | 2 | 2 | 3 | 2.54 µ | 0.75 µ | 0.245 | 1.32 | pm_deg | -0.923 deg |
   | 26 | 17.8 | 14.7 | 9.01 | 12.4 | 16.1 | 12.2 | 17.5 | 11.2 | 0.3 | 0.7 | 1 | 2 | 0.4 | 2 | 2 | 2 | 5.34 µ | 1.59 µ | 0.399 | 1.56 | vnoise_nv_rthz | -2.690 % |

![Pass 1: error distributions](plots/pass-1.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | linear | 0.1764 | -0.000 | 0.159 | 0.254 | 90 |
| gbw_mhz (%) | linear | 0.0073 (ln) | 0.001 | 0.754 | 1.290 | 90 |
| pm_deg (deg) | linear | 0.4023 | 0.000 | 0.426 | 0.937 | 90 |
| power_uw (%) | linear | 0.0020 (ln) | 0.000 | 0.210 | 0.530 | 90 |
| vocm_v (V) | offset | 0.0015 | -0.000 | 0.002 | 0.006 | 90 |
| vnoise_nv_rthz (%) | linear | 0.0127 (ln) | 0.004 | 1.438 | 2.587 | 90 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | MN3.W | -0.70 | 0.938 | 0.275 | yes |
| gbw_mhz (%) | pair.gm_id | -0.54 | 1.466 | 1.005 | yes |
| pm_deg (deg) | MP1.W | +0.77 | 2.929 | 0.735 | yes |
| power_uw (%) | MN9.W | +0.69 | 0.537 | 0.406 | yes |
| vocm_v (V) | tail.gm_id | +0.40 | 0.002 | 0.002 | yes |
| vnoise_nv_rthz (%) | pair.L | -0.32 | 2.085 | 1.977 | yes |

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
