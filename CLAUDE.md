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

python src/run.py status   # which circuit this run is for, and its progress
python src/run.py sizing   # write the gm/ID script, refine it against SPICE
python src/run.py optimize # search it with a particle swarm -- no simulation
python src/run.py signoff  # apply the winner and simulate it for real
python src/run.py all      # sizing, optimize and signoff in order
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
4. `asz run fdda` — the drawn defaults are the reference design's signed-off
   point: **74.51 dB gain, 2.149 MHz GBW, 69.97° PM, 1.094 V/µs slew,
   37.79 µW, Vout_cm 0.9497 V**. Noise reads 777 nV/√Hz against a 250 spec:
   that is expected, the reference design never met it either.
5. `python src/run.py status` — loads the run config, the circuit and the
   sizing map without simulating anything.

`conda run` mangles a multi-line `-c` script and buffers redirected output —
call the env's interpreter directly
(`C:/Users/<you>/.conda/envs/gmid/python.exe`) and pass `-u`.

Stage timings on this machine: one `sizing` attempt is 3 probes × 6
testbenches, about 2 minutes; `optimize` is roughly 6 minutes for 60
iterations of 20 particles; `signoff` is one pass of 6 testbenches.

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

### The flow keeps three kinds of knowledge apart

`src/run.py` runs four stages: read, size (`gmid_generation.py`), search
(`optimizer/`), sign off. It works on any circuit because nothing
circuit-specific is written into it:

| file | owns |
| --- | --- |
| `src/config.yaml` | which circuit, and how hard to search |
| `topologies/<design>/config.yaml` | what the circuit **is**, including `sizing.apply` |
| the generated sizing script | what the **method** is: which design variables exist |

**Pointing the flow at another circuit must stay a one-line change.** Anything
in `src/config.yaml` that would silently carry over is a bug: `gmid.script` is
derived from `design:` by `RunSettings.script_path` and should not be set, and
`pso.bounds` — keyed by the *sizing script's* variable names, which are rewritten
with the script — is reported when it names something the script does not
declare. Never reintroduce a hardcoded path or an example keyed to one circuit.

A variable reaches the schematic only through the circuit's `sizing.apply` map,
whose entries are `INSTANCE.PARAM` optionally scaled by `*factor`. One variable
drives a matched set; a bias source is reached exactly like a dimension. **Active
area is derived from that map** — the scale factors on each width sum to the
device count — so never restate an area formula anywhere else.

`min_width_um` / `max_width_um` are the window the PDK bins its models over.
Above the maximum ngspice stops with *could not find a valid modelname*, so a
size outside it is infeasibility, never something to clamp.

### The agent is in the loop, through files

Stages 2 and 3 ask Claude Code for something. `src/agent.py` writes a
self-contained brief to `results/<design>/agent/` and reads back one artifact —
a `.py` script or a `.json` decision. With no headless `claude -p` on PATH the
stage **stops and asks to be resumed**, which is the normal case from inside
Claude Code: write the reply file, re-run the stage, it picks up from
`flow/gmid_state.json`.

**The headless CLI must be able to write files.** `agent.command` carries
`--permission-mode acceptEdits` for one reason: a `-p` run has no terminal, so
anything that would raise a permission prompt is denied, and an agent denied a
write answers with a sentence *about* the prompt. That sentence lands in the
script path and fails to import, the stage calls it a bad script and refines,
and every remaining attempt hits the same wall. Do not drop the flag to
"tighten" the call; it grants the file tools only, not Bash.

Because the agent can write, it may answer by writing the reply file instead of
printing it — and then stdout is a covering note, not the artifact. `_ask_cli`
prefers whichever of the two *is* the artifact (`_is_artifact`: parses, and
binds a name) so a note can never overwrite a good script. The brief names the
reply path for exactly this reason. Both routes must keep working: printing is
what the contract asks for, writing is what an agent in a repo like this one
tends to do.

**Resolve the executable before launching it.** Windows will not start
`claude` by bare name: the CLI installs as a `claude.cmd` shim, `shutil.which`
finds it through PATHEXT, but `CreateProcess` -- what `subprocess` uses without
a shell -- does not apply PATHEXT and fails with *The system cannot find the
file specified*. `AgentBridge.resolved_command()` substitutes the full path, and
`cli_available` is defined in terms of it so the check and the launch can never
disagree. Do not "simplify" it back to `shutil.which(...) is not None`.

`_strip_fence` pulls the code out of a fenced block anywhere in a reply, not
just one wrapping the whole answer: a headless reply that opens with "Here is
the script:" would otherwise be written verbatim to a `.py` file that cannot
import. It leaves a reply alone when the text before the fence already looks
like code, so a script whose own docstring contains a fence survives.

