# Forward model — cs-amp

Generated 2026-11-05 09:08 by `asz forward cs-amp`. Topology `cs_amp`; testbenches `siso_amp_AC`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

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
| **+ widths** | + tier 1: each transistor's measured VGS shift, gds and capacitance factors at its own W, L, VDS, VSB |
| **surrogate** | + tier 2: the per-metric residual model fitted after the previous pass |

## 2 · Design space

| group | devices | gm/ID [S/A] | L [µm] |
| --- | --- | --- | --- |
| m1 | M1 | 5 – 20 | 0.15 – 1 |

- `I_bias`: 10 – 500 µA (I0's value)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

> The drawn sizes are **outside the model's valid region** (no DC solution): the comparison below is shown for completeness, not as a measure of the model. The passes are the measure.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| gain_db | 18.74 | 9.079 | +9.665 dB |
| gbw_mhz | 78.6 | 112.3 | -30.007 % |
| pm_deg | 96.62 | 110.6 | -13.929 deg |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M1 | 484.400 µA | 639.655 µA | 1.03 | 0.93 | 1.8999 | 1.7012 | 19.9000 | 6.0945 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge.

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor |
| --- | --- | --- | --- | --- | --- | --- |
| nfet_01v8 | 22 × 14 × 3 × 3 × 2 | -35.1 … +65.5 | 0.75 … 1.70 | 0.81 … 1.02 | 0.84 … 1.44 | 0.86 … 1.22 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) |
| --- | ---: | ---: | ---: | ---: |
| 0 | 30 | **0.338**<br><sub>tables 0.761 · widths 0.338</sub> | **3.045** ✗<br><sub>tables 3.147 · widths 3.045</sub> | **3.824** ✗<br><sub>tables 3.790 · widths 3.824</sub> |
| 1 | 15 | **0.091**<br><sub>tables 1.087 · widths 0.337</sub> | **2.453**<br><sub>tables 1.709 · widths 1.670</sub> | **1.071** ✗<br><sub>tables 3.377 · widths 3.402</sub> |
| 2 | 15 | **0.127**<br><sub>tables 1.003 · widths 0.385</sub> | **2.511**<br><sub>tables 7.858 · widths 7.860</sub> | **7.004** ✗<br><sub>tables 12.003 · widths 12.011</sub> |
| 3 | 15 | **0.199**<br><sub>tables 1.034 · widths 0.371</sub> | **0.649**<br><sub>tables 4.668 · widths 4.547</sub> | **0.981**<br><sub>tables 10.740 · widths 10.751</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 90 candidates, 89 were realisable; rejected — width out of range: 1.
2. **Simulate.** 30 points × 1 testbenches in SPICE. **15 did not converge in SPICE and 0 settled on a bias far from the circuit's** (a probed transistor's current more than 3× off) — excluded from scoring and fitting; SPICE's numbers there are not the circuit's.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 0.761 | 0.338 | **0.338** ✓ | -0.161 | 0.401 | 0.500 |
   | gbw_mhz (%) | 3.147 | 3.045 | **3.045** ✗ | -0.032 | 10.561 | 3.000 |
   | pm_deg (deg) | 3.790 | 3.824 | **3.824** ✗ | 1.680 | 8.358 | 1.000 |

4. **Refit tier 2** on all 15 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | m1.gm_id | m1.L | I_bias | worst metric | error |
   | ---: | ---: | ---: | ---: | --- | ---: |
   | 22 | 17.8 | 0.6 | 221 µ | pm_deg | +8.358 deg |
   | 18 | 9.97 | 0.7 | 405 µ | pm_deg | +4.323 deg |
   | 9 | 5.45 | 0.19 | 169 µ | gbw_mhz | +10.561 % |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 15 fresh points from a Latin hypercube, sized by the surrogate of pass 0. Of 45 candidates, 45 were realisable; rejected — none.
