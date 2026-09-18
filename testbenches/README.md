# Testbenches

**User content only.** Standard, reusable measurement setups drawn in the Xschem
GUI. A testbench knows nothing about any particular circuit: it instantiates a
generic placeholder symbol as the device under test, wires the stimuli to it,
and carries the measurement commands.

One testbench therefore serves every circuit of its shape, and one circuit is
measured by every testbench that applies. The binding is done at netlist time
from the topology's `config.yaml` — see
[../topologies/README.md](../topologies/README.md).

## What ships

| File | Purpose | Reports |
| --- | --- | --- |
| `dut_amp.sym` | generic amplifier placeholder — the DUT socket every `*_amp_*` testbench instantiates | — |
| `diso_amp_AC.sch` | differential-in, single-ended-out amplifier, AC analysis | `gain_db`, `gbw_mhz`, `pm_deg` |
| `diso_amp_OP.sch` | the same amplifier, operating point | `isup_ua`, `power_uw`, `vout_v` |
| `diso_amp_NOISE.sch` | the same amplifier, noise (one input driven, so the referral gain is the differential gain) | `vnoise_nv_rthz` at 1 kHz, `vnoise_rms_uv_rms` |
| `siso_amp_AC.sch` | single-ended-in, single-ended-out amplifier, AC analysis | `gain_db`, `gbw_mhz`, `pm_deg` |
| `siso_amp_OP.sch` | the same amplifier, operating point | `isup_ua`, `power_uw`, `vout_v` |
| `siso_amp_NOISE.sch` | the same amplifier, noise | `vnoise_nv_rthz` at 1 kHz, `vnoise_rms_uv_rms` |

## Naming

```
<input><output>_<kind>_<analysis>.sch
```

`input` is `si` / `di` (single-ended / differential), `output` is `so` / `do`.
A topology's `config.yaml` declares its `interface` and its `analyses`, and the
framework derives the file name from them — `differential` in, `single_ended`
out, kind `amp`, analysis `AC` selects `diso_amp_AC.sch`. Asking for an analysis
with no matching file raises `DesignError` listing what does exist.

Further testbenches follow the same pattern: `siso_amp_SLEW`, `diso_amp_CMRR`,
`siso_amp_PSRR`, and whatever non-amplifier kinds come later.

---

## `dut_amp.sym` — the DUT placeholder

The socket. A testbench instantiates **this**, never a real circuit, and the
framework fills the empty subcircuit with the topology at netlist time.

A socket carries **the widest interface its kind can have**, so that one socket
serves every circuit of that kind. `dut_amp` has `INP`, `INN`, `OUTP`, `OUTN`,
`VDD`, `VSS`. A circuit that lacks some of them maps those to `NC` in its
`config.yaml`; they stay ports of the wrapper, so this drawing still decides what
happens to them — **tie them off with an Xschem `noconn`**.

**Ports are signal I/O and supply rails only.** There is deliberately no `VB`
pin: a circuit biases itself, which is what lets this one socket serve circuits
that bias themselves in completely different ways.

Writing a new socket symbol means the same two file-format facts as any symbol:

* `type=subcircuit`, `format=` and `template=` go in the **`K {}`** block, not
  `G {}`. In `G {}` the symbol silently netlists to nothing.
* The `B 5 ... {name=X dir=...}` lines, **in file order**, are the port order.

```
K {type=subcircuit
format="@name @pinlist @symname"
template="name=x1"
}
...
B 5 -122.5 -22.5 -117.5 -17.5 {name=INP dir=in}
B 5 -122.5   7.5 -117.5  12.5 {name=INN dir=in}
B 5  117.5   7.5  122.5  12.5 {name=OUTN dir=out}
B 5  -32.5 -72.5  -27.5 -67.5 {name=VDD dir=inout}
B 5   27.5 -72.5   32.5 -67.5 {name=VSS dir=inout}
B 5  117.5 -22.5  122.5 -17.5 {name=OUTP dir=out}
```

---

## Writing a testbench

### 1. Instantiate the socket

Place `dut_amp.sym` and wire the stimuli to its standard ports. Netlisting the
testbench alone leaves an **empty** `.subckt dut_amp ...`; that is expected — the
connector fills it.

### 2. Supply the stimulus, the rails and the load — never the bias

The supply source, the input stimulus and the load capacitance belong here. The
circuit's own biasing does not: it lives inside the topology.

### 3. Refer to conditions as parameters, never literals

These are Xschem instance attributes, so the quoting is the drawing's, not
SPICE's:

