# Host ↔ Container framework

This project runs Python on the host (a conda environment, `gmid` by default),
while every EDA tool (ngspice, Xschem, the PDKs) lives inside the
**IIC-OSIC-TOOLS** container. The `analog_sizing` package is the bridge.

```mermaid
%%{init: {'theme':'base','themeVariables':{
  'background':'#ffffff','primaryColor':'#ffffff','primaryTextColor':'#000000',
  'primaryBorderColor':'#000000','lineColor':'#000000','textColor':'#000000',
  'clusterBkg':'#ffffff','clusterBorder':'#94a3b8','edgeLabelBackground':'#ffffff',
  'fontSize':'14px'}}}%%
flowchart LR
    subgraph BG[" "]
    direction LR
        subgraph HOST["host — conda env <b>gmid</b>"]
            direction TB
            D["<b>analog_sizing.Design</b>"]
            N["<b>analog_sizing.Ngspice</b>"]
            X["<b>analog_sizing.Xschem</b>"]
            REPO["<b>the repository</b><br/>wherever it is checked out"]
        end

        subgraph CONT["IIC-OSIC-TOOLS container"]
            direction TB
            PDK["<b>$PDK_ROOT/sky130A</b>"]
            NG["<b>ngspice</b>"]
            XS["<b>xschem</b>"]
            MNT["<b>the same files</b><br/>wherever they are mounted"]
        end

        D -- "docker exec" --> NG
        N -- "docker exec" --> NG
        X -- "docker exec" --> XS
        NG -.-> PDK
        XS -.-> PDK
        REPO -- "bind mount — no copying" --> MNT
    end

    classDef host fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    classDef tool fill:#fee2e2,stroke:#b91c1c,stroke-width:1.5px,color:#000000
    classDef files fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000

    class D,N,X host
    class PDK,NG,XS tool
    class REPO,MNT files

    style BG fill:#ffffff,stroke:#ffffff,color:#000000
    style HOST fill:#fafafa,stroke:#94a3b8,stroke-width:1px,color:#000000
    style CONT fill:#fafafa,stroke:#94a3b8,stroke-width:1px,color:#000000
```

Because the repository lives under a directory the container shares, no files
are ever copied: the host writes the netlist, ngspice writes the `.raw` next to
it, and the host reads it straight back.

