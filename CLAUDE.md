# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

LLM-assisted analog circuit sizing. Python runs on the **host** in a conda
environment (`gmid`); ngspice, Xschem and the PDKs run inside the
**IIC-OSIC-TOOLS docker container**. The `analog_sizing` package is the bridge.
The flow is headless — the Xschem GUI is used only by a human, to draw the
inputs and to review the sized output.

## Commands

```bash
# One-time: install editable into the gmid env, then health-check
powershell -ExecutionPolicy Bypass -File scripts\setup_env.ps1   # Windows
./scripts/setup_env.sh                                           # Linux/macOS

conda activate gmid   # or prefix everything: conda run -n gmid --no-capture-output

asz status                 # repo / mount / PDK as discovered on THIS machine
asz doctor                 # 9 end-to-end checks; must print "all checks passed"
asz designs                # topologies, flagging incomplete ones
asz devices <design>       # interface, ports, devices, bias, specs
asz run <design>           # connect to its testbenches and simulate
asz run <design> -t diso_amp_AC -s M1.W=16 -s V1.value=0.8   # one tb, with values
asz plot <design>          # simulate and write plots to results/<design>/plots/
asz open <design>          # the ONLY command that opens a GUI window
asz exec -- <cmd>          # run anything inside the container

python src/example_sizing_loop.py [config.yaml]   # search; default is the OTA
python src/example_plot_best.py   [config.yaml]   # re-simulate the winner, plot
```

Editing `src/` needs no reinstall (editable install); changing `pyproject.toml`
dependencies means re-running `setup_env`.

## Verifying a change

There is **no test suite**. Verify with:

1. `asz doctor` — "all checks passed".
2. `asz run example_ota_5t` — at the drawn default sizes this is a stable
   regression anchor: **38.35 dB gain, 17.66 MHz GBW, 87.87° PM, Vout 0.596 V,
   859 nV/√Hz**. These numbers have survived every refactor so far; if they move,
   something broke.
3. `asz run cs_amp` and `asz plot <design>` for the second circuit and the
   plotting path.

A full sizing search is slow (tens of candidates × 3 testbenches, ~10 min) and
its output buffers badly through `conda run` when redirected — run it with
`python -u` in a terminal, not as a captured subprocess.

## Architecture

```
Design (workflow.py)      topology folder in -> sized circuit + measurements out
  ├── connector.py    binds a topology to a standard testbench, at netlist level
  ├── schematic.py    parse/rewrite Xschem .sch parameters
  ├── xschem.py       headless netlisting, GUI launch
  ├── ngspice.py      batch runs -> SimResult (rawfile.py parses .raw)
  ├── units.py        default units; the registry behind every measurement key
  ├── plotting.py     annotated measurement plots, one plotter per analysis
  └── fsutil.py       host-side writes that retry
        └── container.py   docker exec + host<->container path translation
              └── config.py / paths.py   settings and runtime discovery
```

## Contracts that are easy to break

### Topologies and testbenches never reference each other

- `topologies/<name>/` is **one circuit**: `<name>.sch` (devices, default sizes
  **and its own biasing**), `<name>.sym` (the port list), `config.yaml`
  (interface, port map, conditions, specs).
- `testbenches/<tb>.sch` are **standard, circuit-agnostic** measurement setups.
  They instantiate a placeholder symbol (`dut_amp.sym`) as the DUT and supply
  the stimulus, the rails and the load.
- Do not fix a connection problem by making a testbench mention a circuit, or
  vice versa. The binding is `config.yaml`'s job.

### Ports are signal I/O and supply rails only

A bias voltage or current is part of the circuit and lives inside it as a
`vsource`/`isource` instance — never a port for a testbench to drive.

Bias instances are tunable exactly like device sizes, because they are just
instances with a `value` parameter: `set_sizes({"V1": {"value": 0.75}})`,
`asz run cs_amp -s I0.value=30u`. `Design.bias` lists them; `asz devices` shows
them under *bias*. A search should sweep them alongside geometry — the value
drawn in the `.sch` is only a default.

### How the connector works

Netlisting a testbench alone leaves an **empty** `.subckt dut_amp <ports>`.
`connector.build_deck()` fills it with a call to the topology, ordering nets by
the **topology `.sym`'s pin order** (that is what `@pinlist` expands to) and
mapping names via `interface.ports`. It then appends the topology subcircuit and
prepends `.lib` / `.param` / `.temp`.

- The `.lib` line comes from the framework, never from a testbench.
- Conditions reach testbenches as `.param` names: `'VDD_V'`, `'CL_F'`, never
  literals. Constants describing *the measurement* (a noise spot frequency)
  belong in the testbench's own `.control` block.
- Testbench names are derived: `<si|di><so|do>_<kind>_<analysis>`.
- A socket carries the widest interface of its kind, so a circuit maps the ports
  it lacks to **`NC`** (`Interface.connected` / `.unconnected`). `NC` ports stay
  wrapper ports — the testbench ties them off with `noconn` — but are not passed
  to the circuit. Every port the circuit's symbol *has* must still be mapped.

### Measurements and units

A testbench echoes `MEAS <key> <value>` lines; `parse_measurements()` harvests
them and `TopologyConfig.check_specs()` compares them to `specs:`. Adding a
measurement needs no framework change.

**The value must already be in the project's default unit, and the key must name
that unit.** Nothing rescales it afterwards.

| quantity | unit | key suffix |
| --- | --- | --- |
| gain, CMRR, PSRR | dB | `_db` |
| gain-bandwidth product | MHz | `_mhz` |
| power | microwatt | `_uw` |
| voltage noise density | nV/√Hz | `_nv_rthz` |
| current noise density | pA/√Hz | `_pa_rthz` |

