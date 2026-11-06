# Projects

A **project** is one circuit and everything the flows need to know about it.
Everything a flow generates lands in the project's own `results/`, so a project
folder is self-contained: copy it, and its drawings, settings and models go with
it.

```
projects/<name>/
    project.yaml              what the circuit is, how it is measured, what may vary
    topology/<cell>.sch       the circuit — drawn in Xschem
    topology/<cell>.sym       its symbol: the port list testbenches connect to
    testbenches/*.sch         the measurement setups this project uses
    testbenches/dut_<kind>.sym  the placeholder they instantiate as the device under test
    source/                   optional: where the circuit came from, and the script that drew it
    results/
        sim/                  asz run / plot: the sized copy, decks, logs, measurements
        forward/              asz forward: the calibrated surrogate and its report
        inverse/              asz inverse: the sized schematic that meets the specs, and its report
```

| Project | Circuit | Testbenches |
| --- | --- | --- |
| [5t-ota](5t-ota/) | 5-transistor OTA: NMOS pair, PMOS mirror load, NMOS tail biased by V1 | `diso_amp_AC`, `_OP`, `_NOISE` |
| [cs-amp](cs-amp/) | common-source stage: NMOS with an ideal current-source load | `siso_amp_AC` (closes a DC servo loop) |
| [ldo](ldo/) | PMOS low-dropout regulator, 1.8 V → 1.2 V, 0–10 mA, 1 µF: 5T-OTA error amplifier, external divider on the FB pin; drawn by `source/make_drawings.py` | `siso_ldo_OP`, `_REG` (four copies: load, line, dropout, Iq), `_LOOP` (loop broken at FB, heavy and light load), `_PSRR`, `_TRAN` (load step) |
| [fdda-ina](fdda-ina/) | fully differential difference amplifier with CMFB — the core of an FDDA-based instrumentation amplifier; imported from [SkillSurf/os-ina-pso-smacd_2026](https://github.com/SkillSurf/os-ina-pso-smacd_2026) | `dido_fdda_AC`, `_OP`, `_NOISE`, `_CMRR`, `_PSRR` |

> **A testbench may hold several copies of the circuit** — `siso_ldo_REG` puts four
> side by side, each at its own load or supply, so load and line regulation are
> differences between copies in one operating point. Every copy gets the same
> sizes. Only the bias testbench (the one reporting `vout_v` or `isup_ua`) must
> hold a single copy.

> **fdda-ina is drawn by a script.** `source/make_drawings.py` turns the study's
> final netlist (`source/fdda_cmfb.spice`) into `topology/fdda_cmfb.sch` and the
> testbenches, with [`analog_sizing.drawing`](../src/analog_sizing/drawing.py).
> Run once; the drawings are then ordinary user content. At the drawn sizes it
> reproduces the study's own SPICE results (37.79 µW).

> **Known issue — cs-amp's `siso_amp_AC`.** Its DC servo (an XSPICE limiter of gain
> 10⁶ behind a 4 GΩ / 4 GF loop) does not converge in ngspice for about half the
> design space: from a zero initial input the ideal current-source load drives the
> output to tens of volts, and ngspice then runs AC on that operating point and
> prints numbers anyway. `asz forward` detects and excludes those points. A
> `.nodeset v(IN)=0.7` (or similar) in the testbench would fix it at source.

**Start a new project** by copying one of these, then redraw `topology/`, adjust
`project.yaml`, and run `asz projects` to see that it is picked up.

The drawings (`topology/`, `testbenches/`) are user content: the flows read them
and never write them.

---

## `topology/<cell>.sch` — the circuit

The circuit as you would hand it to a colleague: its devices, their default sizes,
**and its own biasing**.

- **Ports are signal I/O and supply rails only.** A bias voltage or current is part
  of the circuit and lives inside it as a `vsource` / `isource` instance — never a
  port for a testbench to drive. That is what lets one testbench serve every
  circuit of its kind, and it is what makes a bias source a design variable like
  any width (the forward model solves `V1` in the 5T OTA).
- Transistors are the PDK's (`sky130_fd_pr/nfet_01v8.sym`, ...). The forward model
  reads their L, W and nf=1 geometry; give every one a unique instance name.
- Connectivity is geometric: a wire endpoint must land exactly on a pin. Split
  wires at T-junctions so every endpoint coincides.

## `topology/<cell>.sym` — the symbol

Its `B 5 ... {name=X dir=...}` lines, **in file order**, are the subcircuit's port
order. Symbol attributes (`type=subcircuit`, `format=`, `template=`) go in the
**`K {}`** block, not `G {}` — in `G {}` the symbol silently netlists to nothing.

