# Topologies

**User content only.** One folder per circuit, drawn by you in the Xschem GUI.
The framework reads these files and never writes to them.

```
topologies/<name>/
    <name>.sch      the circuit alone
    <name>.sym      its symbol
    config.yaml     what it is, and what it must achieve
```

### `<name>.sch` — the circuit

Devices, wiring, default device parameters, **and the circuit's own biasing**.

**Only signal I/O and supply rails become ports.** A bias voltage or current is
part of the circuit, so draw it inside as an ordinary `vsource`/`isource` rather
than exposing a pin for the testbench to drive. `example_ota_5t` holds its tail
reference `V1` this way; `cs_amp` holds its load current `I0`. Those instances
are tunable just like device sizes, so a sizing loop can search the operating
point along with the geometry.

What stays out: the supply source, the input stimulus, the load, the `.lib`
line and any `.control` block. Those belong to the testbenches, so the same
circuit can be measured by any of them.

* Ports are `devices/ipin.sym`, `devices/opin.sym` and `devices/iopin.sym` —
  signals in, signals out, and supply rails. Use exactly one port symbol per
  net; plain `lab_pin` labels elsewhere on the same net.
* Devices need stable instance names (`M1`, `M2`, …). Those names are the keys a
  sizing script uses, so renaming one in the GUI renames it in the script.
* Anything carrying both `W` and `L` is picked up as sizable.

### `<name>.sym` — the symbol

The port list testbenches connect to. **The order the pins appear in this file
is the subcircuit port order**, which is why the framework reads it rather than
guessing. Draw it in Xschem (*Symbol → Make symbol from schematic* gives you a
starting point).

### `config.yaml` — the design data

Everything the framework needs to know about the circuit that is not in the
drawing. Six sections, of which the last is only needed if an automated flow is
going to size it.

`example_ota_5t/config.yaml` is commented throughout and is the shortest
complete example; `fdda/config.yaml` exercises every section.

#### `name:` and `description:`

```yaml
name: fdda
description: >
  Fully differential difference amplifier with its common-mode feedback loop.
  Two PMOS input pairs share one folded-cascode output stage; the CMFB half
  senses (V_OP+V_ON)/2 against an internal reference.
```

`name` should match the folder. **`description` is worth writing properly**: it
is the first thing the sizing model reads about the circuit, and a description
that names the stages and what each does gives a far better first attempt than
one that says "an amplifier".

#### `interface:` — which testbenches apply, and how they connect

```yaml
interface:
  input: differential        # single_ended | differential
  output: single_ended       # single_ended | differential
  kind: amp                  # what sort of block this is
  dut_symbol: dut_amp        # the socket those testbenches instantiate
  ports:
    INP: INP
    INN: INN
    OUTP: OUTP
    OUTN: NC
    VDD: VDD
    VSS: VSS
```

`input` and `output` give a two-letter code each — `si`/`di` and `so`/`do` — and
with `kind` and the analysis they name a testbench file:
`<in><out>_<kind>_<analysis>.sch`. Differential in, single-ended out, kind
`amp`, analysis `AC` selects `diso_amp_AC.sch`. Nothing else in either file has
to agree; this is the whole binding.

`ports` maps **the standard testbench port name** (left) to **the port name on
your symbol** (right). Rules:

* Every port your `.sym` declares must appear on the right somewhere. A port the
  map does not mention is an error, not a silent omission.
* A socket carries the widest interface of its kind, so map any standard port
  your circuit does not have to **`NC`**. A common-source stage has no `INN` or
  `OUTN`. `NC` ports stay ports of the wrapper — the testbench ties them off
  with a `noconn` — but are not passed to your circuit.
* Two standard ports may not map onto the same port of yours.

`dut_symbol` picks the socket. Use the one that matches `kind`: `dut_amp` has
two input pins, `dut_fdda` has four. If your block needs a socket that does not
exist, it needs a new `kind` and a new socket symbol — widening an existing one
would break every design already using it.

`asz devices <design>` prints the resolved interface and lists the `NC` ports
under *not wired*.

#### `analyses:` — what to measure

```yaml
analyses:
  - AC
  - OP
  - NOISE
```

Each entry names one testbench through the pattern above. Listing an analysis
with no matching file is an error naming the ones that do exist.

#### `conditions:` — the operating point to measure at

```yaml
conditions:
  VDD_V: 1.8      # supply voltage
  VCM_V: 0.9      # input common-mode level
  CL_F: 2p        # load capacitance
  temp: 27        # simulation temperature, degrees C
  corner: tt      # sky130 model corner
```

