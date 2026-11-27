# Case studies

The workflow is to be shown end to end — drawn schematic → forward model →
inverse sizing → layout — on **gold-standard designs that are silicon
proven**: TinyTapeout chips on SKY130, and IHP's analog academy on SG13G2, so
two PDKs are covered. Each case compares what the flow produces against the
taped-out design and its layout.

## The six

The bandgap is done in both PDKs, so the five circuits make six case studies.

| case | circuit | PDK | gold standard (silicon proven) |
| --- | --- | --- | --- |
| **CS1** | LDO | SKY130 | devstdin, TinyTapeout TT08 — [LDO artefacts](https://devstdin.github.io/sky130artefacts_tt08/ldo/ldo/), on chip [tt_um_devstdin_LDO_OSC](https://tinytapeout.com/chips/tt08/tt_um_devstdin_LDO_OSC) |
| **CS2** | OTA | SKY130 | devstdin, TinyTapeout TT08 — [bmbg OTA artefacts](https://devstdin.github.io/sky130artefacts_tt08/bmbg/bmbgota/) |
| **CS3** | FDDA (instrumentation amplifier core) | SKY130 | SkillSurf — [os-ina-pso-smacd_2026](https://github.com/SkillSurf/os-ina-pso-smacd_2026) (SMACD 2026; its repository holds the netlists, GDS layouts and simulation results) |
| **CS4a** | bandgap reference | SKY130 | devstdin, TinyTapeout TT08 — [bmbg artefacts](https://devstdin.github.io/sky130artefacts_tt08/bmbg/bmbg/), on chip [tt_um_devstdin_LDO_OSC](https://tinytapeout.com/chips/tt08/tt_um_devstdin_LDO_OSC) |
| **CS4b** | bandgap reference | IHP SG13G2 | IHP — [IHP-AnalogAcademy, module 1: bandgap reference](https://github.com/IHP-GmbH/IHP-AnalogAcademy/tree/main/modules/module_1_bandgap_reference) (to be cited) |
| **CS5** | PLL | SKY130 | TinyTapeout TTSKY25a — [tt_um_assaify_mssf_pll](https://tinytapeout.com/chips/ttsky25a/tt_um_assaify_mssf_pll) (its paper to be cited) |

## Where each stands in this repository

| case | project here | status | what it needs next |
| --- | --- | --- | --- |
| CS1 LDO | [`projects/ldo-tt08`](../projects/ldo-tt08/) — devstdin's LDO, imported (and [`projects/ldo`](../projects/ldo/), a textbook one) | SPICE baseline matches devstdin's numbers at 3.3 V; forward **converged at pass 0** — the physics model alone, before any metric fit: PM 0.8°, PSRR 0.14 dB, UGF 1.7 %, noise 1.7 % (p90 on fresh points) | the inverse flow against devstdin's specs; compare the sized design with the taped-out one |
| CS2 OTA | [`projects/ota-tt08`](../projects/ota-tt08/) — devstdin's bmbg OTA, imported | SPICE baseline matches devstdin's (96.4 dB, 97° at their conditions); forward, with the finger plan, **converged at pass 0** — the physics model alone: gain 0.32 dB, GBW 2.2 %, PM 0.93°, noise 1.4 % (p90 on fresh points); the drawn OTA at its own fingers: GBW 1.1 %, PM 0.8° — PSRR SPICE-only | the inverse flow against devstdin's specs |
| CS3 FDDA | [`projects/fdda-ina`](../projects/fdda-ina/) — the study's design, imported | forward converged, inverse and campaign done | layout (the companion `bricd-org/llm-automated-layout`), against the study's GDS; the INA closed loop |
| CS4a BGR, SKY130 | [`projects/bgr-tt08`](../projects/bgr-tt08/) — devstdin's bmbg with its OTA, imported (and [`projects/bgr`](../projects/bgr/), a Banba proposal) | SPICE baseline matches devstdin's (1.226 V, −3.1 µV/°C, 7.4 mV over −40…140 °C); the model gets the drawn design (VREF 1 mV, PSRR 0.1 dB) but **does not converge** over the design space: tc20 ~220 µV/°C, curvature ~50 % p90 | MOS tables over temperature: the OTA's systematic offset reaches VREF ×R_out/R_ptat (~10×) — a 16 mV offset modelled to 0.6 mV is 9 mV of VREF, and its drift is the MOS's |
| CS4b BGR, IHP | — | not started; sources read | IHP's module-1 bandgap is **all-CMOS** — a ΔVGS core of weak-inversion NMOS (M1 4 fingers, M2 8), a PMOS mirror, rppd resistors, cmim capacitors and a two-stage OTA, on 1.2 V — so no bipolar, but: a second PDK (PSP 103 through OSDI, `sg13_lv_*` subcircuits and their probes, per-family `.lib` lines, IHP tables and bins), and MOS tables over temperature, since its whole TC is the MOS's |
| CS5 PLL | — | not started | a mixed-signal flow: the analog blocks (VCO, charge pump) sized with the model, the loop (lock time, jitter) verified by transient simulation — the model has no transient analysis yet |

## What the set asks of the framework

In order of how many cases need it:

1. **Importing silicon-proven designs** (CS1, CS2, CS4a, CS4b, CS5) — the
   FDDA's import (`projects/fdda-ina/source/make_drawings.py`) is the pattern.
2. **A bipolar device and temperature** (CS4a, CS4b) — the bandgaps' TC and
   minimum supply. Done for CS4a: a swept PNP table over (VBE, VBC, T) and `dc
   temp` sweeps. The MOS tables are still at 27 °C, which CS4a can live with
   (its TC is the PNPs') and CS4b cannot (its TC is the MOS's).
3. **A second PDK** (CS4b) — lookup tables and characterization for SG13G2,
   and the SKY130 assumptions (model prefix, `.lib` line, table directory)
   made per PDK.
4. **Layout** (all six) — through `bricd-org/llm-automated-layout`.
5. **Transient analysis** (CS1 load step, CS5) — and for the PLL, a block-level
   split between what the model sizes and what SPICE verifies.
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
