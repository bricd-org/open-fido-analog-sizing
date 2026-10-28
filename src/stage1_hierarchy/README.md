# Stage 1 — the hierarchy

Stage 1 takes a transistor-level circuit and builds a hierarchy of small-signal
models over it: the transistors, the primitives they form (a current mirror, a
differential pair), and the amplifiers the primitives form. For every block it
derives equations that give the block's element values in terms of the level
below, so that following them down ends at the transistors. For every amplifier,
and for the circuit, it derives the transfer function, and from it the gain, the
gain-bandwidth and the phase margin as equations. A last step checks every
equation in ngspice.

The analysis is differential mode only, for now: the inputs are taken to be
purely differential, Vinn = −Vinp.

```bash
python src/stage1_hierarchy/stage1-run.py 5t-ota
```

`stage1-run.py` runs the six steps in order, in the `gmid` environment, and
stops at the first that fails. With `--agent`, an agent does steps 1 to 3.
python-control comes with the package's
dependencies; stage 1 also needs SymPy and
[SymMNA](https://github.com/Tiburonboy/SymMNA) (one file, put on the Python path)
in that environment. Each step is a script that can also run on its own, with
the same argument: the design, or for step 1 the topology. Every file goes to
`results/<design>/`; [results/README.md](../../results/README.md) lists them.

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
        S5["`**5 · tf-solve.py**
each amplifier's H(s)
and the circuit's
→ gain, GBW and PM equations`"]
        S6["`**6 · verify.py**
every level against the one below
→ the report, verification/`"]
        NG["`**ngspice**
in the IIC-OSIC-TOOLS container`"]
        CIRC --> S1
        LIB --> S1
        S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> NG
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef input fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000
    classDef work fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef cont fill:#fef3c7,stroke:#b45309,stroke-width:1.5px,color:#000000
    class CIRC,LIB input
    class S1,S2,S3,S4,S5,S6 work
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

Levels above 2 group amplifiers into multi-stage ones, but have no model yet. A
multi-stage amplifier's gain, GBW and PM are the circuit's, from its amplifiers
connected as `tf-solve.py` connects them.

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

## Steps 1 to 3 by an agent: hierarchy-agent.py

```bash
python src/stage1_hierarchy/hierarchy-agent.py 5t-ota                    # steps 1 to 3
python src/stage1_hierarchy/hierarchy-agent.py 5t-ota --with-candidates  # it may consult the matcher (step 1)
python src/stage1_hierarchy/hierarchy-agent.py 5t-ota --with-rules       # it may consult the rules' grouping (step 3)
python src/stage1_hierarchy/stage1-run.py 5t-ota --agent                 # steps 1 to 3, then 4 to 6 as usual
```

Here Claude works as an agent. It is given a goal (steps 1 to 3, checked) and
a toolbox, and decides its own next step from what each tool returns, the way
an expert would. The work is split by what each side does best:

| Step | Decided by | Carried out by | Checked by |
| --- | --- | --- | --- |
| 1 · decomposition | Claude | Python writes it (`place`) | the matching rules, then Claude |
| 2 · primitive models | Python (`netlist-gen.py`) | Python | Claude reads each model; `check-models` |
| 3 · grouping | Claude | Python writes the levels (`group`) | what the flow needs, then Claude; `check-level0` |

- **How it runs.** Through the Claude Code CLI, headless, on its login (no API
  key), from an empty folder of its own, so no project's CLAUDE.md reaches it.
  It can read the repository. The only commands it may run are the toolbox's,
  `hierarchy-tools.py`, each allowed by name; any other command is denied. It
  cannot edit files, so every write goes through the toolbox.
- **Steps 1 and 3 are its own.** By default it decomposes the circuit from
  `circuit` and `library` alone, and groups level 1 from `units` alone. `place`
  and `group` check what it decides but suggest nothing. Python's own answers,
  the matcher's `candidates` and the rules' `rule-grouping`, are denied unless
  `--with-candidates` or `--with-rules` is given, so the modes can be compared;
  `build-hierarchy` is never available to it. For the run, `results/<design>/`
  is moved out of the repository, so no earlier run's answer can be read.
  Afterwards, whatever the run did not write again is put back. Documentation
  that describes a circuit's hierarchy, such as this README's for the 5T OTA,
  stays readable, so evaluate on circuits no document describes.
- **The toolbox.** Each command also runs by hand:

  | Command | Does |
  | --- | --- |
  | `library`, `circuit` | the primitive library; the netlist, polarities, and what touches each node |
  | `candidates` | every placement the deterministic matcher finds, and the cover it would pick; only with `--with-candidates` |
  | `place` | checks a decomposition against the matching rules `extract-primitives.py` places a primitive by, and only then writes step 1's outputs |
  | `netlist-gen` | step 2, the script as it is |
  | `check-models` | step 2, checked: each `_DM.spice` model against its primitive's full transistor-level model |
  | `units` | level 1's units, what step 3 groups: their nodes, and each gm core's inputs (gates), outputs (drains) and tail (sources) |
  | `rule-grouping` | how `build-hierarchy.py`'s rules would group them, writing nothing; only with `--with-rules` |
  | `group` | step 3 as decided: `--amplifier NAME CORE [MEMBER ...]` per amplifier, `--multistage AMP AMP [UNIT ...]` per multi-stage amplifier; checked, then written by `build-hierarchy.py` (below) |
  | `show-hierarchy` | `hierarchy.json`, summarised |
  | `check-level0` | step 3, checked: level 0 against the whole circuit's full transistor-level model |
  | `build-hierarchy` | step 3 by the rules; for running by hand, not offered to the agent |

- **The two checks.** Both are numeric, independent of the scripts they check.
  They expand every transistor into `mosfet-ssm.spice` with nothing pruned and
  only the rails grounded, give every element a dummy value (as `verify.py`
  does, with gmb a fifth of gm, twins sharing values), and solve both networks
  by nodal analysis from 1 kHz to 10 GHz.
  - `check-models` drives a symmetric primitive's port pairs antisymmetrically,
    with the axis node left free, and any other primitive's ports one at a time.
    The model must match exactly: a difference is an error in step 2.
  - `check-level0` drives the circuit's differential input pair, holds any
    other input (a reference) at AC ground, leaves the outputs open, and
    compares the gain. It also shows how far each node level 0 grounds as a
    virtual ground actually moves. A tail that moves a little, under a mirror
    load, costs level 0 a few percent of gain, more with the low gm·ro of the
    dummy values: the accepted approximation. A tail that moves as much as the
    signal, as in a pair driven from one side against a reference, means the
    virtual ground does not hold, and the agent reports it.
- **No new primitives.** Transistors that fit no primitive are not forced into
  one, and nothing is written. The agent reports status `missing_primitive`,
  with the transistors, the structure they form and its role, and the script
  prints a warning and exits 2.
- **What it writes,** in `results/<design>/agent/`:
  - `report.json`: the status, rails, decomposition with each instance's
    function, any missing primitive, a verdict and evidence on each step-2
    model, the grouping it chose and its verdict on step 3, where it disagrees
    with Python's answers when it had them, the issues found, and a summary.
    The runner adds what it checked itself under `run`: the mode (`candidates`,
    `rules`), time, turns, tool calls, which steps' outputs this run really
    wrote, and two comparisons with pure Python, worked out after the agent
    finishes by the scripts' own functions, writing nothing:
    - `matcher_agrees`: whether `extract-primitives.py`, as it runs, knowing
      rails only by name, picks the same decomposition; null where it finds
      none, such as when the rails are called `vpwr`. Beside it,
      `matcher_agrees_given_rails`: the same, told the rails the agent found.
    - `rules_agree`: whether `build-hierarchy.py`'s rules, applied to the
      agent's level 1, group it the same way; null where they fail on it. It
      starts from the agent's step 1 so as to compare the grouping alone.
  - `transcript.jsonl`: every event of the run, each tool call and its output.
- **Exit status:** 0 when steps 1 to 3 are done and no issue is an error; 2
  when a primitive is missing; 1 otherwise.

It shows each tool call as it happens. On the 5T OTA it takes under a minute.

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

### Grouping as decided

```bash
python src/stage1_hierarchy/build-hierarchy.py 5t-ota --grouping grouping.json
```

The grouping can come from outside instead of from the rules: a JSON file, or
the agent's `group` command, naming each amplifier's gm core and other members,
and any multi-stage amplifiers:

```json
{"amplifiers": [{"name": "A1", "core": "X2", "members": ["X1", "X3"]}],
 "multistage": []}
```

A multi-stage entry lists two or more amplifiers by name, then any level-1 unit
outside them that belongs to the whole. A decided grouping is held to what the
flow needs, not to the rules: one gm-structure core per amplifier, every
gm-structure the core of one, each amplifier's members connected through nodes
off the rails, nothing in two places. A unit no amplifier names stays at the
top, where the rules would have joined it to a group. Everything after the
grouping is built as for the rules, and `hierarchy.json` records the decision
under `grouping`.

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
from `hierarchy.json`, keeping what the earlier calls solved. It drops the
block's gain, GBW and PM equations, and the circuit's, for `tf-solve.py` to
write again.

The algebra is symbolic, so this suits small blocks: the 5T OTA's amplifier
solves in seconds.

## 5 · tf-solve.py

Derives each amplifier's transfer function, and the circuit's, and from each the
gain, gain-bandwidth and phase margin as equations. Every one is in the symbols
of the amplifiers' own elements (`G2_X1`, `C6_X1`, ...), and the values
`mna-solve.py` derived map those down, level by level, to the transistors.

- **An amplifier.** Its level-2 model, without the elements its values leave
  out, driven as `mna-solve.py` drove it: a differential input as vd, a single
  input on Vinn. Each output gets a capacitor to GND, `CL_<path>`, and is
  otherwise open. The output is v(Ioutp), or v(Ioutp) − v(Ioutn) for a
  differential output.
- **The circuit.** Its top level, every amplifier replaced by its model and
  connected as the top level connects them, with a capacitor `CL` on each of
  the circuit's outputs. This is how the stages' transfer functions combine:
  through their port equations, so each stage loads the one before it, and a
  Miller capacitor across a stage splits the poles. A product of the stages'
  own transfer functions would miss both. The 5T OTA's circuit is its one
  amplifier, so its equations are the amplifier's with `CL` for `CL_X1`.
- **H(s).** The same port equations as `mna-solve.py`, at the inputs and
  outputs. With the outputs open, v_out = −Y_oo⁻¹ Y_oi v_in. Each output's
  H(s) = N(s) / D(s) is exact, scaled so that D(0) = 1.
- **Poles and zeros.** Each factor of N and D in s gives its roots, each
  −c[k−1] / c[k] of its coefficients c. That is exact for a factor of degree 1,
  and the usual estimate for real roots far apart otherwise. A positive root is
  in the right half-plane.

From N = n0 + n1 s + … and D = 1 + d1 s + …, each in the ones before it:

| Term | Is | |
| --- | --- | --- |
| `A0` | n0, the DC gain, signed | exact |
| `wgbw` | \|n0 / d1\|, the gain-bandwidth product, rad/s | exact |
| `kft` | n1 / d1, the feedthrough the zeros give | exact |
| `wu` | wgbw · √((1 − 1/A0²) / (1 − kft²)), the unity-gain frequency, rad/s | exact for one pole and one zero |
| `gain_db` | 20 log10 \|A0\| | exact |
| `gbw_mhz` | wu / 2π, in MHz | as `wu` |
| `pm_deg` | 180° less the phase lag at wu, Σ atan(wu / \|p\|) over the poles plus Σ atan(wu / z) over the zeros | from the poles and zeros |

`gbw_mhz` is the unity-gain frequency, as the AC testbenches measure it: the
gain-bandwidth product, less the finite gain's and the feedthrough's share.
`wu` is imaginary where the gain stays below 1, and so is everything that uses
it. `gain_db`, `gbw_mhz` and `pm_deg` take the testbenches' keys and units, so
they compare straight with a topology's specs. With a differential output, n0,
n0/d1 and n1/d1 are the differences of the two outputs', and `pm_deg` averages
their phase lags, weighted by each one's |n0/d1|.

The 5T OTA's:

```
A0      = G2_X1*R2_X1/2
wgbw    = G2_X1/(2*(C4_X1 + C6_X1 + CL_X1))
kft     = -C6_X1/(2*(C4_X1 + C6_X1 + CL_X1))
wu      = wgbw*sqrt((1 - 1/A0**2)/(1 - kft**2))
gain_db = 20*log(Abs(A0))/log(10)
gbw_mhz = wu/(2000000*pi)
pm_deg  = 180 - 180*(atan(C6_X1*wu/G2_X1) + atan(R2_X1*wu*(C4_X1 + C6_X1 + CL_X1)))/pi
```

One pole at the output, 1/(R2·(C4 + C6 + CL)), and a right-half-plane zero at
G2/C6, C6 being the pair's gate–drain capacitance. G2_X1 holds the mirror: its
value is G2_X1_X2 + G12_X1_X1 · G1_X1_X2 · (R1_X1_X1 ∥ R1_X1_X2), the pair's gm
plus the half of the signal that comes round through the mirror, close to 2 gm.
R2_X1 is r_o,n ∥ r_o,p, so A0 comes out near gm · (r_o,n ∥ r_o,p).

The equations go into `<design>_differential_equations.json` as `performance`:
in each amplifier's node, before what it is made of, and the circuit's at the
top of the file. `performance_note` there says what each entry is. Each holds:

- `input`, `output` and `load`: the drive, the output, and the load's symbol;
- `transfer_function`: per output, `numerator` and `denominator` as the
  coefficients of s⁰, s¹, …, and `poles_rad_s` and `zeros_rad_s`;
- `terms`, then `gain_db`, `gbw_mhz` and `pm_deg`, as strings SymPy reads back.

To put numbers on them, evaluate each block's values from the transistors up,
set the load, then the terms in order. For exact numbers instead of estimates,
put the same values into `numerator` and `denominator` and solve H(s) with
python-control, as `verify.py` does: `control.margin` gives the unity-gain
frequency and the phase margin.

## 6 · verify.py

Puts numbers on both sides of every equation and simulates them, as AC sweeps
from 1 kHz to 100 GHz. Every deck is a linear small-signal model: no transistor
is simulated.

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

**Gain, GBW and PM.** Step 2 checks each amplifier's equations from
`tf-solve.py`, and step 3 the circuit's, on the runs those steps already made.
Every output is loaded by 1 pF, the value given to each `CL` symbol. No
simulation is added: the loaded response follows from the port currents
simulated, v_out = −(Y_oo + jω·1 pF)⁻¹ Y_oi v_in.

- **H(s)** at those values must match the model's response to numerical
  precision over the whole sweep. That checks the derivation.
- **gain_db, gbw_mhz and pm_deg** are found four ways:

  | Column | From |
  | --- | --- |
  | estimate | the closed-form equations, terms first |
  | H(s) | the equations' H(s), solved exactly by python-control |
  | level 2, or the top level | the model's simulated response, solved by python-control as frequency-response data |
  | level 1, or level 0 | the level below's simulated response, the same way |

  python-control finds the unity-gain frequency and the phase margin there,
  with the response's sign taken out so its low-frequency phase is 0, which is
  how the AC testbenches measure them. The gain is the response's at 1 kHz.
  The estimates must come within 0.1 dB, 10 % and 5° of each of the other
  three columns. Where H(s) solved also misses the level below, the miss is the
  model's, not the estimates', and the report says so.

The report is printed, and `verify.py` exits 1 if any comparison or any set of
gain, GBW and PM equations differs. The decks it ran and their ngspice logs stay
in `results/<design>/verification/`; the waveforms beside them are not
committed.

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
- **GBW and PM are estimates past one pole and one zero.** `wu` comes from H's
  first-order terms, so in a multi-stage amplifier the other poles and zeros
  near the unity-gain frequency move it: in a Miller-compensated two-stage
  amplifier the second pole pulls the real unity-gain frequency below `wu`, the
  more the closer it is. The poles and zeros of a factor of degree 2 or more are
  estimates too, good when they are far apart. `verify.py` sets the estimates
  beside H(s) solved exactly; for an exact number, solve H(s) with
  python-control.
