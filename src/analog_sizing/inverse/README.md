# The inverse flow

`asz inverse <project>` sizes a circuit for its specs: it searches the calibrated
forward model (`asz forward`) for the design that meets every spec in
`project.yaml` at the least cost, checks the best candidates in SPICE, and writes
the sized schematic. It is the right half of Murmann's suggested design flow —
*sizing for specs* — on top of the surrogate the forward flow built.

- [The idea](#the-idea)
- [Step by step](#step-by-step)
- [Settings](#settings)
- [What it produces](#what-it-produces)
- [Measured](#measured)
- [Limits, and what comes next](#limits-and-what-comes-next)

## The idea

SPICE in an optimisation loop is accurate but slow; hand equations are fast but
wrong. The forward flow already paid for accuracy once: its surrogate predicts
every metric in milliseconds, with a known error on points it has never seen
(the tolerance it converged to). So the inverse flow

1. **searches the surrogate, not SPICE** — thousands of designs in about a minute;
2. **designs inside each spec by that known error** — the *margin* — so the
   design the surrogate picks also passes in SPICE;
3. **lets SPICE have the last word** — on a handful of candidates, not thousands —
   and, if SPICE disagrees, moves the margin by what it measured and searches again.

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":300}}}%%
flowchart TB
    subgraph PAGE[" "]
    direction TB
        S["`**specs** — project.yaml
each moved inside by its margin`"]
        F["`**the surrogate** — results/forward/`"]
        A["`**1 · screen** — a Latin hypercube over the design space`"]
        B["`**2 · optimise** — differential evolution from the screen's best`"]
        C["`**3 · check in SPICE** — the best distinct designs`"]
        Q["`**does one meet every spec?**`"]
        R["`**4 · re-anchor** — widen each missed spec's margin
by SPICE's shortfall, or the surrogate's error there`"]
        O["`**5 · confirm** — the sized schematic, every testbench`"]
        S --> A
        F --> A
        A --> B --> C --> Q
        Q -->|"no"| R --> B
        Q -->|"yes"| O
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef input fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000
    classDef work fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef cont fill:#fef3c7,stroke:#b45309,stroke-width:1.5px,color:#000000
    classDef out fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    class S,F input
    class A,B,Q,R work
    class C cont
    class O out
```

## Step by step

**Specs and margins** ([flow.py](flow.py)). Every entry of `specs:` becomes a
bound the search must meet *with a margin*: by default the forward flow's
tolerance for that metric — 0.5 dB on a gain spec, 3 % on a GBW spec — the error
the surrogate is known to stay within on fresh points. A metric the forward flow
did not calibrate (power, when only supply current was) gets 2 %. A spec on a
metric no testbench reports is an error, except supply current and power, which
the model derives from the bias testbench's own supply.

A spec on a metric a testbench reports but `forward.metrics` does not model is
**SPICE-only**: left out of the search, checked on every SPICE candidate, and
never re-anchored (there is no margin the search could act on). A round in
which some candidate meets every modelled spec and misses only SPICE-only ones
hands those specs to SPICE itself ([learned.py](learned.py)). First a ladder of
up to eight designs the surrogate puts inside every modelled spec, at 1.15 to 4
times the failing design's cost, so the checks span what a design pays. Then each
missed metric is fitted on every design SPICE has checked: a linear trend in the
search's own coordinates (currents, ratios and capacitors in log, where a slew
rate's current over capacitance is linear), ridge-fitted with its strength chosen
by leave-one-out, plus a Gaussian process on what the trend leaves. The search runs
again with each learned spec kept one standard deviation inside its bound, and its
best designs are checked in SPICE; every round refits on everything SPICE has
seen. The flow keeps the cheapest design that met every spec in SPICE, and stops
once `learn_patience` rounds (2) find none cheaper, or after `learn_rounds` (6).
If none ever passes, the closest is taken and the report says so;
`learn_spice_only: false` restores the old behaviour, which stops at the first
such round. A modelled proxy (a loop bandwidth for a load-step undershoot, say)
still steers the search more cheaply where one exists. This is how
the FDDA's CMRR and PSRR are handled — in a symmetric nominal simulation both
are unbounded (SPICE prints its ~200 dB floor), so the model has nothing to
predict until mismatch is modelled.

**The design vector** ([search.py](search.py)). Each group's gm/ID (continuous),
the index of its L among the lookup table's lengths (an integer — lengths are never
interpolated), and each current (searched in log). The surrogate turns it into
widths, bias voltages and metrics.

**The score.** `objective / reference + 100 × Σ violations`, where a violation is
the distance outside a spec's margin in units a designer reads — tolerances for an
absolute metric, percent for a relative one — and a design the surrogate cannot
realise (no DC solution, a transistor out of saturation, a width out of range)
scores 10⁶. Feasibility dominates; among feasible designs, the objective decides.

**1 · Screen.** A Latin hypercube over the whole design space (2000 designs by
default): the map of what is feasible and what it costs — Murmann's *forward
evaluation* [1] — and the reference scale of the objective.

**2 · Optimise.** Differential evolution (scipy) started from the screen's best
designs, L handled as an integer, the population evaluated as one vectorised
batch.

**3 · Check in SPICE.** The best few designs that are *distinct* (no two closer
than 8 % of the design space in any direction) go through the project's own
testbench decks, with the same convergence checks as the forward flow.

**4 · Re-anchor.** If none meets every spec in SPICE, each spec SPICE missed has its
margin widened by the typical shortfall SPICE measured — the median over the
candidates, a met spec counting as none, so one far-off candidate does not move
the margin for the rest — and the search continues from where it was — a local,
output-space-mapping correction [2], at most `max_rounds` times. (Widening by the
worst candidate's shortfall had grown CS2's margins past its specs within two
rounds: line regulation designed to ≤ −175 mV/V.) When the surrogate had put the
candidates well past their margin, the shortfall understates its error there, so
the margin widens at least to the median margin the candidates would have needed
(CS5's GBW: the surrogate read 1.6 to 2 times SPICE where the phase margin passes
90°). The next round re-scores every design under the new margins and skips those
SPICE has already checked.

**5 · Confirm.** The chosen design goes through the framework (`Design.measure`):
the sized schematic is written, every testbench is run, and the plots are drawn —
the same path `asz run` takes. Each transistor is written as the forward model's
finger plan drew it (`W` per instance, `nf`, `mult`): the search, the SPICE check
and the schematic all see the fingers the layout will hold
([the finger plan](../forward/fingers.py)).

## Settings

`project.yaml`:

```yaml
specs:
  gain_db: {min: 30}
  gbw_mhz: {min: 20}
  power_uw: {max: 1000}

inverse:
  objective: {minimize: power_uw}   # a metric, or area (the sum of W·L)
  margin: tolerance                 # or per metric: {gain_db: 1.0, gbw_mhz: 5%}
  screen: 2000
  generations: 40
  candidates: 4
  max_rounds: 3
  seed: 1
```

`asz inverse <project> --screen N --generations N --candidates N --rounds N`
overrides them for one run.

## What it produces

`projects/<name>/results/inverse/`:

| File | Holds |
| --- | --- |
| `report.md` | the verdict, every spec (bound, margin, surrogate, SPICE, confirmed), the design, how it was found, every SPICE candidate, the confirmed testbench results, figures |
| `<cell>_sized.sch` / `.sym` | the sized circuit — open it in Xschem |
| `design.json` | the chosen design: design point, sizes, devices' operating points, specs, search, rounds |
| `candidates.csv` | every design checked in SPICE, surrogate against SPICE |
| `search.csv` | every design the search evaluated on the surrogate |
| `plots/` | `specs.png`, `tradeoffs.png`, `search.png`, and the confirmed design's testbench plots |

## Measured

**5T OTA** ([report](../../../projects/5t-ota-zoom/results/inverse/report.md)): minimise
power, five specs. 2000 screened + 3444 optimised designs on the surrogate (about 50 s),
4 distinct candidates in SPICE, all passing; the cheapest:

| spec | required | designed to | surrogate | SPICE |
| --- | --- | --- | ---: | ---: |
| gain | ≥ 30 dB | ≥ 30.5 | 33.36 | 33.35 |
| GBW | ≥ 20 MHz | ≥ 20.6 | 20.60 | **20.59** |
| phase margin | ≥ 60° | ≥ 61 | 86.41 | 86.15 |
| power | ≤ 1000 µW | ≤ 980 | 19.85 | **20.07** |
| noise at 1 kHz | ≤ 400 nV/√Hz | ≤ 388 | 298.8 | 297.7 |

GBW is the binding spec, and the margin is what carries it through.

**The other projects**: what each minimised, SPICE's value for the chosen design, and the
rounds it took. Every design meets every spec in SPICE.

| Project | Minimised | SPICE | Rounds |
| --- | --- | ---: | ---: |
| [5t-ota-corners-zoom](../../../projects/5t-ota-corners-zoom/results/inverse/report.md) | power at tt | 23.6 µW | 1 |
| [opamp2-zoom](../../../projects/opamp2-zoom/results/inverse/report.md) | power | 38.3 µW | 1 |
| [ldo-zoom](../../../projects/ldo-zoom/results/inverse/report.md) | quiescent current | 22.7 µA | 1 |
| [foldcasc-zoom](../../../projects/foldcasc-zoom/results/inverse/report.md) | power | 543.2 µW | 1 |
| [fdda-ina-zoom](../../../projects/fdda-ina-zoom/results/inverse/report.md) | power | 14.4 µW | 1 |
| [fdda-ina-corners-zoom](../../../projects/fdda-ina-corners-zoom/results/inverse/report.md) | power at tt | 15.3 µW | 1 |
| [ota-tt08-zoom](../../../projects/ota-tt08-zoom/results/inverse/report.md) | power | 55.1 µW | 1 |
| [ldo-tt08-zoom](../../../projects/ldo-tt08-zoom/results/inverse/report.md) | gate area | 61.9 µm² | 1 |
| [vthref-tt08-zoom](../../../projects/vthref-tt08-zoom/results/inverse/report.md) | gate area | 339 µm² | 1 |
| [bgr-tt08-zoom](../../../projects/bgr-tt08-zoom/results/inverse/report.md) | curvature | 2.79 mV | 1 |
| [fdota-mmwave-zoom](../../../projects/fdota-mmwave-zoom/results/inverse/report.md) | power at tt | 104.2 µW | 3 |
| [opamp3-ttsky25a-zoom](../../../projects/opamp3-ttsky25a-zoom/results/inverse/report.md) | power | 924.9 µW | 1 |

**Test campaigns**: the [5T OTA](../../../projects/5t-ota-zoom/results/campaign/report.md)
met 23 of 32 achievable spec sets in SPICE (20 in the first round, 172 SPICE designs) and
the [FDDA](../../../projects/fdda-ina-zoom/results/campaign/report.md) 23 of 23 (22 in the
first round, 92 SPICE designs). All six impossible sets were flagged on the surrogate. The
search covered the whole declared space, not only the region the calibration zoomed into:
the 5T OTA's nine misses are generated sets that ask for low noise or high gain, where the
surrogate over-predicts the phase margin.

## Test campaign

One forward model should serve any spec set, not just the one in `specs:`.
`asz campaign <project>` checks that: it runs the inverse flow — search, SPICE
check, re-anchoring; no framework confirmation — for every case of the
project's `campaign:` section ([keys](../../../projects/README.md#the-test-campaign--asz-campaign)),
all on one surrogate loaded once and one shared screen (the screen does not
depend on the specs). Two kinds of case:

- **hand-written** — what a designer would ask for (low power, high speed, low
  noise, minimum area, an output window), and some the circuit cannot do, to see
  the flow say so (`expect: infeasible`);
- **generated** — each anchored on a design the surrogate can realise, drawn one
  per quantile of the objective: its predicted metrics, relaxed by `slack`
  margins, become the specs. Achievable by construction, and the anchor's own
  objective bounds what the search should find.

The report (`results/campaign/report.md`) answers four questions: did SPICE
confirm each case (and by how much — slack in units of tolerance); how accurate
is the surrogate *at the designs the search picks*, which sit on active
constraints, against its error on random points; how close to the anchor the
answer came; and what it cost in SPICE runs.

## Limits, and what comes next

- **One objective.** The search minimises one quantity; a Pareto front (power
  against GBW, say) is the screen's scatter today (`tradeoffs.png`), not a product.
- **The design space bounds the answer.** The search never leaves the `design:`
  ranges the forward model was calibrated over; if the specs need more, the report
  says no design meets them, and the ranges (and the forward model) must widen.
- **The margin is the forward tolerance, a p90.** One candidate in ten can miss by
  up to it; checking several distinct candidates, and re-anchoring, covers that.
- **Process corners** are in the loop only when `project.yaml` lists `corners:`
  (and the forward model was built with them): each spec is then met at its worst
  corner — the margin applies at every corner, the SPICE check runs each
  candidate at every corner and passes it only if all pass, and the report adds a
  per-corner table. The objective is taken at `conditions.corner`. On
  `5t-ota-corners-zoom` all 4 candidates passed in round 0 at 23.6 µW, with a GBW of
  23.2/20.7/25.9 MHz at tt/ss/ff. `asz campaign` stays at the reference corner.
- **Mismatch** is not in the loop, nor temperature beyond what the testbenches
  sweep: sizing is at the nominal temperature in `conditions:`. Specs that only mismatch makes meaningful
  (CMRR, PSRR, offset) are checked in SPICE only, and a nominal SPICE run passes
  them trivially — a Monte Carlo testbench is what would test them.

## References

1. B. Murmann, "Practical Aspects of Script-Based Analog Design Using Precomputed
   Lookup Tables," *ISCAS*, 2024.
2. J. W. Bandler et al., "Space mapping: the state of the art," *IEEE Trans. MTT*, 2004.
