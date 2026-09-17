# Running the optimizer

How to size a circuit with this repository, start to finish: what to install,
what has to be running before you begin, how to configure a run, and what comes
out.

This guide is about **the flow** (`src/run.py`). For how the framework itself
works — netlisting, the connector, the `asz` CLI, the Python API — see
[framework.md](framework.md).

---

## 1. What has to be running

Three things, in this order. Nothing in the flow starts them for you except the
container, and only if it already exists.

### Docker Desktop

ngspice, Xschem and the PDKs live inside the **IIC-OSIC-TOOLS** container. Start
Docker Desktop and leave it running. Everything else fails with a confusing
error if it is not up, so check first:

```bash
docker version
```

### The container

```bash
docker start iic-osic-tools_xserver
```

The flow starts a stopped container itself (`docker.autostart` in
`config.toml`), but it cannot create one that has never existed. If
`docker ps -a` does not list it, follow the IIC-OSIC-TOOLS instructions to
create it, mounting the directory that contains this repository.

### The conda environment

One-time, from the repository root:

```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup_env.ps1   # Windows
```
```bash
./scripts/setup_env.sh                                           # Linux/macOS
```

This installs the package editable into the `gmid` environment and runs
`asz doctor`. Re-run it whenever `pyproject.toml` dependencies change; editing
anything under `src/` needs no reinstall.

### The Claude Code CLI — only for unattended runs