## `testbenches/*.sch` — the measurement setups

A testbench knows nothing about the circuit. It instantiates `dut_amp.sym`, supplies
the stimulus, the rails and the load, and carries the measurement commands. The
framework fills the placeholder with the topology at netlist time, using
`project.yaml`'s port map.

**Naming:** `<si|di><so|do>_<kind>_<analysis>.sch` — `diso_amp_AC` is
differential-in, single-ended-out, an amplifier, AC analysis. `project.yaml`'s
`interface` and `analyses` select the files by this name.

**Rules:**

- **Conditions are parameters, never literals**: `value='VDD_V'`, `value="dc 'VCM_V' ac 0.5"`,
  `value='CL_F'`. The framework emits a `.param` line from `project.yaml`'s
  `conditions`. Constants that describe the *measurement* itself (a noise spot
  frequency) belong in the testbench's `.control` block.
- **No `.lib` line** — the framework emits it from the PDK and the corner.
- **Report every measurement as `MEAS <key> <value>`**, already in the project's
  unit, with the unit in the key (table below). Nothing rescales it afterwards.
- End `.control` with `write` then `quit 0`; with two plots, `set appendwrite` between.
- An unused socket port is tied off with an Xschem `noconn`.

| quantity | unit | key suffix | example |
| --- | --- | --- | --- |
| gain | dB | `_db` | `gain_db` |
| gain-bandwidth product | MHz | `_mhz` | `gbw_mhz` |
| phase | degrees | `_deg` | `pm_deg` |
| supply current | µA | `_ua` | `isup_ua` |
| power | µW | `_uw` | `power_uw` |
| voltage | V | `_v` | `vout_v` |
| voltage noise density | nV/√Hz | `_nv_rthz` | `vnoise_nv_rthz` |

**The forward model reads the same testbench.** An `op` or `ac` testbench's
`.control` code — its `let` expressions, `meas` statements and `echo MEAS` lines —
is *run* on the model by [`control.py`](../src/analog_sizing/forward/control.py),
so a new measurement written there (a differential gain `v(OP) - v(ON)`, a CMRR
across two DUT copies) works in the model with no framework change. It supports
`v(a)`, `v(a,b)`, `vdb()`, `i(src)`, `db`, `mag`, `ph`, `cph`, `real`, `imag`,
arithmetic, and `meas ac ... find ... at=` / `when ...=` / `find ... when ...=`.
A noise testbench's sweep, output (`v(OP,ON)` for a differential one), input
source and `fspot` are read from it and measured in
[`measure.py`](../src/analog_sizing/forward/measure.py).

Measurement gotchas worth knowing:

- **Phase margin is relative to the low-frequency phase**:
  `pm_deg = 180 + (ph_ugb - ph_dc)` with `cph()`. An inverting stage starts at 180°.
- `meas` does not work on noise plots — index the vector:
  `idx = points_per_decade * log10(fspot/fstart)`, then `inoise_spectrum[$&idx]`.
- ngspice noise vectors are amplitude densities (V/√Hz), not V²/Hz.

---

## `project.yaml` — every key

### Identity

| key | meaning |
| --- | --- |
| `name` | the project's name (normally its folder's) |
| `description` | one paragraph: what the circuit is |
| `topology` | the cell, i.e. `topology/<cell>.sch` (optional when there is only one `.sch`) |

### How it meets its testbenches — used by every flow

| key | meaning |
| --- | --- |
| `interface.input` | `single_ended` or `differential` → `si` / `di` |
| `interface.output` | `single_ended` or `differential` → `so` / `do` |
| `interface.kind` | `amp`, ... — the middle of the testbench name |
| `interface.dut_symbol` | the placeholder symbol the testbenches instantiate (`dut_amp`) |
| `interface.ports` | testbench port → this topology's port, or `NC`. Every port the symbol has must be mapped |
| `analyses` | e.g. `[AC, OP, NOISE]` → `testbenches/<prefix>_<kind>_<analysis>.sch` |
| `conditions` | `VDD_V`, `VCM_V`, `CL_F`, ... → `.param`; plus `temp` (°C) and `corner` |

### The forward flow — `asz forward`

`design:` declares the **design variables** of the analytical model — what a
design point is:

