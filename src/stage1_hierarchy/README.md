# Stage 1 — the hierarchy

Stage 1 takes a transistor-level circuit and builds a hierarchy of small-signal
models over it: the transistors, the primitives they form (a current mirror, a
differential pair), and the amplifiers the primitives form. For every block it
derives equations that give the block's element values in terms of the level
below, so that following them down ends at the transistors. A last step checks
every equation in ngspice.

The analysis is differential mode only, for now: the inputs are taken to be
purely differential, Vinn = −Vinp.

```bash
python src/stage1_hierarchy/stage1-run.py 5t-ota
```

`stage1-run.py` runs the five steps in order, in the `gmid` environment, and
stops at the first that fails. Each step is a script that can also run on its
own, with the same argument: the design, or for step 1 the topology. Every file
goes to `results/<design>/`; [results/README.md](../../results/README.md) lists
them.

## The flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":300}}}%%
flowchart TB
    subgraph PAGE[" "]
    direction TB
        CIRC["`**topologies/&lt;name&gt;/**
circuit.spice
the transistor-level circuit`"]
        LIB["`**primitives/**
the primitive library
and the two templates`"]
        S1["`**1 · extract-primitives.py**
finds the circuit's primitives
→ &lt;name&gt;_primitives.spice
→ primitives.json`"]
        S2["`**2 · netlist-gen.py**
each primitive's small-signal model
→ primitive-models/`"]
        S3["`**3 · build-hierarchy.py**
groups them into amplifiers
→ level 0, and every level above it
→ hierarchy.json`"]
        S4["`**4 · mna-solve.py**
once per block, top level down
→ the equations, as a tree`"]
        S5["`**5 · verify.py**
every level against the one below
→ the report, verification/`"]
        NG["`**ngspice**
in the IIC-OSIC-TOOLS container`"]
        CIRC --> S1
        LIB --> S1
        S1 --> S2 --> S3 --> S4 --> S5 --> NG
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef input fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000
    classDef work fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef cont fill:#fef3c7,stroke:#b45309,stroke-width:1.5px,color:#000000
    class CIRC,LIB input
    class S1,S2,S3,S4,S5 work
    class NG cont
```

The primitive library files each primitive by role, as
`primitives/<category>/<primitive>/`: `gm-structure`, `load-structure`,
`bias-structure`. A primitive's folder holds its `circuit_model.spice`, the
transistors to look for, and its `abstract_model.spice`, the small-signal model
that stands for it at level 1. Beside them are the two templates:
`mosfet-ssm.spice`, one transistor's small-signal model, and
`transconductance-amplifier-ssm.spice`, an amplifier's.

## The hierarchy

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":200}}}%%
flowchart TB
    subgraph PAGE[" "]
    direction TB
        TOP["`**5t-ota_differential**
the circuit, built from
its top level`"]
        A1["`**level 2 · X1**
diso_amplifier
C1_X1, G2_X1, ...`"]
        P1["`**level 1 · X1**
pmos_current_mirror_load
C1_X1_X1, ...`"]
        P2["`**level 1 · X2**
nmos_differential_pair
C1_X1_X2, ...`"]
        P3["`**level 1 · X3**
nmos_current_mirror_bias
C1_X1_X3, ...`"]
        T1["`**level 0 · X1**
XM1, XM2
C2_XM1, ...`"]
        T2["`**level 0 · X2**
XM3, XM4
C2_XM3, ...`"]
        T3["`**level 0 · X3**
XM6, XM5
C2_XM6, ...`"]
        TOP --> A1
        A1 --> P1
        A1 --> P2
        A1 --> P3
        P1 --> T1
        P2 --> T2
        P3 --> T3
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef out fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    class TOP,A1,P1,P2,P3,T1,T2,T3 out
```

The 5T OTA's hierarchy, each block over the blocks it is made of:

- **Level 0** is the circuit's own small-signal model. Every primitive block is
  built from its transistors, each replaced by `mosfet-ssm.spice`.
- **Level 1** replaces every primitive by its abstract model.
- **Level 2** replaces every amplifier by `transconductance-amplifier-ssm.spice`.
- **The top level** is `.subckt <design>_differential`: the circuit, built from
  the highest level that has a model.

Levels above 2 group amplifiers into multi-stage ones, but have no model yet.

Every element stands for a symbol, written `<element>_<path>`. The path is the
instances from the top level down to the block holding the element:

| Symbol | Means |
| --- | --- |
| `C1_X1` | C1 of X1, the `diso_amplifier` |
| `C1_X1_X2` | C1 of X2 within it, the `nmos_differential_pair` |
| `C2_XM3` | a level-0 element, which keeps the name `netlist-gen.py` gave it: C2 of transistor XM3 |

Instance names recur from level to level (X1 is both the amplifier and the
load), but a path never does.

## 1 · extract-primitives.py

Finds where each primitive's transistors sit in the circuit, then picks the
matches that cover every transistor exactly once.

- **Matching.** A match maps the primitive's transistors onto circuit
  transistors of the same polarity, and its nodes onto circuit nodes one-to-one,
  terminal by terminal. A rail port (VDD, VSS, ...) must land on a circuit rail.
  A node internal to the primitive must land on a node nothing outside the match
  touches.
- **Choosing a cover.** Among the covers, the one whose port names agree most
  with the circuit's node names wins. A differential pair matches either way
  round, and this puts its Vinp on the circuit's Vinp.
- **Passives.** Resistors, capacitors and inductors outside every primitive stay
  as they were. Any other element is an error.

It writes `<design>_primitives.spice`: one subcircuit per instance, holding the
circuit's own transistor lines, and `.subckt <design>` calling them as X1, X2,
... on the circuit's nodes. Flattened, it is the original circuit. It also
writes `primitives.json`: each instance's subcircuit, primitive, category and
folder, which circuit transistor plays each of its transistors, and the node
behind each port. Nothing is copied from a primitive's folder; the later steps
read it there.

## 2 · netlist-gen.py

Writes each primitive's small-signal model, in differential mode, to
`primitive-models/<primitive>_DM.spice`, in three steps:

1. **Replace.** Every transistor becomes a copy of `mosfet-ssm.spice`, its
   elements renamed `<element>_<transistor>`: C3 of M2 becomes `C3_M2`.
2. **Ground.** The rails are tied to GND, the small-signal ground.
3. **Prune.** Elements left with nothing to do are dropped: a two-terminal
   element shorted end to end, or a VCCS whose controlling nodes are one node.

A differential primitive, one whose ports pair up as p and n (Vinp/Vinn) and
whose circuit maps onto itself when every pair is swapped, gets two more rules:

- The nodes the swap leaves in place, such as the pair's tail, are virtual
  grounds in differential mode, so they go to GND too.
- Mirror-image elements are equal. The first of each pair keeps its symbols, and
  its twin takes them as its value: `C1_M2 Vinn GND {C1_M1}`.

## 3 · build-hierarchy.py

Groups the primitives, level by level, up to a single subcircuit on the
circuit's own ports, the root:

- **Level 2: amplifiers.** Every gm-structure primitive is the core of an
  amplifier. The nodes on its gates are the amplifier's inputs, those on its
  drains its outputs, and those on its sources its tail. A load or bias
  primitive joins the amplifier whose outputs or tail it reaches, never through
  its inputs.
- **Level 3 and up: cascades.** Amplifiers in cascade, one's output another's
  input, form a multi-stage amplifier.
- **The root.** Where the rules stop short of it (two amplifiers side by side,
  a capacitor across the rails), one last level gathers what is left into one
  subcircuit. That subcircuit is typed as its amplifier when it holds just one,
  and as `<circuit>_root` when it holds more.
- **Parts no group takes.** A part such as a bias shared by two amplifiers
  stays at the top of its level until a later group holds every node it
  touches.

An amplifier is named by its type: `siso_amplifier`, `diso_amplifier` or
`dido_amplifier` (single or differential input and output), with `two_stage_`
and so on in front of a multi-stage one.

It writes the small-signal model as two netlists, both
`.subckt <design>_differential` on the circuit's ports, with the rails merged
into GND. Neither carries values: every element stands for the symbol of its
own name.

- **`<design>_differential_primitives.spice`** is level 0. Every primitive block
  is built from its model in `primitive-models/`, its transistors renamed to the
  block's (C2_M1 becomes C2_XM3 where XM3 plays M1). A differential pair's tail
  is on GND wherever it reaches, and twins must be identical transistors.
- **`<design>_differential.spice`** holds every level above it:
  - level 1, each primitive as its abstract model, its ports on the level-0
    ports of the same name;
  - level 2, each amplifier as `transconductance-amplifier-ssm.spice`, with Vinp
    and Vinn on its inputs and Ioutp and Ioutn on its outputs;
  - the circuit, built from the top level, with a comment above each amplifier
    giving the level-1 lines it stands for.

  The amplifier template is wired by type:

  | Amplifier | Wiring |
  | --- | --- |
  | single input, single output | input on Vinn, Vinp on GND; output on Ioutp, Ioutn open |
  | differential input, single output | Ioutn open |
  | differential input, differential output | as it is |

  An open Ioutn sits on a node of its own, `Ioutn_<instance>`.

`hierarchy.json` records every level: each instance's type, members, nodes,
inputs and outputs, and the root. For every block it records what
`mna-solve.py` and `verify.py` need:
- its path;
- the netlist its model is in;
- what the level below builds it from, and in which netlist;
- the node there each of its ports sits on;
- for an open port, the node it stands for. An amplifier's open Ioutn stands for
  its gm core's other output (net0 in the 5T OTA).

## 4 · mna-solve.py

Derives one block's element values from the level below it. `stage1-run.py`
calls it once per block, from the top level down.

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":300}}}%%
flowchart TB
    subgraph PAGE[" "]
    direction TB
        MODEL["`**the block's model**
its elements: the unknowns`"]
        BELOW["`**the level below**
the block as it builds it
its elements: known symbols`"]
        Y["`**port equations**
i = Y(s) v, by SymMNA
inner nodes eliminated`"]
        MATCH["`**match at s = 0**
each port current, per drive
its value and its slope`"]
        VALS["`**the block's values**
expressions in the symbols
of the level below`"]
        MODEL --> Y
        BELOW --> Y
        Y --> MATCH --> VALS
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef work fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef out fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    class Y,MATCH work
    class MODEL,BELOW,VALS out
```

- **The two networks.**
  - The block's elements are the unknowns: the abstract model for a primitive,
    the amplifier template for an amplifier.
  - What they must reproduce is the block as the level below builds it. For an
    amplifier, that is its primitives' level-1 models, wired as level 1 wires
    them. For a primitive, it is its level-0 block.
- **Port equations.** SymMNA builds each network's modified nodal equations.
  SymPy reduces them to the block's ports, eliminating every other node voltage
  and branch current (a Schur complement), which gives i = Y(s) v. Ports on GND
  are the reference in both networks.
- **Drives.** A differential input is driven purely differentially, Vinp at
  +vd/2 and Vinn at −vd/2, as one drive. Every other port is driven on its own.
- **Conditions.** Each port's current is matched per drive, at s = 0 and in its
  slope there, so to first order in s. An open port is matched too, as the node
  it stands for, with every port shorted. That is what fixes the elements on it.
- **Order and contradictions.** Conditions are taken in this order:
  1. values at s = 0 before slopes;
  2. within each, a port's own drive first, then the coupling into an input,
     then the coupling into any other port;
  3. open ports last.

  A condition that contradicts those before it is dropped and reported under
  `unmatched`, with what it leaves over. A term the model has no element for is
  reported under `missing`.
- **Elements without a value.**
  - An element with nothing to do (shorted, or controlled by nothing) has the
    value `null`.
  - One that no condition fixes is listed as `free` and taken as absent: 0 for a
    capacitor or a VCCS, infinite for a resistor.

The values go into `<design>_differential_equations.json`. It is a tree keyed by
instance name: the circuit, its blocks, and under each the blocks it is made
of, down to each primitive's transistors and the symbols their elements stand
for. A symbol's path is where to find its block. Each call rewrites the tree
from `hierarchy.json`, keeping what the earlier calls solved.

The algebra is symbolic, so this suits small blocks: the 5T OTA's amplifier
solves in seconds.

## 5 · verify.py

Puts numbers on both sides of every equation and simulates them, as AC sweeps
from 1 kHz to 100 GHz.

Every transistor element at level 0 gets a dummy value, log-uniform over a small
device's range: C from 1 to 10 fF, G from 50 to 500 µS, R from 20 to 200 kΩ.
The equations carry those values up, so every level stands for the same
transistors.

| Step | The level below | Against | Must agree |
| --- | --- | --- | --- |
| 1 | each primitive block at level 0 | its abstract model at level 1 | to numerical precision, over the whole sweep |
| 2 | each amplifier as level 1 builds it | its model at level 2 | within 1 % at 1 kHz |
| 3 | the whole circuit at level 0 | the circuit built from its top level | within 1 % at 1 kHz |

The table states the criteria for this design. In general, a block whose
equations are exact must agree to numerical precision, and a first-order one
within 1 % at 1 kHz; the report also says up to what frequency it stays within
that. Step 3 runs only if every primitive agreed in step 1.

- **Driving a block.** Each block is driven as `mna-solve.py` matched it: a
  voltage source on every port, one drive at a time, with a differential input
  as one drive. The current into every port is compared, per drive.
- **Open ports and gain.** A port the model leaves open (Ioutn) is compared, as
  a voltage, with the node it stands for. An amplifier's gain with its outputs
  open follows from the same currents, and is compared too.
- **Driving the circuit.** The circuit is driven at its inputs and outputs. Any
  other port, a bias input, is left open.
- **The error measure.** Each response's error is measured against the largest
  response at the same port or node, over every drive. So a port's own
  admittance is held to itself, and a coupling into it to what the port
  carries: a coupling a million times smaller, missing from the model, counts
  as a millionth off.
- **Reusing a run.** When the top level is a single amplifier, as in the 5T OTA,
  it is that amplifier on the same nodes with the same values. Step 3 then
  reuses step 2's run and simulates only level 0.

The report is printed, and `verify.py` exits 1 if any comparison differs. The
decks it ran and their ngspice logs stay in `results/<design>/verification/`;
the waveforms beside them are not committed.

## Known limitations

- **The tail is grounded as a virtual ground.** That is exact only when the
  amplifier is symmetric around it. With a mirror load, as in the 5T OTA, the
  real tail moves. Grounding it costs a few percent of DC gain, more for
  devices with low intrinsic gain (gm·ro): about 0.4 dB for the 5T OTA in
  sky130 at a 1.2 V input common mode and 20 µA bias. This is accepted.
- **The amplifier template couples nothing from Ioutn to Ioutp.** For a
  mirror-loaded amplifier, the mirror's gain is folded into G2: exact at DC, but
  the half of the signal that goes through the mirror skips the mirror pole, and
  the mirror's gate–drain capacitance is lumped to ground. The model therefore
  overestimates phase margin, by about 29° × (unity-gain frequency ÷
  mirror-pole frequency). A VCCS and a capacitor from Ioutn to Ioutp would make
  it exact for this structure.
- **A bias node inside an amplifier floats.** That includes a bias current
  shared by two amplifiers and a bias voltage port, because the template has
  no port for it. Step 2 or step 3 shows the mismatch this causes.
