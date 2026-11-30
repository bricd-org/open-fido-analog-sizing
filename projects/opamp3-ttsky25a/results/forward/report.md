# Forward model — opamp3-ttsky25a

Generated 2026-11-30 01:24 by `asz forward opamp3-ttsky25a`. Topology `opamp3_ttsky25a`; testbenches `diso_opamp_OP`, `diso_opamp_AC`, `diso_opamp_NOISE`, `diso_opamp_TRAN`, `diso_opamp_IOUT`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 6 passes.** Inside tolerance on fresh points: gain_db, gbw_mhz, pm_deg, isup_ua, power_uw, vnoise_nv_rthz, vnoise_1hz_nv_rthz. Still outside: pm_cl_deg — see [where the error is left](#7--where-the-error-is-left).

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
| pair | M16, M15 | 16 – 22 | 0.35 – 1 |
| load1 | M13, M14, M19 | 9 – 14 | 2 – 8 |
| pair2 | M12, M11 | 10 – 17 | 0.35 – 1 |
| load2 | M10, M9 | 6 – 14 | 0.5 – 3 |
| outp | M6, M7, M8, M2 | 10 – 16 | 0.35 – 0.7 |
| outn | M4, M3, M5, M1 | 11 – 20 | 0.35 – 0.7 |
| psrc | M26, M25, M33, M36, M38, M40, M42 | 12 – 17 | 0.5 – 2 |

- `K_q`: 6.6 – 33 (the width ratio M2/M6)

- `K_tail`: 2 – 6 (the width ratio M40/M26)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1; fixed: M17 1x1, M18 1x1, M20 1x1, M21 1x1, M22 1x1, M23 10x1, M24 1x10, M27 1x1, M28 1x1, M29 1x1, M30 1x1, M31 1x1, M32 1x1, M34 1x2, M35 1x1, M37 1x2, M39 1x2, M41 1x4, M43 1x4, M44 1x1, MB1 1x1, MB2 1x8, MB3 1x1, MB4 1x1, MB5 1x2, MB6 1x1, MB7 1x1, MB8 1x1, MB9 1x1, MB10 1x1, MB11 1x1, MB12 1x1, MB13 1x1, MB14 1x1, MB15 1x1, MB16 1x1, MB17 1x1, MB18 1x1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| M2 | 11 × 2 of 10 | 20 × 4 (8–52 × 2–7) | 3.89 (1.53–9.39) | 16.1 × 15.1 |
| M6 | 1 × 1 of 10 | 4 × 1 (2–8 × 1–1) | 4.1 (1.64–9.73) | 4.25 × 4.1 |
| M8 | 1 × 1 of 10 | 4 × 1 (2–8 × 1–1) | 4.1 (1.64–9.73) | 4.25 × 4.1 |
| M7 | 1 × 1 of 10 | 4 × 1 (2–8 × 1–1) | 4.1 (1.64–9.73) | 4.25 × 4.1 |
| M3 | 1 × 1 of 2.5 | 2 × 1 (1–4 × 1–1) | 1.81 (1–4.22) | 1.87 × 1.81 |
| M5 | 1 × 1 of 2.5 | 2 × 1 (1–4 × 1–1) | 1.81 (1–4.22) | 1.87 × 1.81 |
| M4 | 1 × 1 of 2.5 | 2 × 1 (1–4 × 1–1) | 1.81 (1–4.22) | 1.87 × 1.81 |
| M1 | 17 × 2 of 2.5 | 11 × 4 (6–24 × 2–9) | 1.65 (0.836–3.88) | 8.57 × 7.32 |
| M9 | 1 × 1 of 2 | 1 × 1 (1–2 × 1–1) | 2.32 (0.434–7.46) | 2.58 × 2.32 |
| M10 | 1 × 1 of 2 | 1 × 1 (1–2 × 1–1) | 2.32 (0.434–7.46) | 2.58 × 2.32 |
| M11 | 2 × 1 of 10 | 4 × 1 (2–8 × 1–1) | 3.46 (1.54–9.23) | 3.85 × 3.46 |
| M12 | 2 × 1 of 10 | 4 × 1 (2–8 × 1–1) | 3.46 (1.54–9.23) | 3.85 × 3.46 |
| M13 | 2 × 1 of 20 | 2 × 1 (1–6 × 1–2) | 10.6 (2.77–19.9) | 9.16 × 10.8 |
| M14 | 2 × 1 of 20 | 2 × 1 (1–6 × 1–2) | 10.6 (2.77–19.9) | 9.16 × 10.8 |
| M15 | 32 × 2 of 20 | 20 × 1 (8–70 × 1–3) | 18.5 (4.99–20) | 18.7 × 18.5 |
| M16 | 32 × 2 of 20 | 20 × 1 (8–70 × 1–3) | 18.5 (4.99–20) | 18.7 × 18.5 |
| M19 | 2 × 1 of 20 | 2 × 1 (1–6 × 1–2) | 10.6 (2.77–19.9) | 9.16 × 10.8 |
| M20 | 1 × 1 of 10 | 1 × 1 (1–1 × 1–1) | 10 (10–10) | 0.93 × 10 |
| M17 | 1 × 1 of 10 | 1 × 1 (1–1 × 1–1) | 10 (10–10) | 0.93 × 10 |
| M18 | 1 × 1 of 10 | 1 × 1 (1–1 × 1–1) | 10 (10–10) | 0.93 × 10 |
| M21 | 1 × 1 of 3 | 1 × 1 (1–1 × 1–1) | 3 (3–3) | 4.58 × 3 |
| M23 | 10 × 1 of 3 | 10 × 1 (10–10 × 1–1) | 3 (3–3) | 43.2 × 3 |
| M25 | 3 × 1 of 10 | 4 × 1 (4–10 × 1–1) | 6.23 (2.47–18.7) | 6.23 × 6.23 |
| M26 | 3 × 1 of 10 | 4 × 1 (4–10 × 1–1) | 6.23 (2.47–18.7) | 6.23 × 6.23 |
| M27 | 1 × 1 of 10 | 1 × 1 (1–1 × 1–1) | 10 (10–10) | 0.93 × 10 |
| M28 | 1 × 1 of 10 | 1 × 1 (1–1 × 1–1) | 10 (10–10) | 0.93 × 10 |
| M22 | 1 × 1 of 3 | 1 × 1 (1–1 × 1–1) | 3 (3–3) | 4.58 × 3 |
| M24 | 1 × 10 of 3 | 1 × 10 (1–1 × 10–10) | 3 (3–3) | 4.58 × 30 |
| M29 | 1 × 1 of 2.5 | 1 × 1 (1–1 × 1–1) | 2.5 (2.5–2.5) | 0.93 × 2.5 |
| M30 | 1 × 1 of 2.5 | 1 × 1 (1–1 × 1–1) | 2.5 (2.5–2.5) | 0.93 × 2.5 |
| M31 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 4.58 × 8 |
| M32 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 4.58 × 8 |
| M34 | 1 × 2 of 8 | 1 × 2 (1–1 × 2–2) | 8 (8–8) | 4.58 × 16 |
| M33 | 3 × 1 of 10 | 4 × 1 (4–10 × 1–1) | 6.23 (2.47–18.7) | 6.23 × 6.23 |
| M35 | 1 × 1 of 10 | 1 × 1 (1–1 × 1–1) | 10 (10–10) | 0.93 × 10 |
| M36 | 3 × 2 of 10 | 8 × 1 (4–20 × 1–2) | 6.23 (2.47–18.7) | 12.2 × 6.23 |
| M37 | 1 × 2 of 10 | 1 × 2 (1–1 × 2–2) | 10 (10–10) | 0.93 × 20 |
| M38 | 3 × 2 of 10 | 8 × 1 (4–20 × 1–2) | 6.23 (2.47–18.7) | 12.2 × 6.23 |
| M39 | 1 × 2 of 10 | 1 × 2 (1–1 × 2–2) | 10 (10–10) | 0.93 × 20 |
| M40 | 3 × 4 of 10 | 11 × 2 (6–25 × 1–3) | 6.07 (2.27–18.9) | 14.5 × 9.63 |
| M41 | 1 × 4 of 10 | 1 × 4 (1–1 × 4–4) | 10 (10–10) | 0.93 × 40 |
| M42 | 3 × 4 of 10 | 11 × 2 (6–25 × 1–3) | 6.07 (2.27–18.9) | 14.5 × 9.63 |
| M43 | 1 × 4 of 10 | 1 × 4 (1–1 × 4–4) | 10 (10–10) | 0.93 × 40 |
| M44 | 1 × 1 of 2.5 | 1 × 1 (1–1 × 1–1) | 2.5 (2.5–2.5) | 0.93 × 2.5 |
| MB9 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |
| MB10 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |
| MB2 | 1 × 8 of 8 | 1 × 8 (1–1 × 8–8) | 8 (8–8) | 1.58 × 64 |
| MB18 | 1 × 1 of 0.42 | 1 × 1 (1–1 × 1–1) | 0.42 (0.42–0.42) | 8.58 × 0.42 |
| MB17 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |
| MB1 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |
| MB5 | 1 × 2 of 1 | 1 × 2 (1–1 × 2–2) | 1 (1–1) | 8.58 × 2 |
| MB7 | 1 × 1 of 1 | 1 × 1 (1–1 × 1–1) | 1 (1–1) | 13.7 × 1 |
| MB8 | 1 × 1 of 1 | 1 × 1 (1–1 × 1–1) | 1 (1–1) | 8.58 × 1 |
| MB4 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |
| MB6 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |
| MB14 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |
| MB3 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |
| MB16 | 1 × 1 of 0.42 | 1 × 1 (1–1 × 1–1) | 0.42 (0.42–0.42) | 8.58 × 0.42 |
| MB12 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |
| MB13 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |
| MB15 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |
| MB11 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |

## 3 · Baseline — the circuit as drawn

The model (tables + width characterization, no metric calibration) against SPICE at the schematic's own sizes — the first check that the levels describe this circuit.

| metric | model | SPICE | error |
| --- | ---: | ---: | ---: |
| gain_db | 87.36 | 87.37 | -0.008 dB |
| gbw_mhz | 8.868 | 8.826 | +0.483 % |
| pm_deg | 64.01 | 63.49 | +0.518 deg |
| pm_cl_deg | 50.54 | 49.27 | +1.266 deg |
| isup_ua | 559 | 555.8 | +0.575 % |
| power_uw | 1006 | 1000 | +0.574 % |
| vnoise_nv_rthz | 11.66 | 11.79 | -1.132 % |
| vnoise_1hz_nv_rthz | 1477 | 1470 | +0.468 % |

Every transistor's operating point, model against SPICE:

| device | \|ID\| model | \|ID\| SPICE | gm/ID model | gm/ID SPICE | VGS model | VGS SPICE | VDS model | VDS SPICE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| M2 | 394.513 µA | 392.783 µA | 10.35 | 10.51 | 0.4239 | 0.4229 | 0.9000 | 0.8984 |
| M6 | 10.017 µA | 9.931 µA | 11.86 | 11.95 | 0.4109 | 0.4100 | 0.4109 | 0.4095 |
| M8 | 10.891 µA | 10.806 µA | 12.38 | 12.53 | 0.4633 | 0.4620 | 0.7491 | 0.7488 |
| M7 | 10.017 µA | 9.931 µA | 12.48 | 12.56 | 0.4763 | 0.4753 | 0.4763 | 0.4748 |
| M3 | 10.024 µA | 9.936 µA | 16.33 | 16.06 | 0.7108 | 0.7101 | 0.7108 | 0.7095 |
| M5 | 9.119 µA | 9.021 µA | 16.77 | 16.51 | 0.7053 | 0.7043 | 0.7491 | 0.7488 |
| M4 | 10.024 µA | 9.936 µA | 15.91 | 15.73 | 0.6215 | 0.6202 | 0.6215 | 0.6196 |
| M1 | 394.515 µA | 392.785 µA | 15.30 | 15.08 | 0.6270 | 0.6259 | 0.9000 | 0.8987 |
| M9 | 9.918 µA | 9.828 µA | 9.69 | 9.50 | 0.6761 | 0.6742 | 0.6270 | 0.6252 |
| M10 | 9.979 µA | 9.885 µA | 9.67 | 9.49 | 0.6761 | 0.6742 | 0.6761 | 0.6735 |
| M11 | 9.979 µA | 9.885 µA | 14.53 | 14.61 | 1.1576 | 1.1565 | 0.7600 | 0.7607 |
| M12 | 9.950 µA | 9.869 µA | 14.55 | 14.62 | 1.1570 | 1.1561 | 0.8091 | 0.8090 |
| M13 | 20.064 µA | 19.887 µA | 10.22 | 10.23 | 0.5998 | 0.5988 | 0.2785 | 0.2791 |
| M14 | 20.065 µA | 19.888 µA | 10.22 | 10.23 | 0.5998 | 0.5988 | 0.2790 | 0.2796 |
| M15 | 20.065 µA | 19.888 µA | 20.74 | 20.56 | 0.4161 | 0.4149 | 1.0371 | 1.0352 |
| M16 | 20.064 µA | 19.887 µA | 20.74 | 20.56 | 0.4161 | 0.4149 | 1.0376 | 1.0356 |
| M19 | 20.440 µA | 20.276 µA | 10.21 | 10.22 | 0.5998 | 0.5988 | 0.5998 | 0.5987 |
| M20 | 20.440 µA | 20.276 µA | 11.82 | 11.92 | 1.2094 | 1.2087 | 0.6096 | 0.6090 |
| M17 | 9.740 µA | 9.648 µA | 14.49 | 14.46 | 1.1067 | 1.1058 | 1.3857 | 1.3850 |
| M18 | 9.817 µA | 9.708 µA | 14.47 | 14.44 | 1.1072 | 1.1062 | 1.3857 | 1.3850 |
| M21 | 1.011 µA | 1.002 µA | 15.73 | 15.82 | 0.6253 | 0.6246 | 0.6253 | 0.6245 |
| M23 | 10.103 µA | 10.014 µA | 15.64 | 15.69 | 0.6286 | 0.6275 | 0.1907 | 0.1913 |
| M25 | 10.021 µA | 9.934 µA | 14.38 | 14.44 | 1.0824 | 1.0818 | 0.4264 | 0.4274 |
| M26 | 10.103 µA | 10.014 µA | 14.38 | 14.44 | 1.0824 | 1.0818 | 0.5816 | 0.5814 |
| M27 | 10.021 µA | 9.934 µA | 5.58 | 5.85 | 0.6559 | 0.6538 | 0.0356 | 0.0347 |
| M28 | 10.103 µA | 10.014 µA | 12.75 | 12.76 | 0.5007 | 0.4998 | 0.5007 | 0.4994 |
| M22 | 1.011 µA | 1.002 µA | 15.44 | 15.54 | 0.5302 | 0.5296 | 0.5302 | 0.5296 |
| M24 | 10.103 µA | 10.014 µA | 15.44 | 15.55 | 0.5302 | 0.5296 | 0.5269 | 0.5267 |
| M29 | 10.021 µA | 9.934 µA | 16.33 | 16.07 | 0.7114 | 0.7107 | 0.7114 | 0.7101 |
| M30 | 10.017 µA | 9.931 µA | 16.04 | 15.84 | 0.7185 | 0.7173 | 0.2933 | 0.2939 |
| M31 | 10.021 µA | 9.934 µA | 9.34 | 9.33 | 0.6266 | 0.6254 | 0.6266 | 0.6253 |
| M32 | 10.017 µA | 9.931 µA | 9.34 | 9.33 | 0.6266 | 0.6254 | 0.6195 | 0.6186 |
| M34 | 20.042 µA | 19.868 µA | 9.34 | 9.33 | 0.6266 | 0.6254 | 0.6270 | 0.6262 |
| M33 | 10.024 µA | 9.936 µA | 14.37 | 14.44 | 1.0824 | 1.0818 | 0.4310 | 0.4317 |
| M35 | 10.024 µA | 9.936 µA | 5.70 | 5.97 | 0.6514 | 0.6495 | 0.0367 | 0.0358 |
| M36 | 20.010 µA | 19.827 µA | 14.37 | 14.44 | 1.0824 | 1.0818 | 0.3949 | 0.3946 |
| M37 | 20.010 µA | 19.827 µA | 4.84 | 5.03 | 0.6874 | 0.6866 | 0.0290 | 0.0279 |
| M38 | 19.929 µA | 19.754 µA | 14.37 | 14.44 | 1.0824 | 1.0818 | 0.3419 | 0.3419 |
| M39 | 19.929 µA | 19.754 µA | 3.51 | 4.09 | 0.7405 | 0.7393 | 0.0221 | 0.0210 |
| M40 | 40.130 µA | 39.775 µA | 14.37 | 14.44 | 1.0824 | 1.0818 | 0.4436 | 0.4444 |
| M41 | 40.130 µA | 39.775 µA | 6.08 | 6.38 | 0.6388 | 0.6367 | 0.0403 | 0.0395 |
| M42 | 39.997 µA | 39.633 µA | 14.37 | 14.44 | 1.0824 | 1.0818 | 0.3867 | 0.3864 |
| M43 | 39.997 µA | 39.633 µA | 4.68 | 4.86 | 0.6956 | 0.6948 | 0.0276 | 0.0266 |
| M44 | 20.440 µA | 20.276 µA | 3.73 | 3.62 | 1.3857 | 1.3821 | 0.1763 | 0.1686 |
| MB9 | 1.011 µA | 1.002 µA | 24.35 | 24.23 | 0.5318 | 0.5314 | 0.5318 | 0.5314 |
| MB10 | 1.011 µA | 1.002 µA | 24.49 | 24.32 | 0.5353 | 0.5350 | 0.2348 | 0.2345 |
| MB2 | 1.011 µA | 1.002 µA | 24.77 | 24.82 | 0.4800 | 0.4807 | 0.4765 | 0.4771 |
| MB18 | 0.000 µA | 0.000 µA | 27.07 | 25.96 | 0.0098 | 0.0084 | 0.7817 | 0.7818 |
| MB17 | 0.217 µA | 0.216 µA | 7.98 | 19.63 | 0.5504 | 0.5508 | 0.0098 | 0.0084 |
| MB1 | 1.011 µA | 1.002 µA | 22.30 | 22.49 | 0.5504 | 0.5508 | 0.5504 | 0.5507 |
| MB5 | 2.022 µA | 2.004 µA | 2.18 | 1.92 | 1.0909 | 1.0883 | 0.0704 | 0.0698 |
| MB7 | 1.011 µA | 1.002 µA | 5.74 | 5.37 | 0.9334 | 0.9316 | 0.9334 | 0.9314 |
| MB8 | 1.011 µA | 1.002 µA | 2.76 | 2.42 | 1.0206 | 1.0182 | 0.0872 | 0.0863 |
| MB4 | 1.011 µA | 1.002 µA | 16.47 | 16.60 | 1.0183 | 1.0181 | 0.4363 | 0.4360 |
| MB6 | 1.011 µA | 1.002 µA | 16.47 | 16.60 | 1.0183 | 1.0181 | 0.4313 | 0.4308 |
| MB14 | 1.011 µA | 1.002 µA | 16.47 | 16.60 | 1.0183 | 1.0181 | 0.4295 | 0.4291 |
| MB3 | 1.011 µA | 1.002 µA | 16.47 | 16.60 | 1.0183 | 1.0181 | 0.4315 | 0.4310 |
| MB16 | 0.217 µA | 0.216 µA | 5.49 | 5.45 | 1.2496 | 1.2489 | 1.7902 | 1.7909 |
| MB12 | 1.011 µA | 1.002 µA | 16.13 | 16.08 | 0.5821 | 0.5820 | 0.5821 | 0.5820 |
| MB13 | 1.011 µA | 1.002 µA | 16.25 | 16.24 | 0.5870 | 0.5872 | 0.2778 | 0.2805 |
| MB15 | 1.011 µA | 1.002 µA | 16.16 | 16.20 | 0.5888 | 0.5889 | 0.2150 | 0.2164 |
| MB11 | 1.011 µA | 1.002 µA | 16.26 | 16.24 | 0.5869 | 0.5870 | 0.2864 | 0.2866 |

![The drawn circuit through every level, against SPICE](plots/anatomy.png)

## 4 · Tier 1 — the width characterization

sky130's model cards are binned by W and L; the tables describe W = 5 µm only. One SPICE operating-point sweep per device type measures, at every width bin, every length the design space uses, three inversion levels, three VDS and two VSB, the VGS shift that makes the table carry SPICE's current, and SPICE's gds and capacitances over the table's. The model interpolates within a bin, never across an edge. Every width is a finger's — ngspice bins a multi-finger transistor by W/nf — and the same transistor drawn as three fingers gives the share of Cdd and Css one diffusion strip carries, which a plan's shared strips save (JD, JS).

| device | grid (W × L × VGS × VDS × VSB) | VGS shift [mV] | gds factor | cgs factor | cgd factor | cdd factor | JD strip share | JS strip share |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nfet_01v8 | 22 × 3 × 4 × 9 × 5 | -21.3 … +124.7 | 0.44 … 3.86 | 0.88 … 1.06 | 0.78 … 1.71 | 0.81 … 1.59 | 0.01 … 0.53 | 0.01 … 0.20 |
| nfet_01v8_lvt | 19 × 14 × 4 × 9 × 5 | -22.1 … +133.0 | 0.73 … 1.91 | 0.77 … 1.05 | 0.83 … 1.51 | 0.81 … 1.44 | 0.01 … 0.56 | 0.01 … 0.35 |
| pfet_01v8 | 22 × 10 × 3 × 9 × 5 | -152.6 … +62.3 | 0.49 … 13.95 | 0.85 … 1.19 | 0.05 … 1.73 | 0.91 … 1.52 | 0.01 … 0.79 | 0.01 … 0.37 |
| pfet_01v8_lvt | 22 × 12 × 3 × 9 × 5 | -54.6 … +52.4 | 0.73 … 1.36 | 0.79 … 2.29 | 0.72 … 3.41 | 0.77 … 1.51 | 0.10 … 0.87 | 0.10 … 0.68 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | pm_cl_deg (deg) | isup_ua (%) | power_uw (%) | vnoise_nv_rthz (%) | vnoise_1hz_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.164**<br><sub>tables 1.361 · widths 0.164</sub> | **1.553**<br><sub>tables 17.016 · widths 1.553</sub> | **0.931**<br><sub>tables 0.911 · widths 0.931</sub> | **5.488** ✗<br><sub>tables 4.390 · widths 5.488</sub> | **0.926**<br><sub>tables 15.947 · widths 0.926</sub> | **0.925**<br><sub>tables 15.947 · widths 0.925</sub> | **1.814**<br><sub>tables 12.378 · widths 1.814</sub> | **0.976**<br><sub>tables 4.111 · widths 0.976</sub> |
| 1 | 30 | **0.140**<br><sub>tables 1.238 · widths 0.174</sub> | **0.979**<br><sub>tables 15.237 · widths 1.275</sub> | **0.376**<br><sub>tables 0.666 · widths 0.448</sub> | **2.027** ✗<br><sub>tables 2.595 · widths 2.938</sub> | **0.189**<br><sub>tables 15.876 · widths 0.929</sub> | **0.189**<br><sub>tables 15.876 · widths 0.929</sub> | **0.460**<br><sub>tables 11.408 · widths 1.782</sub> | **0.863**<br><sub>tables 4.527 · widths 0.744</sub> |
| 2 | 30 | **0.115**<br><sub>tables 1.481 · widths 0.115</sub> | **0.441**<br><sub>tables 16.502 · widths 1.126</sub> | **0.271**<br><sub>tables 0.956 · widths 0.747</sub> | **1.526** ✗<br><sub>tables 3.707 · widths 3.008</sub> | **0.174**<br><sub>tables 15.784 · widths 0.894</sub> | **0.174**<br><sub>tables 15.784 · widths 0.894</sub> | **0.342**<br><sub>tables 12.392 · widths 1.736</sub> | **0.813**<br><sub>tables 4.505 · widths 0.925</sub> |
| 3 | 30 | **0.139**<br><sub>tables 1.416 · widths 0.139</sub> | **0.354**<br><sub>tables 16.104 · widths 1.223</sub> | **0.208**<br><sub>tables 0.734 · widths 0.551</sub> | **1.635** ✗<br><sub>tables 5.322 · widths 3.427</sub> | **0.164**<br><sub>tables 15.884 · widths 0.906</sub> | **0.164**<br><sub>tables 15.884 · widths 0.906</sub> | **0.437**<br><sub>tables 11.402 · widths 1.895</sub> | **0.588**<br><sub>tables 4.562 · widths 0.881</sub> |
| 4 | 30 | **0.131**<br><sub>tables 1.135 · widths 0.131</sub> | **0.580**<br><sub>tables 16.671 · widths 1.264</sub> | **0.293**<br><sub>tables 0.635 · widths 0.562</sub> | **1.068** ✗<br><sub>tables 2.908 · widths 2.771</sub> | **0.194**<br><sub>tables 16.567 · widths 0.946</sub> | **0.194**<br><sub>tables 16.567 · widths 0.946</sub> | **0.391**<br><sub>tables 12.483 · widths 1.721</sub> | **0.645**<br><sub>tables 4.381 · widths 1.009</sub> |
| 5 | 30 | **0.150**<br><sub>tables 1.949 · widths 0.150</sub> | **0.518**<br><sub>tables 14.981 · widths 1.046</sub> | **0.272**<br><sub>tables 0.681 · widths 0.717</sub> | **1.832** ✗<br><sub>tables 2.265 · widths 3.862</sub> | **0.223**<br><sub>tables 15.370 · widths 0.980</sub> | **0.223**<br><sub>tables 15.370 · widths 0.979</sub> | **0.433**<br><sub>tables 11.139 · widths 1.807</sub> | **0.576**<br><sub>tables 4.295 · widths 0.978</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 1.000 | 3.000 | 3.000 | 5.000 | 5.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 180 candidates, 171 were realisable; rejected — M23 not saturated: 5, M13 not saturated: 3, width out of range: 1.
2. **Simulate.** 60 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.361 | 0.164 | **0.164** ✓ | 0.030 | 0.207 | 0.500 |
   | gbw_mhz (%) | 17.016 | 1.553 | **1.553** ✓ | 0.792 | 2.046 | 3.000 |
   | pm_deg (deg) | 0.911 | 0.931 | **0.931** ✓ | 0.443 | 2.954 | 1.000 |
   | pm_cl_deg (deg) | 4.390 | 5.488 | **5.488** ✗ | 2.312 | 7.417 | 1.000 |
   | isup_ua (%) | 15.947 | 0.926 | **0.926** ✓ | 0.785 | 1.173 | 3.000 |
   | power_uw (%) | 15.947 | 0.925 | **0.925** ✓ | 0.785 | 1.173 | 3.000 |
   | vnoise_nv_rthz (%) | 12.378 | 1.814 | **1.814** ✓ | -1.522 | 2.462 | 5.000 |
   | vnoise_1hz_nv_rthz (%) | 4.111 | 0.976 | **0.976** ✓ | -0.251 | 3.850 | 5.000 |

4. **Refit tier 2** on all 60 SPICE points so far — the form cross-validation chose: `gain_db` linear, `gbw_mhz` linear, `pm_deg` linear, `pm_cl_deg` offset, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset, `vnoise_1hz_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load1.gm_id | pair2.gm_id | load2.gm_id | outp.gm_id | outn.gm_id | psrc.gm_id | pair.L | load1.L | pair2.L | load2.L | outp.L | outn.L | psrc.L | K_q | K_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 57 | 18.8 | 11.5 | 16.8 | 10 | 11.3 | 13.2 | 12.8 | 0.8 | 2 | 0.8 | 0.6 | 0.5 | 0.7 | 0.7 | 27 | 5.94 | pm_cl_deg | +7.417 deg |
   | 26 | 18.7 | 12 | 13.9 | 12 | 13.3 | 19.7 | 12.4 | 0.5 | 8 | 0.6 | 3 | 0.39 | 0.5 | 0.9 | 6.88 | 2.69 | pm_cl_deg | +7.194 deg |
   | 33 | 19.9 | 12.3 | 16.6 | 10.6 | 12.2 | 17.3 | 12.7 | 1 | 4 | 0.5 | 1.2 | 0.6 | 0.7 | 2 | 6.74 | 2.1 | pm_cl_deg | +6.670 deg |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 0. Of 90 candidates, 88 were realisable; rejected — M23 not saturated: 2.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.238 | 0.174 | **0.140** ✓ | -0.051 | 0.663 | 0.500 |
   | gbw_mhz (%) | 15.237 | 1.275 | **0.979** ✓ | 0.113 | 1.603 | 3.000 |
   | pm_deg (deg) | 0.666 | 0.448 | **0.376** ✓ | -0.002 | 0.582 | 1.000 |
   | pm_cl_deg (deg) | 2.595 | 2.938 | **2.027** ✗ | -0.726 | 2.235 | 1.000 |
   | isup_ua (%) | 15.876 | 0.929 | **0.189** ✓ | 0.019 | 0.335 | 3.000 |
   | power_uw (%) | 15.876 | 0.929 | **0.189** ✓ | 0.019 | 0.335 | 3.000 |
   | vnoise_nv_rthz (%) | 11.408 | 1.782 | **0.460** ✓ | 0.085 | 0.618 | 5.000 |
   | vnoise_1hz_nv_rthz (%) | 4.527 | 0.744 | **0.863** ✓ | -0.069 | 1.598 | 5.000 |

4. **Refit tier 2** on all 90 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` linear, `pm_deg` linear, `pm_cl_deg` linear, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset, `vnoise_1hz_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load1.gm_id | pair2.gm_id | load2.gm_id | outp.gm_id | outn.gm_id | psrc.gm_id | pair.L | load1.L | pair2.L | load2.L | outp.L | outn.L | psrc.L | K_q | K_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 21 | 16.2 | 10.5 | 16.8 | 10.2 | 11.2 | 18.9 | 12.4 | 0.5 | 3 | 0.35 | 1.2 | 0.4 | 0.35 | 0.8 | 8.1 | 2.11 | pm_cl_deg | -2.235 deg |
   | 12 | 16.4 | 11.3 | 14.8 | 10.4 | 15 | 18.3 | 14.9 | 0.8 | 3 | 0.8 | 2 | 0.6 | 0.35 | 0.9 | 23.8 | 2.48 | pm_cl_deg | -2.067 deg |
   | 2 | 17.4 | 11.8 | 12.7 | 13.9 | 12.9 | 14.9 | 15 | 0.7 | 3 | 0.8 | 1.2 | 0.4 | 0.4 | 0.6 | 14.7 | 2.13 | pm_cl_deg | -2.060 deg |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 1. Of 90 candidates, 85 were realisable; rejected — M23 not saturated: 4, width out of range: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.481 | 0.115 | **0.115** ✓ | -0.020 | 0.448 | 0.500 |
   | gbw_mhz (%) | 16.502 | 1.126 | **0.441** ✓ | -0.103 | 1.203 | 3.000 |
   | pm_deg (deg) | 0.956 | 0.747 | **0.271** ✓ | -0.013 | 0.338 | 1.000 |
   | pm_cl_deg (deg) | 3.707 | 3.008 | **1.526** ✗ | -0.307 | 4.840 | 1.000 |
   | isup_ua (%) | 15.784 | 0.894 | **0.174** ✓ | -0.009 | 0.272 | 3.000 |
   | power_uw (%) | 15.784 | 0.894 | **0.174** ✓ | -0.009 | 0.272 | 3.000 |
   | vnoise_nv_rthz (%) | 12.392 | 1.736 | **0.342** ✓ | 0.127 | 0.699 | 5.000 |
   | vnoise_1hz_nv_rthz (%) | 4.505 | 0.925 | **0.813** ✓ | 0.173 | 1.950 | 5.000 |

4. **Refit tier 2** on all 120 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` linear, `pm_deg` linear, `pm_cl_deg` linear, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset, `vnoise_1hz_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load1.gm_id | pair2.gm_id | load2.gm_id | outp.gm_id | outn.gm_id | psrc.gm_id | pair.L | load1.L | pair2.L | load2.L | outp.L | outn.L | psrc.L | K_q | K_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 9 | 18.1 | 12.3 | 16.7 | 7.12 | 12.9 | 15.5 | 15.5 | 0.4 | 4.8 | 0.8 | 0.8 | 0.6 | 0.4 | 1 | 12.1 | 3.42 | pm_cl_deg | +4.840 deg |
   | 19 | 18.7 | 13.8 | 14 | 7.79 | 14 | 13.1 | 13.3 | 0.8 | 2 | 0.5 | 1.2 | 0.6 | 0.5 | 0.7 | 7.27 | 5.88 | pm_cl_deg | -2.370 deg |
   | 7 | 21.2 | 9.07 | 10.1 | 7.97 | 10.9 | 18.6 | 16.7 | 0.8 | 4.8 | 0.35 | 2 | 0.5 | 0.7 | 2 | 7.53 | 3.54 | pm_cl_deg | -1.627 deg |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 2. Of 90 candidates, 89 were realisable; rejected — M23 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.416 | 0.139 | **0.139** ✓ | 0.003 | 0.361 | 0.500 |
   | gbw_mhz (%) | 16.104 | 1.223 | **0.354** ✓ | 0.002 | 0.586 | 3.000 |
   | pm_deg (deg) | 0.734 | 0.551 | **0.208** ✓ | -0.048 | 0.311 | 1.000 |
   | pm_cl_deg (deg) | 5.322 | 3.427 | **1.635** ✗ | -0.164 | 3.934 | 1.000 |
   | isup_ua (%) | 15.884 | 0.906 | **0.164** ✓ | -0.009 | 0.214 | 3.000 |
   | power_uw (%) | 15.884 | 0.906 | **0.164** ✓ | -0.009 | 0.214 | 3.000 |
   | vnoise_nv_rthz (%) | 11.402 | 1.895 | **0.437** ✓ | -0.005 | 0.564 | 5.000 |
   | vnoise_1hz_nv_rthz (%) | 4.562 | 0.881 | **0.588** ✓ | 0.081 | 1.007 | 5.000 |

4. **Refit tier 2** on all 150 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` linear, `pm_deg` linear, `pm_cl_deg` linear, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset, `vnoise_1hz_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load1.gm_id | pair2.gm_id | load2.gm_id | outp.gm_id | outn.gm_id | psrc.gm_id | pair.L | load1.L | pair2.L | load2.L | outp.L | outn.L | psrc.L | K_q | K_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 13 | 16.9 | 12.3 | 14.4 | 9.34 | 12.3 | 19 | 12.2 | 0.8 | 3 | 1 | 1.2 | 0.5 | 0.5 | 1 | 6.72 | 2.3 | pm_cl_deg | +3.934 deg |
   | 24 | 20.7 | 12.3 | 12 | 12.7 | 10.6 | 14.1 | 15.9 | 0.9 | 3 | 0.6 | 2 | 0.5 | 0.6 | 2 | 7.72 | 2.02 | pm_cl_deg | +1.930 deg |
   | 1 | 18.3 | 11.7 | 16.7 | 11.5 | 15 | 11.9 | 12.6 | 0.38 | 8 | 0.6 | 0.7 | 0.5 | 0.4 | 2 | 12 | 2.22 | pm_cl_deg | -1.774 deg |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 3. Of 90 candidates, 85 were realisable; rejected — M23 not saturated: 4, width out of range: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.135 | 0.131 | **0.131** ✓ | 0.005 | 0.367 | 0.500 |
   | gbw_mhz (%) | 16.671 | 1.264 | **0.580** ✓ | -0.096 | 1.089 | 3.000 |
   | pm_deg (deg) | 0.635 | 0.562 | **0.293** ✓ | 0.027 | 0.446 | 1.000 |
   | pm_cl_deg (deg) | 2.908 | 2.771 | **1.068** ✗ | 0.313 | 1.278 | 1.000 |
   | isup_ua (%) | 16.567 | 0.946 | **0.194** ✓ | 0.002 | 0.310 | 3.000 |
   | power_uw (%) | 16.567 | 0.946 | **0.194** ✓ | 0.002 | 0.310 | 3.000 |
   | vnoise_nv_rthz (%) | 12.483 | 1.721 | **0.391** ✓ | -0.016 | 0.951 | 5.000 |
   | vnoise_1hz_nv_rthz (%) | 4.381 | 1.009 | **0.645** ✓ | 0.095 | 1.072 | 5.000 |

4. **Refit tier 2** on all 180 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` linear, `pm_deg` linear, `pm_cl_deg` linear, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset, `vnoise_1hz_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load1.gm_id | pair2.gm_id | load2.gm_id | outp.gm_id | outn.gm_id | psrc.gm_id | pair.L | load1.L | pair2.L | load2.L | outp.L | outn.L | psrc.L | K_q | K_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 26 | 16 | 11.3 | 12.6 | 8.47 | 13.4 | 19.5 | 13.4 | 0.8 | 8 | 0.5 | 2 | 0.6 | 0.4 | 0.5 | 19.5 | 2.09 | pm_cl_deg | +1.278 deg |
   | 25 | 17.4 | 12 | 14.3 | 7.19 | 16 | 14.5 | 13.9 | 0.6 | 8 | 0.8 | 0.7 | 0.6 | 0.5 | 0.7 | 7.42 | 3.28 | pm_cl_deg | +1.162 deg |
   | 24 | 16.8 | 13.6 | 12.2 | 9.33 | 12.1 | 15.6 | 12.6 | 0.7 | 8 | 0.6 | 1 | 0.4 | 0.7 | 1 | 9.64 | 4.27 | pm_cl_deg | -1.098 deg |

![Pass 4: error distributions](plots/pass-4.png)

### Pass 5

1. **Draw.** 30 fresh points from a Latin hypercube, sized by the surrogate of pass 4. Of 90 candidates, 87 were realisable; rejected — M23 not saturated: 3.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.949 | 0.150 | **0.150** ✓ | -0.016 | 0.541 | 0.500 |
   | gbw_mhz (%) | 14.981 | 1.046 | **0.518** ✓ | -0.148 | 0.834 | 3.000 |
   | pm_deg (deg) | 0.681 | 0.717 | **0.272** ✓ | 0.071 | 0.353 | 1.000 |
   | pm_cl_deg (deg) | 2.265 | 3.862 | **1.832** ✗ | -0.022 | 2.849 | 1.000 |
   | isup_ua (%) | 15.370 | 0.980 | **0.223** ✓ | -0.000 | 0.345 | 3.000 |
   | power_uw (%) | 15.370 | 0.979 | **0.223** ✓ | -0.000 | 0.345 | 3.000 |
   | vnoise_nv_rthz (%) | 11.139 | 1.807 | **0.433** ✓ | -0.010 | 0.526 | 5.000 |
   | vnoise_1hz_nv_rthz (%) | 4.295 | 0.978 | **0.576** ✓ | 0.052 | 1.074 | 5.000 |

4. **Refit tier 2** on all 210 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` linear, `pm_deg` linear, `pm_cl_deg` linear, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset, `vnoise_1hz_nv_rthz` linear.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load1.gm_id | pair2.gm_id | load2.gm_id | outp.gm_id | outn.gm_id | psrc.gm_id | pair.L | load1.L | pair2.L | load2.L | outp.L | outn.L | psrc.L | K_q | K_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 8 | 17.6 | 9.22 | 15.9 | 6.19 | 14 | 19.8 | 13.8 | 0.6 | 3 | 0.8 | 0.6 | 0.4 | 0.6 | 0.6 | 10.8 | 3.75 | pm_cl_deg | +2.849 deg |
   | 14 | 19.2 | 10.1 | 15.1 | 12.9 | 11.9 | 18.4 | 15 | 0.9 | 4.8 | 0.9 | 1 | 0.6 | 0.7 | 0.5 | 29.8 | 5.21 | pm_cl_deg | +2.207 deg |
   | 5 | 16.2 | 11.6 | 16.2 | 12.4 | 15.2 | 11.9 | 14.6 | 0.37 | 4 | 0.8 | 3 | 0.6 | 0.7 | 1 | 15.8 | 2.24 | pm_cl_deg | -2.111 deg |

![Pass 5: error distributions](plots/pass-5.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | none | 0.1150 | 0.002 | 0.152 | 0.546 | 210 |
| gbw_mhz (%) | linear | 0.0037 (ln) | 0.000 | 0.448 | 2.268 | 210 |
| pm_deg (deg) | linear | 0.2021 | 0.000 | 0.213 | 1.798 | 210 |
| pm_cl_deg (deg) | linear | 1.1825 | 0.000 | 1.592 | 4.423 | 210 |
| isup_ua (%) | offset | 0.0012 (ln) | 0.000 | 0.185 | 0.382 | 210 |
| power_uw (%) | offset | 0.0012 (ln) | 0.000 | 0.185 | 0.382 | 210 |
| vnoise_nv_rthz (%) | offset | 0.0027 (ln) | 0.000 | 0.432 | 1.008 | 210 |
| vnoise_1hz_nv_rthz (%) | linear | 0.0049 (ln) | 0.001 | 0.574 | 2.688 | 210 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | pair.L | +0.22 | 0.150 | 0.150 | yes |
| gbw_mhz (%) | pair.L | +0.48 | 1.046 | 0.518 | yes |
| pm_deg (deg) | M16.W | +0.76 | 0.717 | 0.272 | yes |
| pm_cl_deg (deg) | K_q | -0.48 | 3.862 | 1.832 | no |
| isup_ua (%) | M6.W | -0.14 | 0.980 | 0.223 | yes |
| power_uw (%) | M6.W | -0.14 | 0.979 | 0.223 | yes |
| vnoise_nv_rthz (%) | M12.W | +0.27 | 1.807 | 0.433 | yes |
| vnoise_1hz_nv_rthz (%) | pair.gm_id | +0.54 | 0.978 | 0.576 | yes |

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
