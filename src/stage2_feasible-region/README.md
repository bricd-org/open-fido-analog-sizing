# Stage 2 — the feasible region

Stage 2 takes the specs a circuit must meet and works down stage 1's hierarchy
to the range of every element at every level that meets them, and at the bottom
to every transistor's range of gm/ID, L and drain current. Those transistor
ranges are its output. A last step sizes a few designs from the region with
PyGMID and simulates them on the standard testbenches.

```bash
python src/stage2_feasible-region/stage2-run.py 5t-ota
python src/stage2_feasible-region/stage2-run.py 5t-ota --gain-db 39 --gbw-mhz 30
```

`stage2-run.py` runs the steps in order, in the `gmid` environment, and stops at
the first that fails. Stage 1 must have run on the design first: stage 2 reads its
equations and its hierarchy from `results/<design>/`. Each step is a script that
can also run on its own, with the design as its argument. Every file goes to
`results/<design>/feasible-region/`; [results/README.md](../../results/README.md)
lists them.

## The flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":300}}}%%
flowchart TB
    subgraph PAGE[" "]
    direction TB
        IN["`**&lt;design&gt;.yaml**
the specs, the conditions
and the design space`"]
        S1R["`**stage 1's results**
the equations, the hierarchy`"]
        S0["`**0 · design-space.py**
the DC operating point
designs drawn, the realizable kept
→ design-space.json, designs.npz`"]
        S1["`**1 · level-ranges.py, level 2**
the amplifier's abstract model
→ level-2_ranges.json`"]
        S2["`**2 · level-ranges.py, level 1**
the primitives' abstract models
→ level-1_ranges.json`"]
        S3["`**3 · level-ranges.py, level 0**
the transistors' small-signal models
→ level-0_ranges.json`"]
        S4["`**4 · gmid-ranges.py**
gm/ID, L and ID per transistor
→ gmid-ranges.json, feasible-designs.csv`"]
        S5["`**5 · verify.py**
designs sized with PyGMID
→ verification.json, verification/`"]
        NG["`**ngspice**
the standard testbenches
in the IIC-OSIC-TOOLS container`"]
        IN --> S0
        S1R --> S0
        S0 --> S1 --> S2 --> S3 --> S4 --> S5 --> NG
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef input fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000
    classDef work fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef cont fill:#fef3c7,stroke:#b45309,stroke-width:1.5px,color:#000000
    classDef out fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    class IN input
    class S1R out
    class S0,S1,S2,S3,S4,S5 work
    class NG cont
```

Each step is a view of one set: the **feasible designs**, those the design space
can realize whose amplifier, by stage 1's equations, meets the specs. Steps 1 to
3 give the span of every element of a level over it, step 4 every transistor's
gm/ID, L and drain current over it, and step 5 simulates a few of its members.

The specs reach a level through the derived equations: each level's values,
put into the level above, carry the gain, GBW and PM down to it. A level's
range is not only the image of the range above it. A box of ranges loses how
the elements couple: the gain is G2·R2/2, so a large G2 with a small R2 and a
small G2 with a large R2 can both be inside the boxes and both miss the gain.
Every step therefore says how much a box alone would let through: of the 5T
OTA's 47 003 realizable designs, 2 783 lie inside the amplifier's ranges, and
only the 579 that meet the specs are feasible.

## The inputs: `<design>.yaml`

One file per design, beside these scripts: [5t-ota.yaml](5t-ota.yaml). The
`interface`, `analyses`, `conditions` and `specs` keys are a topology
`config.yaml`'s, as [topologies/README.md](../../topologies/README.md) describes
them. The others are stage 2's own:

| Key | Holds |
| --- | --- |
| `margins` | per spec, how far inside it the equations must land, in the spec's own unit: what simulation shows them to be off by. Simulation is held to the specs themselves. |
| `bias` | each port a bias current drives, and the rail it comes from: `Iref: VDD`. It is part of the circuit; step 5 puts the source inside the DUT. |
| `space.gmid` | per device type, the gm/ID window every transistor must sit in, S/A |
| `space.length_um` | the span of lengths; the lookup table's own lengths within it are used |
| `space.current_a` | the span of every transistor's drain current |
| `space.width_um` | the span of every transistor's width |
| `space.ft_over_gbw` | how much faster than the design's unity-gain frequency a transistor carrying the signal must be: fT ≥ 10× by default |
| `space.samples`, `space.seed` | how many designs to draw, and the seed that draws the same ones again |
| `verify.points`, `verify.seed` | how many feasible designs step 5 simulates, and which |

`design-space.py` and `stage2-run.py` take `--gain-db`, `--gbw-mhz`, `--pm-deg`
(a minimum), `--power-uw` (a maximum), `--samples` and `--seed`, overriding the
yaml. Step 0 records the inputs it ran with, overrides included, in
`design-space.json`; every later step reads them from there.

The 5T OTA's: gain ≥ 38 dB, GBW ≥ 20 MHz and PM ≥ 60°, with 1 pF on the output,
VDD 1.8 V and the inputs at 0.9 V. The equations are held to 39.3 dB, 22 MHz and
70°. The 5T OTA in sky130 does not reach much past 41 dB inside this design
space, so a 40 dB spec leaves only a sliver.

## 0 · design-space.py

Draws designs from the design space and keeps the realizable ones.

### A design

A design is, per **group** of transistors sharing a VGS, a length and that VGS,
and a value for every drain current KCL leaves free. Lengths are the lookup
table's own and VGS lies on its 25 mV grid, so a design reads the table exactly
in L and VGS. Only VDS and VSB fall between grid points.

### The DC operating point

Every node's voltage, in the groups' VGS, comes from walking the circuit out of
its rails and its inputs, which sit at `VCM_V`, one transistor at a time:

- **A diode-connected transistor** whose source is known sets its gate and drain:
  a new group.
- **A transistor whose gate is known and source is not** sets its source, as a
  pair or a follower does: a new group, unless its twin already made one.
- **A transistor whose gate and source are both known** has its VGS set for it: it
  joins that group, as a mirror's output joins its diode.
- **A drain nothing else sets** is high-impedance. In balance it sits at its
  twin's drain voltage: the 5T OTA's output at net0.

Transistors in one group share L as well, as a mirror's should. The drain
currents come from KCL at every node but the rails and the inputs, a bias
port's current entering its node and twins carrying equal currents. For the 5T
OTA that leaves two free: the tail current `I_XM5` and the reference
`I_XM6 = Iref`.

```
net0 = Voutp = VDD_V - vgs_XM1      XM1, XM2 share vgs_XM1
net1 = VCM_V - vgs_XM3              XM3, XM4 share vgs_XM3
Iref = vgs_XM6                      XM6, XM5 share vgs_XM6
ID(XM1..XM4) = I_XM5/2,  ID(XM5) = I_XM5,  ID(XM6) = I_XM6
```

### Realizable

A design is realizable when every transistor:

- is on the table: VDS and VSB inside its sweep;
- sits in its type's gm/ID window;
- is saturated: VDS ≥ 2/(gm/ID), the usual gm/ID estimate of VDsat;
- has its drain current and width inside the space;
- if it carries the signal, has fT = gm/(2π·Cgg) of at least `ft_over_gbw` times
  the design's own unity-gain frequency. A transistor carries the signal when its
  elements reach the performance equations: the load and the pair, not the tail.

The last rule is a condition for the equations to hold. `mosfet-ssm.spice` is a
quasi-static model. Close to fT a transistor's channel charge lags its gate, and
BSIM's non-reciprocal gate-to-drain transcapacitance adds phase that no element
of the template has. Without the rule, the model's PM read about 90° for every
5T OTA design while ngspice measured 58° to 85°, the error growing as fT/GBW
fell: −5° at 12, −12° to −17° at 2 to 5, −31° at 0.9. With it, ngspice reads
2° to 8° below the model.

A design's group VGS is drawn from the window of steps that puts its first
transistor inside its gm/ID window, found at its own bias with the other groups
mid-window. The drawn currents are narrowed first so that every drain current
proportional to one of them stays inside the space. Even so, most draws are not
realizable. Of the 5T OTA's million, 4.7% are, and `design-space.json` lists why
the rest are not.

### The small-signal elements

Each transistor's elements are `mosfet-ssm.spice`'s, read off the lookup table
at its operating point through PyGMID's loaded data:

| Element | Is | From the table, per amp of drain current |
| --- | --- | --- |
| `C1` G–B | Cgb | CGB |
| `C2` G–S | Cgs | CGS |
| `C3` G–D | Cgd | CGD |
| `C4` D–B | Cdb | CDD − CGD |
| `C5` S–B | Csb | CSS − CGS |
| `G1` | gm | GM |
| `G2` | gmb | GMB |
| `R1` D–S | 1/gds | 1/GDS |

The ratios to the drain current are what is interpolated, not the quantities, as
PyGMID's own lookups do, so a width sized with PyGMID's
`lookup('ID_W', GM_ID=...)` is the one the design assumed. Every element is that
ratio times the transistor's drain current: 1/GDS over it for `R1`. Stage 1's
equations then give every level above, and the performance, as arrays: every
design at once.

`designs.npz` keeps the realizable designs' variables, not their values. Every
later step evaluates them again, in a second or two. It is not committed:
running step 0 again with the same seed writes it back.

## 1 to 3 · level-ranges.py

```bash
python src/stage2_feasible-region/level-ranges.py 5t-ota 2   # then 1, then 0
```

For each element of the level, block by block:

| Field | Is |
| --- | --- |
| `feasible` | its span over the feasible designs |
| `realizable` | its span over every realizable design |
| `drives_specs` | it appears in the performance terms pushed down to this level |

`pushed_down` gives the terms A0, wgbw and kft in the level's own symbols:
stage 1's equations substituted in, level by level. `designs` gives how many
realizable designs lie inside every range of the level above, and how many of
those meet the specs. The step stops if a feasible design falls outside the
level above's ranges, which would mean that file is stale.

The 5T OTA's, for the elements that drive the specs:

| Level | Element | Feasible | Realizable |
| --- | --- | --- | --- |
| 2, the amplifier | `G2_X1` | 278 µS .. 1.05 mS | 19.6 µS .. 1.87 mS |
| | `R2_X1` | 178 kΩ .. 773 kΩ | 10.5 kΩ .. 12.8 MΩ |
| | `C4_X1` | 4.77 fF .. 19.2 fF | 428 aF .. 28.7 fF |
| | `C6_X1` | 877 aF .. 6.90 fF | 108 aF .. 13.0 fF |
| 1, the pair | `G1_X1_X2` | 140 µS .. 531 µS | 9.82 µS .. 988 µS |
| | `R1_X1_X2` | 219 kΩ .. 980 kΩ | 12.9 kΩ .. 17.2 MΩ |
| 1, the load | `G12_X1_X1` | 50.8 µS .. 302 µS | 5.17 µS .. 497 µS |
| | `R2_X1_X1` | 739 kΩ .. 7.08 MΩ | 17.4 kΩ .. 138 MΩ |
| 0, XM3 | `G1_XM3`, `R1_XM3` | as the pair's G1 and R1 | |
| 0, XM1 = XM2 | `G1_XM1`, `R1_XM1` | as the load's G12 and R2 | |

GBW sets the floor under G2 and the pair's gm; gain sets the floor under R2 and
both transistors' r_o. The tail mirror drives nothing: the pair's tail is a
virtual ground in stage 1's differential model. Its ranges come from the DC
operating point alone.

## 4 · gmid-ranges.py

The output of stage 2, `gmid-ranges.json`. Per transistor, over the feasible
designs:

- the lengths it takes, and its span of gm/ID, drain current, width, VGS, VDS,
  VSB and fT;
- `by_length`: per length, how many feasible designs use it and their span of
  gm/ID, current, width and VGS;
- `inside_level_0_ranges`: the same spans over every realizable design inside
  step 3's ranges, as if only those were handed down.

Beside them: the groups and what they share, every drain current in the free
ones, the free currents' spans, and the performance over the feasible designs.

The 5T OTA's:

| Transistor | L, µm | gm/ID | ID |
| --- | --- | --- | --- |
| XM1 = XM2, the load | 0.6 .. 1 | 6.9 .. 10.0 | 7.1 .. 33.4 µA |
| XM3 = XM4, the pair | 0.6 .. 2 | 11.2 .. 19.9 | 7.1 .. 33.4 µA |
| XM5, the tail | 0.15 .. 3 | 8.9 .. 20.0 | 14.2 .. 66.8 µA |
| XM6, the reference | 0.15 .. 3 | 8.7 .. 19.6 | 1.0 .. 99.7 µA |

Gain asks for length, speed for less of it. The pair and the load end up between
0.6 and 2 µm, and the pair in moderate to weak inversion. The tail's headroom,
net1 = 0.9 V − VGS of the pair, 0.13 to 0.23 V, keeps XM5 at gm/ID ≥ 8.9.

**The spans are a box, and not every point in the box is a feasible design.**
The transistors of one group share L and VGS, the drain currents are tied as
`currents` gives them, and the specs couple the rest. `feasible-designs.csv`
holds feasible designs themselves, 200 drawn from them with their operating
points and predicted performance, which step 5 draws from.

## 5 · verify.py

```bash
python src/stage2_feasible-region/verify.py 5t-ota --points 20
```

Draws `verify.points` designs from `feasible-designs.csv` and, for each:

1. **Sizes it with PyGMID.** Every width is ID / `lookup('ID_W', GM_ID=..., L=...,
   VDS=..., VSB=...)` at the transistor's own bias.
2. **Draws every group as copies of one finger.** The sky130 models are binned by
   width, so two widths carry different currents per µm, and a table swept at
   one width cannot see it: a tail mirror drawn as 13 µm against 1.5 µm, at
   L = 0.15 µm, carried 44% more current than it was sized for. Copies of one
   finger share a bin, so the mirror copies at the ratio it was sized for: that
   one as 26 × 0.5 µm against 3 × 0.5 µm. The finger is the widest that keeps
   every ratio within 1%.
3. **Builds the circuit** from `circuit.spice`'s transistors at those sizes, with
   the junction areas the table was swept with, and the bias currents inside
   it: the testbenches stay circuit-agnostic.
4. **Simulates it** on the testbenches its interface and analyses select, here
   `diso_amp_AC` and `diso_amp_OP`, through the framework's connector.

It prints, and writes to `verification.json`, each design's sizes and its
predicted against simulated gain_db, gbw_mhz, pm_deg, power_uw and vout_v, and
exits 1 if any misses a spec. The decks and logs stay in `verification/`, one
folder per design.

The 5T OTA's five meet every spec. Against the equations: gain −0.99 to
+0.51 dB, GBW −2% to +18%, PM 2° to 8° low, power −2.5% to +15%, the output's DC
level within 24 mV. The +18% and +15% are one design whose tail mirror sits at
L = 0.19 µm; the rest come within 2.5%.

A run of 20 (`--points 20`), at an earlier gain margin of 0.6 dB, met every spec
19 times. The one that missed read its gain 1.27 dB high: its pair was at
L = 0.6 µm, where stage 1's grounded tail costs the most. That set the margin at
1.3 dB.

## Known limitations

- **The diso testbenches measure the socket's OUTN.** dddc3b8 swapped
  `dut_amp.sym`'s OUTP and OUTN pins, and the diso testbenches were not rewired,
  so as drawn they load and measure the pin named OUTN. `5t-ota.yaml` therefore
  maps the output to OUTN. Swap it back when the testbenches are fixed.
- **One table width.** Widths far from the table's 5 µm carry a somewhat
  different current per µm. Fingers keep mirrors right; the absolute VGS of a
  narrow device is still off by tens of mV.
- **A mirror at the shortest lengths copies less exactly.** Its current moves
  steeply with VDS, so a few tens of mV off in the DC walk move it: a tail at
  L = 0.19 µm carried 15% more current than designed.
- **VSB is swept at 0, 0.2 and 0.4 V only.** The pair's source sits between, and
  is interpolated linearly.
- **The equations' own limits.** Stage 1 grounds the pair's tail, which reads the
  gain a few tenths of a dB high, and its amplifier template has no mirror pole.
  `margins` and `ft_over_gbw` absorb both; stage 1's
  [README](../stage1_hierarchy/README.md#known-limitations) has the detail.
- **Sampled, not solved.** Every range is the span of the designs drawn, so it
  sits slightly inside the true one. More samples close the gap.
- **The DC walk** handles transistors that set their own VGS or share one, as
  the primitives in the library do. A cascode biased from a separate chain is
  refused, not guessed at.
