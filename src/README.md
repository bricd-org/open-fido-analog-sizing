# Source

Two things live here: the framework package, and the flow that drives it.

## The framework

`analog_sizing/` connects the host (conda env `gmid`) to the IIC-OSIC-TOOLS
container:

| Module | Purpose |
| --- | --- |
| `config.py` | loads `config.toml` / `config.local.toml`; read-only path guard |
| `container.py` | docker lifecycle, host↔container path translation, `exec` |
| `schematic.py` | Xschem `.sch` reader/writer (surgical parameter edits) |
| `connector.py` | binds a topology to a standard testbench at netlist level |
| `workflow.py` | `Design`: drawn topology in, sized topology + measurements out |
| `units.py` | the project's default units, and the registry behind them |
| `plotting.py` | annotated measurement plots, one plotter per analysis |
| `ngspice.py` | batch ngspice runs returning `SimResult` |
| `rawfile.py` | ngspice `.raw` reader (binary/ASCII, real/complex) |
| `xschem.py` | headless netlisting and GUI launch |
| `fsutil.py` | host-side writes that retry through the bind mount |
| `cli.py` | the `asz` command line tool |

## The flow

```bash
python src/run.py status      # 1. what this run is for, and where it has got to
python src/run.py sizing      # 2. write the gm/ID script, refine it against SPICE
python src/run.py optimize    # 3. search it with a particle swarm -- no simulation
python src/run.py signoff     # 4. simulate the winner for real
python src/run.py all         # 2, 3 and 4 in order
```

| File | Role |
| --- | --- |
| `run.py` | the four stages, and the CLI over them |
| `config.yaml` | **which circuit, and how hard to search** |
| `settings.py` | loads that, plus the circuit it names |
| `agent.py` | the bridge to Claude Code, and the file protocol behind it |
| `sizing_script.py` | loads a generated script and checks its contract |
| `gmid_generation.py` | stage 2: generate → simulate → compare → refine |
| `optimizer/` | stage 3: the swarm, the evaluator and the search strategy |
| `gmid_scripts/` | `INSTRUCTIONS.md`, and whatever stage 2 last produced |

### Where knowledge lives

The flow works on any circuit because nothing circuit-specific is written into
it. Three files each own one kind of knowledge, and none of them duplicates
another:

| | says | example |
| --- | --- | --- |
| `src/config.yaml` | which circuit, how hard to search | 20 particles, 60 iterations |
| `topologies/<design>/config.yaml` | what the circuit **is** | `W_1` drives `MP1.W, MP2.W, MP3.W, MP4.W` |
| the generated sizing script | what the **method** is | `gm_ID_1` is a variable over 14 … 24 S/A |

So adding a second circuit means drawing it and writing its `config.yaml`;
`src/config.yaml` changes by one line, and nothing under `optimizer/` changes at
all.

### The `sizing:` block

`topologies/<design>/config.yaml` gains one section that the framework itself
does not interpret — it only carries it through:

```yaml
sizing:
  apply:
    W_1: [MP1.W, MP2.W, MP3.W, MP4.W]   # a matched set moves together
    L_1: [MP1.L, MP2.L, MP3.L, MP4.L]
    W_8: [MP13.W, MP9.W*0.5, MP10.W*0.5]  # half the current, half the width
    V_B1: [V1.value]                    # a bias source is reached the same way
  min_width_um: 0.42
  max_width_um: 1010
```

This is the only place that knows `MP1..MP4` are one device group. The active
area follows from it — the scale factors on each width sum to the device count —
so the area formula is derived rather than restated, and a group that gains a
device gets counted without anyone editing a formula.

**Biasing belongs to the circuit, so bias sources are searched like geometry.**
Whatever value the `.sch` carries is only a default. `asz devices <design>`
lists the bias instances available to drive.

### Talking to Claude Code

Stages 2 and 3 need an agent. Both go through `agent.py`, which writes a
self-contained brief and reads back one artifact:

* **`cli`** — runs `claude -p` as a subprocess. Fully automatic.
* **`manual`** — writes the brief to `results/<design>/agent/` and stops,
  naming the file to answer. This is the mode that works when you are *inside*
  Claude Code already: read the brief, write the reply, re-run the stage and it
  resumes from persisted state.
* **`auto`** (the default) — `cli` if the command resolves, `manual` otherwise.
* **`off`** — never ask. Stage 3 falls back to its built-in rules; stage 2
  cannot run.

Every brief and every reply stays on disk, so a run is reconstructable after the
fact: what was asked, what came back, and which attempt it belonged to.

## What a run leaves behind

```
results/<design>/
    best_sizes.json             the search result -- no asz run overwrites this
    reasoning/log.md            WHY, in the order it was decided,
                                and what the agent spent   <- read this
    agent/gmid/*_request.md     every brief, and the reply to it
    agent/strategy/*.json
    flow/gmid_attempt_NN.md     predicted against simulated, per attempt
    flow/optimization_log.txt   every steering decision, with its reason
    flow/optimization_results.md
    flow/signoff_results.md     simulated beside predicted
    flow/convergence.png
    <design>_sized.sch          the sized circuit -- open this in Xschem
    <testbench>.spice/.log/.raw  the decks actually simulated
    plots/*.png
```

`sizes.json` and `measurements.json` describe **the last run**, and any
`asz run` or `asz plot` overwrites them. A search result has to survive that,
which is why it goes in `best_sizes.json`.

Every file above records *what happened*. `reasoning/log.md` records
*why*, in prose, in the order it was decided -- which is what turns a result
into something you can judge rather than just read -- and what each decision
cost in tokens and dollars. `src/reasoning.py` is the
only thing that writes there, and nothing in the flow reads it back.

Docs: [../docs/optimizer-guide.md](../docs/optimizer-guide.md) to run it,
[../docs/framework.md](../docs/framework.md) for the framework underneath.
