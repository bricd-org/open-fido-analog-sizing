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

Declares the interface (which decides which testbenches apply), the port map
that binds this circuit to them, the operating conditions, and the target
specifications. See `example_ota_5t/config.yaml`, which is commented throughout.

The placeholder socket a testbench uses carries the widest interface of its
kind, so map any port your circuit does not have to **`NC`** — a
common-source stage has no `INN` or `OUTN`. Ports your symbol *does* have
must all be mapped. `asz devices <design>` lists the `NC` ones under
*not wired*.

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

### The `sizing:` block

A circuit that an automated flow sizes carries one more section, which the
framework passes through without interpreting:

```yaml
sizing:
  apply:
    W_1: [MP1.W, MP2.W, MP3.W, MP4.W]     # a matched set moves together
    W_8: [MP13.W, MP9.W*0.5, MP10.W*0.5]  # half the current, half the width
    V_B1: [V1.value]                      # a bias source is reached the same way
  min_width_um: 0.42
  max_width_um: 1010
```

This is the **only** place that knows `MP1..MP4` are one device group, and it is
what lets `src/run.py` size a circuit it has never seen. Active area follows from
the same map — the scale factors on each width sum to the device count — so the
area formula is derived rather than restated, and a group that gains a device
gets counted without anyone editing a formula.

The width limits are the window the PDK model cards are binned over. Below the
minimum the device is not manufacturable; above the maximum there is no model
bin at all and ngspice stops with *could not find a valid modelname*, so a
sizing method that asks for one has produced no circuit to measure.

`fdda/config.yaml` is the worked example of all of this.

Sized copies are written to `results/<name>/`, never here.
Details: [../docs/framework.md](../docs/framework.md).
