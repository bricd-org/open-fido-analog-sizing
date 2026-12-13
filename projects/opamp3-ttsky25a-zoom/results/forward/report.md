# Forward model — opamp3-ttsky25a-zoom

Generated 2026-12-11 03:28 by `asz forward opamp3-ttsky25a-zoom`. Topology `opamp3_ttsky25a`; testbenches `diso_opamp_OP`, `diso_opamp_AC`, `diso_opamp_NOISE`, `diso_opamp_TRAN`, `diso_opamp_IOUT`. The method in full: [the forward model](../../../../src/analog_sizing/forward/README.md).

> **Not converged after 8 passes.** Inside tolerance on fresh points: gain_db, gbw_mhz, pm_deg, isup_ua, power_uw, vnoise_nv_rthz, vnoise_1hz_nv_rthz. Still outside: pm_cl_deg — see [where the error is left](#7--where-the-error-is-left).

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
| pair | M16, M15 | 3 – 25 | 0.35 – 4.8 |
| load1 | M13, M14, M19 | 3 – 25 | 0.15 – 8 |
| pair2 | M12, M11 | 3 – 25 | 0.15 – 8 |
| load2 | M10, M9 | 3 – 25 | 0.15 – 8 |
| outp | M6, M7, M8, M2 | 3 – 25 | 0.35 – 4.8 |
| outn | M4, M3, M5, M1 | 3 – 25 | 0.15 – 8 |
| psrc | M26, M25, M33, M36, M38, M40, M42 | 3 – 25 | 0.15 – 8 |

- `K_q`: 0.056 – 56 (the width ratio M2/M6)

- `K_tail`: 0.1 – 10 (the width ratio M40/M26)

Where each pass sampled (grey band: the declared range):

![Design-space coverage by pass](plots/coverage.png)

### Zoom — the region the specs point to

After each pass the project's specs were searched on the surrogate so far, over the whole declared space (no SPICE), and the next pass drew only inside a trust region: a box centred on the best design, 25% of each range to either side after the first pass, shrinking by 0.6 per pass down to 5%.

| after pass | designs searched | meet every spec | best objective | of them in the region | region / declared range (mean) | search [s] |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 6095 | 0 | none feasible | 0 | 48% | 3480 |
| 1 | 6152 | 7 | power_uw 1247 | 1 | 30% | 3322 |
| 2 | 6152 | 13 | power_uw 1364 | 1 | 19% | 2672 |
| 3 | 6152 | 35 | power_uw 1241 | 1 | 12% | 2705 |
| 4 | 6152 | 0 | none feasible | 0 | 10% | 2923 |
| 5 | 6152 | 360 | power_uw 914.3 | 1 | 10% | 5518 |
| 6 | 6152 | 525 | power_uw 841.4 | 1 | 10% | 2706 |

The last pass drew in, and the inverse flow searches: pair.gm_id 19.9–22.1 S/A, load1.gm_id 9–11.2 S/A, pair2.gm_id 16.1–18.3 S/A, load2.gm_id 9.65–11.8 S/A, outp.gm_id 7.46–9.66 S/A, outn.gm_id 17.2–19.4 S/A, psrc.gm_id 12–14.2 S/A, pair.L 0.35–0.37 µm, load1.L 4.8–8 µm, pair2.L 0.4–0.6 µm, load2.L 0.8–1 µm, outp.L 0.38–0.4 µm, outn.L 0.19–0.3 µm, psrc.L 0.7–0.9 µm, K_q 15.7–31.3, K_tail 2.96–4.69.

### How each transistor is drawn — the finger plan

Auto: square blocks (length/height 1), fingers 1-20 um, even counts, rows beyond 3:1; fixed: M17 1x1, M18 1x1, M20 1x1, M21 1x1, M22 1x1, M23 10x1, M24 1x10, M27 1x1, M28 1x1, M29 1x1, M30 1x1, M31 1x1, M32 1x1, M34 1x2, M35 1x1, M37 1x2, M39 1x2, M41 1x4, M43 1x4, M44 1x1, MB1 1x1, MB2 1x8, MB3 1x1, MB4 1x1, MB5 1x2, MB6 1x1, MB7 1x1, MB8 1x1, MB9 1x1, MB10 1x1, MB11 1x1, MB12 1x1, MB13 1x1, MB14 1x1, MB15 1x1, MB16 1x1, MB17 1x1, MB18 1x1. The plan is made from each point's solved widths, the point solved again with it, and every deck SPICE runs carries the same fingers (nf) and rows (m) — so model and SPICE both see the transistor the layout will hold. Across the points SPICE ran:

| device | as drawn | fingers × rows (median, range) | finger width [µm] (median, range) | block [µm] (median) |
| --- | --- | --- | --- | --- |
| M2 | 11 × 2 of 10 | 16 × 5 (1–66 × 1–10) | 2.34 (1.02–168) | 11.3 × 10.1 |
| M6 | 1 × 1 of 10 | 2 × 1 (1–58 × 1–6) | 2.54 (1.14–20) | 1.87 × 2.54 |
| M8 | 1 × 1 of 10 | 2 × 1 (1–58 × 1–6) | 2.54 (1.14–20) | 1.87 × 2.54 |
| M7 | 1 × 1 of 10 | 2 × 1 (1–58 × 1–6) | 2.54 (1.14–20) | 1.87 × 2.54 |
| M3 | 1 × 1 of 2.5 | 1 × 1 (1–16 × 1–5) | 1.49 (0.692–19.7) | 0.955 × 1.49 |
| M5 | 1 × 1 of 2.5 | 1 × 1 (1–16 × 1–5) | 1.49 (0.692–19.7) | 0.955 × 1.49 |
| M4 | 1 × 1 of 2.5 | 1 × 1 (1–16 × 1–5) | 1.49 (0.692–19.7) | 0.955 × 1.49 |
| M1 | 17 × 2 of 2.5 | 12 × 5 (1–42 × 1–11) | 1.37 (0.426–179) | 7.15 × 5.96 |
| M9 | 1 × 1 of 2 | 1 × 1 (1–14 × 1–5) | 2.12 (0.427–18.7) | 2.27 × 2.12 |
| M10 | 1 × 1 of 2 | 1 × 1 (1–14 × 1–5) | 2.12 (0.427–18.7) | 2.27 × 2.12 |
| M11 | 2 × 1 of 10 | 6 × 1 (1–86 × 1–4) | 7.51 (0.572–622) | 8.03 × 7.51 |
| M12 | 2 × 1 of 10 | 6 × 1 (1–86 × 1–4) | 7.51 (0.572–622) | 8.03 × 7.51 |
| M13 | 2 × 1 of 20 | 2 × 1 (1–18 × 1–4) | 9.81 (0.42–57.9) | 10.5 × 9.81 |
| M14 | 2 × 1 of 20 | 2 × 1 (1–18 × 1–4) | 9.81 (0.42–57.9) | 10.5 × 9.81 |
| M15 | 32 × 2 of 20 | 24 × 1 (1–86 × 1–3) | 17 (0.494–330) | 16.8 × 17 |
| M16 | 32 × 2 of 20 | 24 × 1 (1–86 × 1–3) | 17 (0.494–330) | 16.8 × 17 |
| M19 | 2 × 1 of 20 | 2 × 1 (1–18 × 1–4) | 9.81 (0.42–57.9) | 10.5 × 9.81 |
| M20 | 1 × 1 of 10 | 1 × 1 (1–1 × 1–1) | 10 (10–10) | 0.93 × 10 |
| M17 | 1 × 1 of 10 | 1 × 1 (1–1 × 1–1) | 10 (10–10) | 0.93 × 10 |
| M18 | 1 × 1 of 10 | 1 × 1 (1–1 × 1–1) | 10 (10–10) | 0.93 × 10 |
| M21 | 1 × 1 of 3 | 1 × 1 (1–1 × 1–1) | 3 (3–3) | 4.58 × 3 |
| M23 | 10 × 1 of 3 | 10 × 1 (1–10 × 1–1) | 3 (3–30) | 43.2 × 3 |
| M25 | 3 × 1 of 10 | 6 × 1 (1–62 × 1–5) | 5.3 (1.11–58.2) | 5.05 × 5.3 |
| M26 | 3 × 1 of 10 | 6 × 1 (1–62 × 1–5) | 5.3 (1.11–58.2) | 5.05 × 5.3 |
| M27 | 1 × 1 of 10 | 1 × 1 (1–1 × 1–1) | 10 (10–10) | 0.93 × 10 |
| M28 | 1 × 1 of 10 | 1 × 1 (1–1 × 1–1) | 10 (10–10) | 0.93 × 10 |
| M22 | 1 × 1 of 3 | 1 × 1 (1–1 × 1–1) | 3 (3–3) | 4.58 × 3 |
| M24 | 1 × 10 of 3 | 1 × 10 (1–1 × 1–10) | 3 (3–30) | 4.58 × 30 |
| M29 | 1 × 1 of 2.5 | 1 × 1 (1–1 × 1–1) | 2.5 (2.5–2.5) | 0.93 × 2.5 |
| M30 | 1 × 1 of 2.5 | 1 × 1 (1–1 × 1–1) | 2.5 (2.5–2.5) | 0.93 × 2.5 |
| M31 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 4.58 × 8 |
| M32 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 4.58 × 8 |
| M34 | 1 × 2 of 8 | 1 × 2 (1–1 × 1–2) | 8 (8–16) | 4.58 × 16 |
| M33 | 3 × 1 of 10 | 6 × 1 (1–62 × 1–5) | 5.3 (1.11–58.2) | 5.05 × 5.3 |
| M35 | 1 × 1 of 10 | 1 × 1 (1–1 × 1–1) | 10 (10–10) | 0.93 × 10 |
| M36 | 3 × 2 of 10 | 12 × 1 (1–92 × 1–8) | 5.3 (1.11–116) | 9.81 × 5.3 |
| M37 | 1 × 2 of 10 | 1 × 2 (1–1 × 1–2) | 10 (10–20) | 0.93 × 20 |
| M38 | 3 × 2 of 10 | 12 × 1 (1–92 × 1–8) | 5.3 (1.11–116) | 9.81 × 5.3 |
| M39 | 1 × 2 of 10 | 1 × 2 (1–1 × 1–2) | 10 (10–20) | 0.93 × 20 |
| M40 | 3 × 4 of 10 | 12 × 2 (1–104 × 1–9) | 5.16 (0.434–264) | 11.9 × 8.17 |
| M41 | 1 × 4 of 10 | 1 × 4 (1–1 × 1–4) | 10 (10–40) | 0.93 × 40 |
| M42 | 3 × 4 of 10 | 12 × 2 (1–104 × 1–9) | 5.16 (0.434–264) | 11.9 × 8.17 |
| M43 | 1 × 4 of 10 | 1 × 4 (1–1 × 1–4) | 10 (10–40) | 0.93 × 40 |
| M44 | 1 × 1 of 2.5 | 1 × 1 (1–1 × 1–1) | 2.5 (2.5–2.5) | 0.93 × 2.5 |
| MB9 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |
| MB10 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |
| MB2 | 1 × 8 of 8 | 1 × 8 (1–1 × 1–8) | 8 (8–64) | 1.58 × 64 |
| MB18 | 1 × 1 of 0.42 | 1 × 1 (1–1 × 1–1) | 0.42 (0.42–0.42) | 8.58 × 0.42 |
| MB17 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |
| MB1 | 1 × 1 of 8 | 1 × 1 (1–1 × 1–1) | 8 (8–8) | 1.58 × 8 |
| MB5 | 1 × 2 of 1 | 1 × 2 (1–1 × 1–2) | 1 (1–2) | 8.58 × 2 |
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
| isup_ua | 559 | 555.8 | +0.574 % |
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
| nfet_01v8_lvt | 19 × 21 × 4 × 9 × 5 | -30.9 … +144.1 | 0.60 … 1.91 | 0.77 … 1.08 | 0.78 … 1.51 | 0.81 … 1.44 | 0.01 … 0.57 | 0.01 … 0.46 |
| pfet_01v8 | 22 × 19 × 3 × 9 × 5 | -152.6 … +62.7 | 0.39 … 13.95 | 0.82 … 1.19 | 0.00 … 7568.27 | 0.89 … 1.52 | 0.01 … 0.83 | 0.01 … 0.54 |
| pfet_01v8_lvt | 22 × 15 × 3 × 9 × 5 | -54.6 … +60.1 | 0.73 … 1.96 | 0.76 … 2.29 | 0.72 … 6.16 | 0.75 … 2.21 | 0.02 … 0.87 | 0.02 … 0.68 |

![What the width characterization measured](plots/devices.png)

## 5 · The passes

The 90th percentile of |error| on each pass's fresh points — in the metric's unit, or percent — for the three versions. **Bold**: the surrogate; ✗: outside tolerance.

| pass | points | gain_db (dB) | gbw_mhz (%) | pm_deg (deg) | pm_cl_deg (deg) | isup_ua (%) | power_uw (%) | vnoise_nv_rthz (%) | vnoise_1hz_nv_rthz (%) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 60 | **0.623** ✗<br><sub>tables 1.894 · widths 0.623</sub> | **20.872** ✗<br><sub>tables 22.907 · widths 20.872</sub> | **21.023** ✗<br><sub>tables 14.926 · widths 21.023</sub> | **26.482** ✗<br><sub>tables 24.122 · widths 26.482</sub> | **0.989**<br><sub>tables 17.101 · widths 0.989</sub> | **0.989**<br><sub>tables 17.101 · widths 0.989</sub> | **4.320**<br><sub>tables 15.749 · widths 4.320</sub> | **2.551**<br><sub>tables 7.767 · widths 2.551</sub> |
| 1 | 30 | **0.419**<br><sub>tables 1.663 · widths 0.419</sub> | **10.470** ✗<br><sub>tables 16.436 · widths 10.470</sub> | **2.365** ✗<br><sub>tables 2.959 · widths 2.365</sub> | **9.871** ✗<br><sub>tables 10.191 · widths 14.838</sub> | **0.282**<br><sub>tables 17.198 · widths 0.926</sub> | **0.282**<br><sub>tables 17.197 · widths 0.926</sub> | **1.570**<br><sub>tables 10.038 · widths 2.127</sub> | **3.407**<br><sub>tables 6.472 · widths 3.407</sub> |
| 2 | 30 | **0.155**<br><sub>tables 1.497 · widths 0.262</sub> | **10.287** ✗<br><sub>tables 12.961 · widths 10.287</sub> | **5.458** ✗<br><sub>tables 5.119 · widths 5.458</sub> | **27.362** ✗<br><sub>tables 32.043 · widths 32.144</sub> | **0.231**<br><sub>tables 15.485 · widths 0.969</sub> | **0.231**<br><sub>tables 15.485 · widths 0.969</sub> | **1.455**<br><sub>tables 11.008 · widths 2.709</sub> | **1.355**<br><sub>tables 5.895 · widths 1.355</sub> |
| 3 | 30 | **0.309**<br><sub>tables 1.309 · widths 0.305</sub> | **4.871** ✗<br><sub>tables 13.082 · widths 7.788</sub> | **2.615** ✗<br><sub>tables 3.303 · widths 4.806</sub> | **26.716** ✗<br><sub>tables 18.497 · widths 36.321</sub> | **0.302**<br><sub>tables 16.608 · widths 1.034</sub> | **0.302**<br><sub>tables 16.501 · widths 1.034</sub> | **1.335**<br><sub>tables 11.553 · widths 3.053</sub> | **0.770**<br><sub>tables 3.396 · widths 0.770</sub> |
| 4 | 30 | **0.506** ✗<br><sub>tables 1.456 · widths 0.506</sub> | **9.234** ✗<br><sub>tables 12.409 · widths 12.574</sub> | **3.009** ✗<br><sub>tables 1.779 · widths 2.968</sub> | **68.060** ✗<br><sub>tables 70.962 · widths 80.807</sub> | **0.508**<br><sub>tables 14.511 · widths 0.764</sub> | **0.508**<br><sub>tables 14.511 · widths 0.764</sub> | **1.429**<br><sub>tables 10.122 · widths 1.903</sub> | **0.801**<br><sub>tables 4.424 · widths 0.801</sub> |
| 5 | 30 | **0.380**<br><sub>tables 0.933 · widths 0.613</sub> | **4.828** ✗<br><sub>tables 12.669 · widths 4.298</sub> | **1.251** ✗<br><sub>tables 1.168 · widths 0.391</sub> | **23.933** ✗<br><sub>tables 13.874 · widths 19.405</sub> | **0.467**<br><sub>tables 15.018 · widths 1.022</sub> | **0.468**<br><sub>tables 15.018 · widths 1.022</sub> | **1.517**<br><sub>tables 8.309 · widths 1.467</sub> | **0.616**<br><sub>tables 4.901 · widths 1.301</sub> |
| 6 | 30 | **0.316**<br><sub>tables 1.437 · widths 0.307</sub> | **2.555**<br><sub>tables 12.646 · widths 2.555</sub> | **0.220**<br><sub>tables 0.574 · widths 0.470</sub> | **5.028** ✗<br><sub>tables 3.662 · widths 5.311</sub> | **0.274**<br><sub>tables 15.692 · widths 1.050</sub> | **0.274**<br><sub>tables 15.692 · widths 1.050</sub> | **0.972**<br><sub>tables 9.224 · widths 2.041</sub> | **0.624**<br><sub>tables 5.087 · widths 0.926</sub> |
| 7 | 30 | **0.178**<br><sub>tables 1.075 · widths 0.178</sub> | **1.461**<br><sub>tables 12.737 · widths 1.461</sub> | **0.285**<br><sub>tables 1.268 · widths 0.274</sub> | **6.217** ✗<br><sub>tables 11.615 · widths 10.843</sub> | **0.246**<br><sub>tables 15.392 · widths 1.049</sub> | **0.246**<br><sub>tables 15.391 · widths 1.049</sub> | **0.396**<br><sub>tables 9.087 · widths 1.929</sub> | **0.697**<br><sub>tables 4.967 · widths 1.321</sub> |
| tolerance | | 0.500 | 3.000 | 1.000 | 1.000 | 3.000 | 3.000 | 5.000 | 5.000 |

![Error on fresh points, pass by pass](plots/convergence.png)

### Pass 0

1. **Draw.** 60 fresh points from a Latin hypercube, sized by the uncalibrated model (tables + widths). Of 2520 candidates, 66 were realisable; rejected — width out of range: 743, no DC solution: KCL VDD: 410, no DC solution: KCL x1.xdut.CM: 221, no DC solution: KCL x1.xdut.N14: 147, psrc gm/ID above its peak at this L: 137, pair2 gm/ID above its peak at this L: 135, no DC solution: KCL x1.xdut.BG_PTAT: 125, M23 not saturated: 93, no DC solution: KCL x1.xdut.I3: 81, no DC solution: KCL x1.xdut.N18: 48, outp gm/ID above its peak at this L: 37, pair gm/ID above its peak at this L: 36, M38 not saturated: 34, M40 not saturated: 33, M13 not saturated: 29, no DC solution: KCL OUT: 26, M32 not saturated: 22, no DC solution: KCL x1.xdut.N16: 18, no DC solution: KCL x1.xdut.BG_PGATE: 15, no DC solution: KCL x1.xdut.PDRIVE: 14, no DC solution: KCL x1.xdut.N15: 12, M14 not saturated: 11, M33 not saturated: 7, no DC solution: KCL x1.xdut.I4: 6, no DC solution: pair2 gm/ID: 5, a metric is undefined: 4, M9 not saturated: 4, M36 not saturated: 1.
2. **Simulate.** 60 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.894 | 0.623 | **0.623** ✗ | 0.005 | 1.864 | 0.500 |
   | gbw_mhz (%) | 22.907 | 20.872 | **20.872** ✗ | -1.637 | 34.282 | 3.000 |
   | pm_deg (deg) | 14.926 | 21.023 | **21.023** ✗ | 8.135 | 99.006 | 1.000 |
   | pm_cl_deg (deg) | 24.122 | 26.482 | **26.482** ✗ | 9.675 | 107.048 | 1.000 |
   | isup_ua (%) | 17.101 | 0.989 | **0.989** ✓ | 0.884 | 2.362 | 3.000 |
   | power_uw (%) | 17.101 | 0.989 | **0.989** ✓ | 0.884 | 2.362 | 3.000 |
   | vnoise_nv_rthz (%) | 15.749 | 4.320 | **4.320** ✓ | -1.921 | 11.482 | 5.000 |
   | vnoise_1hz_nv_rthz (%) | 7.767 | 2.551 | **2.551** ✓ | -0.148 | 10.972 | 5.000 |

4. **Refit tier 2** on all 59 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` none, `pm_deg` none, `pm_cl_deg` offset, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset, `vnoise_1hz_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load1.gm_id | pair2.gm_id | load2.gm_id | outp.gm_id | outn.gm_id | psrc.gm_id | pair.L | load1.L | pair2.L | load2.L | outp.L | outn.L | psrc.L | K_q | K_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 23 | 21.3 | 23.9 | 15.7 | 14.6 | 12.5 | 21.3 | 16 | 0.6 | 4.8 | 3 | 4.8 | 4.8 | 4 | 1 | 0.306 | 0.165 | pm_cl_deg | +107.048 deg |
   | 41 | 10.7 | 12.7 | 16.8 | 24.8 | 11.8 | 17.4 | 13.8 | 0.8 | 3 | 8 | 1 | 0.7 | 4.8 | 4.8 | 26.4 | 5.8 | pm_deg | +99.006 deg |
   | 40 | 16.9 | 18.8 | 20.6 | 17.7 | 7.55 | 17.9 | 10 | 0.6 | 0.3 | 0.5 | 0.19 | 0.5 | 0.2 | 0.2 | 50.1 | 3.74 | pm_cl_deg | +97.789 deg |

![Pass 0: error distributions](plots/pass-0.png)

### Pass 1

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 0. Of 90 candidates, 37 were realisable; rejected — width out of range: 25, no DC solution: KCL VDD: 14, M23 not saturated: 7, no DC solution: KCL OUT: 2, M32 not saturated: 2, M33 not saturated: 1, no DC solution: KCL x1.xdut.BG_PGATE: 1, M42 not saturated: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.663 | 0.419 | **0.419** ✓ | -0.160 | 0.891 | 0.500 |
   | gbw_mhz (%) | 16.436 | 10.470 | **10.470** ✗ | -3.474 | 46.755 | 3.000 |
   | pm_deg (deg) | 2.959 | 2.365 | **2.365** ✗ | 5.423 | 92.030 | 1.000 |
   | pm_cl_deg (deg) | 10.191 | 14.838 | **9.871** ✗ | -5.042 | 29.127 | 1.000 |
   | isup_ua (%) | 17.198 | 0.926 | **0.282** ✓ | -0.111 | 0.744 | 3.000 |
   | power_uw (%) | 17.197 | 0.926 | **0.282** ✓ | -0.111 | 0.743 | 3.000 |
   | vnoise_nv_rthz (%) | 10.038 | 2.127 | **1.570** ✓ | 0.718 | 2.368 | 5.000 |
   | vnoise_1hz_nv_rthz (%) | 6.472 | 3.407 | **3.407** ✓ | 0.128 | 5.893 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` none, `pm_deg` none, `pm_cl_deg` offset, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset, `vnoise_1hz_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load1.gm_id | pair2.gm_id | load2.gm_id | outp.gm_id | outn.gm_id | psrc.gm_id | pair.L | load1.L | pair2.L | load2.L | outp.L | outn.L | psrc.L | K_q | K_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 6 | 23.9 | 16.1 | 18.9 | 15.8 | 8.92 | 11.8 | 8.65 | 0.38 | 4 | 0.35 | 0.7 | 2 | 0.3 | 0.4 | 13.2 | 6.93 | pm_deg | +92.030 deg |
   | 10 | 19.2 | 23.5 | 19.9 | 10.6 | 14.3 | 14.2 | 17.4 | 0.4 | 4.8 | 0.5 | 0.4 | 0.9 | 0.35 | 0.3 | 10.1 | 5.64 | pm_deg | +49.409 deg |
   | 8 | 19.5 | 19.5 | 19 | 7.16 | 13.7 | 15.2 | 11.3 | 0.5 | 4 | 0.5 | 0.8 | 0.8 | 0.35 | 0.3 | 40.2 | 4.99 | pm_cl_deg | +29.127 deg |

![Pass 1: error distributions](plots/pass-1.png)

### Pass 2

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 1. Of 90 candidates, 74 were realisable; rejected — width out of range: 7, no DC solution: KCL VDD: 6, M23 not saturated: 3.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.497 | 0.262 | **0.155** ✓ | 0.029 | 0.261 | 0.500 |
   | gbw_mhz (%) | 12.961 | 10.287 | **10.287** ✗ | -2.966 | 14.108 | 3.000 |
   | pm_deg (deg) | 5.119 | 5.458 | **5.458** ✗ | 2.191 | 10.552 | 1.000 |
   | pm_cl_deg (deg) | 32.043 | 32.144 | **27.362** ✗ | 4.822 | 38.338 | 1.000 |
   | isup_ua (%) | 15.485 | 0.969 | **0.231** ✓ | -0.040 | 0.678 | 3.000 |
   | power_uw (%) | 15.485 | 0.969 | **0.231** ✓ | -0.040 | 0.678 | 3.000 |
   | vnoise_nv_rthz (%) | 11.008 | 2.709 | **1.455** ✓ | -0.475 | 1.652 | 5.000 |
   | vnoise_1hz_nv_rthz (%) | 5.895 | 1.355 | **1.355** ✓ | -0.118 | 1.678 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `pm_cl_deg` offset, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset, `vnoise_1hz_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load1.gm_id | pair2.gm_id | load2.gm_id | outp.gm_id | outn.gm_id | psrc.gm_id | pair.L | load1.L | pair2.L | load2.L | outp.L | outn.L | psrc.L | K_q | K_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 26 | 21.5 | 10.5 | 14.5 | 9.54 | 6.9 | 18 | 16.9 | 0.5 | 2 | 4.8 | 0.6 | 0.5 | 0.19 | 0.7 | 40.3 | 3.15 | pm_cl_deg | +38.338 deg |
   | 3 | 21.3 | 15.4 | 15.3 | 8.71 | 8.69 | 19.8 | 15.6 | 0.5 | 3 | 3 | 0.4 | 0.5 | 0.35 | 0.4 | 13.4 | 4.94 | pm_cl_deg | +31.676 deg |
   | 25 | 21.3 | 10.7 | 12.1 | 7.9 | 12.7 | 19 | 13.2 | 0.38 | 2 | 4.8 | 0.7 | 0.37 | 0.3 | 0.5 | 34.1 | 5.26 | pm_cl_deg | +31.072 deg |

![Pass 2: error distributions](plots/pass-2.png)

### Pass 3

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 2. Of 180 candidates, 52 were realisable; rejected — no DC solution: KCL VDD: 51, width out of range: 46, M14 not saturated: 26, M13 not saturated: 4, no DC solution: KCL OUT: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.309 | 0.305 | **0.309** ✓ | 0.124 | 0.465 | 0.500 |
   | gbw_mhz (%) | 13.082 | 7.788 | **4.871** ✗ | -0.413 | 28.053 | 3.000 |
   | pm_deg (deg) | 3.303 | 4.806 | **2.615** ✗ | 0.438 | 17.522 | 1.000 |
   | pm_cl_deg (deg) | 18.497 | 36.321 | **26.716** ✗ | 3.143 | 76.174 | 1.000 |
   | isup_ua (%) | 16.608 | 1.034 | **0.302** ✓ | 0.075 | 0.361 | 3.000 |
   | power_uw (%) | 16.501 | 1.034 | **0.302** ✓ | 0.075 | 0.362 | 3.000 |
   | vnoise_nv_rthz (%) | 11.553 | 3.053 | **1.335** ✓ | -0.401 | 1.431 | 5.000 |
   | vnoise_1hz_nv_rthz (%) | 3.396 | 0.770 | **0.770** ✓ | -0.009 | 1.106 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` offset, `pm_deg` offset, `pm_cl_deg` offset, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset, `vnoise_1hz_nv_rthz` none.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load1.gm_id | pair2.gm_id | load2.gm_id | outp.gm_id | outn.gm_id | psrc.gm_id | pair.L | load1.L | pair2.L | load2.L | outp.L | outn.L | psrc.L | K_q | K_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 1 | 23.9 | 8.42 | 18.6 | 14.6 | 12.9 | 16.9 | 17.5 | 0.5 | 8 | 1 | 0.6 | 0.6 | 0.17 | 0.3 | 34.4 | 4.32 | pm_cl_deg | +76.174 deg |
   | 28 | 23 | 7.81 | 18.3 | 15 | 14.7 | 16.6 | 15.9 | 0.5 | 4.8 | 1 | 0.7 | 0.6 | 0.2 | 0.5 | 50.3 | 3.98 | pm_cl_deg | +59.796 deg |
   | 3 | 22.4 | 8.76 | 17.1 | 14.5 | 13.6 | 17.1 | 15.7 | 0.6 | 4.8 | 3 | 0.6 | 0.5 | 0.2 | 0.4 | 19.2 | 2.6 | pm_cl_deg | +57.748 deg |

![Pass 3: error distributions](plots/pass-3.png)

### Pass 4

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 3. Of 90 candidates, 59 were realisable; rejected — M13 not saturated: 28, M14 not saturated: 2, no DC solution: KCL VDD: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.456 | 0.506 | **0.506** ✗ | -0.233 | 0.611 | 0.500 |
   | gbw_mhz (%) | 12.409 | 12.574 | **9.234** ✗ | -0.300 | 19.072 | 3.000 |
   | pm_deg (deg) | 1.779 | 2.968 | **3.009** ✗ | -1.289 | 6.818 | 1.000 |
   | pm_cl_deg (deg) | 70.962 | 80.807 | **68.060** ✗ | 11.418 | 78.417 | 1.000 |
   | isup_ua (%) | 14.511 | 0.764 | **0.508** ✓ | -0.252 | 0.629 | 3.000 |
   | power_uw (%) | 14.511 | 0.764 | **0.508** ✓ | -0.252 | 0.629 | 3.000 |
   | vnoise_nv_rthz (%) | 10.122 | 1.903 | **1.429** ✓ | 0.671 | 1.939 | 5.000 |
   | vnoise_1hz_nv_rthz (%) | 4.424 | 0.801 | **0.801** ✓ | 0.682 | 0.966 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` offset, `pm_deg` offset, `pm_cl_deg` offset, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset, `vnoise_1hz_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load1.gm_id | pair2.gm_id | load2.gm_id | outp.gm_id | outn.gm_id | psrc.gm_id | pair.L | load1.L | pair2.L | load2.L | outp.L | outn.L | psrc.L | K_q | K_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 27 | 21.5 | 7.37 | 18.5 | 7.09 | 7.59 | 14.1 | 14.8 | 0.5 | 4.8 | 0.9 | 2 | 0.5 | 0.3 | 0.6 | 46.9 | 4.01 | pm_cl_deg | +78.417 deg |
   | 20 | 19.6 | 8.56 | 18.2 | 6.35 | 7.3 | 14.6 | 16.4 | 0.4 | 4.8 | 0.9 | 4.8 | 0.5 | 0.2 | 0.6 | 39.2 | 3.52 | pm_cl_deg | +75.617 deg |
   | 16 | 19.2 | 8.08 | 18.3 | 7.74 | 8.38 | 14.7 | 16.5 | 0.5 | 4 | 0.9 | 4 | 0.4 | 0.17 | 0.5 | 55.8 | 4.3 | pm_cl_deg | +74.376 deg |

![Pass 4: error distributions](plots/pass-4.png)

### Pass 5

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 4. Of 90 candidates, 73 were realisable; rejected — no DC solution: KCL VDD: 15, no DC solution: KCL OUT: 1, no DC solution: KCL x1.xdut.BG_PGATE: 1.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 0.933 | 0.613 | **0.380** ✓ | 0.064 | 0.519 | 0.500 |
   | gbw_mhz (%) | 12.669 | 4.298 | **4.828** ✗ | 3.490 | 4.888 | 3.000 |
   | pm_deg (deg) | 1.168 | 0.391 | **1.251** ✗ | -1.090 | 1.721 | 1.000 |
   | pm_cl_deg (deg) | 13.874 | 19.405 | **23.933** ✗ | -18.628 | 23.982 | 1.000 |
   | isup_ua (%) | 15.018 | 1.022 | **0.467** ✓ | 0.221 | 0.966 | 3.000 |
   | power_uw (%) | 15.018 | 1.022 | **0.468** ✓ | 0.221 | 0.967 | 3.000 |
   | vnoise_nv_rthz (%) | 8.309 | 1.467 | **1.517** ✓ | 0.411 | 1.940 | 5.000 |
   | vnoise_1hz_nv_rthz (%) | 4.901 | 1.301 | **0.616** ✓ | 0.163 | 1.792 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` none, `pm_deg` offset, `pm_cl_deg` offset, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset, `vnoise_1hz_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load1.gm_id | pair2.gm_id | load2.gm_id | outp.gm_id | outn.gm_id | psrc.gm_id | pair.L | load1.L | pair2.L | load2.L | outp.L | outn.L | psrc.L | K_q | K_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 8 | 18.4 | 10 | 17.3 | 12.7 | 8.65 | 16.6 | 15.1 | 0.38 | 4.8 | 0.4 | 0.8 | 0.39 | 0.3 | 0.7 | 40.2 | 3.39 | pm_cl_deg | -23.982 deg |
   | 20 | 18.5 | 9.88 | 17.3 | 14.3 | 9.65 | 16.3 | 14.9 | 0.38 | 4.8 | 0.4 | 0.9 | 0.38 | 0.3 | 0.6 | 49.8 | 3.74 | pm_cl_deg | -23.970 deg |
   | 4 | 19.6 | 8.61 | 17 | 13.3 | 8.43 | 16.6 | 15.7 | 0.38 | 4.8 | 0.4 | 0.8 | 0.38 | 0.2 | 0.7 | 45.8 | 3.22 | pm_cl_deg | -23.938 deg |

![Pass 5: error distributions](plots/pass-5.png)

### Pass 6

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 5. Of 90 candidates, 88 were realisable; rejected — no DC solution: KCL VDD: 2.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.437 | 0.307 | **0.316** ✓ | 0.130 | 0.338 | 0.500 |
   | gbw_mhz (%) | 12.646 | 2.555 | **2.555** ✓ | -0.295 | 5.761 | 3.000 |
   | pm_deg (deg) | 0.574 | 0.470 | **0.220** ✓ | 0.097 | 0.900 | 1.000 |
   | pm_cl_deg (deg) | 3.662 | 5.311 | **5.028** ✗ | -0.905 | 45.210 | 1.000 |
   | isup_ua (%) | 15.692 | 1.050 | **0.274** ✓ | 0.062 | 0.430 | 3.000 |
   | power_uw (%) | 15.692 | 1.050 | **0.274** ✓ | 0.062 | 0.431 | 3.000 |
   | vnoise_nv_rthz (%) | 9.224 | 2.041 | **0.972** ✓ | -0.564 | 1.093 | 5.000 |
   | vnoise_1hz_nv_rthz (%) | 5.087 | 0.926 | **0.624** ✓ | -0.223 | 0.815 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` none, `gbw_mhz` none, `pm_deg` offset, `pm_cl_deg` offset, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset, `vnoise_1hz_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load1.gm_id | pair2.gm_id | load2.gm_id | outp.gm_id | outn.gm_id | psrc.gm_id | pair.L | load1.L | pair2.L | load2.L | outp.L | outn.L | psrc.L | K_q | K_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 3 | 21.8 | 8.86 | 18.1 | 8.36 | 8.61 | 16.6 | 16.6 | 0.37 | 8 | 0.7 | 2 | 0.39 | 0.19 | 1 | 21.8 | 3.74 | pm_cl_deg | +45.210 deg |
   | 25 | 21.1 | 10.2 | 18.1 | 9.28 | 9.66 | 16.9 | 15.9 | 0.38 | 4.8 | 0.6 | 1.2 | 0.39 | 0.19 | 2 | 23.4 | 3.7 | pm_cl_deg | +29.339 deg |
   | 27 | 20.9 | 8.6 | 16.6 | 8.41 | 9.44 | 17.1 | 15.7 | 0.39 | 8 | 0.6 | 2 | 0.38 | 0.19 | 1 | 26.3 | 3.04 | pm_cl_deg | -5.100 deg |

![Pass 6: error distributions](plots/pass-6.png)

### Pass 7

1. **Draw.** 30 fresh points from a Latin hypercube inside the zoomed region, sized by the surrogate of pass 6. Of 90 candidates, 72 were realisable; rejected — no DC solution: KCL VDD: 13, M23 not saturated: 3, no DC solution: KCL x1.xdut.BG_PGATE: 2.
2. **Simulate.** 30 points × 3 testbenches in SPICE.
3. **Score** — on these points, before any fitting on them:

   | metric | tables p90 | + widths p90 | surrogate p90 | surrogate mean | surrogate max | tolerance |
   | --- | ---: | ---: | ---: | ---: | ---: | ---: |
   | gain_db (dB) | 1.075 | 0.178 | **0.178** ✓ | -0.080 | 0.525 | 0.500 |
   | gbw_mhz (%) | 12.737 | 1.461 | **1.461** ✓ | -0.070 | 5.004 | 3.000 |
   | pm_deg (deg) | 1.268 | 0.274 | **0.285** ✓ | -0.158 | 0.714 | 1.000 |
   | pm_cl_deg (deg) | 11.615 | 10.843 | **6.217** ✗ | 0.574 | 44.658 | 1.000 |
   | isup_ua (%) | 15.392 | 1.049 | **0.246** ✓ | -0.008 | 0.426 | 3.000 |
   | power_uw (%) | 15.391 | 1.049 | **0.246** ✓ | -0.008 | 0.426 | 3.000 |
   | vnoise_nv_rthz (%) | 9.087 | 1.929 | **0.396** ✓ | 0.117 | 1.230 | 5.000 |
   | vnoise_1hz_nv_rthz (%) | 4.967 | 1.321 | **0.697** ✓ | 0.220 | 1.735 | 5.000 |

4. **Refit tier 2** on all 30 SPICE points so far — the form cross-validation chose: `gain_db` offset, `gbw_mhz` none, `pm_deg` offset, `pm_cl_deg` offset, `isup_ua` offset, `power_uw` offset, `vnoise_nv_rthz` offset, `vnoise_1hz_nv_rthz` offset.
5. **Worst points** — the largest surrogate error, in multiples of its tolerance:

   | point | pair.gm_id | load1.gm_id | pair2.gm_id | load2.gm_id | outp.gm_id | outn.gm_id | psrc.gm_id | pair.L | load1.L | pair2.L | load2.L | outp.L | outn.L | psrc.L | K_q | K_tail | worst metric | error |
   | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | ---: |
   | 22 | 20.9 | 9.52 | 18.3 | 11.1 | 7.81 | 18 | 13.8 | 0.36 | 4.8 | 0.6 | 0.9 | 0.39 | 0.3 | 0.9 | 21.1 | 3.62 | pm_cl_deg | +44.658 deg |
   | 14 | 21.5 | 10.9 | 18.1 | 10 | 8.91 | 18 | 12.2 | 0.37 | 8 | 0.6 | 0.8 | 0.38 | 0.3 | 0.9 | 29.1 | 4.2 | pm_cl_deg | +30.955 deg |
   | 4 | 20.7 | 9.96 | 18.2 | 11.6 | 8.22 | 18.9 | 12.9 | 0.36 | 4.8 | 0.5 | 0.8 | 0.38 | 0.3 | 0.9 | 16.1 | 4.43 | pm_cl_deg | +23.535 deg |

![Pass 7: error distributions](plots/pass-7.png)

## 6 · The final surrogate

Tier 2 as it stands after the last pass, and the final surrogate on every SPICE point (in-sample, so optimistic — the per-pass numbers above are the honest ones):

| metric | correction | CV rms | mean | p90 | max | n |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| gain_db (dB) | offset | 0.1506 | -0.149 | 0.417 | 37.537 | 270 |
| gbw_mhz (%) | none | 0.0166 (ln) | -2.415 | 9.671 | 99.690 | 268 |
| pm_deg (deg) | offset | 0.1931 | 2.919 | 5.410 | 98.818 | 268 |
| pm_cl_deg (deg) | offset | 11.6205 | 4.318 | 24.641 | 101.842 | 270 |
| isup_ua (%) | offset | 0.0017 (ln) | -0.413 | 0.324 | 99.832 | 270 |
| power_uw (%) | offset | 0.0017 (ln) | -0.413 | 0.324 | 99.832 | 270 |
| vnoise_nv_rthz (%) | offset | 0.0038 (ln) | 86.639 | 1.557 | 23423.902 | 270 |
| vnoise_1hz_nv_rthz (%) | offset | 0.0046 (ln) | 0.025 | 2.051 | 151.181 | 270 |

![The final surrogate against SPICE, beside the bare tables](plots/parity.png)

## 7 · Where the error is left

What tier 2 has to correct is the error of the width-characterized model (levels 0–3). For each metric, the design variable that error correlates with most: a strong correlation is structure the physics is missing — a model improvement there would let tier 2 do less, and extrapolate better — while a weak one with a large spread is noise that only more points average down.

| metric | model error follows most | r | p90 before tier 2 | p90 after (last pass) | inside tolerance |
| --- | --- | ---: | ---: | ---: | --- |
| gain_db (dB) | M12.W | -0.41 | 0.178 | 0.178 | yes |
| gbw_mhz (%) | M12.W | -0.59 | 1.461 | 1.461 | yes |
| pm_deg (deg) | M12.W | +0.33 | 0.274 | 0.285 | yes |
| pm_cl_deg (deg) | M12.W | +0.57 | 10.843 | 6.217 | no |
| isup_ua (%) | outp.gm_id | +0.33 | 1.049 | 0.246 | yes |
| power_uw (%) | outp.gm_id | +0.33 | 1.049 | 0.246 | yes |
| vnoise_nv_rthz (%) | M12.W | +0.41 | 1.929 | 0.396 | yes |
| vnoise_1hz_nv_rthz (%) | M13.W | +0.53 | 1.321 | 0.697 | yes |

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