**Nothing about one machine is baked in.** Where the repository sits, how the
container shares it, and where the PDKs live are all discovered at runtime --
see [Portability](#portability). A fresh clone on a new machine needs no edits.

## The design workflow

Everything the automation does is headless. The GUI is used only by the human,
at the two ends of the flow:

```
  1. draw                     2. automate (no GUI)              3. review
  ---------------------       -------------------------         -------------
  topologies/<name>/          asz / Python:                      Xschem GUI
      <name>.sch               read devices, apply sizes              ^
      <name>.sym               connect topology <-> testbench         |
      config.yaml              netlist, simulate, measure             |
  testbenches/<tb>.sch         check against config.yaml specs   results/<name>/
```

### Topology and testbench are drawn separately

A **topology** (`topologies/<name>/`) is the circuit as it would be handed to
a colleague: its devices, its default sizes, **and its own biasing**. Only the
signal I/O and the supply rails come out as ports. Nothing about how it will
be measured is in it -- no stimulus, no load, no simulator directives.

A **testbench** (`testbenches/<tb>.sch`) is a standard measurement setup that
knows nothing about any particular circuit. It instantiates a generic
placeholder symbol as the device under test, wires the stimuli to it, and
carries the measurement commands.

Neither references the other. The framework binds them at netlist time, which
means one circuit can be measured by every applicable testbench, and one
testbench serves every circuit of that shape.

### How the connector binds them

Netlisting a testbench on its own leaves the DUT socket empty -- Xschem emits a
call to a subcircuit that has no body:

```spice
x1 INP INN net1 VDD 0 OUT dut_amp
.subckt dut_amp INP INN OUTN VDD VSS OUTP
.ends
```

The connector fills that in, using the `interface.ports` map from the topology's
`config.yaml` to line the standard port names up with the circuit's own:

```spice
.subckt dut_amp INP INN OUTN VDD VSS OUTP
XDUT VDD OUTP INP INN VSS example_ota_5t_sized
.ends
.subckt example_ota_5t_sized VDD OUTP INP INN VSS
...
.ends
```

The port *order* comes from the topology's `.sym` file, since that is what
Xschem's `@pinlist` expands to. Because the binding happens on the netlist,
neither drawing has to match the other's pin geometry or naming -- only
`config.yaml` has to say which port is which.

The connector also prepends what neither drawing should hard-code: the `.lib`
line for the configured PDK and corner, a `.param` line built from
`conditions:`, and `.temp`.


### Ports a circuit does not have

One placeholder socket serves every circuit of a kind, so it carries the widest
interface that kind can have -- `dut_amp` has `INP`, `INN`, `OUTP`, `OUTN`,
`VDD`, `VSS`. A circuit that uses only some of them maps the rest to `NC`:

```yaml
ports:
  INP: INP
  INN: NC     # a common-source stage has no inverting input
  OUTP: OUTP
  OUTN: NC    # ... and no inverting output
  VDD: VDD
  VSS: VSS
```

`NC` ports stay ports of the wrapper, so the testbench's own drawing still
decides what happens to them -- typically an Xschem `noconn` on the pin. They
are simply not passed through to the circuit:

```spice
.subckt dut_amp INP INN OUTN VDD VSS OUTP
XDUT VDD OUTP INP VSS cs_amp_sized
.ends
```

`asz devices <design>` lists them under *not wired*. Every port the circuit's
symbol *does* have must still be mapped; leaving one out is an error, because a
silently floating circuit port is a bug rather than a decision.


### Biasing belongs to the circuit

A bias reference is a design decision, not a measurement condition, so it lives
in the topology rather than in the testbench. That has two consequences worth
knowing.

First, **the placeholder socket only ever carries signal I/O and supplies**.
There is no `VB` pin for a testbench to drive, which is what lets a single
`dut_amp` socket serve circuits that bias themselves in completely different
ways -- a resistor string, a diode-connected reference, a current mirror.

Second, **a bias instance is tunable exactly like a device size**. It is an
instance of the topology with a `value` parameter, so the same mechanism reaches
it:

```python
d.set_sizes({"M1": {"W": 24}, "V1": {"value": 0.75}})   # geometry and bias
```
```powershell
asz run cs_amp -s M1.W=2 -s I0.value=30u
```

A sizing loop therefore searches the operating point alongside the geometry,
which is usually where the interesting trade sits — and it means the value drawn
in the `.sch` is only a default that the loop overrides, so a poor default costs
nothing. In the worked example, raising the OTA's tail reference from 0.70 V to
0.80 V trades gain (35.7 dB -> 23.0 dB) for bandwidth (68 MHz -> 125 MHz) and
power (85 uW -> 227 uW).

`asz devices <design>` lists these instances under *bias*. See
[Sizing configs](#sizing-configs) for how a sweep reaches them.

### The measurement contract

A testbench reports whatever it measures as lines in the ngspice log:

```spice
meas ac gbw_hz when vdb(OUT)=0
let gbw_mhz = gbw_hz / 1e6
echo MEAS gbw_mhz $&gbw_mhz
```

The framework harvests every `MEAS <key> <value>` line into a dict and checks it
against `specs:` in the topology's `config.yaml`. Adding a measurement to a
testbench needs no framework change.

The value must already be in the project's default unit for that quantity, and
the key must name that unit -- see [Units](#units).

### Run directory

Every artifact of a design ends up in one place:

```
results/example_ota_5t/
    example_ota_5t_sized.sch      the circuit with the applied sizes  <- open this
    example_ota_5t_sized.sym      its symbol, copied so it opens standalone
    example_ota_5t_sized.spice    the circuit netlisted on its own
    diso_amp_AC.spice             the combined deck actually simulated
    diso_amp_AC.log               ngspice log, including the MEAS lines
    diso_amp_AC.raw               waveforms (the only git-ignored output)
    sizes.json                    sizes applied, and the ones they replaced
    measurements.json             what each testbench reported, its units
                                  and the spec verdict
    plots/diso_amp_AC.png         annotated measurement plots
```

**The input files are never modified.** Sizes are applied to a copy in the run
directory, so your drawings stay exactly as you left them.

### From Python

```python
from analog_sizing import Design

d = Design("example_ota_5t")     # topologies/example_ota_5t/
print(d.describe())              # interface, ports, devices, specs
print(d.testbenches)             # ['diso_amp_AC', 'diso_amp_OP']

for sizes in candidates:         # an optimizer, a sweep, an LLM...
    d.set_sizes(sizes)           # {"M1": {"W": 16, "L": 0.5}, ...}
    m = d.measure()              # {'gain_db': 35.6, 'gbw_mhz': 49.5, ...}
    if d.meets_specs():
        keep(sizes, m)

sized = d.save()                 # results/example_ota_5t/..._sized.sch
pngs  = d.plot()                 # results/example_ota_5t/plots/*.png
```

`set_sizes` always starts from the original drawing and re-applies the
accumulated changes, so a long loop never drifts. `reset_sizes()` goes back to
the drawing; `original_sizes()` and `sizes()` report before and after.

`d.run(tb)` runs one testbench and returns a `TestbenchRun` with its
`measurements` and the raw `SimResult`; `d.build_deck(tb)` stops after writing
the combined deck, which is the thing to look at when a run misbehaves.

`src/run.py` is this whole flow end to end, with a gm/ID sizing script and a
particle swarm in front of it; see [The flow](#the-flow). The design targets
stay with the circuit.

### From the command line

```powershell
asz designs                                  # topologies, flagging incomplete ones
asz devices example_ota_5t                   # interface, ports, devices, specs
asz run example_ota_5t                       # all its testbenches, headless
asz run example_ota_5t -t diso_amp_AC        # just one
asz run example_ota_5t -s M1.W=16 -s M1.L=1  # with sizes applied
asz size example_ota_5t -s M5.W=12           # just write the sized circuit
asz plot example_ota_5t                      # simulate and write plots/
asz open example_ota_5t                      # open the result in the GUI
asz open example_ota_5t --source             # open the original drawing instead
```

`asz open` is the only command that opens a window.

## Units

Every measurement carries its unit **in its own name**, and a testbench echoes
the number already in that unit. The value in the ngspice log, in
`measurements.json`, in a `config.yaml` spec and on a plot axis is therefore the
same number -- nothing is silently rescaled anywhere.

| quantity | unit | key suffix | example key |
| --- | --- | --- | --- |
| gain, CMRR, PSRR | dB | `_db` | `gain_db`, `cmrr_db`, `psrr_db` |
| gain-bandwidth product | MHz | `_mhz` | `gbw_mhz` |
| power | microwatt | `_uw` | `power_uw` |
| voltage noise density | nV/sqrt(Hz) | `_nv_rthz` | `vnoise_nv_rthz` |
| current noise density | pA/sqrt(Hz) | `_pa_rthz` | `inoise_pa_rthz` |

`src/analog_sizing/units.py` is the registry: the symbol to print, the factor to
SI for when a calculation needs it, and the quantity name for a plot axis. Keys
it does not know fall back to a suffix table (`_deg`, `_v`, `_ua`, `_v_per_us`,
...), so a measurement named by the convention gets its unit for free.

```python
from analog_sizing import format_value, axis_label

format_value("gbw_mhz", 104.45)      # '104.5 MHz'
axis_label("vnoise_nv_rthz")         # 'input-referred voltage noise density (nV/sqrt(Hz))'
```

Specs in `config.yaml` are written in the same units, so they read as the design
intent rather than as SI arithmetic:

```yaml
specs:
  gain_db:         {min: 30}     # dB
  gbw_mhz:         {min: 20}     # MHz
  power_uw:        {max: 1000}   # microwatts
  vnoise_nv_rthz:  {max: 400}    # nV/sqrt(Hz) at the testbench's spot frequency
```

## Plots

After a search settles on a design, the measured curves can be turned into
annotated figures:

```powershell
asz plot example_ota_5t       # the sizes the topology currently carries
```
```bash
python src/run.py signoff     # the sizes the search settled on
```

PNGs land in `results/<design>/plots/`, one per analysis that has a plotter.
Each carries measurement cursors and annotates the values the specs are written
against, so a plot and `measurements.json` cannot disagree:

| analysis | plot | cursors and annotations |
| --- | --- | --- |
| `AC` | magnitude and phase vs frequency | unity-gain, DC-gain and zero-margin lines, a cursor at GBW; DC gain, GBW and phase margin labelled |
| `NOISE` | input-referred density, log-log | cursor at the quoted spot frequency, the density there labelled, integrated rms in a corner box |
| `SLEW` | differential input and output vs time | the 10 % and 90 % levels the slew was measured between, the rate labelled |
| `CMRR` / `PSRR` | rejection vs frequency | the common-mode-referred curve solid, the differential-referred one faint and dotted, cursor at the spot frequency |

`src/analog_sizing/plotting.py` holds one plotter per analysis in the `PLOTTERS`
registry, keyed by the analysis suffix of the testbench name (`diso_amp_AC` ->
`AC`). Adding a plot for a new analysis is one function and one registry entry;
an analysis with no plotter is simply skipped.

Styling is [scienceplots](https://github.com/garrettj403/SciencePlots) with
`no-latex`, so no LaTeX installation is needed.

## Drawing content the framework can drive

### A topology

`topologies/<name>/` holds exactly three files: `<name>.sch`, `<name>.sym` and
`config.yaml`. Copy `example_ota_5t/` as a starting point.

* The **schematic** carries the circuit and its biasing. Ports are
  `devices/ipin.sym`, `devices/opin.sym` and `devices/iopin.sym`; use exactly
  one port symbol per net and plain `lab_pin` labels elsewhere on the same net.
* **Only signal I/O and supply rails are ports.** A bias voltage or current is
  part of the circuit, so it goes *inside* as an ordinary `vsource`/`isource`
  instance -- not a port for the testbench to drive. The 5T OTA holds its tail
  reference `V1` this way; the common-source stage holds its load current `I0`.
* What still stays out: the supply source, the input stimulus, the load
  capacitance, the `.lib` line and any `code_shown` block. Those belong to the
  testbench, which is why one circuit can be measured by several of them.
* Devices must be sky130 symbols with `W` and `L` attributes and stable instance
  names (`M1`, `M2`, ...) -- those names are the keys a sizing script uses.
  Anything carrying both `W` and `L` is picked up as sizable.
* The **symbol** is the port list testbenches connect to. The order pins appear
  in the file is the subcircuit port order.
* `config.yaml` declares the interface, the port map, conditions and specs. The
  example's is commented throughout. Map any standard testbench port the
  circuit does not have to `NC`.

### A testbench

* Instantiate the placeholder symbol for the kind of block being measured
  (`dut_amp.sym`) and wire the stimuli to its standard ports.
* Refer to operating conditions as parameters (`'VDD_V'`, `'CL_F'`), never
  literals -- the framework supplies them from `config.yaml`.
* Do not add a `.lib` line; the framework emits it.
* End the `.control` block with `write` then `quit 0`, and echo one
  `MEAS <key> <value>` line per measurement.
* Name it `<in><out>_<kind>_<analysis>.sch`, e.g. `diso_amp_AC.sch`; a
  topology's `interface` and `analyses` select it.

## The flow

`src/run.py` sizes a circuit from its drawing, in four stages.

```powershell
python src/run.py status      # 1. what this run is for, and where it has got to
python src/run.py sizing      # 2. write the gm/ID script, refine it against SPICE
python src/run.py optimize    # 3. search it with a particle swarm -- no simulation
python src/run.py signoff     # 4. simulate the winner for real
python src/run.py all         # 2, 3 and 4 in order
```

### Where knowledge lives

The flow works on any circuit because nothing circuit-specific is written into
it. Three files each own one kind of knowledge, and none duplicates another:

| | says | example |
| --- | --- | --- |
| `src/config.yaml` | which circuit, how hard to search | 20 particles, 60 iterations |
| `topologies/<design>/config.yaml` | what the circuit **is** | `W_1` drives `MP1.W, MP2.W, MP3.W, MP4.W` |
| the generated sizing script | what the **method** is | `gm_ID_1` is a variable over 14 .. 24 S/A |

Adding a second circuit therefore means drawing it and writing its
`config.yaml`. `src/config.yaml` changes by one line, and nothing under
`src/optimizer/` changes at all.

### The `sizing:` block

A circuit an automated flow sizes carries one more section in its `config.yaml`,
which the framework passes through without interpreting:

```yaml
sizing:
  apply:
    W_1: [MP1.W, MP2.W, MP3.W, MP4.W]     # a matched set moves together
    L_1: [MP1.L, MP2.L, MP3.L, MP4.L]
    W_8: [MP13.W, MP9.W*0.5, MP10.W*0.5]  # half the current, half the width
    V_B1: [V1.value]                      # a bias source is reached the same way
  min_width_um: 0.42
  max_width_um: 1010
```

Targets are `INSTANCE.PARAM`, optionally scaled by `*factor`. Two things follow
from naming them this way:

* One variable can drive several instances, which is how a matched pair stays
  matched.
* **A bias source is reached exactly like a device dimension**, because it is
  just another instance with a parameter. The value in the `.sch` is only a
  starting point.

This is the only place that knows `MP1..MP4` are one device group. Active area
follows from the same map -- the scale factors on each width sum to the device
count -- so the area formula is derived rather than restated.

The width limits are the window the PDK model cards are binned over. Below the
minimum the device is not manufacturable; above the maximum there is no model
bin at all and ngspice stops with *could not find a valid modelname*.

### 2. Size

Claude Code reads the circuit's netlist and its specifications and derives a
gm/ID sizing script for it. The framework applies the sizes that script produces
to the real schematic, runs every testbench, and hands back the signed
difference between predicted and measured so the next attempt can correct the
*model*. It repeats until they agree inside the tolerance in `src/config.yaml`.

```
generate ->  size a few design points  ->  simulate them  ->  compare
    ^                                                            |
    +------------------ what the difference was -----------------+
```

Nothing is translated from an existing script. `src/gmid_scripts/` holds
`INSTRUCTIONS.md` -- the standing brief, the contract, the PyGMID reference and
the rules for reading a disagreement -- and the scripts beside it are the loop's
output.

The generated module must define `VARIABLES` and `size(params)`, and may define
`feasible_region(specs, conditions)`. `size()` returns sizes in microns and
volts and a prediction for every specification, already in the unit its key
names, and **never raises**: a bad design point is `feasible=False` with a
reason, not an exception. `src/sizing_script.py` checks all of that.

Each attempt leaves `results/<design>/flow/gmid_attempt_NN.md`: every probe
point, the sizes it produced, and predicted against simulated per specification,
with the worst disagreement in units of its tolerance.

### 3. Search

A mixed discrete/continuous particle swarm minimises the objective over that
script. **No simulation runs here** -- a lookup-table verdict costs a
millisecond instead of a minute, which is what stage 2 bought.

A particle is a float vector, one slot per design variable; a discrete slot
holds an index into that variable's allowed values. Continuous slots get the
classical velocity update; discrete ones are drawn from a distribution learned
from the better half of the swarm, because the distance from L = 0.19 to
L = 0.20 is not the distance from L = 2 to L = 3.

Candidates carry a **violation**: how far outside its bound each missed
specification sits, as a fraction of that bound. Ranking is three tiers --
feasible by objective, sized-but-missing by violation, unsizable last -- so the
swarm can start anywhere and walk towards the feasible region rather than
needing a feasible population to exist before it begins.

Claude Code steers it: explore or exploit, scatter part of the swarm, narrow or
re-widen the space, with a reason that lands in the log. Every suggestion is
clamped against `pso.strategy` before it is applied, so a bad one costs an
iteration rather than the run, and a built-in heuristic decides on the same
evidence when no agent is reachable.

The result is `results/<design>/best_sizes.json`. It is deliberately separate
from `sizes.json`, which describes whatever ran last and which any `asz run`
overwrites.

### 4. Sign off

The optimised sizes go back into the schematic and through every testbench.
Prediction and measurement sit side by side in
`results/<design>/flow/signoff_results.md`; the simulated column is the one that
counts. A specification the circuit misses once simulated is reported as the
next refinement's input, not swallowed.

### Talking to Claude Code

Stages 2 and 3 need an agent. Both go through `src/agent.py`, which writes a
self-contained brief and reads back one artifact:

| `agent.backend` | what it does |
| --- | --- |
| `cli` | runs `claude -p` as a subprocess; fully automatic |
| `manual` | writes the brief to `results/<design>/agent/` and stops, naming the file to answer |
| `auto` | `cli` if the command resolves, `manual` otherwise (the default) |
| `off` | never ask; stage 3 falls back to its rules, stage 2 cannot run |

`manual` is the mode that works when you are *inside* Claude Code already: read
the brief, write the reply, re-run the stage and it resumes from persisted state
in `results/<design>/flow/gmid_state.json`. Every brief and reply stays on disk,
so a run is reconstructable afterwards.

The *design targets* stay with the circuit in `topologies/<design>/config.yaml`;
every stage asks the framework whether a candidate meets them.

## Setup

Windows:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup_env.ps1
```

Linux / macOS:

```bash
./scripts/setup_env.sh
```

Either one installs the package editable into the `gmid` conda environment and
runs `asz doctor`. After that, activate the env (`conda activate gmid`) and use
`asz` directly, or use the wrappers `scripts\asz.ps1` / `scripts/asz.sh`, which
do the `conda run` for you.

## CLI reference

| Command | What it does |
| --- | --- |
| `asz status` | container state, mount mapping, tool locations |
| `asz doctor` | end-to-end checks: docker, mount, ngspice, Xschem, PDK files |
| `asz up` / `asz down` | start / stop the container (creating it if needed) |
| `asz shell` | interactive shell inside the container, at the repo root |
| `asz exec -- <cmd>` | run any command in the container |
| `asz designs` | list the topologies in the input directory |
| `asz devices <design>` | show a topology: interface, ports, devices, specs |
| `asz size <design> -s M1.W=12` | apply sizes, write the sized circuit |
| `asz run <design> [-s ...] [-t tb]` | connect to its testbenches and simulate |
| `asz plot <design>` | simulate and write annotated measurement plots |
| `asz open <design>` | open the sized circuit in the GUI |
| `asz ngspice <netlist>` | batch simulation of a raw `.spice` file |
| `asz netlist <sch>` | headless Xschem netlisting of any schematic |
| `asz xschem [sch]` | open the Xschem GUI on any path |
| `asz raw <file.raw>` | list the plots and variables in a raw file |

## Lower-level Python API

```python
from analog_sizing import Ngspice, Xschem, Schematic, Container, symbol_pins

sim = Ngspice()
res = sim.run("path/to/a/testbench.spice")            # any netlist file
vg  = res["v(v-sweep)"]                               # numpy array
gm  = res["@m.xm1.msky130_fd_pr__nfet_01v8[gm]"]
res = sim.run_source(netlist_text, name="iter_017")   # generated netlist

sch = Schematic("topologies/example_ota_5t/example_ota_5t.sch")   # read/write
sch.set_sizes({"M1": {"W": 12, "L": 0.5}})
sch.save("results/scratch/example_ota_5t_sized.sch")

xs = Xschem()
xs.netlist("testbenches/diso_amp_AC.sch", outdir="results/scratch")   # headless
xs.open("topologies/example_ota_5t/example_ota_5t.sch")               # GUI

symbol_pins("topologies/example_ota_5t/example_ota_5t.sym")   # port order
Container().run(["magic", "-dnull", "-noconsole", "-T", "sky130A"])
```

`SimResult` holds every plot in the raw file. `res.plot` is the last one,
`res.by_name("AC")` picks one by name, `res.to_dict()` gives
`{variable: ndarray}`. Complex analyses (`ac`, `sp`) come back as `complex128`.

`Schematic` edits are surgical: only the values you change are replaced, and an
untouched file round-trips byte for byte, so the result is a schematic Xschem
opens without complaint.

Paths passed to any of these may be relative to the repo root or absolute host
paths; translation into the container's view of them is automatic, whatever the
mount happens to be on this machine. A path *outside* the shared directory
raises `ContainerError` naming the mounts it found, rather than failing inside
the container.

## Portability

The repository is meant to be cloned onto any machine that runs Docker and
IIC-OSIC-TOOLS. Three things differ per machine, and all three are resolved
automatically:

| What | How it is found |
| --- | --- |
| Where the repository is | `$ANALOG_SIZING_ROOT` if set; otherwise the installed package's own location, or an upward search for `config.toml` |
| How the container shares it | `docker inspect` lists the container's bind mounts; the one **containing the repository** is used, whatever its destination is called (`/foss/designs`, `/work`, anything) |
| Where the PDKs are | the container's own `$PDK_ROOT` |

`asz status` prints all three, so it is the first thing to run on a new machine:

```
container      : iic-osic-tools_xserver [running]
host mount     : D:\ic\work  ->  /work/designs
repo (host)    : D:\ic\work\llm-analog-sizing
repo (in cont.): /work/designs/llm-analog-sizing
pdk            : sky130A at /foss/pdks
```

If the named container does not exist yet, the framework creates one that mounts
**the repository root** at `/foss/designs`, plus whatever display plumbing the
host supports (WSLg on Windows, the X socket on Linux, XQuartz on macOS). If
that plumbing is unavailable it retries headless -- the automation does not need
a display, only `asz open` does.

Netlists refer to the models as `$PDK_ROOT/sky130A/...`, which ngspice expands
and Xschem passes through untouched, so the example schematic and the
testbenches are not tied to one image layout either.

### Overriding per machine

`config.toml` is committed and must stay machine-neutral. For anything specific
to one computer use either of:

* **`config.local.toml`** next to it -- same schema, git-ignored, merged on top;
* **environment variables** -- `ANALOG_SIZING_ROOT`, `ANALOG_SIZING_CONTAINER`,
  `ANALOG_SIZING_IMAGE`, `ANALOG_SIZING_HOST_MOUNT`,
  `ANALOG_SIZING_CONTAINER_MOUNT`, `ANALOG_SIZING_PDK_ROOT`,
  `ANALOG_SIZING_PDK`, `ANALOG_SIZING_INPUT_DIR`,
  `ANALOG_SIZING_TESTBENCH_DIR`, `ANALOG_SIZING_OUTPUT_DIR`
  (highest priority -- handy for CI, or for driving two containers side by side).

A `config.local.toml` on a machine whose container is named differently:

```toml
[docker]
container = "my-osic-tools"
```

If the repository is checked out *outside* every directory the container shares,
`asz status` says so and lists the mounts it found. Either restart the container
with a mount covering the checkout, or pin it:

```toml
[docker]
host_mount = "/home/me/ic"
container_mount = "/foss/designs"
```

## Configuration reference

`config.toml` at the repo root, overlaid by `config.local.toml`, overlaid by the
environment:

```toml
[docker]
container = "iic-osic-tools_xserver"
image = "hpretl/iic-osic-tools:latest"
host_mount = ""                             # empty = discover from the container
container_mount = ""                        # empty = discover from the container
autostart = true
default_container_mount = "/foss/designs"   # only when creating a container

[pdk]
name = "sky130A"
root = ""                                   # empty = the container's $PDK_ROOT
fallback_root = "/foss/pdks"
model_library = "combined/sky130.lib.spice" # the connector's .lib line

[tools]
path = "/foss/tools/bin:/foss/tools/sak"

[sim]
workdir = "results"         # fallback for raw-netlist runs (asz ngspice <file>)

[workflow]
input_dir     = "topologies"   # one folder per circuit
testbench_dir = "testbenches"  # standard measurement setups
output_dir    = "results"      # where run directories are created
sized_suffix  = "_sized"
library_paths = []             # extra symbol/sub-schematic directories
read_only_dirs = ["lookup_tables"]
```

## Writing sky130 netlists

* Include the models with the **combined** library, not the ngspice-only one:

  ```spice
  .lib $PDK_ROOT/sky130A/libs.tech/combined/sky130.lib.spice tt
  ```

  ngspice expands `$PDK_ROOT`, so a netlist is not tied to one image layout;
  Xschem passes the line through verbatim when netlisting.

  `libs.tech/ngspice/sky130.lib.spice` fails to parse in ngspice 47 ("Undefined
  parameter [l]").

* **Do not name a top-level `.param` `LN`.** It collides with names inside the
  sky130 model cards and the whole deck fails with `Undefined parameter
  [swx_nrds]`. `LEN`, `LP`, `L_N` are all fine.

* A bare `write` saves only the *current* plot. To keep the operating point
  as well as an AC sweep, write after each analysis:

  ```spice
  .control
    save all
    op
    write
    set appendwrite
    ac dec 20 1 1G
    write
    quit 0
  .endc
  ```

* `.option savecurrents` makes `save all` request device-current vectors that do
  not exist in an AC analysis, and `write` then aborts with *"no writable vector
  found"*. Leave it out unless you need it in a DC-only deck.

* Operating-point quantities are saved per instance, e.g.
  `save @m.xm1.msky130_fd_pr__nfet_01v8[gm]`. The inner name is
  `m<model name>` for a device instantiated as `XM1`.

The container's `~/.spiceinit` already sets `ngbehavior=hsa` and
`ng_nomodcheck`, which sky130 requires — nothing to do on your side.

## Layout

```
config.toml                       framework configuration
pyproject.toml                    installable package (editable into "gmid")
scripts/                          convenience wrappers around the CLI
src/analog_sizing/
    config.py                     settings, discovery, read-only path guard
    container.py                  docker lifecycle, path translation, exec
    schematic.py                  Xschem .sch reader/writer
    connector.py                  binds a topology to a testbench
    workflow.py                   Design: topology in, sized topology out
    units.py                      the project's default units
    plotting.py                   annotated measurement plots
    ngspice.py                    batch runs -> SimResult
    rawfile.py                    ngspice .raw reader
    xschem.py                     headless netlisting + GUI launch
    cli.py                        the `asz` command
src/run.py                        the four-stage flow
src/config.yaml                   which circuit, and how hard to search
src/settings.py                   loads that, plus the circuit it names
src/agent.py                      the bridge to Claude Code
src/sizing_script.py              loads a generated script, checks its contract
src/gmid_generation.py            stage 2: generate, simulate, compare, refine
src/gmid_scripts/INSTRUCTIONS.md  the standing brief for writing one
src/optimizer/                    stage 3: swarm, evaluator, search strategy
topologies/<name>/                user content: one circuit (.sch, .sym, config.yaml)
testbenches/                      user content: standard measurement setups
results/<design>/                 generated outputs incl. the sized circuit
results/<design>/plots/           annotated measurement plots
lookup_tables/                    READ-ONLY curated sweep data
docs/                             documentation
```

### What is tracked, and what is not

Outputs **are** committed: sized circuits, decks, logs, `sizes.json` and
`measurements.json` under `results/`, so a sizing result can be reviewed,
diffed and shared. The only generated files git ignores are `.raw`
waveforms — large, and regenerable by re-running.

### Read-only directories

`lookup_tables/` holds curated sweep data and is treated as **input only**. Every
write the framework performs goes through `Config.check_writable()`, which
refuses any path inside a read-only directory, so a mis-set output directory
cannot clobber it:

```python
>>> Ngspice().run("tb.spice", rawfile="lookup_tables/x.raw")
ReadOnlyPathError: refusing to write inside the read-only directory .../lookup_tables
```

The list is `workflow.read_only_dirs` in `config.toml`.

### Examples

Exactly one example flow ships with the repository, tagged with an `example_`
prefix so it is obvious what is a demonstration and what is real work:

* `topologies/example_ota_5t/` — the input circuit, symbol and config.yaml
  (a 5-transistor OTA);
* `testbenches/diso_amp_AC.sch`, `diso_amp_OP.sch` and `diso_amp_NOISE.sch` —
  the measurement setups its `config.yaml` selects;
* `src/run.py` — the flow that sizes it, driven by `src/config.yaml`.

`topologies/fdda/` is the worked example of the automated flow: a fully
differential difference amplifier with its common-mode feedback loop, six
`dido_fdda_*` testbenches, and the `sizing:` block that binds a design
variable to the instances it drives.
