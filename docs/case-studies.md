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
| CS1 LDO | [`projects/ldo`](../projects/ldo/) is a *textbook* LDO drawn here, not devstdin's | flow proven on the textbook design (forward, inverse, campaign) | import devstdin's LDO as the topology; reuse the `siso_ldo_*` testbenches; compare the sized design with the taped-out one |
| CS2 OTA | [`projects/5t-ota`](../projects/5t-ota/) is our own five-transistor OTA, not devstdin's | flow proven on our own OTA | import devstdin's bmbg OTA; reuse the amplifier testbenches |
| CS3 FDDA | [`projects/fdda-ina`](../projects/fdda-ina/) — the study's design, imported | forward converged, inverse and campaign done | layout (the companion `bricd-org/llm-automated-layout`), against the study's GDS; the INA closed loop |
| CS4a BGR, SKY130 | [`projects/bgr`](../projects/bgr/) is a Banba *proposal*, not devstdin's bmbg | topology only, not simulated | import devstdin's bmbg; the model needs a bipolar device, temperature, DC sweeps ([DESIGN.md](../projects/bgr/DESIGN.md)) |
| CS4b BGR, IHP | — | not started | everything CS4a needs, plus a second PDK: IHP lookup tables, characterization of its bins, the netlist and model rules of SG13G2 (the framework assumes SKY130 today) |
| CS5 PLL | — | not started | a mixed-signal flow: the analog blocks (VCO, charge pump) sized with the model, the loop (lock time, jitter) verified by transient simulation — the model has no transient analysis yet |

## What the set asks of the framework

In order of how many cases need it:

1. **Importing silicon-proven designs** (CS1, CS2, CS4a, CS4b, CS5) — the
   FDDA's import (`projects/fdda-ina/source/make_drawings.py`) is the pattern.
2. **A bipolar device and temperature** (CS4a, CS4b) — the bandgaps' TC and
   minimum supply.
3. **A second PDK** (CS4b) — lookup tables and characterization for SG13G2,
   and the SKY130 assumptions (model prefix, `.lib` line, table directory)
   made per PDK.
4. **Layout** (all six) — through `bricd-org/llm-automated-layout`.
5. **Transient analysis** (CS1 load step, CS5) — and for the PLL, a block-level
   split between what the model sizes and what SPICE verifies.
