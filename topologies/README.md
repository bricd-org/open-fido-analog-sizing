# Topologies

**User content only.** One folder per circuit, drawn by you in the Xschem GUI.
The framework reads these files and never writes to them — sized copies go to
`results/<name>/`.

```
topologies/<name>/
    <name>.sch      the circuit alone
    <name>.sym      its symbol — the port list, in port order
    config.yaml     what it is, and what it must achieve
```

All three must be present and share the folder's name, or `asz designs` flags
the topology as incomplete. Copy `example_ota_5t/` as a starting point.

---

## `<name>.sch` — the circuit

Devices, wiring, default device parameters, **and the circuit's own biasing**.
Nothing about how the circuit will be measured belongs here.

### What goes in

* **Devices** — sky130 symbols carrying `W` and `L` attributes. Anything with
  both is picked up as sizable.
* **Stable instance names** (`M1`, `M2`, …). These names are the keys every
  sizing script uses, so renaming one in the GUI renames it in the script.
* **The biasing.** See below.
* **Default sizes.** They are only defaults; a sizing loop overrides them, so a
  poor starting value costs nothing.

### What stays out

The supply source, the input stimulus, the load capacitance, the `.lib` line and
any `.control` / `code_shown` block. Those belong to the testbench — which is
exactly why one circuit can be measured by several of them. See
[../testbenches/README.md](../testbenches/README.md).

### Ports are signal I/O and supply rails only

Use `devices/ipin.sym`, `devices/opin.sym` and `devices/iopin.sym` — signals in,
signals out, and supply rails. Use **exactly one port symbol per net**; put plain
`lab_pin` labels elsewhere on the same net.

**A bias voltage or current is not a port.** It is part of the circuit, so draw
it inside as an ordinary `vsource` / `isource` instance rather than exposing a
pin for the testbench to drive. `example_ota_5t` holds its tail reference `V1`
this way; `cs_amp` holds its load current `I0`.

Two things follow:

* The placeholder socket a testbench uses never needs a `VB` pin, which is what
  lets one `dut_amp` socket serve circuits that bias themselves in completely
  different ways — a resistor string, a diode-connected reference, a mirror.
* **A bias instance is tunable exactly like a device size**, because it is just
  an instance with a `value` parameter:

  ```powershell
  asz run cs_amp -s M1.W=2 -s I0.value=30u
  ```
  ```python
  d.set_sizes({"M1": {"W": 24}, "V1": {"value": 0.75}})   # geometry and bias
  ```

  A search therefore sweeps the operating point alongside the geometry, which is
  usually where the interesting trade sits. On the worked example, raising the
  OTA's tail reference from 0.70 V to 0.80 V trades gain (35.7 → 23.0 dB) for
  bandwidth (68 → 125 MHz) and power (85 → 227 µW).

`asz devices <design>` lists sizable devices under *devices* and bias sources
under *bias*.

### Connectivity is geometric

A wire endpoint must land exactly on a pin. Split wires at T-junctions so every
endpoint coincides — a wire that merely crosses a pin is not connected to it.

---

## `<name>.sym` — the symbol

The port list testbenches connect to. **The order the pins appear in this file is
the subcircuit port order**, because that is what Xschem's `@pinlist` expands to,
which is why the framework reads the file rather than guessing.

Draw it in Xschem (*Symbol → Make symbol from schematic* gives a starting point).
Two file-format facts matter:

* Symbol attributes (`type=subcircuit`, `format=`, `template=`) go in the
  **`K {}`** block, not `G {}`. Put them in `G {}` and the symbol silently
  netlists to nothing.
* The `B 5 ... {name=X dir=...}` lines, **in file order**, are the port order.

```
K {type=subcircuit
format="@name @pinlist @symname"
template="name=x1"
}
...
B 5 -122.5 -22.5 -117.5 -17.5 {name=INP dir=in}
B 5 -122.5   7.5 -117.5  12.5 {name=INN dir=in}
```

`asz devices <design>` prints the port order it read, which is the quickest way
to confirm the symbol says what you think it says.

---

## `config.yaml` — the design data

This file is the *entire* connection between a circuit and the standard
testbenches. Neither drawing references the other; `config.yaml` says which port
is which, under what conditions to simulate, and what the result has to achieve.

`example_ota_5t/config.yaml` is commented throughout. The keys in full:

### `name`

The design name. Matches the folder and the `.sch` / `.sym` basenames.

### `description` *(optional)*

Free text, shown by `asz devices`.

### `interface` — which testbenches apply, and how they attach

```yaml
interface:
  input: differential        # or single_ended
  output: single_ended       # or differential
  kind: amp
  dut_symbol: dut_amp
  ports:
    INP: INP
    INN: INN
    OUTP: OUTP
    OUTN: NC
    VDD: VDD
    VSS: VSS
```

| Key | Meaning |
| --- | --- |
| `input` / `output` | `single_ended` → `si`/`so`, `differential` → `di`/`do`. Together they give the testbench file-name prefix — here `diso`. |
| `kind` | the block kind, e.g. `amp`. Completes the name: `diso_amp_<analysis>.sch`. |
| `dut_symbol` | the generic placeholder those testbenches instantiate as the DUT. |
| `ports` | **standard testbench port → the port name on this circuit's own symbol.** |

**Map every port your symbol has.** Leaving one out is an error, not a default —
a silently floating circuit port is a bug rather than a decision.

