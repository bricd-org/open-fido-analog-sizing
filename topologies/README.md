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

Sized copies are written to `results/<name>/`, never here.
Details: [../docs/framework.md](../docs/framework.md).