`python src/run.py all` runs start to finish without stopping **only** if a
headless `claude` is on PATH. Without it the flow still works, but each brief
stops the stage and waits for you to answer it (see
[§6](#6-where-the-llm-fits)).

```bash
python -c "import shutil; print(shutil.which('claude'))"
```

A path means you are set. `None` means the flow will use the file protocol,
whatever `agent.backend` says.

Two things catch people out:

* **A terminal opened before the install still has the old PATH.** Open a new
  one. This is the usual reason a freshly installed CLI "isn't there".
* **Check it with the command above, not with `where claude`.** What matters is
  whether *Python* can find it, and the conda environment's `PATH` is what the
  flow actually searches.

`python src/run.py status` reports this for you and says outright whether `all`
can run unattended.

### Check everything at once

```bash
conda activate gmid
asz doctor                  # docker, container, mount, PDK, ngspice, xschem
python src/run.py status    # the circuit, the sizing map, and the agent
```

`asz doctor` must print **`all checks passed`**. If a line fails, fix that line
before going further — every later error will be a worse-disguised version of
the same problem.

`run.py status` then answers the question `doctor` cannot: whether *this run* is
set up. It names the circuit it will size, the design variables it will drive,
and whether `all` can run unattended or will stop at each brief.

> **Windows note.** `conda run` mangles multi-line `-c` scripts and buffers
> redirected output. Call the environment's interpreter directly
> (`C:/Users/<you>/.conda/envs/gmid/python.exe`) and pass `-u` for anything
> long-running.

---

## 2. What the flow does

```
python src/run.py status      # 1. what this run is for, and where it has got to
python src/run.py sizing      # 2. write the gm/ID script, refine it against SPICE
python src/run.py optimize    # 3. search it with a particle swarm -- no simulation
python src/run.py signoff     # 4. simulate the winner for real
python src/run.py all         # 2, 3 and 4 in order
```

| stage | simulates? | asks the model? | typical time | produces |
| --- | --- | --- | --- | --- |
| `status` | no | no | instant | nothing; it only reports |
| `sizing` | yes | once per attempt | **10-30 min per attempt** | `src/gmid_scripts/<design>_sizing.py` |
| `optimize` | **no** | every few iterations | ~6 min | `results/<design>/best_sizes.json` |
| `signoff` | yes | no | ~1 min | the sized `.sch`, plots, the final report |

**`sizing` is slow, and most of it is the model thinking.** Deriving a sizing
flow for a real circuit from its netlist is a hard task with a long brief; ten
to thirty minutes for one attempt is normal, and only about two of those minutes
are simulation. With `max_attempts: 8` an unattended `all` is a **multi-hour
job**, not a command you wait on.

The stage prints elapsed time every thirty seconds while the model works, so a
long wait is visibly a wait rather than a hang. If you would rather cap it, lower
`gmid.max_attempts`, or run the stages separately.

Run `status` first, always. It loads the run configuration, the circuit and the
sizing map, and tells you what is missing — without touching the simulator.

`all` stops at the first stage that does not complete, which is usually what you
want: there is no point searching a script that does not yet agree with SPICE.
To carry on anyway, run `optimize` on its own.

---

## 3. Configuring a run: `src/config.yaml`

**This is the only file you edit to point the flow at a different circuit.**
Everything about the circuit itself lives beside the circuit; see
[§5](#5-configuring-a-circuit) and
[topologies/README.md](../topologies/README.md).

### The one line that matters

```yaml
design: fdda
```

A folder under `topologies/` carrying `<name>.sch`, `<name>.sym` and a
`config.yaml` with a `sizing:` block. `asz designs` lists the candidates;
`python src/run.py status` checks that the one you named is complete.

### Everything else, by section

#### `lookup_tables:` — the gm/ID data

```yaml
lookup_tables:
  nch: lookup_tables/sky130_lookup/nfet_01v8.mat
  pch: lookup_tables/sky130_lookup/pfet_01v8.mat
```

PyGMID `.mat` files, relative to the repository root. The keys are free-form —
they become the names the generated script loads the tables under. Add a row per
device flavour the circuit uses; a design with low-Vt devices wants
`nch_lvt`/`pch_lvt` rows too. `lookup_tables/` is read-only and the flow only
ever reads it.

#### `gmid:` — how hard to try for a trustworthy script

```yaml
gmid:
  # script: src/gmid_scripts/<design>_sizing.py   # derived; set only to override
  instructions: src/gmid_scripts/INSTRUCTIONS.md
  max_attempts: 8
  probes: 3
  tolerance:
    relative: 0.30
    db: 4.0
    deg: 12.0
  skip_specs: [cmrr_db, psrr_db]
```

| key | what it controls |
| --- | --- |
| `script` | where the generated script lands. **Leave it out** — it derives from `design:`, which is what keeps switching circuits to one line |
| `instructions` | the standing brief. Circuit-independent; you should not need to change it |
| `max_attempts` | how many generate → simulate → compare → refine rounds to allow |
| `probes` | design points checked per attempt. Each runs *every* testbench, so this is the main cost knob |
| `tolerance` | when a script is accepted. `_db` keys judged in dB, `_deg` in degrees, everything else as relative error |
| `skip_specs` | specs the script is not asked to predict — **circuit-specific, revisit it** |

Tolerances are deliberately loose. The script only has to *rank* designs so a
swarm can search it; stage 4 re-simulates the winner anyway. Tightening them
buys accuracy at the cost of many more attempts.

`skip_specs` needs judgement. List a spec here when no analytical value could
agree with what SPICE reports. The shipped example excludes `cmrr_db` and
`psrr_db` because for a *matched fully differential* stage the quantity they
divide by is zero by symmetry, so SPICE returns its own noise floor (~200 dB)
whatever the sizes are. **A single-ended circuit has no such problem and should
list nothing.**

#### `pso:` — how hard to search

```yaml
pso:
  particles: 20
  iterations: 60
  objective: area_um2
  seed: 1
  inertia: 0.7
  cognitive: 1.7
  social: 1.7
  max_velocity_updates: 5
  bounds:            # optional, and circuit-specific
    gm_ID_1: [15.0, 22.0]
  strategy:
    every: 5
    max_coefficient_step: 0.6
    min_bound_fraction: 0.15
    allow_widening: true
```

`objective` must be a key the sizing script returns under `specs`. `area_um2` is
always available — the framework derives it from the circuit's `sizing.apply`
map when the script does not predict it.

`seed: null` draws a fresh seed each run; a number makes the search reproducible.

**`bounds` is the one part that does not survive a change of `design:`.** Its
keys are the *sizing script's own variable names*, and the script is rewritten
whenever the circuit changes. Delete the block when you switch circuits and let
the script's declared ranges stand — the search prints a warning for any name
that no variable answers to. `python src/run.py status` lists the variables the
current script declares.

`strategy` bounds what the model is allowed to do to the search; see
[§6](#6-where-the-llm-fits).

#### `signoff:`

```yaml
signoff:
  plots: true
  strict: false
```

`strict: true` makes the run fail when the simulated design misses a spec the
script predicted it would meet. `false` records the miss and carries on, which
is the more useful default — that gap is the next sizing attempt's input.

#### `agent:` — how to reach Claude Code

```yaml
agent:
  backend: auto
  command: ["claude", "-p", "--output-format", "json",
            "--permission-mode", "acceptEdits"]
  wait_seconds: 0
```

| key | what it controls |
| --- | --- |
| `backend` | how to reach the model, below |
| `command` | the CLI and its flags. **A Windows path here needs forward slashes or single quotes** -- a backslash inside a double-quoted YAML string is an escape character. **Keep `--permission-mode acceptEdits`**: see below |
| `timeout_seconds` | how long one call may take. 3600 by default, because deriving a sizing flow genuinely takes tens of minutes |
| `heartbeat_seconds` | how often the stage prints that it is still waiting |
| `wait_seconds` | for `manual`: poll for the reply this long instead of stopping |

| backend | behaviour |
| --- | --- |
| `auto` | headless CLI if `claude` resolves on PATH, otherwise the file protocol. The default |
| `cli` | always run `claude -p` as a subprocess. Fully automatic |
| `manual` | always the file protocol: the brief is written and the stage stops until you answer it |
| `off` | never ask. The search falls back to its built-in rules; `sizing` cannot run |

`wait_seconds: 0` makes a `manual` stage stop immediately and ask to be resumed.
Set it to poll for the reply instead.

##### Why the CLI needs `--permission-mode acceptEdits`

A `-p` run has no terminal, so there is nobody to answer a permission prompt
and anything that would raise one is denied. An agent denied a file write does
not fail loudly — it answers with a *sentence about the prompt*, which is then
written to the script path and fails to import. The stage reads that as a bad
script and refines, so the same wall is hit on every attempt until
`max_attempts` runs out, with nothing to show but import errors in the log.

`acceptEdits` pre-approves the file tools and nothing else — it does not grant
Bash. The agent is not obliged to write anything: printing the answer is still
the primary route, and the brief names the reply file only as an alternative.
When both arrive, the one that is actually the artifact wins, so a covering
note printed alongside a written file is discarded rather than overwriting it.

##### Why the CLI is asked for `json`

`--output-format json` wraps the answer in an envelope that also carries the
token counts, the cost and the wall time. That envelope is the only source of
those numbers, and it is what lets `reasoning/log.md` end each entry with what
the decision cost. The envelope is unwrapped before anything downstream sees
it, so the two formats are interchangeable — switch back to `text` and the run
log simply records the calls as unmeasured rather than guessing at them.

---

## 4. Switching to another circuit

The flow is not specific to any one topology. To size a different circuit:

1. **Draw it** under `topologies/<name>/` and write its `config.yaml`
   ([§5](#5-configuring-a-circuit)).
2. **Check it**: `asz devices <name>` then `asz run <name>` — the circuit must
   simulate at its drawn sizes before any of this is worth starting.
3. **Point the flow at it**: change `design:` in `src/config.yaml`.
4. **Revisit the two circuit-specific keys**: `gmid.skip_specs` and
   `pso.bounds`. Delete `bounds` unless you have a reason for it; the generated
   script declares its own ranges.
5. `python src/run.py status`, then `python src/run.py all`.

Nothing under `src/optimizer/`, `src/gmid_generation.py` or
`src/gmid_scripts/INSTRUCTIONS.md` changes — none of them knows about any
particular circuit. A new sizing script is generated for the new circuit from
its netlist, and the swarm takes its variables from whatever that script
declares.

---

## 5. Configuring a circuit

Full detail in [topologies/README.md](../topologies/README.md); the summary:

```yaml
name: fdda
description: >
  One or two sentences. This goes into the brief, so it is worth writing.

interface:                  # picks which testbenches apply
  input: differential       # single_ended | differential
  output: differential
  kind: fdda                # <in><out>_<kind>_<analysis>.sch
  dut_symbol: dut_fdda      # the socket those testbenches instantiate
  ports:                    # standard port -> this circuit's port, or NC
    INPP: V_PP              # ... one row per port the socket offers; every
    OUTP: V_OP              #     port your symbol has must appear, and a
    VDD: VDD                #     socket port your circuit lacks maps to NC
    VSS: VSS

analyses: [AC, OP, SLEW, CMRR, PSRR, NOISE]

conditions:                 # reach testbenches as .param names
  VDD_V: 1.8
  VCM_V: 0.9
  CL_F: 2p
  temp: 27
  corner: tt

specs:                      # checked against the MEAS values testbenches echo
  gain_db:   {min: 72}
  power_uw:  {max: 40}
  vout_cm_v: {min: 0.75, max: 1.05}

sizing:                     # only needed for the automated flow
  apply:
    W_1: [MP1.W, MP2.W, MP3.W, MP4.W]
    L_1: [MP1.L, MP2.L, MP3.L, MP4.L]
    W_8: [MP13.W, MP9.W*0.5, MP10.W*0.5]
    V_B1: [V1.value]
  min_width_um: 0.42
  max_width_um: 1010
```

Four things are worth knowing before you write one:

**Every spec value is already in the project's default unit, and the key says
which** — `gbw_mhz` in MHz, `power_uw` in microwatts. Nothing rescales anything.

**Bound the operating point.** A spec that can pass for the wrong reason is
worse than one that fails. Give the circuit `vout_v` or `vout_cm_v` limits so a
bias point that has run past the rails cannot report a healthy small-signal gain
and pass.

**`sizing.apply` is the only place that knows which devices are a matched set.**
Targets are `INSTANCE.PARAM`, optionally scaled by `*factor` for a device that
carries a fraction of the current. A bias source is reached exactly like a
dimension — `V_B1: [V1.value]` — so the search tunes the operating point along
with the geometry. Active area is derived from this map.

**The width limits are the PDK's model bins**, not preferences. Above the
maximum ngspice stops with *could not find a valid modelname* and there is no
circuit to measure at all.

---

## 6. Where the LLM fits

Two stages hand a decision to Claude Code. Both go through the same file
protocol, so a run is inspectable afterwards.

**Stage 2 — writing the sizing script.** The model is given the circuit's
netlist, its specifications, the variables it must produce, and the PyGMID
reference, and derives a gm/ID sizing flow. The framework applies the sizes that
flow produces to the real schematic, runs every testbench, and hands back a
table of predicted against simulated with the signed error on each spec at each
probe point. The next attempt corrects the *model*.

**Stage 3 — steering the search.** The model is given the swarm's telemetry —
feasible fraction, diversity, stagnation, how the best and mean have moved,
which spec the rejections keep failing — and answers with coefficients, a
scatter fraction and new variable windows, **with a reason**.

Nothing it suggests is trusted blindly. `pso.strategy` clamps every coefficient
step and every bound change, so a bad suggestion costs an iteration rather than
the run, and a built-in heuristic makes the same decision on the same evidence
when no agent answers. **The flow never requires an agent to complete** — only
stage 2 does, because there is no script without one.

### Answering a brief by hand

With no headless `claude` on PATH — the normal case when you are already inside
Claude Code — a stage writes its brief and stops:

```
stage 'sizing' is waiting for Claude Code.

  brief  : results/fdda/agent/gmid/gmid_01_request.md
  answer : results/fdda/agent/gmid/gmid_01_reply.py

Read the brief, write the answer to that path, then run
  python src/run.py sizing
again -- the stage resumes where it stopped.
```

The brief is self-contained: everything needed to answer it is in that one file.
Write the reply to the named path and re-run the stage; it picks up from
`results/<design>/flow/gmid_state.json`.

`--restart` forgets previous attempts and starts from attempt 1.

---

## 7. What a run leaves behind

```
results/<design>/
    best_sizes.json             the search result -- no asz run overwrites this
    <design>_sized.sch          the sized circuit -- open this in Xschem
    <testbench>.spice/.log/.raw the decks actually simulated
    plots/*.png                 annotated measurement plots
    sizes.json                  sizes the LAST run used
    measurements.json           what the LAST run measured

    reasoning/log.md            WHY, in the order it was decided,
                                and what the agent spent   <- read this
    agent/gmid/*_request.md     every brief, and the reply to it
    agent/strategy/*.json
    flow/gmid_attempt_NN.md     predicted against simulated, per attempt
    flow/optimization_log.txt   every steering decision, with its reason
    flow/optimization_results.md
    flow/signoff_results.md     simulated beside predicted
    flow/convergence.png
```

**Start with `reasoning/log.md`.** Every other artifact records what
happened; the run log records why, in prose, in the order it was decided. It is
what turns "the search found 1349 µm²" into something you can judge. Each
entry also ends with what the agent spent reaching it -- tokens, dollars and
wall time -- and a run stopped by the session usage limit says so in its own
entry, so a short log never reads as a method that gave up.

`sizes.json` and `measurements.json` describe **the last run**, and any
`asz run` or `asz plot` overwrites them. A search result has to survive that,
which is why it goes in `best_sizes.json`.

---

## 8. When something goes wrong

| symptom | where to look |
| --- | --- |
| any confusing failure | `asz doctor` first — most are a stopped container |
| `no topology folder matching ...` | `asz designs`; the name in `design:` must be a folder under `topologies/` |
| `has no 'sizing.apply' block` | the circuit's `config.yaml` needs a `sizing:` section |
| the sizing loop never accepts | `flow/gmid_attempt_NN.md` — a constant error is a missing term, an error that varies with the design point is a term that should depend on something and does not |
| `no feasible design point` | `flow/optimization_log.txt` names which spec rejected each draw. A spec rejecting nearly every sized draw is either out of reach for the topology or being mispredicted |
| `pso.bounds names ... which the script does not declare` | bounds left over from another circuit; delete them |
| `all` stops at a brief instead of running through | no `claude` on PATH. Check with the command in [§1](#the-claude-code-cli--only-for-unattended-runs); a terminal opened before the install has the old PATH |
| `stage 'sizing' could not reach the agent` | `agent.backend: cli` but the CLI is not resolvable. The message names the three ways out |
| `all` stops after `sizing` with everything else unrun | the script has not converged, so the later stages are deliberately skipped. The message lists the options; `optimize` on its own goes ahead anyway |
| `sizing` prints `nothing to do: all N attempts were used` | the attempt budget is spent. **Running `sizing` again does not help** — it is the counter, not the tolerance, that stopped the loop. Raise `gmid.max_attempts` to carry on with the history intact, or `--restart` to begin again from attempt 1 and re-spend the whole budget |
| `sizing` sits for many minutes saying nothing new | normal -- the model is deriving the flow. It prints elapsed time every 30 s. Raise `agent.timeout_seconds` if it gives up too early |
| `... is not valid YAML` naming a backslash | a Windows path in `agent.command` inside double quotes. Use forward slashes, or single quotes |
| `<cli> has no budget left` | the CLI hit its session/usage limit. Transient: the brief is already written, so re-run the stage when the limit resets, or answer it by hand with `agent.backend: manual` |
| every attempt fails to import, and the reply file reads like a chat message about a permission prompt | `--permission-mode acceptEdits` is missing from `agent.command`. The headless agent is being denied the file write and is describing the denial instead of answering |
| `could not find a valid modelname` | a device wider than `max_width_um`; the circuit's `sizing:` block should bound it |
| sign-off misses a spec the search met | expected, and useful — it is the next sizing attempt's input. Re-run `sizing` |

---

## Reference

* [framework.md](framework.md) — the framework underneath: netlisting, the
  connector, the `asz` CLI, the Python API, sky130 gotchas.
* [../topologies/README.md](../topologies/README.md) — drawing a circuit and
  writing its `config.yaml`.
* [../testbenches/README.md](../testbenches/README.md) — writing a measurement
  setup.
* [../src/gmid_scripts/README.md](../src/gmid_scripts/README.md) — the sizing
  script contract.
* [../src/optimizer/README.md](../src/optimizer/README.md) — the swarm, the
  ranking and the strategy.