```yaml
design:
  groups:                  # matched transistors: one gm/ID and one L per group
    pair: {devices: [M1, M2], gm_id: [10, 22], L: [0.15, 1.0]}
    load: {devices: [M13, M5], gm_id: [11, 17], L: [1, 3],
           ratios: {M5: "I_casc / (I_tail + I_casc)"}}   # a ratio that must follow the currents
  currents:                # what sets the operating current, one of:
    I_tail: {range: [5u, 100u], device: M5, solve: V1}   # M5's |ID|, delivered by solving V1
    I_bias: {range: [10u, 500u], source: I0}             # I0's value, set directly
  voltages:                # optional, one of:
    V_fold: {range: [0.2, 0.45], node: MN9.d, solve: V3} # MN9's drain voltage, held by solving V3
    V_cas:  {range: [0.8, 1.3], source: V4}              # V4's value, set directly
```

| key | meaning |
| --- | --- |
| `design.groups.<g>.devices` | the matched transistors. The **first** is the one placed at the group's gm/ID; the others keep their drawn width ratio to it |
| `design.groups.<g>.ratios` | optional: a member's width over the first's, as an expression of the currents — for a mirror whose ratio must track them (the FDDA's CMFB load) |
| `design.groups.<g>.gm_id` | gm/ID range, S/A |
| `design.groups.<g>.L` | length range, µm. Lengths are always the lookup table's own (0.15–0.2 in 0.01 steps, 0.3–1 in 0.1, then 2 and 3) |
| `design.currents.<c>.range` | the current's range, A (SPICE suffixes allowed) |
| `design.currents.<c>.device` + `.solve` | the current is `device`'s drain current, delivered by solving the bias source `solve` |
| `design.currents.<c>.source` | the current is that bias source's value, set directly |
| `design.voltages.<v>.range` | the voltage's range, V (searched linearly) |
| `design.voltages.<v>.node` + `.solve` | the voltage at a transistor terminal, `<device>.<d\|g\|s\|b>`, held there by solving the bias source `solve` — a cascode's gate, so the transistor under it sits at a chosen VDS |
| `design.voltages.<v>.source` | the voltage is that bias source's value, set directly |

Transistors in no group keep their drawn size. Widths and every bias source not
declared as a variable are never inputs — the model solves them. Prefer a
**node** voltage to a gate voltage where a transistor's headroom matters: it
fixes that VDS whatever the gm/IDs are, where a gate voltage leaves it to chance.
The ranges bound where the model is calibrated, so they should cover every
design the inverse step may want; points the model cannot realise (no DC
solution, a transistor out of saturation, a width out of range) are skipped and
replaced — keep that share small by centring ranges on what the circuit can do.

`forward:` sets how the model is built and calibrated:

| key | meaning |
| --- | --- |
| `forward.metrics` | the metrics to model, as the testbenches report them |
| `forward.tolerance.<metric>` | the error allowed on fresh points: a number (absolute, in the metric's unit) or `"x%"` (relative). Checked against the 90th percentile |
| `forward.samples.initial` | SPICE points in the first pass |
| `forward.samples.per_pass` | fresh SPICE points in each later pass |
| `forward.max_passes` | stop after this many passes if not converged |
| `forward.seed` | makes the sampling repeatable |
| `forward.saturation_margin` | V of VDS a transistor needs above 2/(gm/ID) to count as saturated (default 0; negative accepts the edge of triode, as a tail with little headroom by design needs) |
| `forward.width_limits` | `[min, max]` widths a transistor may take, µm (default `[0.42, 500]`) |

### The inverse flow — `asz inverse`

| key | meaning |
| --- | --- |
| `specs.<metric>.min` / `.max` | what the sized circuit must achieve, in the metric's unit. `asz run` checks a simulated circuit against them; `asz inverse` sizes for them |
| `inverse.objective.minimize` | what the search minimises among designs meeting every spec: a metric (default `power_uw`) or `area` (Σ W·L) |
| `inverse.margin` | how far inside each spec to design: `tolerance` (the forward flow's, default), or per metric — a number in its unit or `"x%"` |
| `inverse.screen` | surrogate designs in the first, global look over the design space |
| `inverse.generations` | differential-evolution generations after the screen |
| `inverse.candidates` | best distinct designs checked in SPICE per round |
| `inverse.max_rounds` | most rounds that widen a missed spec's margin by SPICE's shortfall and search again |
| `inverse.seed` | makes the search repeatable |

Every spec metric must be one a testbench reports, or supply current / power,
which the model derives from the bias testbench's supply source, and gate area
`area_um2` (Σ W·L, exact, so designed to with no margin). A spec on a
metric `forward.metrics` does not list — a CMRR that only mismatch makes finite,
say — is **checked in SPICE only**: the search cannot see it, so it is met or
missed by the designs the other specs pick.
