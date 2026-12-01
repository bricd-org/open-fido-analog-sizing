# Case studies

The workflow is to be shown end to end — drawn schematic → forward model →
inverse sizing → layout — on **gold-standard designs that are silicon
proven**: TinyTapeout chips on SKY130, and IHP's analog academy on SG13G2, so
two PDKs are covered. Each case compares what the flow produces against the
taped-out design and its layout.

## The seven

The bandgap is done in both PDKs, so the six circuits make seven case studies.
(CS5 was a 2.4 GHz PLL until 27 November; it was dropped — its repository held
only a GDS, and its metrics are transient-only — for devstdin's Vth current
reference. CS3 was the FDDA until 28 November; it moved to CS6 — a published
design, not a silicon-proven one — and CS3 became Rod Burt's three-stage op-amp.
On 29 November the cases were renumbered to run from small to complex: CS3 is now
the Vth current reference and CS5 the op-amp; and CS6 became Nikhil Poole's fully
differential folded-cascode OTA (measured silicon), the FDDA rejoining the drawn
circuits. Later on 29 November CS1 and CS2 swapped, for the same order: CS1 is now the
two-stage OTA (8 transistors) and CS2 the LDO (12).)
On 30 November CS5 and CS6 swapped, small to complex again: CS5 is Poole's OTA
(37 transistors) and CS6 Burt's op-amp (62).

