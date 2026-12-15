# Projects

A **project** is one circuit and everything the flows need to know about it.
Everything a flow generates lands in the project's own `results/`, so a project
folder is self-contained: copy it, and its drawings, settings and models go with
it.

```
projects/<name>/
    README.md                 optional, written by asz readme: the drawings, the baseline circuit, its surrogate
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
        campaign/             asz campaign: many spec sets on the one surrogate, each checked in SPICE
        drawings/             asz readme: the topology, symbol and testbenches as PNG and SVG
```

**`asz readme <project>`** writes the project's own `README.md`: its schematic, symbol
and testbenches, the exact baseline circuit (every device's size and connections, its
bias, its SPICE performance as drawn), and what its surrogate is made of and how accurate
it is. It is generated, so edit the drawings and settings, not it.

| Project | Circuit | Testbenches |
| --- | --- | --- |
| [5t-ota-zoom](5t-ota-zoom/), [5t-ota-corners-zoom](5t-ota-corners-zoom/) (tt/ss/ff) | B1: 5-transistor OTA: NMOS pair, PMOS mirror load, NMOS tail biased by V1 | `diso_amp_AC`, `_OP`, `_NOISE` |
| [opamp2-zoom](opamp2-zoom/) | B2: two-stage Miller op-amp biased from one current, after Park et al. | `diso_opamp_AC`, `_OP`, `_SWING`, `_TRAN`, `_RULES` |
| [ldo-zoom](ldo-zoom/) | B3: LDO, the op-amp of B2 driving a PMOS pass device, at three loads | `siso_ldo_OP`, `_REG`, `_LOOP`, `_PSRR`, `_DROPOUT`, `_TRAN`, `_RULES` |
| [foldcasc-zoom](foldcasc-zoom/) | B4: folded-cascode amplifier, PMOS pair and wide-swing cascode mirror | `diso_opamp_AC`, `_OP`, `_SWING`, `_TRAN`, `_RULES` |
| [fdda-ina-zoom](fdda-ina-zoom/), [fdda-ina-corners-zoom](fdda-ina-corners-zoom/) (tt/ss/ff) | B5: fully differential difference amplifier with CMFB, the core of an FDDA-based instrumentation amplifier; imported from [SkillSurf/os-ina-pso-smacd_2026](https://github.com/SkillSurf/os-ina-pso-smacd_2026) | `dido_fdda_AC`, `_OP`, `_NOISE`, `_CMRR`, `_PSRR` |
| [ota-tt08-zoom](ota-tt08-zoom/) | CS1: two-stage OTA of devstdin's bandgap, Tiny Tapeout 8 | `diso_ota_AC`, `_OP`, `_NOISE`, `_TRAN` |
| [ldo-tt08-zoom](ldo-tt08-zoom/) | CS2: devstdin's low-dropout regulator, Tiny Tapeout 8 | `siso_ldo_OP`, `_REG`, `_LOOP`, `_PSRR`, `_NOISE`, `_TRAN` |
| [vthref-tt08-zoom](vthref-tt08-zoom/) | CS3: devstdin's threshold-referenced current source, Tiny Tapeout 8 | `siso_ref_OP`, `_LINE`, `_TEMP`, `_START` |
| [bgr-tt08-zoom](bgr-tt08-zoom/) | CS4: devstdin's bandgap, Tiny Tapeout 8 | `siso_ref_OP`, `_LINE`, `_PSRR`, `_TEMP`, `_START` |
| [fdota-mmwave-zoom](fdota-mmwave-zoom/) (tt/ss/ff) | CS5: N. Poole's fully differential folded-cascode OTA | `dido_fdota_AC`, `_OP`, `_NOISE` |
| [opamp3-ttsky25a-zoom](opamp3-ttsky25a-zoom/) | CS6: R. Burt's three-stage op-amp with its bias generator, Tiny Tapeout SKY 25a | `diso_opamp_AC`, `_OP`, `_NOISE`, `_TRAN`, `_IOUT` |

`-zoom` in a name: the design space is ranged from the PDK alone, and the calibration
narrows it to the region the specs ask for (`forward.zoom` below).

> **A testbench may hold several copies of the circuit** — `siso_ldo_REG` puts four
> side by side, each at its own load or supply, so load and line regulation are
> differences between copies in one operating point. Every copy gets the same
> sizes. Only the bias testbench (the one reporting `vout_v` or `isup_ua`) must
> hold a single copy.

> **Imported circuits are drawn by a script.** `source/make_drawings.py` turns the
> original drawing or netlist, kept beside it with its licence, into `topology/` and
> `testbenches/` with [`analog_sizing.drawing`](../src/analog_sizing/drawing.py). Run
> once; the drawings are then ordinary user content.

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
| `pdk` | `sky130A` (default) or `ihp-sg13g2`: the symbols the netlister finds, the model libraries a deck loads (IHP's: its MOS, resistor and capacitor corners, `tt` → `mos_tt`), and the `.spiceinit` that loads IHP's OSDI models in every run directory. A transistor's PDK otherwise follows from its model name ([`pdk.py`](../src/analog_sizing/pdk.py)); its tables live in `lookup_tables/<pdk's>/` (`sky130_lookup`; IHP's `sg13g2_lookup` is not included, so sweep it first with `asz tables`) |
| `pdk_fixes` | fixes to the PDK's models, from `pdk.FIXES` — `[xhigh_po_tc]` (sky130A): xhigh_po with its model cards' temperature coefficients, which ngspice 47 does not apply to the resistor's behavioural body (in SPICE it does not move with temperature at all). The decks then load a fixed copy of the PDK's library, made from the container's PDK on first use (`src/analog_sizing/models/`), and carry `.param asz_xhigh_po_tc=1`, by which the forward model applies the same coefficients. For a circuit whose behaviour over temperature hangs on an xhigh_po resistor (CS3). `pd2nw_rs0` (sky130A): the pd2nw_11v0 diode without its 600 Ω series resistance, whose femtosecond internal node collapses ngspice's time step in a supply-ramp transient (CS3's startup stalled for hours; rs = 0 runs in seconds, at most ~60 µV of error, and the model's diode has none). Several fixes combine into one library copy (`[xhigh_po_tc, pd2nw_rs0]`) |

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
| `corners` | process corners the forward model and the inverse flow cover, e.g. `[tt, ss, ff]` (absent: `conditions.corner` alone). Design mode and the objective are at `conditions.corner`; every other corner evaluates the same sizes with its own tables (`lookup_tables/<pdk>/<corner>/`, from `asz tables <device> --corner <c>`), width characterization and tier 2, and a spec holds only if it holds at every corner. `asz run` and `asz campaign` stay at `conditions.corner` |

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
  ratios:                  # optional: width ratios, for a bias current the testbench supplies
    B: {range: [2, 8], of: [MO, MMIRR]}                  # W(MO)/W(MMIRR), used in a group's ratios
  fingers:                 # optional: how each transistor is drawn (default: auto, as below)
    mode: auto             # auto | drawn | single
    finger_w: [1, 20]      # um, the finger width range
    fixed: {M1: 8, M2: 8}  # a transistor's nf (or [nf, m]) the plan must use
```

| key | meaning |
| --- | --- |
| `design.groups.<g>.devices` | the matched transistors. The **first** is the one placed at the group's gm/ID; the others keep their drawn width ratio to it |
| `design.groups.<g>.ratios` | optional: a member's width over the first's, as an expression of the currents and ratios — for a mirror whose ratio must track the currents (the FDDA's CMFB load), or whose gain is a design variable (CS2's `MO: "B"`) |
| `design.groups.<g>.gm_id` | gm/ID range, S/A |
| `design.groups.<g>.L` | length range, µm. Lengths are always the lookup table's own (0.15–0.2 in 0.01 steps, 0.3–1 in 0.1, then 2 and 3) |
| `design.currents.<c>.range` | the current's range, A (SPICE suffixes allowed) |
| `design.currents.<c>.device` + `.solve` | the current is `device`'s drain current, delivered by solving the bias source `solve` |
| `design.currents.<c>.source` | the current is that bias source's value, set directly |
| `design.voltages.<v>.range` | the voltage's range, V (searched linearly) |
| `design.voltages.<v>.node` + `.solve` | the voltage at a transistor terminal, `<device>.<d\|g\|s\|b>`, held there by solving the bias source `solve` — a cascode's gate, so the transistor under it sits at a chosen VDS |
| `design.voltages.<v>.source` | the voltage is that bias source's value, set directly |
| `design.ratios.<r>.range` + `.of` | a width ratio W(`of[0]`)/W(`of[1]`) (searched in log), applied by the groups' `ratios` that name it. For a circuit whose bias current comes from outside (CS2's IB): its currents are then mirror gains, not sources to solve |

**The finger plan** (`design.fingers`) decides, for every point, how each
transistor is drawn — nf fingers to an instance, m instances (rows) — from its
total width and length, so the layout is compact; the model then looks each
transistor up at its *finger* width (what sky130's binned cards see) with the
junction its shared strips save, and every deck SPICE runs carries the same nf
and m. The rule (`auto`): the most nearly square block, nf (L + 0.29) + 0.29
long against W/nf high; finger width inside `finger_w`; an even count beyond
one finger (drain inside, sources outside, a pair interdigitates); a block that
the finger limit leaves over 3:1 folded into rows; and matched transistors
alike — a group's transistor of another width takes the first one's finger as
its unit, so a 1:2:3 mirror is 1, 2 and 3 fingers of one width. The method:
[the finger plan](../src/analog_sizing/forward/fingers.py).

| key | meaning |
| --- | --- |
| `design.fingers` | `auto` (default), `drawn` — every transistor keeps its drawn nf and m, its finger width following W — or `single`: one finger, as few instances as the bins allow (the model before the plan; a model saved without a plan loads as this) |
| `design.fingers.finger_w` | `[min, max]` finger width, µm (default `[1, 20]`) |
| `design.fingers.aspect` | the block's length over its height the plan aims for (default 1) |
| `design.fingers.max_aspect` | a block longer than this, once the finger limit binds, folds into rows (default 3) |
| `design.fingers.even` | even finger counts beyond one (default true) |
| `design.fingers.fixed.<device>` | that transistor's nf, or `[nf, m]`, whatever its width |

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
| `forward.tolerance.<metric>` | the error allowed on fresh points: a number (absolute, in the metric's unit), `"x%"` (relative), or `"x% + y"` (the larger of x % and y units — for a metric that spans orders of magnitude, absolute near zero and relative above). Checked against the 90th percentile |
| `forward.samples.initial` | SPICE points in the first pass |
| `forward.samples.per_pass` | fresh SPICE points in each later pass |
| `forward.max_passes` | stop after this many passes if not converged |
| `forward.seed` | makes the sampling repeatable |
| `forward.saturation_margin` | V of VDS a transistor needs above 2/(gm/ID) to count as saturated (default 0; negative accepts the edge of triode, as a tail with little headroom by design needs) |
| `forward.characterize_vsb` | the \|VSB\| points of the width characterization (default 0 and 0.3 V) — wider for a transistor whose body sits far from its source (CS1's PMOS pair: 1.25 V) |
| `forward.triode` | transistors meant to be out of saturation — a startup device, a switch — which the saturation check skips (CS4's `[MSIT3, MSIT4]`) |
| `forward.width_limits` | `[min, max]` widths a transistor may take, µm (default `[0.42, 500]`) |
| `forward.characterize_vds` | the \|VDS\| points of the width characterization (default 7, from 0.1 to 1.7 V) — denser for metrics that hang on how current changes with VDS |
| `forward.characterize_gm_id` | the gm/ID levels (S/A) the width characterization measures its shift at, per type: `{nfet: [...], pfet: [...]}` (default nfet 6, 12, 20; pfet 5, 9, 13) — a lower one for a transistor in strong inversion, beyond which the shift is extrapolated (CS3's triode resistor at ~2 S/A: `nfet: [2.5, 6, 12, 20]`) |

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

### The test campaign — `asz campaign`

Many spec sets sized on the one surrogate, each checked in SPICE — does the
surrogate serve whatever is asked of it?

```yaml
campaign:
  objective: power_uw        # default for every case
  screen: 5000               # one shared screen of the surrogate
  generations: 25
  candidates: 4
  max_rounds: 3
  seed: 7
  cases:                     # hand-written spec sets
    low-power: {specs: {gain_db: {min: 30}, gbw_mhz: {min: 5}}}
    min-area:  {specs: {gbw_mhz: {min: 20}}, objective: area}
    too-fast:  {specs: {gbw_mhz: {min: 300}}, expect: infeasible}
  generated:                 # anchored on realisable designs, across the objective's range
    count: 20
    seed: 11
    specs: {gain_db: min, gbw_mhz: min, vnoise_nv_rthz: max}
    slack: 1.5               # the anchor's metrics relaxed by this many margins
```

| key | meaning |
| --- | --- |
| `campaign.cases.<name>.specs` | the case's specs, as `specs:` writes them |
| `campaign.cases.<name>.objective` | what it minimises (default `campaign.objective`) |
| `campaign.cases.<name>.expect: infeasible` | a case the circuit cannot meet — the flow should say so |
| `campaign.generated.count` | cases built from realisable designs, one per quantile of the objective |
| `campaign.generated.specs` | the metrics each generated case constrains, and which way (`min`: at least) |
| `campaign.generated.slack` | how many margins each anchor's value is relaxed by — so the anchor itself meets its case |
| `campaign.population` | differential evolution's population per case (default 12 per design variable) — smaller for a slow surrogate |
| `inverse.population` | the same, for `asz inverse` |
