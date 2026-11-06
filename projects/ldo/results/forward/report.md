# Forward model — ldo

Generated 2026-11-05 18:01 by `asz forward ldo`. Topology `ldo_pmos`; testbenches `siso_ldo_OP`, `siso_ldo_REG`, `siso_ldo_LOOP`, `siso_ldo_PSRR`, `siso_ldo_TRAN`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 5 passes.** Inside tolerance on fresh points: vout_v, ignd_ua, iq_ua, load_reg_mv_per_ma, lg_heavy_db, ugf_heavy_khz, pm_heavy_deg, pm_light_deg. Still outside: dropout_err_mv, line_reg_mv_per_v, psrr_db — see [where the error is left](#7--where-the-error-is-left).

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
| pair | M1, M2 | 12 – 20 | 0.4 – 2 |
| load | M3, M4 | 6 – 14 | 0.15 – 2 |
| tail | M5 | 6 – 14 | 0.3 – 3 |
| pass | MP | 5 – 14 | 0.15 – 0.5 |

- `I_tail`: 2 – 50 µA (M5's drain current, solved through V1)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| vout_v | 1.203 | 1.203 | +0.000 V |
| ignd_ua | 9.614 | 9.677 | -0.654 % |
| iq_ua | 9.647 | 9.709 | -0.640 % |
| dropout_err_mv | 3.531 | 4.024 | -0.493 mV |
| load_reg_mv_per_ma | 1.655 | 1.626 | +0.029 mV/mA |
| line_reg_mv_per_v | 1.08 | 0.8243 | +0.256 mV/V |
| psrr_db | 51.62 | 51.61 | +0.002 dB |
| lg_heavy_db | 48 | 48 | -0.006 dB |
| ugf_heavy_khz | 342.8 | 332.2 | +3.209 % |
| pm_heavy_deg | 79.97 | 80.1 | -0.128 deg |
| pm_light_deg | 90.27 | 90.26 | +0.008 deg |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M1 | 4.847 µA | 4.878 µA | 16.08 | 15.80 | 0.6472 | 0.6469 | 0.4972 | 0.4958 |
| M2 | 4.767 µA | 4.800 µA | 16.17 | 15.89 | 0.6449 | 0.6447 | 0.5993 | 0.5986 |
| M3 | 4.847 µA | 4.878 µA | 10.15 | 9.76 | 1.0477 | 1.0466 | 1.0477 | 1.0449 |
| M4 | 4.767 µA | 4.800 µA | 10.18 | 9.79 | 1.0477 | 1.0467 | 0.9456 | 0.9422 |
| M5 | 9.614 µA | 9.677 µA | 10.14 | 9.88 | 0.7700 | 0.7694 | 0.2551 | 0.2538 |
| MP | 10007.519 µA | 10007.500 µA | 8.00 | 8.06 | 0.9456 | 0.9418 | 0.5970 | 0.5892 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge.

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor |
| --- | --- | --- | --- | --- | --- | --- |
| nfet_01v8 | 22 × 10 × 3 × 7 × 2 | -40.8 … +47.1 | 0.80 … 2.59 | 0.82 … 1.03 | 0.79 … 1.44 | 0.80 … 1.23 |
| nfet_01v8_lvt | 19 × 8 × 3 × 7 × 2 | -13.5 … +49.3 | 0.76 … 1.38 | 0.80 … 1.04 | 0.80 … 1.11 | 0.87 … 1.07 |
| pfet_01v8 | 22 × 15 × 3 × 7 × 2 | -132.5 … +44.7 | 0.39 … 4.09 | 0.88 … 1.06 | 0.01 … 13.44 | 0.89 … 1.32 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | vout_v (V) | ignd_ua (%) | iq_ua (%) | dropout_err_mv (mV) | load_reg_mv_per_ma (mV/mA) | line_reg_mv_per_v (mV/V) | psrr_db (dB) | lg_heavy_db (dB) | ugf_heavy_khz (%) | pm_heavy_deg (deg) | pm_light_deg (deg) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.000**<br><sub>tables 0.003 · widths 0.000</sub> | **0.505**<br><sub>tables 16.215 · widths 0.505</sub> | **0.448**<br><sub>tables 16.661 · widths 0.448</sub> | **2.072** ✗<br><sub>tables 61.835 · widths 2.072</sub> | **0.041**<br><sub>tables 0.257 · widths 0.041</sub> | **4.318** ✗<br><sub>tables 269.390 · widths 4.318</sub> | **0.944**<br><sub>tables 13.108 · widths 0.944</sub> | **0.377**<br><sub>tables 2.642 · widths 0.377</sub> | **3.177**<br><sub>tables 8.652 · widths 3.177</sub> | **0.578**<br><sub>tables 3.633 · widths 0.578</sub> | **0.104**<br><sub>tables 0.524 · widths 0.104</sub> |
| 1 | 30 | **0.000**<br><sub>tables 0.003 · widths 0.000</sub> | **0.437**<br><sub>tables 16.969 · widths 0.554</sub> | **0.439**<br><sub>tables 16.972 · widths 0.518</sub> | **1.310** ✗<br><sub>tables 35.077 · widths 1.144</sub> | **0.047**<br><sub>tables 0.354 · widths 0.042</sub> | **5.542** ✗<br><sub>tables 288.836 · widths 5.542</sub> | **0.650**<br><sub>tables 6.995 · widths 0.650</sub> | **0.209**<br><sub>tables 3.036 · widths 0.374</sub> | **1.661**<br><sub>tables 10.118 · widths 3.951</sub> | **0.446**<br><sub>tables 3.450 · widths 0.567</sub> | **0.111**<br><sub>tables 0.733 · widths 0.059</sub> |
| 2 | 30 | **0.000**<br><sub>tables 0.003 · widths 0.000</sub> | **0.369**<br><sub>tables 15.004 · widths 0.485</sub> | **0.373**<br><sub>tables 15.025 · widths 0.488</sub> | **1.244** ✗<br><sub>tables 40.102 · widths 1.128</sub> | **0.052**<br><sub>tables 0.183 · widths 0.052</sub> | **2.989** ✗<br><sub>tables 517.529 · widths 2.989</sub> | **0.646**<br><sub>tables 10.646 · widths 0.646</sub> | **0.214**<br><sub>tables 2.715 · widths 0.393</sub> | **1.941**<br><sub>tables 9.530 · widths 3.084</sub> | **0.552**<br><sub>tables 3.336 · widths 0.564</sub> | **0.124**<br><sub>tables 0.243 · widths 0.071</sub> |
| 3 | 30 | **0.000**<br><sub>tables 0.002 · widths 0.000</sub> | **0.273**<br><sub>tables 17.937 · widths 0.412</sub> | **0.278**<br><sub>tables 18.006 · widths 0.408</sub> | **1.165** ✗<br><sub>tables 68.532 · widths 1.509</sub> | **0.048**<br><sub>tables 0.275 · widths 0.048</sub> | **4.482** ✗<br><sub>tables 237.351 · widths 4.482</sub> | **0.732**<br><sub>tables 13.247 · widths 0.732</sub> | **0.189**<br><sub>tables 2.372 · widths 0.312</sub> | **1.276**<br><sub>tables 7.475 · widths 2.141</sub> | **0.482**<br><sub>tables 3.865 · widths 0.450</sub> | **0.060**<br><sub>tables 0.339 · widths 0.060</sub> |
| 4 | 30 | **0.000**<br><sub>tables 0.003 · widths 0.000</sub> | **0.428**<br><sub>tables 16.084 · widths 0.654</sub> | **0.417**<br><sub>tables 16.175 · widths 0.611</sub> | **1.347** ✗<br><sub>tables 81.469 · widths 1.284</sub> | **0.032**<br><sub>tables 0.210 · widths 0.033</sub> | **4.349** ✗<br><sub>tables 252.045 · widths 4.349</sub> | **1.254** ✗<br><sub>tables 15.292 · widths 1.254</sub> | **0.183**<br><sub>tables 2.871 · widths 0.313</sub> | **1.493**<br><sub>tables 9.005 · widths 2.383</sub> | **0.303**<br><sub>tables 3.793 · widths 0.360</sub> | **0.108**<br><sub>tables 0.138 · widths 0.029</sub> |
| tolerance | | 0.003 | 3.000 | 3.000 | 1.000 | 0.100 | 1.000 | 1.000 | 1.000 | 5.000 | 2.000 | 2.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 180 candidates, 121 were realisable; rejected — width out of range: 33, M5 not saturated: 23, no DC solution on a testbench: 3.
2. **Simulate.** 60 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.003 | 0.000 | **0.000** ✓ | 0.000 | 0.000 | 0.003 |
   | ignd_ua (%) | 16.215 | 0.505 | **0.505** ✓ | -0.143 | 1.181 | 3.000 |
   | iq_ua (%) | 16.661 | 0.448 | **0.448** ✓ | -0.128 | 1.138 | 3.000 |
   | dropout_err_mv (mV) | 61.835 | 2.072 | **2.072** ✗ | -0.318 | 5.487 | 1.000 |
   | load_reg_mv_per_ma (mV/mA) | 0.257 | 0.041 | **0.041** ✓ | 0.010 | 0.082 | 0.100 |
   | line_reg_mv_per_v (mV/V) | 269.390 | 4.318 | **4.318** ✗ | 0.050 | 12.989 | 1.000 |
   | psrr_db (dB) | 13.108 | 0.944 | **0.944** ✓ | -0.090 | 1.532 | 1.000 |
   | lg_heavy_db (dB) | 2.642 | 0.377 | **0.377** ✓ | -0.111 | 0.666 | 1.000 |
   | ugf_heavy_khz (%) | 8.652 | 3.177 | **3.177** ✓ | 0.710 | 5.487 | 5.000 |
   | pm_heavy_deg (deg) | 3.633 | 0.578 | **0.578** ✓ | 0.011 | 1.337 | 2.000 |
   | pm_light_deg (deg) | 0.524 | 0.104 | **0.104** ✓ | -0.017 | 0.454 | 2.000 |

4. **Refit tier 2** on all 60 SPICE points so far — the form cross-validation chose: `vout_v` none, `ignd_ua` offset, `iq_ua` offset, `dropout_err_mv` linear, `load_reg_mv_per_ma` offset, `line_reg_mv_per_v` none, `psrr_db` none, `lg_heavy_db` linear, `ugf_heavy_khz` linear, `pm_heavy_deg` linear, `pm_light_deg` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pass.gm_id | pair.L | load.L | tail.L | pass.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 51 | 19.7 | 10.5 | 12.9 | 9.98 | 0.6 | 1 | 2 | 0.19 | 8.87 µ | line_reg_mv_per_v | +12.989 mV/V |
   | 25 | 16 | 8.11 | 10.7 | 8.9 | 0.6 | 2 | 1 | 0.4 | 2.46 µ | line_reg_mv_per_v | -12.381 mV/V |
   | 54 | 15.9 | 9.39 | 9.63 | 10.1 | 1 | 0.6 | 2 | 0.2 | 30.4 µ | line_reg_mv_per_v | +7.941 mV/V |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 0. Of 90 candidates, 65 were realisable; rejected — width out of range: 15, M5 not saturated: 10.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.003 | 0.000 | **0.000** ✓ | 0.000 | 0.000 | 0.003 |
   | ignd_ua (%) | 16.969 | 0.554 | **0.437** ✓ | -0.039 | 0.515 | 3.000 |
   | iq_ua (%) | 16.972 | 0.518 | **0.439** ✓ | -0.041 | 0.502 | 3.000 |
   | dropout_err_mv (mV) | 35.077 | 1.144 | **1.310** ✗ | 0.031 | 1.916 | 1.000 |
   | load_reg_mv_per_ma (mV/mA) | 0.354 | 0.042 | **0.047** ✓ | -0.008 | 0.083 | 0.100 |
   | line_reg_mv_per_v (mV/V) | 288.836 | 5.542 | **5.542** ✗ | -0.462 | 18.580 | 1.000 |
   | psrr_db (dB) | 6.995 | 0.650 | **0.650** ✓ | -0.087 | 1.068 | 1.000 |
   | lg_heavy_db (dB) | 3.036 | 0.374 | **0.209** ✓ | -0.007 | 0.267 | 1.000 |
   | ugf_heavy_khz (%) | 10.118 | 3.951 | **1.661** ✓ | 0.253 | 4.400 | 5.000 |
   | pm_heavy_deg (deg) | 3.450 | 0.567 | **0.446** ✓ | 0.008 | 1.181 | 2.000 |
   | pm_light_deg (deg) | 0.733 | 0.059 | **0.111** ✓ | -0.026 | 1.324 | 2.000 |

4. **Refit tier 2** on all 90 SPICE points so far — the form cross-validation chose: `vout_v` none, `ignd_ua` linear, `iq_ua` linear, `dropout_err_mv` linear, `load_reg_mv_per_ma` none, `line_reg_mv_per_v` none, `psrr_db` none, `lg_heavy_db` linear, `ugf_heavy_khz` linear, `pm_heavy_deg` linear, `pm_light_deg` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pass.gm_id | pair.L | load.L | tail.L | pass.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 14 | 13 | 6.38 | 10.3 | 8.84 | 0.9 | 0.9 | 3 | 0.15 | 4.22 µ | line_reg_mv_per_v | -18.580 mV/V |
   | 27 | 18.5 | 10.5 | 11.1 | 8.32 | 0.7 | 1 | 0.4 | 0.19 | 11.1 µ | line_reg_mv_per_v | +11.570 mV/V |
   | 8 | 14.8 | 9.8 | 11.9 | 13.7 | 0.9 | 2 | 2 | 0.4 | 2.14 µ | line_reg_mv_per_v | -8.616 mV/V |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 1. Of 90 candidates, 57 were realisable; rejected — width out of range: 20, M5 not saturated: 12, no DC solution on a testbench: 1.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.003 | 0.000 | **0.000** ✓ | 0.000 | 0.001 | 0.003 |
   | ignd_ua (%) | 15.004 | 0.485 | **0.369** ✓ | -0.010 | 0.805 | 3.000 |
   | iq_ua (%) | 15.025 | 0.488 | **0.373** ✓ | -0.012 | 0.762 | 3.000 |
   | dropout_err_mv (mV) | 40.102 | 1.128 | **1.244** ✗ | 0.098 | 1.399 | 1.000 |
   | load_reg_mv_per_ma (mV/mA) | 0.183 | 0.052 | **0.052** ✓ | 0.011 | 0.078 | 0.100 |
   | line_reg_mv_per_v (mV/V) | 517.529 | 2.989 | **2.989** ✗ | 1.009 | 4.444 | 1.000 |
   | psrr_db (dB) | 10.646 | 0.646 | **0.646** ✓ | -0.101 | 1.633 | 1.000 |
   | lg_heavy_db (dB) | 2.715 | 0.393 | **0.214** ✓ | -0.014 | 0.471 | 1.000 |
   | ugf_heavy_khz (%) | 9.530 | 3.084 | **1.941** ✓ | -0.059 | 4.010 | 5.000 |
   | pm_heavy_deg (deg) | 3.336 | 0.564 | **0.552** ✓ | -0.031 | 0.975 | 2.000 |
   | pm_light_deg (deg) | 0.243 | 0.071 | **0.124** ✓ | 0.015 | 0.249 | 2.000 |

4. **Refit tier 2** on all 120 SPICE points so far — the form cross-validation chose: `vout_v` none, `ignd_ua` linear, `iq_ua` linear, `dropout_err_mv` linear, `load_reg_mv_per_ma` none, `line_reg_mv_per_v` none, `psrr_db` none, `lg_heavy_db` linear, `ugf_heavy_khz` linear, `pm_heavy_deg` linear, `pm_light_deg` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pass.gm_id | pair.L | load.L | tail.L | pass.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 17 | 16.5 | 7.75 | 13.7 | 12.9 | 1 | 1 | 3 | 0.2 | 3.45 µ | line_reg_mv_per_v | +4.444 mV/V |
   | 15 | 13.6 | 11.5 | 12.3 | 7.78 | 2 | 1 | 1 | 0.16 | 2.72 µ | line_reg_mv_per_v | +4.299 mV/V |
   | 2 | 19.1 | 9.58 | 13.6 | 6.35 | 2 | 0.5 | 2 | 0.2 | 10.8 µ | line_reg_mv_per_v | +3.371 mV/V |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 2. Of 90 candidates, 62 were realisable; rejected — width out of range: 15, M5 not saturated: 12, no DC solution on a testbench: 1.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.002 | 0.000 | **0.000** ✓ | -0.000 | 0.000 | 0.003 |
   | ignd_ua (%) | 17.937 | 0.412 | **0.273** ✓ | 0.040 | 0.428 | 3.000 |
   | iq_ua (%) | 18.006 | 0.408 | **0.278** ✓ | 0.040 | 0.459 | 3.000 |
   | dropout_err_mv (mV) | 68.532 | 1.509 | **1.165** ✗ | -0.104 | 1.457 | 1.000 |
   | load_reg_mv_per_ma (mV/mA) | 0.275 | 0.048 | **0.048** ✓ | 0.012 | 0.055 | 0.100 |
   | line_reg_mv_per_v (mV/V) | 237.351 | 4.482 | **4.482** ✗ | -0.153 | 6.526 | 1.000 |
   | psrr_db (dB) | 13.247 | 0.732 | **0.732** ✓ | 0.294 | 12.057 | 1.000 |
   | lg_heavy_db (dB) | 2.372 | 0.312 | **0.189** ✓ | -0.005 | 0.361 | 1.000 |
   | ugf_heavy_khz (%) | 7.475 | 2.141 | **1.276** ✓ | 0.025 | 7.561 | 5.000 |
   | pm_heavy_deg (deg) | 3.865 | 0.450 | **0.482** ✓ | -0.047 | 0.644 | 2.000 |
   | pm_light_deg (deg) | 0.339 | 0.060 | **0.060** ✓ | 0.007 | 0.080 | 2.000 |

4. **Refit tier 2** on all 150 SPICE points so far — the form cross-validation chose: `vout_v` none, `ignd_ua` linear, `iq_ua` linear, `dropout_err_mv` linear, `load_reg_mv_per_ma` offset, `line_reg_mv_per_v` none, `psrr_db` none, `lg_heavy_db` linear, `ugf_heavy_khz` linear, `pm_heavy_deg` linear, `pm_light_deg` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pass.gm_id | pair.L | load.L | tail.L | pass.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 23 | 12 | 6.86 | 9.72 | 8 | 0.6 | 0.3 | 2 | 0.3 | 46.4 µ | psrr_db | +12.057 dB |
   | 28 | 14.7 | 11.4 | 11.8 | 13.8 | 2 | 1 | 0.9 | 0.5 | 21.4 µ | line_reg_mv_per_v | +6.526 mV/V |
   | 27 | 12.9 | 10.6 | 11.6 | 13 | 2 | 2 | 1 | 0.15 | 14.3 µ | line_reg_mv_per_v | -6.290 mV/V |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 3. Of 90 candidates, 57 were realisable; rejected — width out of range: 20, M5 not saturated: 11, no DC solution on a testbench: 2.
2. **Simulate.** 30 points × 4 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | vout_v (V) | 0.003 | 0.000 | **0.000** ✓ | 0.000 | 0.000 | 0.003 |
   | ignd_ua (%) | 16.084 | 0.654 | **0.428** ✓ | -0.049 | 0.573 | 3.000 |
   | iq_ua (%) | 16.175 | 0.611 | **0.417** ✓ | -0.049 | 0.568 | 3.000 |
   | dropout_err_mv (mV) | 81.469 | 1.284 | **1.347** ✗ | 0.269 | 3.271 | 1.000 |
   | load_reg_mv_per_ma (mV/mA) | 0.210 | 0.033 | **0.032** ✓ | -0.001 | 0.048 | 0.100 |
   | line_reg_mv_per_v (mV/V) | 252.045 | 4.349 | **4.349** ✗ | -1.259 | 29.762 | 1.000 |
   | psrr_db (dB) | 15.292 | 1.254 | **1.254** ✗ | -0.049 | 2.359 | 1.000 |
   | lg_heavy_db (dB) | 2.871 | 0.313 | **0.183** ✓ | -0.008 | 0.222 | 1.000 |
   | ugf_heavy_khz (%) | 9.005 | 2.383 | **1.493** ✓ | -0.081 | 3.804 | 5.000 |
   | pm_heavy_deg (deg) | 3.793 | 0.360 | **0.303** ✓ | -0.002 | 0.435 | 2.000 |
   | pm_light_deg (deg) | 0.138 | 0.029 | **0.108** ✓ | 0.001 | 0.122 | 2.000 |

4. **Refit tier 2** on all 180 SPICE points so far — the form cross-validation chose: `vout_v` none, `ignd_ua` linear, `iq_ua` linear, `dropout_err_mv` linear, `load_reg_mv_per_ma` none, `line_reg_mv_per_v` linear, `psrr_db` none, `lg_heavy_db` linear, `ugf_heavy_khz` linear, `pm_heavy_deg` linear, `pm_light_deg` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load.gm_id | tail.gm_id | pass.gm_id | pair.L | load.L | tail.L | pass.L | I_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 4 | 12.7 | 6.6 | 10.1 | 10.7 | 1 | 0.5 | 0.5 | 0.3 | 15.4 µ | line_reg_mv_per_v | -29.762 mV/V |
   | 2 | 19.6 | 10.4 | 10.2 | 6.96 | 0.7 | 2 | 0.6 | 0.17 | 3.27 µ | line_reg_mv_per_v | -13.832 mV/V |
   | 1 | 14.7 | 7.65 | 9.94 | 8.59 | 1 | 0.8 | 1 | 0.3 | 3.76 µ | line_reg_mv_per_v | -4.466 mV/V |

![Pass 4: error distributions](plots/pass-4.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| vout_v (V) | none | 0.0001 | 0.000 | 0.000 | 0.001 | 180 |
| ignd_ua (%) | linear | 0.0024 (ln) | 0.000 | 0.355 | 0.946 | 180 |
| iq_ua (%) | linear | 0.0024 (ln) | 0.000 | 0.374 | 0.950 | 180 |
| dropout_err_mv (mV) | linear | 0.8905 | 0.000 | 1.168 | 3.593 | 180 |
| load_reg_mv_per_ma (mV/mA) | none | 0.0275 | 0.009 | 0.045 | 0.082 | 180 |
| line_reg_mv_per_v (mV/V) | linear | 3.7636 | 0.000 | 4.102 | 27.350 | 180 |
| psrr_db (dB) | none | 1.0666 | -0.020 | 0.944 | 12.057 | 180 |
| lg_heavy_db (dB) | linear | 0.1211 | 0.000 | 0.176 | 0.449 | 180 |
| ugf_heavy_khz (%) | linear | 0.0129 (ln) | 0.007 | 1.423 | 6.889 | 180 |
| pm_heavy_deg (deg) | linear | 0.2627 | 0.000 | 0.346 | 1.013 | 180 |
| pm_light_deg (deg) | none | 0.1273 | -0.014 | 0.069 | 1.492 | 180 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| vout_v (V) | pass.gm_id | +0.15 | 0.000 | 0.000 | yes |
| ignd_ua (%) | M5.W | +0.58 | 0.654 | 0.428 | yes |
| iq_ua (%) | M5.W | +0.57 | 0.611 | 0.417 | yes |
| dropout_err_mv (mV) | M1.W | +0.37 | 1.284 | 1.347 | no |
| load_reg_mv_per_ma (mV/mA) | pair.L | -0.16 | 0.033 | 0.032 | yes |
| line_reg_mv_per_v (mV/V) | load.gm_id | +0.27 | 4.349 | 4.349 | no |
| psrr_db (dB) | pair.gm_id | -0.13 | 1.254 | 1.254 | no |
| lg_heavy_db (dB) | M1.W | -0.74 | 0.313 | 0.183 | yes |
| ugf_heavy_khz (%) | M1.W | -0.55 | 2.383 | 1.493 | yes |
| pm_heavy_deg (deg) | MP.W | +0.48 | 0.360 | 0.303 | yes |
| pm_light_deg (deg) | M1.W | +0.35 | 0.029 | 0.108 | yes |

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
