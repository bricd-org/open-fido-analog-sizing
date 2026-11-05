# Forward model — 5t-ota

Generated 2026-11-05 09:25 by `asz forward 5t-ota`. Topology `ota_5t`; testbenches `diso_amp_AC`, `diso_amp_OP`, `diso_amp_NOISE`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Converged at pass 4.** Every metric's 90th-percentile error on fresh points is inside its tolerance.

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
| pair | M1, M2 | 10 – 22 | 0.15 – 1 |
| load | M3, M4 | 5 – 12 | 0.15 – 1 |
| tail | M5 | 10 – 20 | 0.15 – 1 |

- `I_tail`: 5 – 100 µA (M5's drain current, solved through V1)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

> The drawn sizes are **outside the model's valid region** (M5 not saturated): the comparison below is shown for completeness, not as a measure of the model. The passes are the measure.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| gain_db | 38.34 | 38.35 | -0.011 dB |
| gbw_mhz | 17.71 | 17.66 | +0.333 % |
| pm_deg | 88.06 | 87.87 | +0.192 deg |
| isup_ua | 13.04 | 13.05 | -0.021 % |
| vout_v | 0.5958 | 0.596 | -0.000 V |
| vnoise_nv_rthz | 860 | 858.8 | +0.137 % |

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

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge.

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor |
| --- | --- | --- | --- | --- | --- | --- |
| nfet_01v8 | 22 × 14 × 3 × 7 × 2 | -42.7 … +68.1 | 0.69 … 1.79 | 0.79 … 1.04 | 0.82 … 1.44 | 0.82 … 1.22 |
| pfet_01v8 | 22 × 14 × 3 × 7 × 2 | -124.7 … +44.7 | 0.39 … 4.09 | 0.88 … 1.06 | 0.01 … 13.44 | 0.89 … 1.32 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | isup_ua (%) | vout_v (V) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 40 | **0.521** ✗<br><sub>tables 1.496 · widths 0.521</sub> | **4.393** ✗<br><sub>tables 11.865 · widths 4.393</sub> | **1.452** ✗<br><sub>tables 1.351 · widths 1.452</sub> | **0.506**<br><sub>tables 12.909 · widths 0.506</sub> | **0.001**<br><sub>tables 0.056 · widths 0.001</sub> | **6.594** ✗<br><sub>tables 5.542 · widths 6.594</sub> |
| 1 | 24 | **0.374**<br><sub>tables 0.944 · widths 0.602</sub> | **3.001** ✗<br><sub>tables 11.429 · widths 2.651</sub> | **0.779**<br><sub>tables 1.842 · widths 1.837</sub> | **0.333**<br><sub>tables 7.406 · widths 0.333</sub> | **0.001**<br><sub>tables 0.037 · widths 0.001</sub> | **4.029** ✗<br><sub>tables 6.772 · widths 6.053</sub> |
| 2 | 24 | **0.368**<br><sub>tables 1.037 · widths 0.442</sub> | **2.838**<br><sub>tables 7.669 · widths 2.896</sub> | **0.561**<br><sub>tables 2.050 · widths 2.107</sub> | **0.457**<br><sub>tables 8.287 · widths 0.457</sub> | **0.001**<br><sub>tables 0.033 · widths 0.001</sub> | **3.907** ✗<br><sub>tables 3.570 · widths 3.433</sub> |
| 3 | 24 | **0.328**<br><sub>tables 1.475 · widths 0.549</sub> | **2.975**<br><sub>tables 9.579 · widths 7.221</sub> | **0.719**<br><sub>tables 1.182 · widths 1.279</sub> | **0.398**<br><sub>tables 10.027 · widths 0.398</sub> | **0.001**<br><sub>tables 0.053 · widths 0.001</sub> | **3.688** ✗<br><sub>tables 9.148 · widths 8.179</sub> |
| 4 | 24 | **0.280**<br><sub>tables 1.600 · widths 0.535</sub> | **2.476**<br><sub>tables 11.230 · widths 6.652</sub> | **0.761**<br><sub>tables 1.781 · widths 1.903</sub> | **0.825**<br><sub>tables 13.767 · widths 0.825</sub> | **0.002**<br><sub>tables 0.050 · widths 0.002</sub> | **2.425**<br><sub>tables 7.129 · widths 6.372</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 3.000 | 0.015 | 3.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 40 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 120 candidates, 72 were realisable; rejected — M5 not saturated: 36, width out of range: 12.
2. **Simulate.** 40 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.496 | 0.521 | **0.521** ✗ | -0.051 | 1.242 | 0.500 |
   | gbw_mhz (%) | 11.865 | 4.393 | **4.393** ✗ | 0.707 | 12.774 | 3.000 |
   | pm_deg (deg) | 1.351 | 1.452 | **1.452** ✗ | 0.644 | 3.416 | 1.000 |
   | isup_ua (%) | 12.909 | 0.506 | **0.506** ✓ | -0.109 | 0.997 | 3.000 |
   | vout_v (V) | 0.056 | 0.001 | **0.001** ✓ | 0.000 | 0.002 | 0.015 |
   | vnoise_nv_rthz (%) | 5.542 | 6.594 | **6.594** ✗ | 0.358 | 11.976 | 3.000 |

4. **Refit tier 2** on all 40 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` none, `vout_v` none, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 26 | 18.5 | 11.8 | 14.3 | 0.18 | 0.4 | 0.5 | 10.8 µ | gbw_mhz | +12.774 % |
   | 34 | 19.3 | 6.83 | 14.2 | 0.7 | 0.17 | 0.6 | 77.2 µ | pm_deg | +3.416 deg |
   | 22 | 15.4 | 5.89 | 17.7 | 0.3 | 1 | 0.3 | 9.7 µ | gbw_mhz | +8.897 % |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 24 fresh points from a Latin hypercube, sized by the surrogate of pass 0. Of 72 candidates, 38 were realisable; rejected — M5 not saturated: 26, width out of range: 8.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 0.944 | 0.602 | **0.374** ✓ | -0.074 | 0.426 | 0.500 |
   | gbw_mhz (%) | 11.429 | 2.651 | **3.001** ✗ | -0.310 | 7.196 | 3.000 |
   | pm_deg (deg) | 1.842 | 1.837 | **0.779** ✓ | 0.075 | 1.071 | 1.000 |
   | isup_ua (%) | 7.406 | 0.333 | **0.333** ✓ | -0.104 | 0.961 | 3.000 |
   | vout_v (V) | 0.037 | 0.001 | **0.001** ✓ | 0.000 | 0.002 | 0.015 |
   | vnoise_nv_rthz (%) | 6.772 | 6.053 | **4.029** ✗ | 0.300 | 7.321 | 3.000 |

4. **Refit tier 2** on all 64 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` none, `vout_v` none, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 8 | 15.3 | 11.3 | 17.1 | 0.2 | 0.4 | 0.5 | 7.37 µ | vnoise_nv_rthz | -7.321 % |
   | 13 | 16 | 12 | 17.9 | 0.3 | 1 | 0.2 | 79.7 µ | vnoise_nv_rthz | +4.154 % |
   | 18 | 16.7 | 6.87 | 18.2 | 0.3 | 0.7 | 0.6 | 56.6 µ | vnoise_nv_rthz | +4.044 % |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 24 fresh points from a Latin hypercube, sized by the surrogate of pass 1. Of 72 candidates, 37 were realisable; rejected — M5 not saturated: 26, width out of range: 9.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.037 | 0.442 | **0.368** ✓ | 0.048 | 0.908 | 0.500 |
   | gbw_mhz (%) | 7.669 | 2.896 | **2.838** ✓ | 0.301 | 8.926 | 3.000 |
   | pm_deg (deg) | 2.050 | 2.107 | **0.561** ✓ | 0.069 | 1.458 | 1.000 |
   | isup_ua (%) | 8.287 | 0.457 | **0.457** ✓ | -0.101 | 1.152 | 3.000 |
   | vout_v (V) | 0.033 | 0.001 | **0.001** ✓ | 0.000 | 0.001 | 0.015 |
   | vnoise_nv_rthz (%) | 3.570 | 3.433 | **3.907** ✗ | -0.451 | 10.009 | 3.000 |

4. **Refit tier 2** on all 88 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` none, `vout_v` none, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 9 | 17.5 | 10.9 | 16.9 | 0.2 | 0.2 | 0.18 | 8.6 µ | vnoise_nv_rthz | -10.009 % |
   | 5 | 20.8 | 6.6 | 12.1 | 0.16 | 0.4 | 0.3 | 55.8 µ | vnoise_nv_rthz | -4.671 % |
   | 7 | 18.7 | 10.6 | 10.8 | 0.6 | 0.9 | 0.6 | 95.2 µ | pm_deg | +1.458 deg |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 24 fresh points from a Latin hypercube, sized by the surrogate of pass 2. Of 72 candidates, 38 were realisable; rejected — M5 not saturated: 23, width out of range: 10, no DC solution: 1.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.475 | 0.549 | **0.328** ✓ | -0.045 | 0.595 | 0.500 |
   | gbw_mhz (%) | 9.579 | 7.221 | **2.975** ✓ | -0.447 | 6.723 | 3.000 |
   | pm_deg (deg) | 1.182 | 1.279 | **0.719** ✓ | 0.050 | 2.981 | 1.000 |
   | isup_ua (%) | 10.027 | 0.398 | **0.398** ✓ | -0.084 | 1.027 | 3.000 |
   | vout_v (V) | 0.053 | 0.001 | **0.001** ✓ | -0.000 | 0.001 | 0.015 |
   | vnoise_nv_rthz (%) | 9.148 | 8.179 | **3.688** ✗ | 0.807 | 9.126 | 3.000 |

4. **Refit tier 2** on all 112 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` none, `vout_v` none, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 23 | 20 | 6.55 | 16.8 | 0.15 | 0.4 | 0.7 | 26.1 µ | vnoise_nv_rthz | -9.126 % |
   | 7 | 21.8 | 9.09 | 17.5 | 0.9 | 0.3 | 0.3 | 34.4 µ | pm_deg | +2.981 deg |
   | 17 | 17.2 | 5.93 | 19.6 | 0.9 | 0.3 | 0.15 | 21.2 µ | vnoise_nv_rthz | +6.333 % |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 24 fresh points from a Latin hypercube, sized by the surrogate of pass 3. Of 72 candidates, 47 were realisable; rejected — M5 not saturated: 21, width out of range: 4.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.600 | 0.535 | **0.280** ✓ | 0.036 | 0.765 | 0.500 |
   | gbw_mhz (%) | 11.230 | 6.652 | **2.476** ✓ | 0.055 | 5.981 | 3.000 |
   | pm_deg (deg) | 1.781 | 1.903 | **0.761** ✓ | 0.028 | 1.329 | 1.000 |
   | isup_ua (%) | 13.767 | 0.825 | **0.825** ✓ | -0.194 | 1.298 | 3.000 |
   | vout_v (V) | 0.050 | 0.002 | **0.002** ✓ | 0.000 | 0.002 | 0.015 |
   | vnoise_nv_rthz (%) | 7.129 | 6.372 | **2.425** ✓ | -0.167 | 5.712 | 3.000 |

4. **Refit tier 2** on all 136 SPICE points so far — the form cross-validation chose: `gain_db` quadratic, `gbw_mhz` quadratic, `pm_deg` quadratic, `isup_ua` quadratic, `vout_v` quadratic, `vnoise_nv_rthz` quadratic.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 15 | 18.9 | 10.7 | 17.3 | 0.18 | 0.9 | 0.4 | 11.9 µ | gbw_mhz | +5.981 % |
   | 21 | 17.2 | 7.54 | 16.7 | 0.2 | 0.4 | 0.19 | 5.15 µ | vnoise_nv_rthz | -5.712 % |
   | 16 | 20.5 | 10.5 | 12.9 | 0.7 | 1 | 0.5 | 52.6 µ | pm_deg | +1.329 deg |

![Pass 4: error distributions](plots/pass-4.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | quadratic | 0.1616 | 0.000 | 0.142 | 0.407 | 136 |
| gbw_mhz (%) | quadratic | 0.0146 (ln) | 0.004 | 1.270 | 3.692 | 136 |
| pm_deg (deg) | quadratic | 0.4213 | 0.000 | 0.317 | 1.381 | 136 |
| isup_ua (%) | quadratic | 0.0030 (ln) | 0.000 | 0.292 | 0.514 | 136 |
| vout_v (V) | quadratic | 0.0006 | 0.000 | 0.001 | 0.001 | 136 |
| vnoise_nv_rthz (%) | quadratic | 0.0184 (ln) | 0.006 | 1.711 | 4.306 | 136 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | M1.W | -0.65 | 0.535 | 0.280 | yes |
| gbw_mhz (%) | M1.W | -0.74 | 6.652 | 2.476 | yes |
| pm_deg (deg) | M1.W | +0.79 | 1.903 | 0.761 | yes |
| isup_ua (%) | tail.L | +0.38 | 0.825 | 0.825 | yes |
| vout_v (V) | tail.L | -0.36 | 0.002 | 0.002 | yes |
| vnoise_nv_rthz (%) | M1.W | +0.69 | 6.372 | 2.425 | yes |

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
