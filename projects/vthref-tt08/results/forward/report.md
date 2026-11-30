# Forward model — vthref-tt08

Generated 2026-11-29 20:19 by `asz forward vthref-tt08`. Topology `vthref_tt08`; testbenches `siso_ref_OP`, `siso_ref_LINE`, `siso_ref_TEMP`, `siso_ref_START`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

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
| mir | MMIR1R, MMIR1L, MSIT | 2.5 – 8 | 2 – 10 |
| fb | MFB | 8 – 22 | 1 – 5 |
| vth | MVTH | 12 – 26 | 1 – 10 |
| casc | MMCB1, MMCB2, MMCB3 | 6 – 16 | 1 – 5 |
| sink | MMB1, MMB2, MMB3 | 2.5 – 10 | 4 – 20 |
| src | MSOTL, MSOTR | 2.5 – 8 | 2 – 10 |

- `R_ref`: 40 – 80 kΩ (RREF1's resistance)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| MMIR1L | 1 × 1 of 20 | 2 × 1 (1–4 × 1–2) | 10.9 (2.65–17.2) | 8.22 × 11 |
| MMIR1R | 1 × 1 of 20 | 2 × 1 (1–4 × 1–2) | 10.9 (2.65–17.2) | 8.22 × 11 |
| MSIT | 1 × 1 of 20 | 2 × 1 (1–4 × 1–2) | 10.9 (2.65–17.2) | 8.22 × 11 |
| MFB | 1 × 10 of 9 | 4 × 1 (1–12 × 1–2) | 7.37 (2.6–19.1) | 7.74 × 7.37 |
| MVTH | 1 × 20 of 9 | 4 × 1 (2–24 × 1–3) | 11.8 (2.86–19.9) | 14.9 × 13 |
| MSUL | 1 × 1 of 20 | 4 × 1 (4–4 × 1–1) | 5 (5–5) | 9.45 × 5 |
| MMCB1 | 1 × 1 of 10 | 2 × 1 (1–4 × 1–1) | 6.68 (1.78–18.8) | 6.06 × 6.68 |
| MMCB2 | 1 × 1 of 10 | 2 × 1 (1–4 × 1–1) | 6.68 (1.78–18.8) | 6.06 × 6.68 |
| MMCB3 | 1 × 1 of 10 | 2 × 1 (1–4 × 1–1) | 6.68 (1.78–18.8) | 6.06 × 6.68 |
| MMB1 | 1 × 1 of 10 | 1 × 1 (1–2 × 1–3) | 7.08 (0.279–17.8) | 9.58 × 7.08 |
| MMB2 | 1 × 1 of 10 | 1 × 1 (1–2 × 1–3) | 7.08 (0.279–17.8) | 9.58 × 7.08 |
| MMB3 | 1 × 1 of 10 | 1 × 1 (1–2 × 1–3) | 7.08 (0.279–17.8) | 9.58 × 7.08 |
| MSOTL | 1 × 1 of 20 | 2 × 1 (1–4 × 1–2) | 9 (2.52–18.9) | 10.2 × 9 |
| MSOTR | 1 × 1 of 20 | 2 × 1 (1–4 × 1–2) | 9 (2.52–18.9) | 10.2 × 9 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| isink_ua | 9.094 | 9.102 | -0.086 % |
| isource_ua | 9.105 | 9.113 | -0.088 % |
| isup_ua | 53.06 | 53.11 | -0.101 % |
| isink_line_pct_per_v | 1.292 | 1.291 | +0.001 %/V |
| isink_pp_ua | 0.2053 | 0.1936 | +1.758 % |
| isource_pp_ua | 0.2005 | 0.1886 | +1.784 % |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MMIR1L | 9.153 µA | 9.161 µA | 3.51 | 3.56 | 1.5422 | 1.5397 | 1.6953 | 1.6963 |
| MMIR1R | 9.138 µA | 9.146 µA | 3.51 | 3.56 | 1.5422 | 1.5397 | 1.5422 | 1.5395 |
| MSIT | 9.095 µA | 9.102 µA | 3.52 | 3.57 | 1.5422 | 1.5397 | 1.1114 | 1.1131 |
| MFB | 9.138 µA | 9.146 µA | 14.77 | 15.52 | 1.0660 | 1.0642 | 1.2190 | 1.2210 |
| MVTH | 9.153 µA | 9.159 µA | 21.35 | 21.51 | 0.5388 | 0.5391 | 1.6047 | 1.6033 |
| MSUL | 7.475 µA | 7.490 µA | 0.21 | 1.21 | 1.6047 | 1.6032 | 0.0083 | 0.0078 |
| MMCB1 | 9.095 µA | 9.102 µA | 9.98 | 10.14 | 1.2717 | 1.2701 | 1.2717 | 1.2700 |
| MMCB2 | 9.094 µA | 9.102 µA | 9.94 | 10.10 | 1.2724 | 1.2707 | 0.7338 | 0.7341 |
| MMCB3 | 9.095 µA | 9.102 µA | 9.95 | 10.11 | 1.2722 | 1.2706 | 0.8428 | 0.8453 |
| MMB1 | 9.095 µA | 9.102 µA | 4.82 | 4.87 | 0.9169 | 0.9162 | 0.9169 | 0.9161 |
| MMB2 | 9.094 µA | 9.102 µA | 4.82 | 4.87 | 0.9169 | 0.9162 | 0.9162 | 0.9155 |
| MMB3 | 9.095 µA | 9.102 µA | 4.82 | 4.87 | 0.9169 | 0.9162 | 0.9164 | 0.9156 |
| MSOTL | 9.095 µA | 9.102 µA | 3.52 | 3.57 | 1.5408 | 1.5384 | 1.5408 | 1.5382 |
| MSOTR | 9.105 µA | 9.113 µA | 3.52 | 3.57 | 1.5408 | 1.5384 | 1.6500 | 1.6496 |
## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge. Every width is a finger's — ngspice bins a multi-finger transistor by W/nf — and the same transistor drawn as three fingers gives the share of Cdd and Css one diffusion strip carries, which a plan's shared strips save (JD, JS).

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor | JD strip share | JS strip share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nfet_01v8 | 22 × 10 × 3 × 7 × 3 | -19.6 … +95.2 | 0.27 … 6.39 | 0.86 … 1.03 | 0.86 … 1.92 | 0.88 … 1.83 | 0.01 … 0.53 | 0.01 … 0.19 |
| nfet_g5v0d10v5 | 28 × 8 × 3 × 7 × 3 | -44.6 … +31.8 | 0.83 … 6.08 | 0.81 … 1.06 | 0.80 … 2.26 | 0.89 … 1.80 | 0.06 … 0.66 | 0.05 … 0.32 |
| pfet_g5v0d10v5 | 25 × 7 × 3 × 7 × 3 | -113.0 … +10.7 | 0.53 … 2.46 | 0.82 … 1.22 | 0.65 … 1.42 | 0.81 … 1.30 | 0.04 … 0.65 | 0.03 … 0.32 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | isink_ua (%) | isource_ua (%) | isup_ua (%) | isink_line_pct_per_v (%/V) | isink_pp_ua (%) | isource_pp_ua (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 40 | **0.153**<br><sub>tables 0.862 · widths 0.153</sub> | **0.176**<br><sub>tables 0.863 · widths 0.176</sub> | **0.125**<br><sub>tables 0.768 · widths 0.125</sub> | **0.026**<br><sub>tables 0.102 · widths 0.026</sub> | **3.133**<br><sub>tables 5.460 · widths 3.133</sub> | **3.136**<br><sub>tables 5.456 · widths 3.136</sub> |
| tolerance | | 2.000 | 2.000 | 3.000 | 0.300 | 15.000 | 15.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 40 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 120 candidates, 68 were realisable; rejected — fb gm/ID above its peak at this L: 31, width out of range: 20, MSIT not saturated: 1.
2. **Simulate.** 40 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | isink_ua (%) | 0.862 | 0.153 | **0.153** ✓ | 0.020 | 3.412 | 2.000 |
   | isource_ua (%) | 0.863 | 0.176 | **0.176** ✓ | 0.010 | 3.394 | 2.000 |
   | isup_ua (%) | 0.768 | 0.125 | **0.125** ✓ | 0.005 | 2.141 | 3.000 |
   | isink_line_pct_per_v (%/V) | 0.102 | 0.026 | **0.026** ✓ | -0.161 | 6.034 | 0.300 |
   | isink_pp_ua (%) | 5.460 | 3.133 | **3.133** ✓ | -1.917 | 58.736 | 15.000 |
   | isource_pp_ua (%) | 5.456 | 3.136 | **3.136** ✓ | -1.917 | 58.037 | 15.000 |

4. **Refit tier 2** on all 39 SPICE points so far — the form cross-validation chose: `isink_ua` none, `isource_ua` none, `isup_ua` none, `isink_line_pct_per_v` none, `isink_pp_ua` none, `isource_pp_ua` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | mir.gm_id | fb.gm_id | vth.gm_id | casc.gm_id | sink.gm_id | src.gm_id | mir.L | fb.L | vth.L | casc.L | sink.L | src.L | R_ref | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 29 | 2.74 | 8.33 | 20.3 | 9.14 | 9.27 | 6.22 | 2 | 1.5 | 8 | 1.5 | 5 | 7 | 52.4 | isink_line_pct_per_v | -6.034 %/V |
   | 3 | 5.67 | 16.8 | 13.2 | 12.3 | 2.94 | 2.76 | 5 | 2.5 | 3 | 1.5 | 10 | 3 | 68.7 | isink_line_pct_per_v | -0.158 %/V |
   | 14 | 5.04 | 17 | 17 | 11.7 | 3.08 | 2.84 | 10 | 4 | 3 | 1.5 | 5 | 2.5 | 75.4 | isink_line_pct_per_v | -0.154 %/V |

![Pass 0: error distributions](plots/pass-0.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| isink_ua (%) | none | 0.0054 (ln) | 0.020 | 0.153 | 3.412 | 39 |
| isource_ua (%) | none | 0.0055 (ln) | 0.010 | 0.176 | 3.394 | 39 |
| isup_ua (%) | none | 0.0035 (ln) | 0.005 | 0.125 | 2.141 | 39 |
| isink_line_pct_per_v (%/V) | none | 0.9669 | -0.161 | 0.026 | 6.034 | 39 |
| isink_pp_ua (%) | none | 0.0662 (ln) | -1.917 | 3.133 | 58.736 | 39 |
| isource_pp_ua (%) | none | 0.0659 (ln) | -1.917 | 3.136 | 58.037 | 39 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| isink_ua (%) | MMIR1R.W | -0.37 | 0.153 | 0.153 | yes |
| isource_ua (%) | MMIR1R.W | -0.37 | 0.176 | 0.176 | yes |
| isup_ua (%) | MMIR1R.W | -0.38 | 0.125 | 0.125 | yes |
| isink_line_pct_per_v (%/V) | MMIR1R.W | +0.39 | 0.026 | 0.026 | yes |
| isink_pp_ua (%) | MMIR1R.W | +0.34 | 3.133 | 3.133 | yes |
| isource_pp_ua (%) | MMIR1R.W | +0.35 | 3.136 | 3.136 | yes |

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