```
{name=Vsup  value='VDD_V'}                  # the supply
{name=Vinp  value="dc 'VCM_V' ac 0.5"}      # one half of a differential drive
{name=Vinn  value="dc 'VCM_V' ac -0.5"}
{name=Cload value='CL_F'}                   # the load
```

The framework emits a `.param` line built from the topology's `conditions:`, so
one testbench serves every design at whatever supply and load that design
declares. Never write `1.8` where `'VDD_V'` belongs.

Constants that describe *the measurement itself* rather than the design — the
spot frequency a noise density is quoted at, for instance — belong here instead,
in the testbench's own `.control` block.

### 4. Do not add a `.lib` line

The framework emits it from the configured PDK and the corner in the topology's
`config.yaml`. A `.lib` line in a testbench would pin every design to one corner.

### 5. End the `.control` block with `write`, then `quit 0`

```spice
.control
  save all
  ac dec 40 1 1G
  ...
  write
  quit 0
.endc
```

A bare `write` saves only the *current* plot. A testbench that produces more than
one plot — `diso_amp_NOISE` writes both the spectrum and the integrated total —
needs `set appendwrite` between them, or the second `write` replaces the first:

```spice
  setplot noise1
  ...
  write
  set appendwrite
  setplot noise2
  ...
  write
```

### 6. Report every measurement as `MEAS <key> <value>`

```spice
meas ac gbw_hz when vdb(OUT)=0
let gbw_mhz = gbw_hz / 1e6
echo MEAS gbw_mhz $&gbw_mhz
```

**That is the entire contract between a testbench and the framework.** It
harvests every `MEAS <key> <value>` line out of the ngspice log into a dict;
keys become the measurement names, `config.yaml` specs are checked against them,
and `units.py` supplies the symbol and the plot-axis label. Adding a measurement
needs no framework change.

**The value must already be in the project's default unit, and the key must name
that unit** — nothing rescales it afterwards. See the unit table in
[../docs/framework.md](../docs/framework.md#units).

> Escaped double quotes inside a `code_shown` value get mangled by Xschem. Use
> the unquoted form `echo MEAS key $&vec`.

---

## Measurement notes

### Phase margin is measured relative to the low-frequency phase

```spice
let gph_deg = 180/pi * cph(v(OUT))
meas ac ph_dc   find gph_deg at=1
meas ac ph_ugb  find gph_deg when vdb(OUT)=0
let pm_deg  = 180 + (ph_ugb - ph_dc)
```

Without the `ph_dc` term an inverting stage reports nonsense: its open-loop phase
starts at 180°, so a common-source amplifier with a perfectly healthy 92° of
margin came out as 272° — and passed a `min: 60` spec for the wrong reason.
`cph` is the unwrapped phase, so a sweep crossing ±180° does not jump.

### `meas` does not work on noise plots

Index the vector instead — the index is
`points-per-decade × log10(fspot / fstart)`, so the spot frequency has to lie on
the sweep grid:

```spice
  let npd    = 20
  let fstart = 1
  let fspot  = 1e3
  noise v(OUT) Vinp dec 20 1 1e9

  setplot noise1
  let idx = npd * log10(fspot/fstart)
  let vnoise_nv_rthz = inoise_spectrum[$&idx] * 1e9
```

ngspice noise vectors are **amplitude** densities (V/√Hz), not V²/Hz — hence the
single factor of `1e9` to reach nV/√Hz.

### `.option savecurrents` breaks an AC `write`

It makes `save all` request device-current vectors that do not exist in an AC
analysis, and `write` then aborts with *"no writable vector found"*. Leave it out
unless the deck is DC-only.

### Per-instance operating point

```spice
save @m.xm1.msky130_fd_pr__nfet_01v8[gm]
```

The inner name is `m<model name>` for a device instantiated as `XM1`.

---

## Checking one

```powershell
asz netlist testbenches/diso_amp_AC.sch     # headless netlist of the drawing alone
asz run example_ota_5t -t diso_amp_AC       # bound to a real circuit and simulated
```

`asz run` leaves the combined deck and the ngspice log in `results/<design>/`, so
`<testbench>.spice` is the thing to read when a measurement misbehaves and
`<testbench>.log` carries the `MEAS` lines it echoed.

## See also

* [../topologies/README.md](../topologies/README.md) — the other half of the
  pair: the circuit, its symbol and `config.yaml`.
* [../docs/framework.md](../docs/framework.md) — how the connector fills the
  socket, the unit registry, and the sky130 netlist rules in full.
* [../docs/workflow.md](../docs/workflow.md) — the whole flow, start to finish.