`units.py` maps a key to its symbol, factor to SI, and plot-axis label; unknown
keys fall back to a suffix table. Use `format_value(key, value)` when printing.

A spec that can pass for the wrong reason is worse than one that fails — an
operating point outside the rails passed everything until `vout_v` bounds were
added to `cs_amp`. Bound the operating point when a circuit can run away.

### Sizing configs are data-driven

`src/*_sizing.yaml` carries `sweep` plus an `apply` map naming `INSTANCE.PARAM`
targets, so one variable can drive a matched pair and a bias source is reached
like a dimension. Nothing circuit-specific belongs in the loop script; both
scripts take the config path as `argv[1]`.

### Nothing about one machine may be hardcoded

`config.toml` is committed and must stay machine-neutral. Three things are
**discovered at runtime**: the repo root (`paths.find_repo_root`), the bind
mount (`Container.mount` — the mount *containing the repo* wins, whatever its
destination is called), and the PDK root (the container's `$PDK_ROOT`).
Overrides go in `config.local.toml` (git-ignored) or `ANALOG_SIZING_*` env vars.
A new machine-dependent setting gets an empty default and is discovered.

Netlists reference models as `$PDK_ROOT/sky130A/...` — ngspice expands it and
Xschem passes it through verbatim.

### Other invariants

- **Paths**: everything accepts repo-relative or absolute *host* paths;
  `Container.to_container()` maps them across the mount (case-insensitive on
  Windows, normalizing Docker Desktop's `/run/desktop/mnt/host/c/...`).
- **Container commands use `bash -c`, not `bash -l`** — the image's login
  profile prints `[INFO]` banners that corrupt captured stdout.
- **`Schematic` edits are surgical** and folded in lazily by `_sync()`. Any read
  must go through the properties that call it (`text`, `instances`,
  `__getitem__`), or writes read back as their old values. `Instance` objects
  are invalidated by an edit. A device is "sizable" if it has both `W` and `L`.
- **`Xschem.netlist()` deletes its output first** and requires it afterwards.
  Do not reintroduce a timestamp comparison: two runs in a tight loop can land
  inside one filesystem timestamp tick.
- **All host-side writes go through `fsutil.write_text`**, which retries. A file
  the container just wrote can be briefly locked, and Windows then reports
  `OSError: [Errno 22]` on a valid path — enough to kill a long search.
- **`lookup_tables/` is read-only.** Every write goes through
  `Config.check_writable()`. New write sites must be routed through it too.
- **`results/` is committed** — sized circuits, decks, logs, JSON, plots; only
  `*.raw` is ignored. `sizes.json` / `measurements.json` describe *the last run*
  and any `asz run`/`asz plot` overwrites them; a search result that must
  survive goes in its own file (`best_sizes.json`, written only by the loop).
- **Two PDK copies**: `pdks/sky130A/` in the repo is a vendored host-side copy.
  Simulations never use it — they use the container's `$PDK_ROOT`.

## Conventions

- `example_*` files are the shipped demonstration (`topologies/example_ota_5t/`,
  `src/example_sizing_loop.py`, `src/example_plot_best.py`). Keep it to one.
- `.gitattributes` pins `*.sch`, `*.sym`, `*.spice`, `*.cir`, `*.log`, `*.sh` to
  LF — they are consumed inside the Linux container. Write with `newline="\n"`.
- Do not edit files under `topologies/` or `testbenches/` without being asked:
  they are user-drawn content. Report circuit problems rather than "fixing" them.

## Xschem file-format facts

- Symbol attributes (`type=subcircuit`, `format=`, `template=`) go in the
  **`K {}`** block, not `G {}`. In `G {}` the symbol silently netlists to
  nothing.
- A symbol's `B 5 ... {name=X dir=...}` lines, **in file order**, are the
  subcircuit port order (`@pinlist`).
- Escaped double quotes inside a `code_shown` value get mangled. Use unquoted
  `echo MEAS key $&vec`.
- Connectivity is geometric: a wire endpoint must land exactly on a pin. Split
  wires at T-junctions so every endpoint coincides.

## sky130 / ngspice gotchas

- Use `libs.tech/combined/sky130.lib.spice`, **not** `libs.tech/ngspice/...` —
  the latter fails in ngspice 47 with `Undefined parameter [l]`.
- **Never name a top-level `.param` `LN`** — it collides with the model cards
  and the deck dies with `Undefined parameter [swx_nrds]`.
- A bare `write` saves only the *current* plot; `set appendwrite` between
  analyses keeps both.
- `.option savecurrents` makes `save all` request device currents that do not
  exist in AC; `write` then aborts with "no writable vector found".
- Per-instance operating point: `save @m.xm1.msky130_fd_pr__nfet_01v8[gm]` —
  inner name is `m<model>` for `XM1`.
- **`meas` does not work on noise plots.** Index the vector instead:
  `index = points_per_decade * log10(fspot/fstart)`, then
  `inoise_spectrum[$&idx]`.
- ngspice noise vectors are **amplitude** densities (V/√Hz), not V²/Hz.
- **Phase margin is measured relative to the low-frequency phase**:
  `pm_deg = 180 + (ph_ugb - ph_dc)`, with `cph()` (unwrapped), not `ph()`. An
  inverting stage starts at 180°, so the naive form reported 272° for a
  common-source amp that actually had 92° — and it *passed* a `min: 60` spec.
- The container's `~/.spiceinit` already sets `ngbehavior=hsa` and
  `ng_nomodcheck`, which sky130 requires.

## Reference

`docs/framework.md` is the full documentation: workflow, how to draw a topology
and a testbench, sizing configs, units, plots, portability and per-machine
overrides, CLI reference, Python API. Each directory also has its own README.
