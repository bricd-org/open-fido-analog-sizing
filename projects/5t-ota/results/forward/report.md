# Forward model — 5t-ota

Generated 2026-11-30 11:43 by `asz forward 5t-ota`. Topology `ota_5t`; testbenches `diso_amp_AC`, `diso_amp_OP`, `diso_amp_NOISE`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Converged at pass 2.** Every metric's 90th-percentile error on fresh points is inside its tolerance.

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
| pair | M1, M2 | 10 – 22 | 0.15 – 1 |
| load | M3, M4 | 5 – 12 | 0.15 – 1 |
| tail | M5 | 10 – 20 | 0.15 – 1 |

- `I_tail`: 5 – 100 µA (M5's drain current, solved through V1)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| M3 | 1 × 1 of 4 | 2 × 1 (1–6 × 1–1) | 1.63 (0.621–9.47) | 1.77 × 1.63 |
| M4 | 1 × 1 of 4 | 2 × 1 (1–6 × 1–1) | 1.63 (0.621–9.47) | 1.77 × 1.63 |
| M1 | 1 × 1 of 4 | 4 × 1 (1–10 × 1–1) | 3.22 (0.483–10.8) | 3.05 × 3.22 |
| M2 | 1 × 1 of 4 | 4 × 1 (1–10 × 1–1) | 3.22 (0.483–10.8) | 3.05 × 3.22 |
| M5 | 1 × 1 of 4 | 4 × 1 (1–12 × 1–1) | 2.69 (1.04–11.4) | 2.99 × 2.69 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

> The drawn sizes are **outside the model's valid region** (M5 not saturated): the comparison below is shown for completeness, not as a measure of the model. The passes are the measure.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| gain_db | 38.33 | 38.35 | -0.019 dB |
| gbw_mhz | 17.7 | 17.66 | +0.237 % |
| pm_deg | 88.06 | 87.87 | +0.191 deg |
| isup_ua | 13.04 | 13.05 | -0.021 % |
| vout_v | 0.5958 | 0.596 | -0.000 V |
| vnoise_nv_rthz | 860.6 | 858.8 | +0.211 % |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M3 | 6.522 µA | 6.523 µA | 8.75 | 8.73 | 1.2042 | 1.2032 | 1.2042 | 1.2025 |
| M4 | 6.522 µA | 6.523 µA | 8.75 | 8.73 | 1.2042 | 1.2032 | 1.2042 | 1.2025 |
| M1 | 6.522 µA | 6.523 µA | 17.40 | 17.41 | 0.7185 | 0.7182 | 0.4143 | 0.4140 |
| M2 | 6.522 µA | 6.523 µA | 17.40 | 17.41 | 0.7185 | 0.7182 | 0.4143 | 0.4140 |
| M5 | 13.044 µA | 13.046 µA | 10.59 | 10.50 | 0.7500 | 0.7496 | 0.1815 | 0.1807 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge. Every width is a finger's — ngspice bins a multi-finger transistor by W/nf — and the same transistor drawn as three fingers gives the share of Cdd and Css one diffusion strip carries, which a plan's shared strips save (JD, JS).

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor | JD strip share | JS strip share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nfet_01v8 | 22 × 14 × 3 × 7 × 2 | -42.7 … +68.1 | 0.69 … 1.79 | 0.86 … 1.04 | 0.87 … 1.44 | 0.89 … 1.22 | 0.11 … 0.54 | 0.10 … 0.44 |
| pfet_01v8 | 22 × 15 × 3 × 7 × 2 | -124.7 … +44.7 | 0.39 … 4.09 | 0.89 … 1.08 | 0.01 … 13.33 | 0.94 … 1.32 | 0.11 … 0.82 | 0.09 … 0.47 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | isup_ua (%) | vout_v (V) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 40 | **0.388**<br><sub>tables 1.805 · widths 0.388</sub> | **1.706**<br><sub>tables 18.871 · widths 1.706</sub> | **1.430** ✗<br><sub>tables 1.089 · widths 1.430</sub> | **0.888**<br><sub>tables 18.235 · widths 0.888</sub> | **0.001**<br><sub>tables 0.071 · widths 0.001</sub> | **3.453** ✗<br><sub>tables 6.780 · widths 3.453</sub> |
| 1 | 24 | **0.289**<br><sub>tables 1.436 · widths 0.414</sub> | **1.350**<br><sub>tables 18.477 · widths 2.280</sub> | **1.057** ✗<br><sub>tables 1.572 · widths 1.729</sub> | **0.747**<br><sub>tables 13.120 · widths 1.107</sub> | **0.001**<br><sub>tables 0.051 · widths 0.002</sub> | **2.300**<br><sub>tables 10.367 · widths 3.868</sub> |
| 2 | 24 | **0.146**<br><sub>tables 1.695 · widths 0.268</sub> | **0.831**<br><sub>tables 20.688 · widths 1.879</sub> | **0.901**<br><sub>tables 1.856 · widths 2.019</sub> | **0.567**<br><sub>tables 22.606 · widths 0.850</sub> | **0.001**<br><sub>tables 0.057 · widths 0.001</sub> | **1.704**<br><sub>tables 6.899 · widths 2.989</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 3.000 | 0.015 | 3.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 40 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 120 candidates, 67 were realisable; rejected — M5 not saturated: 41, width out of range: 12.
2. **Simulate.** 40 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.805 | 0.388 | **0.388** ✓ | -0.058 | 0.642 | 0.500 |
   | gbw_mhz (%) | 18.871 | 1.706 | **1.706** ✓ | 0.295 | 3.763 | 3.000 |
   | pm_deg (deg) | 1.089 | 1.430 | **1.430** ✗ | 0.795 | 7.736 | 1.000 |
   | isup_ua (%) | 18.235 | 0.888 | **0.888** ✓ | -0.400 | 1.226 | 3.000 |
   | vout_v (V) | 0.071 | 0.001 | **0.001** ✓ | 0.000 | 0.002 | 0.015 |
   | vnoise_nv_rthz (%) | 6.780 | 3.453 | **3.453** ✗ | 0.413 | 4.742 | 3.000 |

4. **Refit tier 2** on all 40 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` offset, `vout_v` offset, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 36 | 19.6 | 11.3 | 19.6 | 1 | 0.9 | 0.15 | 83.3 | pm_deg | +7.736 deg |
   | 30 | 19.3 | 6.83 | 14.2 | 0.7 | 0.17 | 0.6 | 77.2 | pm_deg | +3.242 deg |
   | 10 | 20 | 6.74 | 11.2 | 0.5 | 0.5 | 0.7 | 95.2 | pm_deg | +2.663 deg |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 24 fresh points from a Latin hypercube, sized by the surrogate of pass 0. Of 72 candidates, 38 were realisable; rejected — M5 not saturated: 26, width out of range: 8.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.436 | 0.414 | **0.289** ✓ | 0.000 | 0.347 | 0.500 |
   | gbw_mhz (%) | 18.477 | 2.280 | **1.350** ✓ | 0.182 | 2.545 | 3.000 |
   | pm_deg (deg) | 1.572 | 1.729 | **1.057** ✗ | -0.133 | 1.750 | 1.000 |
   | isup_ua (%) | 13.120 | 1.107 | **0.747** ✓ | -0.111 | 1.147 | 3.000 |
   | vout_v (V) | 0.051 | 0.002 | **0.001** ✓ | 0.000 | 0.003 | 0.015 |
   | vnoise_nv_rthz (%) | 10.367 | 3.868 | **2.300** ✓ | -0.076 | 3.671 | 3.000 |

4. **Refit tier 2** on all 64 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `vout_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 0 | 19.6 | 11.1 | 18 | 0.7 | 0.2 | 0.15 | 44.2 | pm_deg | -1.750 deg |
   | 9 | 21.8 | 11.9 | 19.9 | 0.7 | 1 | 0.2 | 12.1 | pm_deg | -1.640 deg |
   | 13 | 16 | 12 | 17.9 | 0.3 | 1 | 0.2 | 79.7 | vnoise_nv_rthz | +3.671 % |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 24 fresh points from a Latin hypercube, sized by the surrogate of pass 1. Of 72 candidates, 37 were realisable; rejected — M5 not saturated: 26, width out of range: 9.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.695 | 0.268 | **0.146** ✓ | 0.033 | 0.285 | 0.500 |
   | gbw_mhz (%) | 20.688 | 1.879 | **0.831** ✓ | 0.039 | 1.345 | 3.000 |
   | pm_deg (deg) | 1.856 | 2.019 | **0.901** ✓ | 0.029 | 1.198 | 1.000 |
   | isup_ua (%) | 22.606 | 0.850 | **0.567** ✓ | 0.062 | 0.728 | 3.000 |
   | vout_v (V) | 0.057 | 0.001 | **0.001** ✓ | -0.000 | 0.001 | 0.015 |
   | vnoise_nv_rthz (%) | 6.899 | 2.989 | **1.704** ✓ | 0.040 | 2.006 | 3.000 |

4. **Refit tier 2** on all 88 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `vout_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 11 | 20.5 | 9.88 | 12.9 | 0.7 | 0.17 | 0.6 | 56 | pm_deg | +1.198 deg |
   | 7 | 18.7 | 10.6 | 10.8 | 0.6 | 0.9 | 0.6 | 95.2 | pm_deg | +1.056 deg |
   | 17 | 18 | 12 | 11 | 0.5 | 0.4 | 0.5 | 36.8 | pm_deg | -0.943 deg |

![Pass 2: error distributions](plots/pass-2.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | linear | 0.1319 | 0.000 | 0.191 | 0.378 | 88 |
| gbw_mhz (%) | linear | 0.0067 (ln) | 0.002 | 0.939 | 2.065 | 88 |
| pm_deg (deg) | linear | 0.7183 | 0.000 | 0.783 | 2.233 | 88 |
| isup_ua (%) | linear | 0.0034 (ln) | 0.000 | 0.528 | 0.733 | 88 |
| vout_v (V) | linear | 0.0007 | 0.000 | 0.001 | 0.002 | 88 |
| vnoise_nv_rthz (%) | linear | 0.0144 (ln) | 0.007 | 1.850 | 2.619 | 88 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | pair.L | -0.56 | 0.268 | 0.146 | yes |
| gbw_mhz (%) | pair.L | -0.60 | 1.879 | 0.831 | yes |
| pm_deg (deg) | M1.W | +0.69 | 2.019 | 0.901 | yes |
| isup_ua (%) | tail.L | +0.55 | 0.850 | 0.567 | yes |
| vout_v (V) | tail.L | -0.49 | 0.001 | 0.001 | yes |
| vnoise_nv_rthz (%) | pair.L | +0.55 | 2.989 | 1.704 | yes |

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