**Map the ports your circuit does not have to `NC`.** One placeholder socket
serves every circuit of a kind, so it carries the widest interface that kind can
have: `dut_amp` has `INP`, `INN`, `OUTP`, `OUTN`, `VDD`, `VSS`. A common-source
stage has no inverting input or output, so:

```yaml
    INN: NC     # no inverting input
    OUTN: NC    # ... and no inverting output
```

`NC` ports stay ports of the *wrapper*, so the testbench's own drawing still
decides what happens to them — typically an Xschem `noconn` on the pin. They are
simply not passed through to the circuit. `asz devices <design>` lists them
under *not wired*.

### `analyses` — which measurements to run

```yaml
analyses:
  - AC
  - OP
  - NOISE
```

Each entry selects `testbenches/<prefix>_<kind>_<analysis>.sch` — here
`diso_amp_AC`, `diso_amp_OP` and `diso_amp_NOISE`. Naming an analysis with no
matching testbench file raises `DesignError`, listing the testbenches that do
exist.

### `conditions` — the operating conditions

```yaml
conditions:
  VDD_V: 1.8      # supply voltage
  VCM_V: 0.9      # input common-mode level
  CL_F: 1p        # load capacitance
  temp: 27        # simulation temperature, degrees C
  corner: tt      # sky130 model corner
```

These are emitted as a `.param` line ahead of the deck, so a testbench refers to
them **by name** — `'VDD_V'`, `'CL_F'` — and never as literals. `temp` becomes
`.temp` and `corner` selects the model corner on the `.lib` line.

> **Never use a bare one- or two-letter name such as `LN`.** It collides with
> parameters inside the sky130 model cards and the whole deck dies with
> `Undefined parameter [swx_nrds]`.

Constants that describe *the measurement itself* rather than the design — the
spot frequency a noise density is quoted at, for instance — do **not** belong
here. They live in the testbench's own `.control` block.

### `specs` — the design targets

```yaml
specs:
  gain_db:         {min: 30}     # dB
  gbw_mhz:         {min: 20}     # MHz
  pm_deg:          {min: 60}     # degrees
  power_uw:        {max: 1000}   # microwatts
  vnoise_nv_rthz:  {max: 400}    # nV/sqrt(Hz) at the testbench's spot frequency
```

Each key is a measurement key a testbench reports, with `min`, `max`, or both.
The value is **already in the project's default unit for that quantity, and the
key names that unit** — nothing is rescaled anywhere, so a spec reads as the
design intent rather than as SI arithmetic. See the unit table in
[../docs/framework.md](../docs/framework.md#units).

> **A spec nothing measures is silently skipped.** `check_specs()` only compares
> the keys that actually came back, so a spec key no selected testbench reports
> — a typo, or an analysis left out of `analyses:` — is not an error and never
> fails. Check the verdict table `asz run` prints: every spec you wrote should
> appear in it.

> **Bound the operating point when a circuit can run away.** A spec that can pass
> for the wrong reason is worse than one that fails: an operating point outside
> the rails passed everything until `vout_v` bounds were added to `cs_amp`.
>
> ```yaml
>   vout_v:                # with an ideal current-source load a bad bias simply
>     min: 0.4             # runs the output node past VDD -- and every AC and
>     max: 1.4             # noise number then looks fine
> ```

### `vars` — the knobs a search may turn *(optional)*

```yaml
vars:
  l1:     [M1.L]        # one variable may drive several targets,
  gmid1:  [M1.gmid]     # so a matched pair moves together
```

Each entry names a variable and the `INSTANCE.PARAM` targets it drives — the
same form the sizing configs' `apply` maps use, so a variable reaches a device
dimension (`M1.W`), a bias source (`I0.value`) and a gm/ID knob (`M1.gmid`)
alike. What the `.sch` carries is only the starting point.

`TopologyConfig.vars` parses these into `Target(instance, parameter)` pairs and
validates them at load: a target that is not `INSTANCE.PARAM`, or a variable
with an empty target list, is an error naming the file and the variable.
`vars_driving("gmid")` returns `{instance: variable}` for every var that turns a
given parameter, matched case-insensitively — that is how
[../gmid_scripts/README.md](../gmid_scripts/README.md) works out which
transistors a gm/ID screen applies to, and what to call the ranges it hands
back.

`gmid` is not a real Xschem instance attribute; it is a knob a sizing flow
resolves into `W` before anything is netlisted.

---

## Working with them

```powershell
asz designs                    # list topologies, flagging incomplete ones
asz devices example_ota_5t     # interface, ports, devices, bias, specs
asz run example_ota_5t         # connect to its testbenches and simulate
asz plot example_ota_5t        # simulate and write annotated plots
asz open example_ota_5t        # look at the sized circuit in Xschem
```

`example_ota_5t/` is the single worked example shipped with the repo — a
5-transistor OTA. Files and folders named `example_*` are demonstrations; copy
one as the starting point for a real design. `cs_amp/` is a second circuit, a
common-source stage, which exercises the `NC` port path.

## See also

* [../testbenches/README.md](../testbenches/README.md) — the other half of the
  pair: how a standard measurement setup is drawn.
* [../docs/workflow.md](../docs/workflow.md) — the whole flow, start to finish.
* [../docs/framework.md](../docs/framework.md) — how the connector binds the two
  at netlist level, and the sky130 netlist gotchas.
* [../src/README.md](../src/README.md) — writing a sizing config that sweeps
  these devices and bias sources.
