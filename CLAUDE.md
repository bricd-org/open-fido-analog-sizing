# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

**Keep this file current.** Every change to the project's structure, contracts
or conventions is recorded in the [Change log](#change-log) at the bottom, and
the relevant section above is updated in the same commit.

## What this is

LLM-assisted analog circuit sizing. Python runs on the **host** in a conda
environment (`gmid`); ngspice, Xschem and the PDKs run inside the
**IIC-OSIC-TOOLS docker container**. The `analog_sizing` package is the bridge.
The sizing loop is headless — a human uses the Xschem GUI only to draw the
inputs and to review the sized output.

## Commands

```bash
# One-time install (editable) into the gmid env, then health check
powershell -ExecutionPolicy Bypass -File scripts\setup_env.ps1   # Windows
./scripts/setup_env.sh                                           # Linux/macOS

conda activate gmid          # or prefix everything with: conda run -n gmid --no-capture-output

asz status                   # repo / mount / PDK as discovered on THIS machine
asz doctor                   # 9 end-to-end checks: docker, mount, tools, PDK files
asz designs                  # topologies, flagging incomplete ones
asz devices example_ota_5t   # interface, ports, devices, specs
asz run example_ota_5t       # connect to its testbenches and simulate, headless
asz run example_ota_5t -t diso_amp_AC -s M1.W=16   # one testbench, with sizes
asz plot example_ota_5t      # simulate and write annotated plots to results/<d>/plots/
asz open example_ota_5t      # the ONLY command that opens a GUI window
asz exec -- <cmd>            # run anything inside the container
```

There is **no test suite**. Verification is:

1. `asz doctor` — must print "all checks passed";
2. `conda run -n gmid --no-capture-output python src/example_sizing_loop.py`
   (add `src/cs_amp_sizing.yaml` for the other circuit)
   — searches 16 candidates. At default sizes the circuit gives ~38.4 dB gain,
   Vout ~0.596 V and 859 nV/√Hz. The noise spec is the binding constraint: only
   the widest input pair meets 400 nV/√Hz, and the best is ~104.5 MHz GBW at
   ~31.7 dB, ~80.9° PM, ~153 µW, ~339 nV/√Hz.
3. `conda run -n gmid --no-capture-output python src/example_plot_best.py`
   — re-simulates that design and writes two PNGs.

After editing `pyproject.toml` dependencies, re-run `setup_env`. Editing files
under `src/` needs no reinstall (editable install).

## Architecture

```
Design (workflow.py)      topology folder in -> sized circuit + measurements out
  ├── Connector (connector.py)   binds a topology to a standard testbench
  ├── Schematic (schematic.py)   parse/rewrite Xschem .sch parameters
  ├── Xschem (xschem.py)         headless netlisting, GUI launch
  ├── Ngspice (ngspice.py)       batch runs -> SimResult (rawfile.py parses .raw)
  ├── units.py                   default units; the registry behind every key
  └── plotting.py                annotated measurement plots, one per analysis
        └── Container (container.py)   docker exec + host<->container paths
              └── Config (config.py) / paths.py   discovery and settings
```

### Topologies and testbenches are separate user content

- `topologies/<name>/` — **one circuit**: `<name>.sch` (devices, default sizes
  **and its own biasing**), `<name>.sym` (the port list), `config.yaml`
  (interface, port map, conditions, specs).
- **Only signal I/O and supply rails are ports.** A bias voltage or current is
  part of the circuit and lives inside it as a `vsource`/`isource` instance —
  never a port for a testbench to drive. Stimulus, rails, load and directives
  stay in the testbench.
- Bias instances are tunable like device sizes: `set_sizes({"V1": {"value":
  0.75}})`, `asz run cs_amp -s I0.value=30u`. `Design.bias` lists them and
  `asz devices` shows them under *bias*. A sizing loop searches them
  alongside the geometry, so the value drawn in the `.sch` is only a default.
- Sizing runs are described by a YAML config (`src/*_sizing.yaml`,
  `src/example_sizing_loop.yaml`) with `sweep` plus an `apply` map naming
  `INSTANCE.PARAM` targets. Nothing circuit-specific is hard-coded in the
  loop script; both scripts take the config path as argv[1].
- `testbenches/<tb>.sch` — **standard measurement setups**, circuit-agnostic.
  They instantiate a generic placeholder symbol (`dut_amp.sym`) as the DUT.

Neither references the other. Do not "fix" a connection problem by making a
testbench mention a circuit or vice versa.

### How the connector works

Netlisting a testbench alone leaves an **empty** `.subckt dut_amp <ports>` that
Xschem emits for the placeholder symbol. `connector.build_deck()` fills it with
a call to the topology, ordering nets by the **topology's `.sym` pin order**
(that is what `@pinlist` expands to) and mapping names via
`interface.ports` in `config.yaml`. It then appends the topology subcircuit and
prepends `.lib` / `.param` / `.temp`.

Consequences worth remembering:
- The `.lib` line is emitted by the framework, never by a testbench.
- Operating conditions reach testbenches as `.param` names from
  `conditions:` — testbenches refer to `'VDD_V'`, `'CL_F'`, never literals.
- Constants describing *the measurement* rather than the design (a noise spot
  frequency, say) live in the testbench's own `.control` block.
- Testbench names are derived: `<si|di><so|do>_<kind>_<analysis>`, from
  `interface.input`/`output`/`kind` and `analyses` in `config.yaml`.
- A placeholder socket carries the widest interface of its kind, so a circuit
  maps the ports it lacks to **`NC`** (`Interface.connected` /
  `.unconnected`). `NC` ports stay wrapper ports — the testbench's own
  drawing ties them off with `noconn` — but are not passed to the circuit.
  Every port the circuit's symbol *has* must still be mapped.

### The measurement contract

A testbench echoes `MEAS <key> <value>` lines; `parse_measurements()` harvests
them from the ngspice log and `TopologyConfig.check_specs()` compares them to
`specs:`. Adding a measurement needs no framework change.

**The value must already be in the project's default unit, and the key must name
that unit.** Nothing rescales it afterwards.

### Units

| quantity | unit | key suffix |
| --- | --- | --- |
| gain, CMRR, PSRR | dB | `_db` |
| gain-bandwidth product | MHz | `_mhz` |
| power | microwatt | `_uw` |
| voltage noise density | nV/√Hz | `_nv_rthz` |
| current noise density | pA/√Hz | `_pa_rthz` |

`units.py` maps a key to its symbol, its factor to SI, and a plot-axis label;
unknown keys fall back to a suffix table (`_deg`, `_v`, `_ua`, `_v_per_us`, …).
Use `format_value(key, value)` whenever printing a measurement.

### Plots

`plotting.PLOTTERS` maps an analysis suffix (`diso_amp_AC` → `AC`) to a plotter.
Each draws the swept curve, adds measurement cursors and annotates the values
the specs are written against. An analysis with no plotter is skipped. PNGs go
to `results/<design>/plots/` via `Design.plot_dir`, so the read-only guard
applies. Style is scienceplots with `no-latex` — **`use_style()` must import
`scienceplots`**, since that import is what registers the styles.

### Nothing about one machine may be hardcoded

`config.toml` is committed and must stay machine-neutral. Per machine, three
things are **discovered at runtime**:

- **Repo root** (`paths.find_repo_root`): `$ANALOG_SIZING_ROOT` → the installed
  package's location → upward search for `config.toml`.
- **Bind mount** (`Container.mount`): `docker inspect` lists the container's
  mounts; the one *containing the repo* wins, whatever its destination is named.
- **PDK root** (`Container.pdk_root`): the container's own `$PDK_ROOT`.

Overrides go in `config.local.toml` (git-ignored) or `ANALOG_SIZING_*` env vars
(see `ENV_OVERRIDES`). A new setting that could vary by machine gets an empty
default and is discovered.

Netlists reference models as `$PDK_ROOT/sky130A/...` — ngspice expands it and
Xschem passes it through verbatim.

### Path translation

Everything accepts repo-relative or absolute **host** paths;
`Container.to_container()` maps them across the mount (case-insensitively on
Windows, normalizing Docker Desktop's `/run/desktop/mnt/host/c/...`). A path
outside the shared directory raises `ContainerError` listing the mounts found.

Container commands run through `bash -c` (**not** `bash -l`): the image's login
profile prints `[INFO]` banners that corrupt captured stdout.

### Schematic editing is surgical

`Schematic` records byte spans for each `key=value` and replaces only values you
change — untouched files round-trip byte for byte. Edits are queued and folded
in lazily by `_sync()`; **any read must go through the properties that call it**
(`text`, `instances`, `__getitem__`), or writes read back as their old values.
`Instance` objects are invalidated by an edit.

A device is "sizable" if it carries both `W` and `L` (case-insensitive).

### Design run directory

`Design` never modifies the topology folder. Sizes go onto a copy in
`results/<name>/`, which is what gets netlisted, connected, simulated and handed
back. `set_sizes()` re-applies accumulated changes from the *original* each
time, so a long loop cannot drift.

`Xschem.netlist()` deletes the expected output before running and requires it to
exist afterwards. Do not reintroduce a timestamp comparison — two runs in a
tight sizing loop can land inside one filesystem timestamp tick.

### Read-only directories

`lookup_tables/` is input-only. Every write goes through
`Config.check_writable()`, which raises `ReadOnlyPathError` for paths inside
`workflow.read_only_dirs`. **New write sites must be routed through it too.**

### Generated outputs are tracked

`results/` is committed — sized circuits, decks, logs, `sizes.json`,
`measurements.json`, `plots/*.png`. Only `*.raw` waveforms are git-ignored
(with `!lookup_tables/**/*.raw`, since that curated data is tracked).

`sizes.json` and `measurements.json` describe **the last run**, whatever it was;
every `asz run` and `asz plot` overwrites them. A search result that must
survive later runs goes in its own file — the example loop writes
`best_sizes.json`, which only it writes and which `example_plot_best.py` reads.

### Two different PDK copies

`pdks/sky130A/` in the repo is a vendored host-side copy (linguist-vendored,
GDS/MAG stripped). **Simulations never use it** — they use the container's
`$PDK_ROOT`.

## Conventions

- Files and folders named `example_*` are the single shipped demonstration
  (`topologies/example_ota_5t/`, `testbenches/*_amp_*.sch`,
  `src/example_sizing_loop.py`, `src/example_plot_best.py`). Keep it to one
  example.
- `.gitattributes` pins `*.sch`, `*.sym`, `*.spice`, `*.cir`, `*.log`, `*.sh` to
  LF — consumed inside the Linux container. Write them with `newline="\n"`.
- Commit to the `framework-setup` branch; do not commit to `main`.
- Record every change in the [Change log](#change-log).

## Xschem file-format facts (learned the hard way)

- Symbol attributes (`type=subcircuit`, `format=`, `template=`) go in the
  **`K {}`** block, not `G {}`. Put them in `G {}` and the symbol silently
  netlists to nothing.
- A symbol's `B 5 ... {name=X dir=...}` lines, **in file order**, are the
  subcircuit port order (`@pinlist`).
- Escaped double quotes inside a `code_shown` value get mangled. Use unquoted
  `echo MEAS key $&vec`, not `echo "MEAS key $&vec"`.
- Connectivity is geometric: a wire endpoint must land exactly on a pin. Split
  wires at T-junctions so every endpoint coincides.

## sky130 / ngspice gotchas (all cost real debugging time)

- Use `libs.tech/combined/sky130.lib.spice`, **not** `libs.tech/ngspice/...` —
  the latter fails in ngspice 47 with `Undefined parameter [l]`.
- **Never name a top-level `.param` `LN`.** It collides with names inside the
  model cards; the whole deck dies with `Undefined parameter [swx_nrds]`.
- A bare `write` saves only the *current* plot; `set appendwrite` between
  analyses keeps both.
- `.option savecurrents` makes `save all` request device currents that don't
  exist in AC; `write` then aborts with "no writable vector found".
- Per-instance operating point values: `save @m.xm1.msky130_fd_pr__nfet_01v8[gm]`
  — inner name is `m<model>` for `XM1`.
- **`meas` does not work on noise plots** ("limited to tran, dc, sp, or ac").
  Index the vector instead: `index = points_per_decade * log10(fspot/fstart)`,
  then `inoise_spectrum[$&idx]`, which lands exactly on the grid point.
- ngspice noise vectors are **amplitude** densities (V/√Hz), not V²/Hz.
- **Phase margin must be measured relative to the low-frequency phase**:
  `pm_deg = 180 + (ph_ugb - ph_dc)`, with `cph()` (unwrapped) not `ph()`.
  An inverting stage starts at 180°, so the naive `180 + ph_ugb` reported 272°
  for a common-source amp that actually had 92° — and it *passed* a `min: 60`
  spec. Both `*_amp_AC` testbenches use the relative form.
- The container's `~/.spiceinit` already sets `ngbehavior=hsa` and
  `ng_nomodcheck`, which sky130 requires.

## Reference

`docs/framework.md` is the full documentation: workflow, how to draw a topology
and a testbench, units, plots, portability and overrides, CLI reference,
Python API.

## Change log

Newest first. Add an entry for every change to structure, contracts or
conventions, with the commit that made it.

### Sweeps became data-driven
- **`apply` map.** A sizing config now names `INSTANCE.PARAM` targets, so the
  loop script is circuit-agnostic and bias sources are swept like geometry.
  Added `src/cs_amp_sizing.yaml`; both scripts take a config path.
- **`fsutil.write_text`.** Every host-side write retries: a file the
  container just wrote can be briefly locked, and Windows then reports
  `OSError: [Errno 22]` on a perfectly valid path, killing a long search
  partway through.
- Added a `vout_v` spec to `topologies/cs_amp/config.yaml` — with an ideal
  current-source load a bad bias runs the output past VDD, and without an
  operating-point bound the search cannot tell that apart from a good design.

### Biasing moved into the circuit
- **Phase-margin fix.** `diso_amp_AC` and `siso_amp_AC` now measure phase
  relative to its DC value using `cph()`. cs_amp went 272° -> 92°; the OTA is
  unchanged at 80.93°. `plot_ac`'s zero-margin line follows the same relative
  definition instead of sitting at -180°.
- **Ports are signal I/O and supplies only.** Bias voltages and currents are
  now instances inside the topology (`V1` in the OTA, `I0` in cs_amp), not
  ports a testbench drives. Docs updated throughout; `Design.bias` and the
  *bias* line in `asz devices` surface them, and the example loop now
  searches the OTA's tail reference alongside the device geometry.
- (user) `cs_amp` load current lowered to 50 µA; `dut_amp.sym` widened to
  cover several amplifier shapes.

### Second topology, and unconnected ports
- **`NC` port mapping.** `interface.ports` accepts `NC` for a standard
  testbench port the circuit does not have, so one `dut_amp` socket serves
  both the differential OTA and a single-ended common-source stage.
  Surfaced by `asz devices` as *not wired*.
- `01c7103` (user) Added `topologies/cs_amp/` and the `siso_amp_*`
  testbenches; redrew the OTA with `INP`/`INN`/`OUTP` ports and no separate
  bias port; removed `requirements.txt`. **Note:** `cs_amp` as drawn has no
  valid operating point — an ideal 1 mA load into a W=1 µm device pushes the
  output to ~13 V. It needs W ≈ 20–25 µm, or a smaller load current.

### Units and measurement plots
- **Search result vs last run.** `sizes.json` records whatever the *last* run
  simulated, so `asz run`/`asz plot` overwrite it. The sizing loop therefore
  writes its own `best_sizes.json`, and `example_plot_best.py` reads that --
  otherwise an intervening `asz plot` silently made it plot the wrong circuit.
- `c424e64` Document units and plots across the READMEs and the guide.
- `1f95915` **Measurement plots.** `plotting.py` with one plotter per analysis
  (`PLOTTERS`), `Design.plot()`/`plot_dir`, `asz plot`, and
  `src/example_plot_best.py`, which re-simulates the sizes the loop settled on
  (read back from `sizes.json`) and writes annotated PNGs.
- `24ae8f7` **Default units.** Every measurement key names its own unit
  (`gbw_mhz`, `power_uw`, `vnoise_nv_rthz`); `units.py` is the registry. Added
  `diso_amp_NOISE`, which made the noise density the binding spec for the
  example.

### Topologies split from testbenches
- `2907736`, `a36d88b` Documentation for the split.
- `ed3eed7` Loop tunables moved to `example_sizing_loop.yaml`; `Xschem.netlist`
  stopped comparing timestamps (unreliable inside one filesystem tick).
- `d6d65a6` **The split.** `topologies/<name>/` holds one circuit (`.sch`,
  `.sym`, `config.yaml`); `simulations/` became `testbenches/` holding standard
  circuit-agnostic setups; `connector.py` binds them at netlist level. The
  sizing script moved to `src/`.

### Framework foundation
- `9a9f4f2` **Initial framework.** `analog_sizing` package and the `asz` CLI
  driving ngspice and Xschem inside the container: runtime discovery of repo
  root, bind mount and PDK root; surgical `.sch` editing; raw-file reader;
  read-only guard on `lookup_tables/`.