A brief is only rewritten when its content changes. Do not "fix" that by always
writing it: the manual backend decides a reply is current by comparing
modification times, and a rewritten brief is permanently newer than the answer
written for it.

Never let an agent suggestion reach the search unchecked. `strategy.sanitise()`
clamps every coefficient step and every bound change, and `heuristic()` makes
the same decision on the same evidence when no agent answers, so the flow never
*requires* one.

### A generated script is an interface, not code we own

`src/sizing_script.py` loads it, checks that it declares `VARIABLES` and
`size()`, and wraps every call: an exception becomes one infeasible candidate,
and stdout is swallowed because PyGMID prints a line each time an interpolation
leaves the table. `size()` must return specs already in the project's default
units — nothing rescales them.

Only `src/gmid_scripts/INSTRUCTIONS.md` is authored by hand. The scripts beside
it are the loop's output and are expected to be rewritten wholesale.

### Infeasible is not one thing

The search ranks by `Candidate.score` in three tiers: feasible by objective,
sized-but-missing-a-spec by normalised violation, unsizable last. Collapsing the
last two — which the reference flow did by scoring both infinity — means the
swarm chases points that tell it nothing and cannot start until a feasible
population exists by luck. Keep the tiers ordered.

### The run log is the argument, not the numbers

`results/<design>/reasoning/log.md` records *why* a run went the way it did,
in prose, in the order it was decided: what the model was asked, the reasoning it
recorded, the evidence that came back, what it concluded. Everything else records
*what happened*.

Three rules. **Nothing in the flow reads it back** — it exists to be read by a
person, so it may be deleted at any time without affecting a run. **Every entry
names who decided**, agent or built-in rules, because a reader cannot otherwise
tell a model's judgement from a fallback. **A stage that fails still logs**;
a search that found nothing is exactly when the reasoning is worth keeping.

Add an entry wherever a new decision point appears. `src/reasoning.py` is the
only place that writes there.

**The one exception to "not the numbers" is what the agent cost.** Every entry
ends with the tokens, dollars and wall time of the calls made since the previous
entry, plus the running total, because whether a flow is worth running again is
partly a question about its bill. Those come from `agent.UsageLedger`, a single
per-process ledger every `AgentBridge` records into, and the log slices it with
`since(mark)` — so a new stage gets cost reporting for free and must never start
threading usage through its own signatures.

Only `--output-format json` reports usage; the envelope is unwrapped by
`_unwrap_envelope` on the way in, so nothing downstream sees the difference. Under
`text` the calls are still counted and the entry says the cost is unknown. **Never
estimate it** — a log that guesses its own numbers is worse than one that admits
it cannot see them.

**A usage limit gets its own entry.** Running out of budget says nothing about the
circuit, and a half-finished log that does not distinguish it from a run that
stopped because the method was failing invites exactly the wrong conclusion.
`run.py` writes that entry from `SESSION.limits` when a stage dies of an
`AgentError`, and swallows any failure to do so — the original error is the story.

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
  survive goes in its own file (`best_sizes.json`, written only by the search).
  The flow's own reports live under `results/<design>/flow/` and its briefs
  under `results/<design>/agent/`.
- **Two PDK copies**: `pdks/sky130A/` in the repo is a vendored host-side copy.
  Simulations never use it — they use the container's `$PDK_ROOT`.

## Conventions

- `example_*` files are the shipped demonstration of the *framework*
  (`topologies/example_ota_5t/`). Keep it to one. `topologies/fdda/` is the
  worked example of the *flow*.
- **A socket carries the widest interface of its kind.** `dut_amp` has two
  input pins; an FDDA needs four, so its kind is `fdda` and it plugs into
  `dut_fdda`. Widening an existing socket would break every design using it.
- For a matched fully differential stage, the classical CMRR and PSRR divide
  by a conversion that is **zero by symmetry**: SPICE returns its own noise
  floor, ~200 dB, whatever the sizes are. `cmrr_db`/`psrr_db` are reported
  because the specs were written against them; `cmrr_cm_db`/`psrr_cm_db`
  divide by the common-mode response and are the ones that depend on the
  devices. Size against those.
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

`docs/optimizer-guide.md` is the user-facing guide to running the flow: what has
to be running first, every key of `src/config.yaml` and which are
circuit-specific, how to switch circuits, how to answer a brief by hand, and a
symptom-to-file troubleshooting table. Keep it in step with `src/config.yaml`.

`docs/framework.md` is the full documentation: workflow, how to draw a topology
and a testbench, sizing configs, units, plots, portability and per-machine
overrides, CLI reference, Python API. Each directory also has its own README.