These are emitted as a `.param` line, so a testbench refers to them by name —
`'VDD_V'`, `'CL_F'` — and never as a literal. That is what lets one testbench
serve every circuit. `temp` becomes `.temp` and `corner` selects the model
library; neither reaches the deck as a parameter.

Avoid bare one- and two-letter names: a top-level `.param` called `LN` collides
with the sky130 model cards and the deck dies somewhere unrelated.

A constant that describes **the measurement** rather than the design — the spot
frequency a noise density is quoted at — belongs in the testbench's own
`.control` block, not here.

#### `specs:` — what the circuit has to achieve

```yaml
specs:
  gain_db:         {min: 30}
  gbw_mhz:         {min: 20}
  pm_deg:          {min: 60}
  power_uw:        {max: 1000}
  vnoise_nv_rthz:  {max: 400}
  vout_v:          {min: 0.4, max: 1.4}
```

Each key is a measurement a testbench echoes as `MEAS <key> <value>`, with
`min`, `max`, or both. A spec whose key no testbench reports is skipped, not an
error — which is how a spec the search computes but nothing measures, like
`area_um2`, can still live here.

Two rules matter:

**The value is already in the project's default unit, and the key says which.**
`gbw_mhz` is in MHz, `power_uw` in microwatts, `vnoise_nv_rthz` in nV/√Hz.
Nothing rescales anything, anywhere — the ngspice log, `measurements.json`, this
file and the plot axis all show the same number. See
[../docs/framework.md](../docs/framework.md#units) for the table.

**Bound the operating point.** A spec that can pass for the wrong reason is
worse than one that fails. `cs_amp` passed everything for a while with its
output node driven past the supply, because nothing checked where the bias point
actually sat; the `vout_v` limits above are what fixed it. Any circuit whose
bias can run away wants a `vout_v`, `vout_cm_v` or equivalent bound.

#### `sizing:` — how a design variable reaches the schematic

Only needed if `src/run.py` is going to size the circuit. The framework carries
this through without interpreting it.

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

Each entry is `INSTANCE.PARAM`, optionally scaled by `*factor`. Three things
follow:

* **One variable can drive several instances**, which is how a matched pair stays
  matched. This is the only place that knows `MP1..MP4` are one device group.
* **A scale factor keeps a ratio.** A device carrying half the current of its
  reference is drawn half as wide, and stays that way however the search moves.
* **A bias source is reached exactly like a dimension**, because it is just
  another instance with a parameter. The value drawn in the `.sch` is only a
  default; the search tunes the operating point along with the geometry.

**Active area is derived from this map** — for each `W_n`/`L_n` pair the scale
factors sum to the device count — so no area formula is written anywhere, and a
group that gains a device gets counted without anyone editing anything.

The width limits are the window the PDK model cards are binned over, not
preferences. Below the minimum the device is not manufacturable; above the
maximum there is no model bin and ngspice stops with *could not find a valid
modelname*, so a sizing method that asks for one has produced no circuit to
measure at all.

Variable names are yours to choose — the generated sizing script must return
exactly these keys, and it is told what they are. Widths and lengths are in
microns, voltages in volts.

#### Checking it

```powershell
asz devices <design>        # the resolved interface, ports, devices, bias, specs
asz run <design>            # does it actually simulate at its drawn sizes?
python src/run.py status    # does the flow understand it?
```

Do all three before starting a sizing run. A circuit that does not simulate at
its drawn sizes will not be rescued by an optimiser.

## Working with them

```powershell
asz designs                    # list topologies, flagging incomplete ones
asz devices example_ota_5t     # interface, ports, devices, specs
asz run example_ota_5t         # connect to its testbenches and simulate
```

`example_ota_5t/` is the single worked example shipped with the repo — a
5-transistor OTA. Files and folders named `example_*` are demonstrations; copy
one as the starting point for a real design.

| folder | what it is |
| --- | --- |
| `example_ota_5t/` | 5-transistor OTA — the worked example |
| `cs_amp/` | common-source stage, single-ended in and out |
| `fdda/` | fully differential difference amplifier with its CMFB loop |

`fdda/config.yaml` is the worked example of every section above, including
the `sizing:` block; `example_ota_5t/config.yaml` is the shortest complete
one.

Sized copies are written to `results/<name>/`, never here.

Running a sizing job: [../docs/optimizer-guide.md](../docs/optimizer-guide.md).
Framework details: [../docs/framework.md](../docs/framework.md).
