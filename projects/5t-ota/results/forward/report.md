# Forward model — 5t-ota

Generated 2026-11-05 09:08 by `asz forward 5t-ota`. Topology `ota_5t`; testbenches `diso_amp_AC`, `diso_amp_OP`, `diso_amp_NOISE`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 5 passes.** Inside tolerance on fresh points: gain_db, gbw_mhz, pm_deg, vout_v. Still outside: isup_ua, vnoise_nv_rthz — see [where the error is left](#7--where-the-error-is-left).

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
| gain_db | 38.28 | 38.35 | -0.070 dB |
| gbw_mhz | 17.77 | 17.66 | +0.661 % |
| pm_deg | 88.06 | 87.87 | +0.191 deg |
| isup_ua | 13.1 | 13.05 | +0.426 % |
| vout_v | 0.5952 | 0.596 | -0.001 V |
| vnoise_nv_rthz | 859.8 | 858.8 | +0.123 % |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M3 | 6.551 µA | 6.523 µA | 8.73 | 8.73 | 1.2048 | 1.2032 | 1.2048 | 1.2025 |
| M4 | 6.551 µA | 6.523 µA | 8.73 | 8.73 | 1.2048 | 1.2032 | 1.2048 | 1.2025 |
| M1 | 6.551 µA | 6.523 µA | 17.39 | 17.41 | 0.7186 | 0.7182 | 0.4138 | 0.4140 |
| M2 | 6.551 µA | 6.523 µA | 17.39 | 17.41 | 0.7186 | 0.7182 | 0.4138 | 0.4140 |
| M5 | 13.102 µA | 13.046 µA | 10.56 | 10.50 | 0.7500 | 0.7496 | 0.1814 | 0.1807 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge.

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor |
| --- | --- | --- | --- | --- | --- | --- |
| nfet_01v8 | 22 × 14 × 3 × 3 × 2 | -35.1 … +65.5 | 0.75 … 1.70 | 0.81 … 1.02 | 0.84 … 1.44 | 0.86 … 1.22 |
| pfet_01v8 | 22 × 14 × 3 × 3 × 2 | -123.6 … +23.6 | 0.41 … 3.38 | 0.90 … 1.05 | 0.08 … 6.27 | 0.90 … 1.31 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | isup_ua (%) | vout_v (V) | vnoise_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 40 | **0.510** ✗<br><sub>tables 1.353 · widths 0.510</sub> | **4.850** ✗<br><sub>tables 9.937 · widths 4.850</sub> | **1.390** ✗<br><sub>tables 1.350 · widths 1.390</sub> | **3.182** ✗<br><sub>tables 12.988 · widths 3.182</sub> | **0.005**<br><sub>tables 0.057 · widths 0.005</sub> | **5.916** ✗<br><sub>tables 5.276 · widths 5.916</sub> |
| 1 | 24 | **0.425**<br><sub>tables 0.956 · widths 0.537</sub> | **2.870**<br><sub>tables 8.222 · widths 4.310</sub> | **0.695**<br><sub>tables 1.844 · widths 1.803</sub> | **5.063** ✗<br><sub>tables 7.409 · widths 5.063</sub> | **0.009**<br><sub>tables 0.037 · widths 0.009</sub> | **3.133** ✗<br><sub>tables 5.519 · widths 4.707</sub> |
| 2 | 24 | **0.330**<br><sub>tables 1.043 · widths 0.451</sub> | **5.279** ✗<br><sub>tables 7.687 · widths 3.783</sub> | **0.512**<br><sub>tables 2.045 · widths 2.058</sub> | **5.312** ✗<br><sub>tables 8.317 · widths 3.100</sub> | **0.006**<br><sub>tables 0.033 · widths 0.005</sub> | **4.038** ✗<br><sub>tables 3.558 · widths 3.421</sub> |
| 3 | 24 | **0.376**<br><sub>tables 1.466 · widths 0.552</sub> | **3.403** ✗<br><sub>tables 9.575 · widths 9.049</sub> | **0.728**<br><sub>tables 1.181 · widths 1.276</sub> | **2.141**<br><sub>tables 10.047 · widths 4.120</sub> | **0.003**<br><sub>tables 0.053 · widths 0.006</sub> | **3.986** ✗<br><sub>tables 8.989 · widths 8.466</sub> |
| 4 | 24 | **0.499**<br><sub>tables 1.626 · widths 0.717</sub> | **2.747**<br><sub>tables 11.143 · widths 5.692</sub> | **0.715**<br><sub>tables 1.775 · widths 1.819</sub> | **3.576** ✗<br><sub>tables 13.700 · widths 4.494</sub> | **0.008**<br><sub>tables 0.050 · widths 0.010</sub> | **3.308** ✗<br><sub>tables 7.175 · widths 6.322</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 3.000 | 0.015 | 3.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 40 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 120 candidates, 71 were realisable; rejected — M5 not saturated: 37, width out of range: 12.
2. **Simulate.** 40 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.353 | 0.510 | **0.510** ✗ | -0.064 | 0.641 | 0.500 |
   | gbw_mhz (%) | 9.937 | 4.850 | **4.850** ✗ | 0.513 | 11.050 | 3.000 |
   | pm_deg (deg) | 1.350 | 1.390 | **1.390** ✗ | 0.640 | 3.317 | 1.000 |
   | isup_ua (%) | 12.988 | 3.182 | **3.182** ✗ | 0.119 | 11.209 | 3.000 |
   | vout_v (V) | 0.057 | 0.005 | **0.005** ✓ | 0.000 | 0.019 | 0.015 |
   | vnoise_nv_rthz (%) | 5.276 | 5.916 | **5.916** ✗ | 0.691 | 8.652 | 3.000 |

4. **Refit tier 2** on all 40 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` none, `vout_v` none, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 25 | 13.9 | 6.55 | 19 | 0.8 | 0.5 | 0.16 | 74.4 µ | isup_ua | -11.209 % |
   | 20 | 16.4 | 11.2 | 19.2 | 0.3 | 0.2 | 0.9 | 10.2 µ | gbw_mhz | +11.050 % |
   | 33 | 19.3 | 6.83 | 14.2 | 0.7 | 0.17 | 0.6 | 77.2 µ | pm_deg | +3.317 deg |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 24 fresh points from a Latin hypercube, sized by the surrogate of pass 0. Of 72 candidates, 37 were realisable; rejected — M5 not saturated: 27, width out of range: 8.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 0.956 | 0.537 | **0.425** ✓ | -0.140 | 0.583 | 0.500 |
   | gbw_mhz (%) | 8.222 | 4.310 | **2.870** ✓ | -0.441 | 5.729 | 3.000 |
   | pm_deg (deg) | 1.844 | 1.803 | **0.695** ✓ | 0.034 | 1.153 | 1.000 |
   | isup_ua (%) | 7.409 | 5.063 | **5.063** ✗ | 0.347 | 9.761 | 3.000 |
   | vout_v (V) | 0.037 | 0.009 | **0.009** ✓ | -0.000 | 0.010 | 0.015 |
   | vnoise_nv_rthz (%) | 5.519 | 4.707 | **3.133** ✗ | 0.426 | 3.793 | 3.000 |

4. **Refit tier 2** on all 64 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `vout_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 0 | 19.6 | 11.1 | 18 | 0.7 | 0.2 | 0.15 | 44.2 µ | isup_ua | -9.761 % |
   | 6 | 21.1 | 5.15 | 19.5 | 0.5 | 0.17 | 0.9 | 29.4 µ | isup_ua | +5.697 % |
   | 19 | 18.9 | 6.98 | 18.9 | 0.16 | 0.7 | 0.17 | 9.77 µ | isup_ua | -5.231 % |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 24 fresh points from a Latin hypercube, sized by the surrogate of pass 1. Of 72 candidates, 36 were realisable; rejected — M5 not saturated: 27, width out of range: 9.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.043 | 0.451 | **0.330** ✓ | 0.122 | 1.255 | 0.500 |
   | gbw_mhz (%) | 7.687 | 3.783 | **5.279** ✗ | 1.167 | 6.147 | 3.000 |
   | pm_deg (deg) | 2.045 | 2.058 | **0.512** ✓ | 0.098 | 1.467 | 1.000 |
   | isup_ua (%) | 8.317 | 3.100 | **5.312** ✗ | 0.688 | 7.348 | 3.000 |
   | vout_v (V) | 0.033 | 0.005 | **0.006** ✓ | -0.001 | 0.008 | 0.015 |
   | vnoise_nv_rthz (%) | 3.558 | 3.421 | **4.038** ✗ | -0.933 | 12.490 | 3.000 |

4. **Refit tier 2** on all 88 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `vout_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 9 | 17.5 | 10.9 | 16.9 | 0.2 | 0.2 | 0.18 | 8.6 µ | vnoise_nv_rthz | -12.490 % |
   | 20 | 11.5 | 10.5 | 19.9 | 0.9 | 0.4 | 0.3 | 17.7 µ | isup_ua | +7.205 % |
   | 18 | 15.4 | 11 | 17.9 | 0.3 | 0.19 | 0.3 | 11.7 µ | gbw_mhz | +6.147 % |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 24 fresh points from a Latin hypercube, sized by the surrogate of pass 2. Of 72 candidates, 38 were realisable; rejected — M5 not saturated: 23, width out of range: 10, no DC solution: 1.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.466 | 0.552 | **0.376** ✓ | 0.010 | 0.526 | 0.500 |
   | gbw_mhz (%) | 9.575 | 9.049 | **3.403** ✗ | -0.179 | 9.737 | 3.000 |
   | pm_deg (deg) | 1.181 | 1.276 | **0.728** ✓ | 0.081 | 2.798 | 1.000 |
   | isup_ua (%) | 10.047 | 4.120 | **2.141** ✓ | -0.131 | 9.424 | 3.000 |
   | vout_v (V) | 0.053 | 0.006 | **0.003** ✓ | 0.000 | 0.026 | 0.015 |
   | vnoise_nv_rthz (%) | 8.989 | 8.466 | **3.986** ✗ | 0.432 | 9.183 | 3.000 |

4. **Refit tier 2** on all 112 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `isup_ua` linear, `vout_v` linear, `vnoise_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 17 | 17.2 | 5.93 | 19.6 | 0.9 | 0.3 | 0.15 | 21.2 µ | gbw_mhz | -9.737 % |
   | 23 | 20 | 6.55 | 16.8 | 0.15 | 0.4 | 0.7 | 26.1 µ | vnoise_nv_rthz | -9.183 % |
   | 7 | 21.8 | 9.09 | 17.5 | 0.9 | 0.3 | 0.3 | 34.4 µ | pm_deg | +2.798 deg |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 24 fresh points from a Latin hypercube, sized by the surrogate of pass 3. Of 72 candidates, 47 were realisable; rejected — M5 not saturated: 21, width out of range: 4.
2. **Simulate.** 24 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.626 | 0.717 | **0.499** ✓ | 0.103 | 1.004 | 0.500 |
   | gbw_mhz (%) | 11.143 | 5.692 | **2.747** ✓ | 0.348 | 6.757 | 3.000 |
   | pm_deg (deg) | 1.775 | 1.819 | **0.715** ✓ | 0.040 | 1.304 | 1.000 |
   | isup_ua (%) | 13.700 | 4.494 | **3.576** ✗ | 0.055 | 8.344 | 3.000 |
   | vout_v (V) | 0.050 | 0.010 | **0.008** ✓ | 0.001 | 0.013 | 0.015 |
   | vnoise_nv_rthz (%) | 7.175 | 6.322 | **3.308** ✗ | -0.394 | 6.411 | 3.000 |

4. **Refit tier 2** on all 136 SPICE points so far — the form cross-validation chose: `gain_db` quadratic, `gbw_mhz` quadratic, `pm_deg` quadratic, `isup_ua` quadratic, `vout_v` quadratic, `vnoise_nv_rthz` quadratic.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pair.L | load.L | tail.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 21 | 17.2 | 7.54 | 16.7 | 0.2 | 0.4 | 0.19 | 5.15 µ | isup_ua | -8.344 % |
   | 15 | 18.9 | 10.7 | 17.3 | 0.18 | 0.9 | 0.4 | 11.9 µ | gbw_mhz | +6.757 % |
   | 22 | 17.5 | 6.05 | 15.3 | 0.7 | 0.5 | 0.18 | 16.9 µ | gbw_mhz | -4.672 % |

![Pass 4: error distributions](plots/pass-4.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | quadratic | 0.2178 | 0.000 | 0.176 | 0.496 | 136 |
| gbw_mhz (%) | quadratic | 0.0164 (ln) | 0.005 | 1.498 | 3.607 | 136 |
| pm_deg (deg) | quadratic | 0.3944 | -0.000 | 0.300 | 1.215 | 136 |
| isup_ua (%) | quadratic | 0.0200 (ln) | 0.004 | 1.477 | 3.148 | 136 |
| vout_v (V) | quadratic | 0.0030 | -0.000 | 0.002 | 0.004 | 136 |
| vnoise_nv_rthz (%) | quadratic | 0.0196 (ln) | 0.005 | 1.522 | 4.568 | 136 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | M1.W | -0.53 | 0.717 | 0.499 | yes |
| gbw_mhz (%) | M1.W | -0.60 | 5.692 | 2.747 | yes |
| pm_deg (deg) | M1.W | +0.78 | 1.819 | 0.715 | yes |
| isup_ua (%) | tail.L | +0.59 | 4.494 | 3.576 | no |
| vout_v (V) | tail.L | -0.52 | 0.010 | 0.008 | yes |
| vnoise_nv_rthz (%) | M1.W | +0.65 | 6.322 | 3.308 | no |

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
