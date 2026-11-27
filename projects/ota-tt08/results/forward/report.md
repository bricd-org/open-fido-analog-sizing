# Forward model — ota-tt08

Generated 2026-11-27 01:35 by `asz forward ota-tt08`. Topology `ota_tt08`; testbenches `diso_ota_OP`, `diso_ota_AC`, `diso_ota_NOISE`, `diso_ota_TRAN`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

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
| pair | MDL, MDR | 8 – 22 | 0.5 – 4 |
| load | MMIRL, MMIRR | ID/W 0.05 – 5 µA/µm | 0.5 – 4 |
| stage2 | MO | ID/W 0.1 – 10 µA/µm | 0.5 – 4 |
| bias | MMIR1, MMIR2, MMIR3 | 3 – 14 | 0.5 – 4 |

- `K_tail`: 0.5 – 6 (the width ratio MMIR2/MMIR1)

- `K_2`: 0.5 – 10 (the width ratio MMIR3/MMIR1)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| MMIR1 | 1 × 1 of 5 | 2 × 1 (1–8 × 1–1) | 3.76 (0.974–18) | 3.87 × 3.76 |
| MMIR2 | 1 × 2 of 5 | 4 × 1 (1–14 × 1–3) | 3.66 (0.818–17.9) | 6.25 × 5.38 |
| MMIR3 | 1 × 3 of 5 | 4 × 1 (1–18 × 1–3) | 3.97 (0.79–15.7) | 6.71 × 5.18 |
| MDL | 1 × 8 of 20 | 8 × 1 (2–32 × 1–3) | 12.4 (1.44–19.9) | 13.7 × 12.4 |
| MDR | 1 × 8 of 20 | 8 × 1 (2–32 × 1–3) | 12.4 (1.44–19.9) | 13.7 × 12.4 |
| MMIRL | 1 × 4 of 5 | 4 × 1 (1–18 × 1–1) | 6.95 (0.929–19.8) | 6.85 × 6.95 |
| MMIRR | 1 × 4 of 5 | 4 × 1 (1–18 × 1–1) | 6.95 (0.929–19.8) | 6.85 × 6.95 |
| MO | 1 × 4 of 5 | 4 × 1 (1–30 × 1–2) | 7.01 (0.871–19.9) | 7.14 × 7.01 |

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
| nfet_g5v0d10v5 | 28 × 11 × 3 × 9 × 5 | -60.1 … +117.6 | 0.80 … 493.38 | 0.69 … 1.70 | 0.66 … 7672.41 | 0.78 … 45.73 | 0.07 … 0.66 | 0.06 … 0.47 |
| pfet_g5v0d10v5 | 25 × 11 × 3 × 9 × 5 | -114.3 … +34.8 | 0.48 … 2.46 | 0.74 … 1.31 | 0.70 … 1.52 | 0.86 … 1.35 | 0.09 … 0.65 | 0.07 … 0.53 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | isup_ua (%) | power_uw (%) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.319**<br><sub>tables 4.492 · widths 0.319</sub> | **2.198**<br><sub>tables 22.278 · widths 2.198</sub> | **0.929**<br><sub>tables 13.265 · widths 0.929</sub> | **0.128**<br><sub>tables 3.838 · widths 0.128</sub> | **0.128**<br><sub>tables 3.838 · widths 0.128</sub> | **1.407**<br><sub>tables 2.740 · widths 1.407</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 3.000 | 3.000 | 5.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 180 candidates, 173 were realisable; rejected — width out of range: 4, pair gm/ID above its peak at this L: 3.
2. **Simulate.** 60 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 4.492 | 0.319 | **0.319** ✓ | 2.091 | 65.318 | 0.500 |
   | gbw_mhz (%) | 22.278 | 2.198 | **2.198** ✓ | 1193867.701 | 63251469.009 | 3.000 |
   | pm_deg (deg) | 13.265 | 0.929 | **0.929** ✓ | -17.905 | 904.459 | 1.000 |
   | isup_ua (%) | 3.838 | 0.128 | **0.128** ✓ | -0.030 | 1.227 | 3.000 |
   | power_uw (%) | 3.838 | 0.128 | **0.128** ✓ | -0.030 | 1.227 | 3.000 |
   | vnoise_nv_rthz (%) | 2.740 | 1.407 | **1.407** ✓ | 0.185 | 2.524 | 5.000 |

4. **Refit tier 2** on all 60 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` none, `pm_deg` none, `isup_ua` none, `power_uw` none, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.id_w | stage2.id_w | bias.gm_id | pair.L | load.L | stage2.L | bias.L | K_tail | K_2 | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 19 | 16.3 | 1.09 | 0.405 | 5.46 | 2 | 1.2 | 4 | 1.5 | 3.8 | 0.661 | gbw_mhz | +63251469.009 % |
   | 21 | 20.7 | 0.167 | 0.825 | 6.07 | 0.5 | 0.7 | 2 | 4 | 1.89 | 1.51 | gbw_mhz | +6243384.460 % |
   | 53 | 16.8 | 0.065 | 1.39 | 5.27 | 2.5 | 3 | 3 | 3 | 0.968 | 0.708 | gbw_mhz | +2137195.232 % |

![Pass 0: error distributions](plots/pass-0.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | none | 11.1806 | 2.091 | 0.319 | 65.318 | 60 |
| gbw_mhz (%) | none | 2.5812 (ln) | 1193867.701 | 2.198 | 63251469.009 | 60 |
| pm_deg (deg) | none | 118.9396 | -17.905 | 0.929 | 904.459 | 60 |
| isup_ua (%) | none | 0.0019 (ln) | -0.030 | 0.128 | 1.227 | 60 |
| power_uw (%) | none | 0.0019 (ln) | -0.030 | 0.128 | 1.227 | 60 |
| vnoise_nv_rthz (%) | linear | 0.0081 (ln) | 0.002 | 0.864 | 2.085 | 60 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | stage2.L | +0.20 | 0.319 | 0.319 | yes |
| gbw_mhz (%) | stage2.L | +0.23 | 2.198 | 2.198 | yes |
| pm_deg (deg) | bias.L | -0.24 | 0.929 | 0.929 | yes |
| isup_ua (%) | load.L | +0.21 | 0.128 | 0.128 | yes |
| power_uw (%) | load.L | +0.21 | 0.128 | 0.128 | yes |
| vnoise_nv_rthz (%) | pair.gm_id | +0.66 | 1.407 | 1.407 | yes |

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
