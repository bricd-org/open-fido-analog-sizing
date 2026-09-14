# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

LLM-assisted analog circuit sizing. Python runs on the **host** in a conda
environment (`gmid`); ngspice, Xschem and the PDKs run inside the
**IIC-OSIC-TOOLS docker container**. The `analog_sizing` package is the bridge.
The sizing loop is headless — a human uses the Xschem GUI only to draw the input
schematic and to review the sized output.

## Commands

```bash
# One-time install (editable) into the gmid env, then health check
powershell -ExecutionPolicy Bypass -File scripts\setup_env.ps1   # Windows
./scripts/setup_env.sh                                           # Linux/macOS

conda activate gmid          # or prefix everything with: conda run -n gmid --no-capture-output

asz status                   # repo / mount / PDK as discovered on THIS machine
asz doctor                   # 9 end-to-end checks: docker, mount, tools, PDK files
asz designs                  # schematics waiting in topologies/
asz devices example_ota_5t   # sizable devices of a design
asz run example_ota_5t -s M1.W=16 -s M1.L=1   # size + netlist + simulate, headless
asz open example_ota_5t      # the ONLY command that opens a GUI window
asz exec -- <cmd>            # run anything inside the container
asz raw <file.raw>           # inspect an ngspice raw file
```

There is **no test suite**. Verification is:

1. `asz doctor` — must print "all checks passed";
2. `conda run -n gmid --no-capture-output python simulations/example_sizing_loop.py`
   — the full flow; it should report ~36 dB gain and ~63 MHz UGB for the best
   candidate, and write `results/example_ota_5t/`.

After editing `pyproject.toml` dependencies, re-run `setup_env`. Editing files
under `src/` needs no reinstall (editable install).

## Architecture

Three layers, each usable on its own:

```
Design (workflow.py)      drawn .sch -> sized .sch; owns the run directory
  ├── Schematic (schematic.py)   parse/rewrite Xschem .sch parameters
  ├── Xschem (xschem.py)         headless netlisting, GUI launch
  └── Ngspice (ngspice.py)       batch runs -> SimResult (rawfile.py parses .raw)
        └── Container (container.py)   docker exec + host<->container path translation
              └── Config (config.py) / paths.py   discovery and settings
```

### Nothing about one machine may be hardcoded

This is the invariant most easily broken. `config.toml` is committed and must
stay machine-neutral. Per machine, three things are **discovered at runtime**:

- **Repo root** (`paths.find_repo_root`): `$ANALOG_SIZING_ROOT` → the installed
  package's location → upward search for `config.toml`.
- **Bind mount** (`Container.mount`): `docker inspect` lists the container's
  mounts; the one *containing the repo* wins, whatever its destination is named.
  Deepest match wins. `host_mount`/`container_mount` in config are empty on
  purpose; setting them pins and disables discovery.
- **PDK root** (`Container.pdk_root`): the container's own `$PDK_ROOT`.

Per-machine overrides go in `config.local.toml` (git-ignored) or
`ANALOG_SIZING_*` env vars (see `ENV_OVERRIDES` in `config.py`). When adding a
setting that could vary by machine, give it an empty default and discover it.

Netlists must reference models as `$PDK_ROOT/sky130A/...` — ngspice expands the
variable and Xschem passes the line through verbatim.

### Path translation

Everything in the framework accepts repo-relative or absolute **host** paths;
`Container.to_container()` maps them across the mount (case-insensitively on
Windows, normalizing Docker Desktop's `/run/desktop/mnt/host/c/...` form). A
path outside the shared directory raises `ContainerError` listing the mounts
found — never let it fail inside the container instead.

Container commands run through `bash -c` (**not** `bash -l`): the image's login
profile prints `[INFO]` banners that corrupt captured stdout. `PATH` and
`PDK_ROOT` are exported explicitly in `Container._env_prelude`.

### Schematic editing is surgical

`Schematic` records byte spans for each `key=value` in a component's attribute
block and replaces only the values you change — an untouched file round-trips
byte for byte, so Xschem always accepts the result. Edits are queued and folded
in lazily by `_sync()`; **any read must go through the properties that call
`_sync()`** (`text`, `instances`, `__getitem__`), or writes made this session
read back as their old values. `Instance` objects are invalidated by an edit.

A device is "sizable" if it carries both `W` and `L` (case-insensitive).
Instance names (`M1`, `M2`, …) are the keys sizing scripts use.

### Design run directory

`Design` never modifies the input schematic. Sizes are applied to a copy in
`results/<design>/`, which is what gets netlisted, simulated and handed back.
`set_sizes()` re-applies the accumulated changes from the *original* drawing
each time, so a long loop cannot drift.

### Read-only directories

`lookup_tables/` is input-only. Every write the framework performs goes through
`Config.check_writable()`, which raises `ReadOnlyPathError` for paths inside
`workflow.read_only_dirs`. **New write sites must be routed through it too.**

### Generated outputs are tracked

`results/` and `simulations/results/` are committed — sized schematics,
netlists, logs, `sizes.json`, plots. Only `*.raw` waveforms are git-ignored
(with `!lookup_tables/**/*.raw`, since that curated data is tracked).

### Two different PDK copies

`pdks/sky130A/` in the repo is a vendored host-side copy (linguist-vendored,
GDS/MAG stripped). **Simulations never use it** — they use the container's
`$PDK_ROOT`. Don't wire one to the other.

## Conventions

- Files named `example_*` are the single shipped demonstration
  (`topologies/example_ota_5t.sch` + `simulations/example_sizing_loop.py`).
  Keep it to one example.
- `.gitattributes` pins `*.sch`, `*.sym`, `*.spice`, `*.cir`, `*.sh` to LF —
  these are consumed inside the Linux container. Write them with `newline="\n"`.

## sky130 netlist gotchas (all cost real debugging time)

- Use `libs.tech/combined/sky130.lib.spice`, **not** `libs.tech/ngspice/...` —
  the latter fails in ngspice 47 with `Undefined parameter [l]`.
- **Never name a top-level `.param` `LN`.** It collides with names inside the
  model cards; the whole deck dies with `Undefined parameter [swx_nrds]`.
  `LEN`, `LP`, `L_N` are fine.
- A bare `write` saves only the *current* plot. To keep an operating point and
  an AC sweep, `write`, then `set appendwrite`, then the next analysis, then
  `write` again.
- `.option savecurrents` makes `save all` request device currents that don't
  exist in AC; `write` then aborts with "no writable vector found".
- Per-instance operating point values are saved as
  `save @m.xm1.msky130_fd_pr__nfet_01v8[gm]` — inner name is `m<model>` for `XM1`.
- The container's `~/.spiceinit` already sets `ngbehavior=hsa` and
  `ng_nomodcheck`, which sky130 requires.

## Reference

`docs/framework.md` is the full documentation: workflow, how to draw a drivable
schematic, portability and overrides, CLI reference, Python API.