| case | circuit | PDK | gold standard (silicon proven) |
| --- | --- | --- | --- |
| **CS1** | OTA | SKY130 | devstdin, TinyTapeout TT08 — [bmbg OTA artefacts](https://devstdin.github.io/sky130artefacts_tt08/bmbg/bmbgota/) |
| **CS2** | LDO | SKY130 | devstdin, TinyTapeout TT08 — [LDO artefacts](https://devstdin.github.io/sky130artefacts_tt08/ldo/ldo/), on chip [tt_um_devstdin_LDO_OSC](https://tinytapeout.com/chips/tt08/tt_um_devstdin_LDO_OSC) |
| **CS3** | Vth current reference (10 µA, sink and source) | SKY130 | devstdin, Tiny Tapeout 8 — [vthref artefacts](https://devstdin.github.io/sky130artefacts_tt08/vthref_tt/vthref/) (schematic, LVS and simulated results published; on-chip status not stated there) |
| **CS4a** | bandgap reference | SKY130 | devstdin, TinyTapeout TT08 — [bmbg artefacts](https://devstdin.github.io/sky130artefacts_tt08/bmbg/bmbg/), on chip [tt_um_devstdin_LDO_OSC](https://tinytapeout.com/chips/tt08/tt_um_devstdin_LDO_OSC) |
| **CS4b** | bandgap reference | IHP SG13G2 | IHP — [IHP-AnalogAcademy, module 1: bandgap reference](https://github.com/IHP-GmbH/IHP-AnalogAcademy/tree/main/modules/module_1_bandgap_reference) (to be cited) |
| **CS5** | fully differential folded-cascode OTA (CMFB, LVT input pair, own bias network) | SKY130 | Nikhil Poole and Amin Arbabian, Stanford EE272B (Spring 2021) — the input amplifier's OTA of their mmWave motion-compensation IC, measured: IEEE Access 11, 132223–132238 (2023), doi 10.1109/ACCESS.2023.3336408; [tapeout repository](https://github.com/nhpoole/mixed_signal_mmwave_accelerator_tapeout) (taped-out Xschem schematics, Apache-2.0). No block-level measurement of the OTA is published |
| **CS6** | three-stage op-amp (class-AB output, nested Miller, own bias generator) | SKY130 | Rod Burt, Tiny Tapeout SKY 25a — [tt_um_rburt16_opamp_3stage](https://tinytapeout.com/chips/ttsky25a/tt_um_rburt16_opamp_3stage), [repository](https://github.com/rburt16/tt09-analog-opamp-3stage) (Xschem schematic and testbench, design reviews, silicon results note) |
| drawn | FDDA (instrumentation amplifier core) | SKY130 | not a case study (published, not silicon proven; with the 5T-OTA, the paper's drawn circuits): SkillSurf — [os-ina-pso-smacd_2026](https://github.com/SkillSurf/os-ina-pso-smacd_2026) (SMACD 2026; its repository holds the netlists, GDS layouts and simulation results) |

## Where each stands in this repository

| case | project here | status | what it needs next |
| --- | --- | --- | --- |
| CS1 OTA | [`projects/ota-tt08`](../projects/ota-tt08/) — devstdin's bmbg OTA, imported | SPICE baseline matches devstdin's (96.4 dB, 97° at their conditions). Forward, with the finger plan, **converged at pass 0** (gain 0.32 dB, GBW 2.2 %, PM 0.93°, noise 1.4 %); PSRR SPICE-only. **Inverse (min. power): every spec met in SPICE, first round** — gain 92.0 dB, GBW 26.2 MHz, PM 64.1°, PSRR 108.6 dB, slew 45/48 V/µs — at **104 µW against the taped-out 197 µW** (which reads 89.7 dB here, under devstdin's 90) | layout |
| CS2 LDO | [`projects/ldo-tt08`](../projects/ldo-tt08/) — devstdin's LDO, imported (and [`projects/ldo`](../projects/ldo/), a textbook one) | SPICE baseline matches devstdin's at 3.3 V. Forward, with the finger plan, **converged at pass 0** on the physics model alone (p90 PSRR 0.18 dB, PM 0.78°, UGF 1.7 %, noise 1.6 %). **Inverse (min. gate area): every spec met in SPICE** — with the loop bandwidth (≥ 2 MHz) as a modelled proxy for the 1 V line step the model cannot see (without it: 102 vs 50 mV): line step 31.7 mV, load step 6.4 mV, PM 66°, PSRR 44.8 dB, at **67 µm² against the taped-out 1400 µm²** | layout |
| CS3 Vth current ref. | [`projects/vthref-tt08`](../projects/vthref-tt08/) — devstdin's vthref, drawn from its published schematic (checked against its LVS device list) | SPICE baseline 9.10 µA sink / 9.11 µA source, 0.194 µA drift over −40…140 °C (with the PDK's xhigh_po temperature coefficients, `pdk_fixes`). Forward **converged at pass 0** (40 points). Inverse: minimising drift reached 0.198 µA, no better than the taped-out 0.194 (the drift is VGS(MVTH) and RREF1's TC cancelling); now minimising gate area with the taped-out drift and line sensitivity held: **761 µm² against the taped-out 3050 (−75 %)**, 9.30 µA, drift 0.194 / 0.201 µA, 1.21 %/V, startup 8.08 µs, 22.7 min (tcas-i-v1 re-run, 29 Nov; the model now characterized at every length, so more cautious on drift than the 510 µm² run before it). Three of its four candidates' startup transients stopped on ngspice's "timestep too small", so SPICE could not confirm them; the fourth met every spec. The first run (664 µm²) took 2.8 h: its startup transients stalled on the PDK diode's 600 Ω series resistance (now `pdk_fixes: pd2nw_rs0`, and a 600 s per-deck limit), and three of its four candidates oscillate at 4–5 MHz though they met every DC spec (found by re-simulating each candidate's startup transient). The schematic's startup diode carries the symbol's default area (1e12), a 1 m² junction under sky130's scale that keeps the reference from starting — drawn as the 1 µm² it stands for. The 1.8 V nfet table extended to L = 20 µm and the 5 V pfet to 10 µm (old lengths bit-identical) | the area run; layout |
| CS4a BGR, SKY130 | [`projects/bgr-tt08`](../projects/bgr-tt08/) — devstdin's bmbg with its OTA, imported (and [`projects/bgr`](../projects/bgr/), a Banba proposal) | SPICE baseline matches devstdin's (1.226 V, −3.1 µV/°C, 7.4 mV over −40…140 °C). With MOS temperature tables the drawn design is exact over temperature (core nodes 0.1 mV, VREF ≤ 1.6 mV); over the space **not converged**, 3 of 6 metrics inside tolerance after the width characterisation was measured where its PMOS devices run (|VDS| to 3 V, VSB to 1.6 V, gm/ID from 3; 29 Nov): p90 VREF 3 mV (tol 2), line 3.3 mV/V (0.5), slope 120 µV/°C (20). **Inverse (min. curvature): every spec met in SPICE** — **1.55 mV of curvature against the taped-out 7.41 mV**, 78.1 µA (80.1), PSRR 58.6 dB, startup 4.8 µs | a mismatch/offset model for precision references; layout |
| CS4b BGR, IHP | [`projects/bgr-ihp`](../projects/bgr-ihp/) — IHP's module-1 bandgap with its two-stage OTA, imported (`pdk: ihp-sg13g2`) | SPICE baseline on SG13G2: VREF 0.602 V, 1.94 mV over −50…100 °C, 19.2 µV/°C, 5.0 mV/V, 46.4 dB, 184 µA; its startup transient does not settle (a finding). Forward: drawn VREF 0.6 mV (29 mV on the bare tables), **not converged** over the space (line 2.4 mV/V, tc20 39 µV/°C outside; VREF, isup, PSRR, curvature inside). **Inverse (min. supply current, limits around IHP's design): every spec met in SPICE** — **129.3 µA against IHP's 183.5 µA**, 0.598 V, 2.67 mV, 23.0 µV/°C (surrogate −6.1: the slope its forward model did not converge on) | layout |
| CS5 FD OTA | [`projects/fdota-mmwave`](../projects/fdota-mmwave/) — Poole's taped-out OTA, imported from the tapeout repository's LVS schematic (37 transistors kept, 36 layout dummies left out; checked device by device) | SPICE baseline at his testbench's conditions (1.8 V, common modes 1.0 V, 10 µA): 62.5 dB, 8.11 MHz, PM 80.2°, 210 µW, 127 nV/√Hz at 1 kHz; output common mode 1.081 V; the PMOS LVT sources run in triode as drawn. Tables extended to its lengths (4.8 µm; LVT NMOS 1.2 µm), LVT tables swept at ss and ff. **Sized across tt, ss, ff** (29 Nov): forward inside every tolerance at tt but PM (1.03° against 1°), not at ss (gain, PM, VOCM) and ff (VOCM); drawn PM 6.6° high before tier 2 (no transcapacitances in the 1.8 V tables). **Inverse (min. power, every spec at its worst corner): 4/4 candidates met every spec at every corner — 139.7 µW against the taped-out 209.9 (−33 %)**, 5 % less gate area; I_B 6.6 µA (drawn 10), so power follows the reference | transcapacitance tables for 1.8 V / LVT; layout |
| CS6 op-amp | [`projects/opamp3-ttsky25a`](../projects/opamp3-ttsky25a/) — Burt's op-amp with its bias generator, imported from his netlist (62 transistors, 4 MIM caps; checked against both schematics) | SPICE baseline at his conditions (1.8 V, 10 kΩ to mid supply): 87.4 dB, 8.83 MHz, PM 63.5° (49.3° with 50 pF), 556 µA, 11.8 nV/√Hz at 1 MHz, 1.47 µV/√Hz at 1 Hz. Forward: 6 passes (210 points), every metric in tolerance but the 50 pF PM (1.8°). **Inverse (min. power): every spec met in SPICE, first round — 847 µW against the taped-out 1000 µW (−15 %)**, at the standard search budget (3000 screened, 40 generations; at half of it the search ended at 893, then 953 µW), with GBW and 1 MHz noise held at the taped-out values (his 10 MHz / 10 nV goals are out of reach of this topology) | layout |
| FDDA (drawn) | [`projects/fdda-ina`](../projects/fdda-ina/) — the study's design, imported; [`projects/fdda-ina-corners`](../projects/fdda-ina-corners/) — the same across tt, ss, ff | forward converged at pass 3 (150 points; fingers 1–20 µm, the auto plan), inverse 35.1 µW (4/4 candidates met), campaign 20/20 + 4/4 in 47 min (fresh run, 30 Nov: the nfet's characterization was the 5 Nov one until then). Across corners: forward inside tolerance at tt, GBW 4.2 % and noise 5.3 % / 3.5 % at ss / ff (tol 3 %); inverse: no design met every spec at its worst corner — the closest missed noise (one of the four also CMRR), 427 nV/√Hz at ss (≤ 400), power 39.5 µW at ff (≤ 40): its bias is ideal voltage sources, so the current follows the corner | layout (the companion `bricd-org/llm-automated-layout`), against the study's GDS; the INA closed loop |

## What the set asks of the framework

In order of how many cases need it:

1. **Importing silicon-proven designs** (CS1 to CS6) — the
   FDDA's import (`projects/fdda-ina/source/make_drawings.py`) is the pattern.
2. **A bipolar device and temperature** (CS3, CS4a, CS4b) — the references'
   temperature behaviour. Done: a swept PNP table over (VBE, VBC, T), `dc temp`
   sweeps, MOS tables' currents over −55…165 °C with each finger width's own
   drift, and resistor temperature coefficients.
3. **A second PDK** (CS4b) — done: [`pdk.py`](../src/analog_sizing/pdk.py) holds
   each PDK's transistor names, units, finger parameter, model libraries,
   `.spiceinit`, probe names and table composition; a project names its PDK
   (`pdk: ihp-sg13g2`). SG13G2's tables come from DC sweeps alone — PSP reports
   its thermal and flicker noise in the operating point — and its rppd
   resistors carry their temperature coefficients into the model.
4. **Layout** (all seven) — through `bricd-org/llm-automated-layout`.
5. **Transient analysis** (CS2's load and line steps, the references' startup) —
   checked in SPICE only until the model has one.
6. **The finger count — done.** The model used to size total widths and write
   each device as one instance; devstdin draws multipliers (the bmbg OTA's pair
   is 8 × 20 µm), and sky130's cards bin by the finger, so against the drawn OTA
   the model's GBW was 11 % low. Now a finger plan
   ([`forward/fingers.py`](../src/analog_sizing/forward/fingers.py)) draws every
   transistor before the final solve — square blocks, fingers 1–20 µm, even
   counts, matched devices on one unit finger — and the model looks each one up
   at its finger width with its shared-diffusion junctions; the decks carry the
   same nf and m. The drawn OTA, at its drawn fingers: GBW 1.1 %, PM 0.8°,
   supply current exact.
