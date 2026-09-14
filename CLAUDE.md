# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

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
asz open example_ota_5t      # the ONLY command that opens a GUI window
asz exec -- <cmd>            # run anything inside the container
```

There is **no test suite**. Verification is:

1. `asz doctor` — must print "all checks passed";
2. `conda run -n gmid --no-capture-output python src/example_sizing_loop.py`
   — the full flow over 16 candidates. At default sizes the circuit gives
   ~38.4 dB gain and Vout ~0.596 V; the best candidate meeting every spec is
   ~104 MHz GBW at ~31.7 dB, ~81° PM, ~153 µW.

After editing `pyproject.toml` dependencies, re-run `setup_env`. Editing files
under `src/` needs no reinstall (editable install).

## Architecture

```
Design (workflow.py)      topology folder in -> sized circuit + measurements out
  ├── Connector (connector.py)   binds a topology to a standard testbench
  ├── Schematic (schematic.py)   parse/rewrite Xschem .sch parameters
  ├── Xschem (xschem.py)         headless netlisting, GUI launch
  └── Ngspice (ngspice.py)       batch runs -> SimResult (rawfile.py parses .raw)
        └── Container (container.py)   docker exec + host<->container paths
              └── Config (config.py) / paths.py   discovery and settings
```

### Topologies and testbenches are separate user content

- `topologies/<name>/` — **one circuit**: `<name>.sch` (circuit only: ports,
  devices, default sizes — no sources, stimuli or directives), `<name>.sym` (the
  port list), `config.yaml` (interface, port map, conditions, specs).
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
- Testbench names are derived: `<si|di><so|do>_<kind>_<analysis>`, from
  `interface.input`/`output`/`kind` and `analyses` in `config.yaml`.

### The measurement contract

A testbench echoes `MEAS <key> <value>` lines; `parse_measurements()` harvests
them from the ngspice log and `TopologyConfig.check_specs()` compares them to
`specs:`. Adding a measurement needs no framework change.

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
`measurements.json`. Only `*.raw` waveforms are git-ignored (with
`!lookup_tables/**/*.raw`, since that curated data is tracked).

### Two different PDK copies

`pdks/sky130A/` in the repo is a vendored host-side copy (linguist-vendored,
GDS/MAG stripped). **Simulations never use it** — they use the container's
`$PDK_ROOT`.

## Conventions

- Files and folders named `example_*` are the single shipped demonstration
  (`topologies/example_ota_5t/`, `testbenches/diso_amp_*.sch`,
  `src/example_sizing_loop.py`). Keep it to one example.
- `.gitattributes` pins `*.sch`, `*.sym`, `*.spice`, `*.cir`, `*.log`, `*.sh` to
  LF — consumed inside the Linux container. Write them with `newline="\n"`.
- Commit to the `framework-setup` branch; do not commit to `main`.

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

## sky130 netlist gotchas (all cost real debugging time)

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
- The container's `~/.spiceinit` already sets `ngbehavior=hsa` and
  `ng_nomodcheck`, which sky130 requires.

## Reference

`docs/framework.md` is the full documentation: workflow, how to draw a topology
and a testbench, portability and overrides, CLI reference, Python API.
