# Forward model — vthref-tt08-zoom

Generated 2026-12-07 22:00 by `asz forward vthref-tt08-zoom`. Topology `vthref_tt08`; testbenches `siso_ref_OP`, `siso_ref_LINE`, `siso_ref_TEMP`, `siso_ref_START`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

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
| **+ widths** | + tier 1: each transistor's measured VGS shift, gm, gmb, gds and capacitance factors at its own finger width, L, VDS, VSB, and the junction its shared strips save |
| **surrogate** | + tier 2: the per-metric residual model fitted after the previous pass |

## 2 · Design space

| group | devices | gm/ID [S/A] or ID/W | L [µm] |
| --- | --- | --- | --- |
| mir | MMIR1R, MMIR1L, MSIT | 3 – 25 | 0.5 – 10 |
| fb | MFB | ID/W 0.01 – 10 µA/µm | 0.5 – 5 |
| vth | MVTH | 3 – 25 | 0.15 – 20 |
| casc | MMCB1, MMCB2, MMCB3 | ID/W 0.01 – 10 µA/µm | 0.5 – 5 |
| sink | MMB1, MMB2, MMB3 | 3 – 25 | 0.15 – 20 |
| src | MSOTL, MSOTR | 3 – 25 | 0.5 – 10 |

- `R_ref`: 1 – 1e+03 kΩ (RREF1's resistance)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### Zoom — the region the specs point to

After each pass the project's specs were searched on the surrogate so far, over the whole declared space (no SPICE), and the next pass drew only inside a trust region: a box centred on the best design, 25% of each range to either side after the first pass, shrinking by 0.6 per pass down to 5%.

| after pass | designs searched | meet every spec | best objective | of them in the region | region / declared range (mean) | search [s] |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 5276 | 0 | none feasible | 0 | 48% | 794 |

The last pass drew in, and the inverse flow searches: mir.gm_id 3–9.85 S/A, fb.id_w 1.09–10 µA/µm, vth.gm_id 16.6–25 S/A, casc.id_w 0.128–4.06 µA/µm, sink.gm_id 3–12 S/A, src.gm_id 5.82–16.8 S/A, mir.L 1–7 µm, fb.L 0.5–1.5 µm, vth.L 0.17–2 µm, casc.L 0.7–2.5 µm, sink.L 0.4–8 µm, src.L 2–10 µm, R_ref 10.4–329 kΩ.

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| MMIR1L | 1 × 1 of 20 | 4 × 1 (1–24 × 1–4) | 6.81 (0.777–19.9) | 6.06 × 6.81 |
| MMIR1R | 1 × 1 of 20 | 4 × 1 (1–24 × 1–4) | 6.81 (0.777–19.9) | 6.06 × 6.81 |
| MSIT | 1 × 1 of 20 | 4 × 1 (1–24 × 1–4) | 6.81 (0.777–19.9) | 6.06 × 6.81 |
| MFB | 1 × 10 of 9 | 2 × 1 (1–26 × 1–2) | 4.06 (0.736–19.6) | 3.86 × 4.06 |
| MVTH | 1 × 20 of 9 | 4 × 1 (1–30 × 1–2) | 6.08 (0.486–19.5) | 5.72 × 6.08 |
| MSUL | 1 × 1 of 20 | 4 × 1 (4–4 × 1–1) | 5 (5–5) | 9.45 × 5 |
| MMCB1 | 1 × 1 of 10 | 4 × 1 (1–40 × 1–3) | 5.87 (0.851–19.9) | 5.92 × 5.87 |
| MMCB2 | 1 × 1 of 10 | 4 × 1 (1–40 × 1–3) | 5.87 (0.851–19.9) | 5.92 × 5.87 |
| MMCB3 | 1 × 1 of 10 | 4 × 1 (1–40 × 1–3) | 5.87 (0.851–19.9) | 5.92 × 5.87 |
| MMB1 | 1 × 1 of 10 | 2 × 1 (1–44 × 1–5) | 4.42 (0.421–19.7) | 5.42 × 4.42 |
| MMB2 | 1 × 1 of 10 | 2 × 1 (1–44 × 1–5) | 4.42 (0.421–19.7) | 5.42 × 4.42 |
| MMB3 | 1 × 1 of 10 | 2 × 1 (1–44 × 1–5) | 4.42 (0.421–19.7) | 5.42 × 4.42 |
| MSOTL | 1 × 1 of 20 | 5 × 1 (1–20 × 1–4) | 15 (0.663–19.8) | 21.4 × 15.4 |
| MSOTR | 1 × 1 of 20 | 5 × 1 (1–20 × 1–4) | 15 (0.663–19.8) | 21.4 × 15.4 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| isink_ua | 9.095 | 9.102 | -0.086 % |
| isource_ua | 9.105 | 9.113 | -0.088 % |
| isup_ua | 53.06 | 53.11 | -0.102 % |
| isink_line_pct_per_v | 1.29 | 1.291 | -0.000 %/V |
| isink_pp_ua | 0.2054 | 0.1936 | +1.783 % |
| isource_pp_ua | 0.2007 | 0.1886 | +1.808 % |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| MMIR1L | 9.153 µA | 9.161 µA | 3.51 | 3.56 | 1.5422 | 1.5397 | 1.6917 | 1.6963 |
| MMIR1R | 9.138 µA | 9.146 µA | 3.51 | 3.56 | 1.5422 | 1.5397 | 1.5422 | 1.5395 |
| MSIT | 9.095 µA | 9.102 µA | 3.52 | 3.57 | 1.5422 | 1.5397 | 1.1138 | 1.1131 |
| MFB | 9.138 µA | 9.146 µA | 14.77 | 15.52 | 1.0695 | 1.0642 | 1.2190 | 1.2210 |
| MVTH | 9.153 µA | 9.159 µA | 21.35 | 21.51 | 0.5388 | 0.5391 | 1.6083 | 1.6033 |
| MSUL | 7.475 µA | 7.490 µA | 0.20 | 1.21 | 1.6083 | 1.6032 | 0.0082 | 0.0078 |
| MMCB1 | 9.095 µA | 9.102 µA | 9.98 | 10.14 | 1.2693 | 1.2701 | 1.2693 | 1.2700 |
| MMCB2 | 9.095 µA | 9.102 µA | 9.94 | 10.10 | 1.2700 | 1.2707 | 0.7338 | 0.7341 |
| MMCB3 | 9.095 µA | 9.102 µA | 9.95 | 10.11 | 1.2698 | 1.2706 | 0.8428 | 0.8453 |
| MMB1 | 9.095 µA | 9.102 µA | 4.82 | 4.87 | 0.9169 | 0.9162 | 0.9169 | 0.9161 |
| MMB2 | 9.095 µA | 9.102 µA | 4.82 | 4.87 | 0.9169 | 0.9162 | 0.9162 | 0.9155 |
| MMB3 | 9.095 µA | 9.102 µA | 4.82 | 4.87 | 0.9169 | 0.9162 | 0.9164 | 0.9156 |
| MSOTL | 9.095 µA | 9.102 µA | 3.52 | 3.57 | 1.5408 | 1.5384 | 1.5408 | 1.5382 |
| MSOTR | 9.105 µA | 9.113 µA | 3.52 | 3.57 | 1.5408 | 1.5384 | 1.6500 | 1.6496 |
## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge. Every width is a finger's — ngspice bins a multi-finger transistor by W/nf — and the same transistor drawn as three fingers gives the share of Cdd and Css one diffusion strip carries, which a plan's shared strips save (JD, JS).

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor | JD strip share | JS strip share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nfet_01v8 | 22 × 23 × 3 × 7 × 5 | -44.5 … +181.6 | 0.23 … 4.87 | 0.79 … 1.14 | 0.83 … 2.13 | 0.83 … 1.92 | 0.01 … 0.54 | 0.01 … 0.48 |
| nfet_g5v0d10v5 | 28 × 12 × 3 × 7 × 5 | -59.8 … +128.1 | 0.80 … 493.38 | 0.69 … 2.02 | 0.65 … 7672.41 | 0.76 … 2571.75 | 0.06 … 0.66 | 0.05 … 0.47 |
| pfet_g5v0d10v5 | 25 × 14 × 3 × 7 × 5 | -117.8 … +31.5 | 0.49 … 2.46 | 0.74 … 1.30 | 0.70 … 1.52 | 0.86 … 1.35 | 0.04 … 0.65 | 0.03 … 0.53 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | isink_ua (%) | isource_ua (%) | isup_ua (%) | isink_line_pct_per_v (%/V) | isink_pp_ua (%) | isource_pp_ua (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 40 | **0.488**<br><sub>tables 2.446 · widths 0.488</sub> | **0.484**<br><sub>tables 2.364 · widths 0.484</sub> | **0.448**<br><sub>tables 2.201 · widths 0.448</sub> | **0.672** ✗<br><sub>tables 2.775 · widths 0.672</sub> | **2.608**<br><sub>tables 9.336 · widths 2.608</sub> | **3.190**<br><sub>tables 8.898 · widths 3.190</sub> |
| 1 | 20 | **0.260**<br><sub>tables 1.092 · widths 0.260</sub> | **0.254**<br><sub>tables 1.076 · widths 0.254</sub> | **0.238**<br><sub>tables 0.942 · widths 0.238</sub> | **0.227**<br><sub>tables 0.229 · widths 0.055</sub> | **7.544**<br><sub>tables 8.519 · widths 7.544</sub> | **7.686**<br><sub>tables 8.491 · widths 7.686</sub> |
| tolerance | | 2.000 | 2.000 | 3.000 | 0.300 | 15.000 | 15.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 40 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 240 candidates, 46 were realisable; rejected — width out of range: 123, mir gm/ID above its peak at this L: 36, src gm/ID above its peak at this L: 33, vth gm/ID above its peak at this L: 1, no DC solution: KCL x1.xdut.VS: 1.
2. **Simulate.** 40 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | isink_ua (%) | 2.446 | 0.488 | **0.488** ✓ | 0.143 | 1.891 | 2.000 |
   | isource_ua (%) | 2.364 | 0.484 | **0.484** ✓ | 0.132 | 1.878 | 2.000 |
   | isup_ua (%) | 2.201 | 0.448 | **0.448** ✓ | 0.147 | 1.582 | 3.000 |
   | isink_line_pct_per_v (%/V) | 2.775 | 0.672 | **0.672** ✗ | 0.192 | 1.880 | 0.300 |
   | isink_pp_ua (%) | 9.336 | 2.608 | **2.608** ✓ | 0.461 | 19.011 | 15.000 |
   | isource_pp_ua (%) | 8.898 | 3.190 | **3.190** ✓ | 0.288 | 18.067 | 15.000 |

4. **Refit tier 2** on all 40 SPICE points so far — the form cross-validation chose: `isink_ua` none, `isource_ua` none, `isup_ua` none, `isink_line_pct_per_v` offset, `isink_pp_ua` none, `isource_pp_ua` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | mir.gm_id | fb.id_w | vth.gm_id | casc.id_w | sink.gm_id | src.gm_id | mir.L | fb.L | vth.L | casc.L | sink.L | src.L | R_ref | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 13 | 11.2 | 1.11 | 12.3 | 0.0425 | 23.4 | 18.5 | 0.8 | 0.6 | 0.3 | 4 | 1 | 5 | 132 | isink_line_pct_per_v | +1.880 %/V |
   | 17 | 11.3 | 0.0334 | 22.3 | 0.0166 | 9.7 | 13.6 | 0.8 | 1 | 3 | 5 | 10 | 0.8 | 54.3 | isink_line_pct_per_v | +1.565 %/V |
   | 1 | 19.5 | 0.0214 | 21.7 | 0.628 | 12.2 | 13.1 | 0.5 | 0.5 | 2 | 0.6 | 0.4 | 1.5 | 113 | isink_line_pct_per_v | +1.330 %/V |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 20 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 0. Of 60 candidates, 48 were realisable; rejected — width out of range: 11, vth gm/ID above its peak at this L: 1.
2. **Simulate.** 20 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | isink_ua (%) | 1.092 | 0.260 | **0.260** ✓ | -0.056 | 0.474 | 2.000 |
   | isource_ua (%) | 1.076 | 0.254 | **0.254** ✓ | -0.057 | 0.464 | 2.000 |
   | isup_ua (%) | 0.942 | 0.238 | **0.238** ✓ | -0.045 | 0.427 | 3.000 |
   | isink_line_pct_per_v (%/V) | 0.229 | 0.055 | **0.227** ✓ | -0.204 | 0.341 | 0.300 |
   | isink_pp_ua (%) | 8.519 | 7.544 | **7.544** ✓ | -1.702 | 9.206 | 15.000 |
   | isource_pp_ua (%) | 8.491 | 7.686 | **7.686** ✓ | -1.745 | 9.976 | 15.000 |

4. **Refit tier 2** on all 20 SPICE points so far — the form cross-validation chose: `isink_ua` none, `isource_ua` none, `isup_ua` none, `isink_line_pct_per_v` none, `isink_pp_ua` none, `isource_pp_ua` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | mir.gm_id | fb.id_w | vth.gm_id | casc.id_w | sink.gm_id | src.gm_id | mir.L | fb.L | vth.L | casc.L | sink.L | src.L | R_ref | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 11 | 4.58 | 1.67 | 21.1 | 0.825 | 3.59 | 9.2 | 1.5 | 0.7 | 0.2 | 1 | 2 | 2 | 63.3 | isink_line_pct_per_v | -0.341 %/V |
   | 9 | 6.15 | 8.71 | 19.3 | 0.13 | 4.27 | 11.3 | 1.2 | 0.6 | 0.4 | 2 | 3 | 7 | 43.8 | isink_line_pct_per_v | -0.257 %/V |
   | 17 | 3.02 | 3.35 | 18.5 | 0.578 | 6.04 | 11.7 | 1.2 | 0.7 | 0.3 | 2.5 | 1 | 7 | 11.7 | isink_line_pct_per_v | -0.223 %/V |

![Pass 1: error distributions](plots/pass-1.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| isink_ua (%) | none | 0.0017 (ln) | 0.077 | 0.403 | 1.891 | 60 |
| isource_ua (%) | none | 0.0017 (ln) | 0.069 | 0.391 | 1.878 | 60 |
| isup_ua (%) | none | 0.0015 (ln) | 0.083 | 0.276 | 1.582 | 60 |
| isink_line_pct_per_v (%/V) | none | 0.0404 | 0.124 | 0.213 | 1.880 | 60 |
| isink_pp_ua (%) | none | 0.0292 (ln) | -0.260 | 5.159 | 19.011 | 60 |
| isource_pp_ua (%) | none | 0.0293 (ln) | -0.390 | 6.307 | 18.067 | 60 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| isink_ua (%) | MVTH.W | -0.33 | 0.260 | 0.260 | yes |
| isource_ua (%) | MVTH.W | -0.35 | 0.254 | 0.254 | yes |
| isup_ua (%) | mir.L | -0.31 | 0.238 | 0.238 | yes |
| isink_line_pct_per_v (%/V) | mir.L | -0.45 | 0.055 | 0.227 | yes |
| isink_pp_ua (%) | mir.gm_id | +0.36 | 7.544 | 7.544 | yes |
| isource_pp_ua (%) | mir.gm_id | +0.35 | 7.686 | 7.686 | yes |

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