2. **Simulate.** 15 points × 1 testbenches in SPICE. **10 did not converge in SPICE and 0 settled on a bias far from the circuit's** (a probed transistor's current more than 3× off) — excluded from scoring and fitting; SPICE's numbers there are not the circuit's.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.087 | 0.337 | **0.091** ✓ | 0.004 | 0.103 | 0.500 |
   | gbw_mhz (%) | 1.709 | 1.670 | **2.453** ✓ | -0.220 | 2.664 | 3.000 |
   | pm_deg (deg) | 3.377 | 3.402 | **1.071** ✗ | -0.370 | 1.196 | 1.000 |

4. **Refit tier 2** on all 20 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | m1.gm_id | m1.L | I_bias | worst metric | error |
   | ---: | ---: | ---: | ---: | --- | ---: |
   | 4 | 11.1 | 0.5 | 310 µ | pm_deg | -1.196 deg |
   | 6 | 17.6 | 0.8 | 60.6 µ | gbw_mhz | +2.664 % |
   | 14 | 10.3 | 0.6 | 219 µ | pm_deg | -0.883 deg |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 15 fresh points from a Latin hypercube, sized by the surrogate of pass 1. Of 45 candidates, 45 were realisable; rejected — none.
2. **Simulate.** 15 points × 1 testbenches in SPICE. **4 did not converge in SPICE and 0 settled on a bias far from the circuit's** (a probed transistor's current more than 3× off) — excluded from scoring and fitting; SPICE's numbers there are not the circuit's.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.003 | 0.385 | **0.127** ✓ | 0.058 | 0.235 | 0.500 |
   | gbw_mhz (%) | 7.858 | 7.860 | **2.511** ✓ | -0.110 | 3.689 | 3.000 |
   | pm_deg (deg) | 12.003 | 12.011 | **7.004** ✗ | 2.829 | 13.004 | 1.000 |

4. **Refit tier 2** on all 31 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` quadratic.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | m1.gm_id | m1.L | I_bias | worst metric | error |
   | ---: | ---: | ---: | ---: | --- | ---: |
   | 14 | 17.5 | 0.9 | 254 µ | pm_deg | +13.004 deg |
   | 9 | 14.3 | 0.9 | 304 µ | pm_deg | +7.004 deg |
   | 2 | 12.7 | 0.8 | 450 µ | pm_deg | +5.338 deg |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 15 fresh points from a Latin hypercube, sized by the surrogate of pass 2. Of 45 candidates, 44 were realisable; rejected — width out of range: 1.
2. **Simulate.** 15 points × 1 testbenches in SPICE. **8 did not converge in SPICE and 0 settled on a bias far from the circuit's** (a probed transistor's current more than 3× off) — excluded from scoring and fitting; SPICE's numbers there are not the circuit's.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.034 | 0.371 | **0.199** ✓ | 0.015 | 0.312 | 0.500 |
   | gbw_mhz (%) | 4.668 | 4.547 | **0.649** ✓ | 0.033 | 0.680 | 3.000 |
   | pm_deg (deg) | 10.740 | 10.751 | **0.981** ✓ | -0.154 | 1.215 | 1.000 |

4. **Refit tier 2** on all 38 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` quadratic.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | m1.gm_id | m1.L | I_bias | worst metric | error |
   | ---: | ---: | ---: | ---: | --- | ---: |
   | 7 | 10.9 | 0.7 | 10.4 µ | pm_deg | -1.215 deg |
   | 10 | 18.2 | 0.8 | 180 µ | pm_deg | +0.825 deg |
   | 12 | 14.4 | 0.4 | 193 µ | pm_deg | -0.500 deg |

![Pass 3: error distributions](plots/pass-3.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | linear | 0.1094 | -0.000 | 0.156 | 0.244 | 38 |
| gbw_mhz (%) | linear | 0.0131 (ln) | 0.006 | 1.887 | 2.904 | 38 |
| pm_deg (deg) | quadratic | 1.6903 | -0.000 | 1.389 | 3.564 | 38 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | M1.W | -0.82 | 0.371 | 0.199 | yes |
| gbw_mhz (%) | M1.W | -0.84 | 4.547 | 0.649 | yes |
| pm_deg (deg) | M1.W | +0.81 | 10.751 | 0.981 | yes |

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
