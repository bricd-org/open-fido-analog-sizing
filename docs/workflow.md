# The design workflow

How a circuit gets from a drawing to a sized, measured, plotted result.

Everything the automation does is **headless**. The Xschem GUI is used only by
the human, at the two ends of the flow: to draw the inputs, and to review the
output.

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":300}}}%%
flowchart TB
    subgraph PAGE[" "]
    direction TB
        subgraph DRAW["1 · draw — the only GUI step"]
            TOPO["`**topologies/&lt;name&gt;/**
&lt;name&gt;.sch · &lt;name&gt;.sym · config.yaml`"]
            TBS["`**testbenches/&lt;tb&gt;.sch**
standard measurement setups`"]
        end
        A0["`**2 · automate** — asz / Python, headless`"]
        A1["`read devices, apply sizes`"]
        A2["`connect topology ↔ testbench`"]
        A3["`netlist, simulate, measure`"]
        A4["`check against config.yaml specs`"]
        R0["`**3 · review — Xschem GUI**
results/&lt;name&gt;/ — sized circuit · decks · logs
measurements.json · plots/`"]
        TOPO --> A0
        TBS --> A0
        A0 --> A1 --> A2 --> A3 --> A4 --> R0
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef input fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000
    classDef work fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef out fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    class TOPO,TBS input
    class A0,A1,A2,A3,A4 work
    class R0 out
```

---

## Step 0 — set the environment up, once

```powershell
powershell -ExecutionPolicy Bypass -File src\wrappers\setup_env.ps1   # Windows
```
```bash
./src/wrappers/setup_env.sh                                           # Linux/macOS
```

Either one installs the package editable into the `gmid` conda environment and
runs `asz doctor`. After that, `conda activate gmid` and use `asz` directly, or
use the wrappers in [../src/wrappers/](../src/wrappers/README.md), which do the
`conda run` for you.

```powershell
asz status     # repo, mount and PDK as discovered on THIS machine
asz doctor     # nine end-to-end checks; must print "all checks passed"
```

Editing anything under `src/` needs no reinstall — the install is editable.
Changing `pyproject.toml` dependencies means re-running `setup_env`.

---

## Step 1 — draw the circuit

A **topology** is the circuit as you would hand it to a colleague: its devices,
its default sizes, **and its own biasing**. Only signal I/O and supply rails come
out as ports. Nothing about how it will be measured is in it.

```
topologies/<name>/
    <name>.sch      the circuit alone
    <name>.sym      its symbol — the port list, in port order
    config.yaml     what it is, and what it must achieve
```

Copy `topologies/example_ota_5t/` as a starting point.

> **Full detail: [../topologies/README.md](../topologies/README.md)** — what goes
> in the schematic and what stays out, why biasing lives in the circuit, the
> symbol's port order, and every `config.yaml` key.

---

## Step 2 — check the testbench

A **testbench** is a standard measurement setup that knows nothing about any
particular circuit. It instantiates a generic placeholder symbol as the device
under test, supplies the stimulus, the rails and the load, and carries the
measurement commands.

Most of the time there is nothing to do here: a testbench already exists for the
interface and analysis your `config.yaml` names. Write one only when you need a
measurement the shipped set does not make.

**Neither drawing references the other.** The framework binds them at netlist
time, which is why one circuit can be measured by every applicable testbench and
one testbench serves every circuit of that shape.

> **Full detail: [../testbenches/README.md](../testbenches/README.md)** — the DUT
> placeholder symbol, the naming rule that selects a testbench, the
> `MEAS <key> <value>` contract, and the measurement gotchas.

---

## Step 3 — configure

`config.yaml` beside the circuit is the entire connection between the two
drawings. It declares four things:

| Section | Says |
| --- | --- |
| `interface` | single-ended or differential, in and out; and the **port map** binding this circuit's pin names to the standard ones |
| `analyses` | which measurements to run — each selects one testbench file |
| `conditions` | supply, common mode, load, temperature, corner — emitted as `.param`, so testbenches never hard-code a number |
| `specs` | the design targets, in the project's default units |

```yaml
interface:
  input: differential
  output: single_ended
  kind: amp
  dut_symbol: dut_amp
  ports:
    INP: INP
    INN: INN
    OUTP: OUTP
    OUTN: NC        # this circuit has no inverting output
    VDD: VDD
    VSS: VSS

analyses: [AC, OP, NOISE]

conditions:
  VDD_V: 1.8
  VCM_V: 0.9
  CL_F: 1p
  temp: 27
  corner: tt

specs:
  gain_db: {min: 30}
  gbw_mhz: {min: 20}
  pm_deg:  {min: 60}
```

Check it read the way you meant:

```powershell
asz designs                    # topologies, flagging incomplete ones
asz devices example_ota_5t     # interface, ports, devices, bias, specs
```

> **Every key explained: [../topologies/README.md](../topologies/README.md#configyaml--the-design-data)**

---

## Step 4 — run it

```powershell
asz run example_ota_5t                          # every testbench its config selects
asz run example_ota_5t -t diso_amp_AC           # just one
asz run example_ota_5t -s M1.W=16 -s M1.L=1     # with sizes applied
asz run cs_amp -s I0.value=30u                  # a bias source, same syntax
asz size example_ota_5t -s M5.W=12              # only write the sized circuit
asz plot example_ota_5t                         # simulate and write plots/
```

or from Python:

```python
from analog_sizing import Design

d = Design("example_ota_5t")
d.set_sizes({"M1": {"W": 16, "L": 0.5}, "V1": {"value": 0.8}})
m = d.measure()                 # {'gain_db': 35.6, 'gbw_mhz': 49.5, ...}
if d.meets_specs():
    sized = d.save()
    pngs  = d.plot()
```

**Sizes and bias values are the same mechanism.** A bias source is just an
instance with a `value` parameter, so `I0.value` is reached exactly like `M1.W`,
and the number drawn in the `.sch` is only a default.

> **What happens between the command and the answer:
> [framework.md](framework.md#the-round-trip-netlist--simulate--measure--back)**

---

## Step 5 — review the results

Everything a run produces lands in one directory, and **your drawings are never
modified**:

```
results/<design>/
    <design>_sized.sch      the circuit with the applied sizes   <- open this
    <design>_sized.spice    the circuit netlisted on its own
    <testbench>.spice       the combined deck actually simulated
    <testbench>.log         ngspice log, including the MEAS lines
    sizes.json              sizes the LAST run used
    measurements.json       what the LAST run measured, its units, spec verdict
    plots/<testbench>.png   annotated measurement plots
```

```powershell
asz open example_ota_5t             # the sized circuit in Xschem
asz open example_ota_5t --source    # the original drawing instead
```

When a run misbehaves, read `<testbench>.spice` — the deck that actually ran —
and `<testbench>.log`, which carries the `MEAS` lines the testbench echoed.

> **Full detail: [../results/README.md](../results/README.md)** — what each file
> is, which are overwritten by any run, and what git tracks.

---

## Step 6 — search for sizes

A sizing run is described by a YAML file handed to the loop script, so nothing
about a particular circuit lives in Python:

```yaml
design: cs_amp
objective:
  maximize: gbw_mhz
sweep:
  device_w: [1, 2, 4, 8]
  bias_i:   [10u, 20u, 30u, 50u]
apply:
  device_w: [M1.W]
  bias_i:   [I0.value]     # a bias source is reached like any other instance
```

```powershell
python src/example_sizing_loop.py                         # example_ota_5t
python src/example_plot_best.py

python src/example_sizing_loop.py src/cs_amp_sizing.yaml  # cs_amp
python src/example_plot_best.py src/cs_amp_sizing.yaml
```

`sweep` is the search space; `apply` names the `INSTANCE.PARAM` targets each
variable drives. One variable can drive several instances, which is how a matched
pair stays matched (`input_pair_w: [M1.W, M2.W]`).

The **design targets are not in this file** — they stay with the circuit in
`topologies/<design>/config.yaml`. The loop asks the framework whether each
candidate meets them and keeps the best of those that do.

> A full search is slow — tens of candidates × three testbenches, ~10 min — and
> its output buffers badly through `conda run` when redirected. Run it with
> `python -u` in a terminal rather than as a captured subprocess.

> **Full detail: [../src/README.md](../src/README.md)** — the two scripts, and
> how to write a sizing config.

---

## Where to look next

| Question | Document |
| --- | --- |
| How does the host actually drive ngspice and Xschem? | [framework.md](framework.md) |
| How do I draw a circuit the framework can size? | [../topologies/README.md](../topologies/README.md) |
| How do I draw a measurement setup? | [../testbenches/README.md](../testbenches/README.md) |
| What did a run produce? | [../results/README.md](../results/README.md) |
| How do I write a sizing config? | [../src/README.md](../src/README.md) |
| The environment wrappers | [../src/wrappers/README.md](../src/wrappers/README.md) |
