# Optimizer

Stage 3 of the flow: a mixed discrete/continuous particle swarm that minimises
the objective over the generated gm/ID sizing script.

```bash
python src/run.py optimize
```

**No simulation runs here.** Every candidate is judged by calling the script
against the lookup tables, which takes a millisecond instead of a minute — that
is what stage 2 bought by refining the script until its predictions agreed with
SPICE, and stage 4 is what confirms the winner.

| module | what it holds |
| --- | --- |
| `space.py` | the design variables, and what a particle is |
| `evaluator.py` | sizing one point and judging it against the specs |
| `population.py` | drawing the starting swarm |
| `swarm.py` | the mixed-variable PSO update |
| `strategy.py` | explore/exploit and search-space decisions, agent-advised |
| `reporting.py` | the log, the summary and the convergence plot |
| `loop.py` | `optimize()`, which ties the rest together |

## What a particle is

A plain float vector, one slot per design variable. A continuous slot holds the
value; a discrete slot holds an **index** into that variable's allowed values,
so one velocity update serves both kinds.

The layout comes from whatever `VARIABLES` the sizing script declares, not from
hard-coded slot numbers. A different circuit, or a refined script that adds a
variable, needs no change here.

Two kinds of variable, two kinds of update:

* **continuous** (a gm/ID, a bias current) — the classical velocity update,
  then a clip back into bounds.
* **discrete** (a channel length) — no velocity, because the distance from
  L = 0.19 to L = 0.20 is not the distance from L = 2 to L = 3. Each is drawn
  from a distribution learned from the better half of the swarm, blended with
  its own history so it moves rather than jumps. This is what makes it a
  *mixed-variable* PSO rather than a continuous one with rounding.

## Bounds

Three sources, narrowest last, and none of them can exceed the first:

1. the script's declared range — the physical limit;
2. `feasible_region()` — what the specifications imply arithmetically (a slew
   rate puts a floor under the bias current, a power budget a ceiling);
3. `pso.bounds` in `src/config.yaml` — the operator's window.

The strategy may narrow further during a run, and may widen again, but never
past the script's own declaration.

## Ranking, and why it is not just the objective

The reference flow scored every infeasible candidate as infinity. A design that
missed one spec by 2 % was therefore worth exactly as much as one that missed
all of them, so the swarm could not tell "nearly there" from "hopeless" — and
could not start at all until rejection sampling had found a full population of
feasible points by luck. On a circuit with tight specifications that search
never begins.

Here every candidate carries a **violation**: how far outside its bound each
missed spec sits, as a fraction of that bound, summed. Ranking is then three
tiers:

| tier | score | why it sits there |
| --- | --- | --- |
| feasible | the objective | the thing being minimised |
| sized, missing a spec | offset + violation | carries a gradient to walk down |
| could not be sized | worst | says nothing about which way to move |

So the swarm starts anywhere and walks towards the feasible region. When
nothing feasible exists at all it still returns its closest approach and names
the specification it could not reach, which is a far more useful answer than
"no feasible design point".

## Steering

`strategy.py` decides, every `pso.strategy.every` iterations, whether to
explore, exploit, scatter part of the swarm, or narrow the space — and **why**.

The reference made both decisions blind: `w=0.7, c1=1.7, c2=1.7` fixed for the
whole run, and one rule for the space — on every new global best, every gm/ID
window jumped to `best ± 1.0`. That rule cannot tell a genuine convergence from
a lucky draw, never widens again, and lets one early outlier lock the search
into the wrong corner.

Now the swarm's telemetry — feasible fraction, diversity, stagnation, how the
best and mean have moved, and which specification the rejections keep failing —
goes to Claude Code, which answers with coefficients, a scatter fraction and new
windows, plus a reason that lands in the log. The reason is the useful part: the
shape of a search becomes reconstructable instead of being an emergent property
of one hard-coded constant.

Nothing is trusted blindly. `sanitise()` clamps every suggestion against
`pso.strategy` in `src/config.yaml`:

```yaml
strategy:
  every: 5
  max_coefficient_step: 0.6    # a coefficient may not jump further in one step
  min_bound_fraction: 0.15     # a window may not collapse below this
  allow_widening: true         # but never past the script's declared range
```

A bad suggestion costs an iteration, not the run. And when no agent is
reachable, `heuristic()` decides on the same evidence — the flow never *needs*
an agent to complete, it only does better with one.

## What comes out

```
results/<design>/best_sizes.json          the handover to sign-off
results/<design>/flow/optimization_log.txt      every decision, with its reason
results/<design>/flow/optimization_results.md   the readable summary
results/<design>/flow/convergence.png           best and mean, interventions marked
results/<design>/agent/strategy/*.md            every brief, and its answer
```

`best_sizes.json` is separate from `sizes.json` on purpose: `sizes.json`
describes whatever ran last and any `asz run` overwrites it, and a search result
has to survive that.
