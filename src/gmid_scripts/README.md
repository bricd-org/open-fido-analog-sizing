# gm/ID sizing scripts

Stage 2 of the flow: turning a drawn circuit into a script that can size it from
the lookup tables alone.

```bash
python src/run.py sizing
```

## What is stored here

**[`INSTRUCTIONS.md`](INSTRUCTIONS.md)** — the standing brief. The contract a
generated script must satisfy, the PyGMID reference, where the tables stop, how
to derive a sizing flow from a netlist, and how to read a disagreement with
SPICE. `src/gmid_generation.py` sends it on every attempt, followed by the
circuit's netlist, its specifications, and — from attempt 2 — the difference
between what the last script predicted and what the testbenches measured.

**`<design>_sizing.py`** — whatever the loop last produced. It is *output*, not
input: nothing here is translated from an existing project, and it is expected
to be rewritten from scratch on any attempt where the evidence calls for it.

## The loop

```mermaid
%%{init: {'theme':'base','themeVariables':{
  'background':'#ffffff','primaryColor':'#ffffff','primaryTextColor':'#000000',
  'primaryBorderColor':'#000000','lineColor':'#000000','textColor':'#000000',
  'clusterBkg':'#ffffff','clusterBorder':'#94a3b8','edgeLabelBackground':'#ffffff',
  'fontSize':'14px'}}}%%
flowchart TD
    subgraph BG[" "]
    direction TB
        GEN["<b>generate</b><br/>Claude Code derives a<br/>gm/ID sizing script"]
        SZ["<b>size a few design points</b><br/>call the script, get<br/>sizes and predictions"]
        SIM["<b>simulate them</b><br/>every testbench,<br/>on the real schematic"]
        CMP["<b>compare</b><br/>predicted against measured,<br/>signed error on every spec"]

        GEN --> SZ --> SIM --> CMP
        CMP -- "what the difference was" --> GEN
    end

    classDef llm fill:#fce7f3,stroke:#9d174d,stroke-width:2px,color:#000000
    classDef work fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    classDef sim fill:#fee2e2,stroke:#b91c1c,stroke-width:1.5px,color:#000000

    class GEN llm
    class SZ,CMP work
    class SIM sim

    style BG fill:#ffffff,stroke:#ffffff,color:#000000
```

Claude Code reads the netlist and derives the sizing flow. The framework takes
the sizes that flow produces, applies them to the real schematic, runs every
testbench, and hands back a table of predicted against simulated with the signed
error on each specification at each probe point. The next attempt corrects the
*model* — a missing term, a lookup at the wrong operating point, a per-device
versus per-pair factor. It stops when every prediction agrees inside the
tolerance in `src/config.yaml`.

Those tolerances are deliberately loose (30 % relative, 4 dB, 12°). The script
has to *rank* candidate designs correctly so a swarm can search it; stage 4
re-simulates the winner anyway.

## The contract

```python
VARIABLES = [
    {"name": "gm_ID_1", "kind": "continuous", "low": 14.0, "high": 24.0, ...},
    {"name": "L_1",     "kind": "discrete",   "values": L_GRID, ...},
]

def feasible_region(specs, conditions) -> dict:   # optional
    """Bounds that follow arithmetically from the specifications."""

def size(params) -> dict:
    """{"feasible": bool, "reason": str, "sizes": {...}, "specs": {...}}"""
```

Three rules matter more than the rest:

* **`size()` never raises.** A lookup off the end of a table, a node outside the
  rails, a negative overdrive — all ordinary outcomes of a bad design point.
  Return `feasible=False` with a reason. An exception costs the swarm a particle
  and tells it nothing.
* **Units are already right.** `specs` values are in the unit their key names
  (`gbw_mhz` in MHz, `power_uw` in microwatts). Nothing rescales them afterwards.
* **`sizes` names design variables, never instances.** The map from `W_1` to
  `MP1.W, MP2.W, MP3.W, MP4.W` lives with the circuit, in
  `topologies/<design>/config.yaml`.

`src/sizing_script.py` loads the module and checks all of this, and wraps every
call so a script that misbehaves costs one candidate rather than the run.

## Resuming

An agent turn may be taken by a human, or by another Claude Code session. When
the headless CLI is not reachable the stage writes its brief to
`results/<design>/agent/gmid/` and stops, naming the file to answer. Write the
reply and run the stage again: it picks up from persisted state in
`results/<design>/flow/gmid_state.json`.

`--restart` forgets the previous attempts and starts from attempt 1.

## Reading the reports

Each attempt leaves `results/<design>/flow/gmid_attempt_NN.md`: every probe
point, the sizes it produced, and a row per specification with predicted,
simulated, and the error. At the end, the worst disagreement per spec in units
of its tolerance, so `1.00x` is exactly at the limit.

A constant error across every probe is a missing term. An error that varies with
the design point is a term that should depend on something and does not. A wild
error at one point only usually means that point is being extrapolated off the
end of a table — check `VSB` first, the tables only carry 0 to 0.4 V.

**Never add a fudge factor.** A constant tacked on to make one table agree is a
script that will mislead the swarm everywhere else. If the physical term cannot
be found, say so in the module docstring and leave the error visible.
