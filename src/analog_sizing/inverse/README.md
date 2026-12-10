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
fdda-ina's CMRR and PSRR are handled — in a symmetric nominal simulation both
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

**5T OTA** ([report](../../../projects/5t-ota/results/inverse/report.md)) — minimise
power, five specs. 2000 screened + 3444 optimised designs on the surrogate (~69 s),
4 distinct candidates in SPICE, all passing; the cheapest:

| spec | required | designed to | surrogate | SPICE |
| --- | --- | --- | ---: | ---: |
| gain | ≥ 30 dB | ≥ 30.5 | 41.29 | 41.21 |
| GBW | ≥ 20 MHz | ≥ 20.6 | 20.61 | **20.35** |
| phase margin | ≥ 60° | ≥ 61 | 85.30 | 84.25 |
| power | ≤ 1000 µW | ≤ 980 | 21.22 | **21.29** |
| noise at 1 kHz | ≤ 400 nV/√Hz | ≤ 388 | 268.5 | 272.1 |

GBW is the binding spec: the pair goes to the top of its gm/ID range (22 S/A, the
most gm per µA), long (L = 1 µm, W = 30.4 µm), with noise well inside its bound;
tail and load follow. The margin is what carries GBW through: the surrogate's
20.61 MHz lands at 20.35 MHz in SPICE, inside the 3 % it was given.

**5T OTA, test campaign** ([report](../../../projects/5t-ota/results/campaign/report.md)) —
33 spec sets on the one surrogate: 10 hand-written (the spec sheet, low power,
high speed, high gain, low noise, balanced, tight phase margin, an output
window, two minimum-area cases), 3 impossible, 20 generated across the power
range. **27 of the 30 achievable sets met every spec in SPICE, all in the first
round with 4 SPICE designs each; all 3 impossible ones were flagged by the
surrogate.** The three misses are generated sets asking 40, 82 and 134 MHz: each
missed phase margin, by 0.5 to 1.4° after three re-anchoring rounds. At the 156
designs checked the surrogate's p90 error stayed inside its tolerance on every
metric but phase margin — gain 0.18 dB, GBW 0.96 %, current 0.81 %, Vout 1.2 mV,
noise 2.3 % — while phase margin, 0.9° on random points, was 3.7° here, over-predicted
at almost every design above 40 MHz (near the pair's fT; the 1.8 V tables hold no
transcapacitances). The search matched or beat the anchor of all 17 generated cases
it met. 33 cases, 156 SPICE runs, 20 minutes.

**FDDA, test campaign** ([report](../../../projects/fdda-ina/results/campaign/report.md)) —
24 spec sets: 8 hand-written (low power, high gain, fast, low noise, robust
phase margin, a ±10 mV output common-mode window, minimum area, the study's
specs with noise relaxed to 400 nV/√Hz), 4 impossible (among them the study's
own specs, whose 250 nV/√Hz noise lies below the space's floor), 12 generated.
**All 20 achievable met in SPICE in the first round, 4 SPICE designs each; all
4 impossible flagged**; all 12 anchors matched or beaten. The surrogate's p90
error at the 96 checked designs stayed inside every tolerance (gain 0.24 dB,
GBW 1.1 %, phase margin 0.90°, power 0.35 %, noise 1.8 %); only phase margin
sits above its figure on random points (0.58°).

**LDO, test campaign** ([report](../../../projects/ldo/results/campaign/report.md)) —
23 spec sets: 8 hand-written, 3 impossible, 12 generated, on the rebuilt
surrogate (mixed tolerances, 15-point VDS characterization). **19 of 20
achievable met in SPICE in the first round; all 3 impossible flagged**; all 12
anchors matched or beaten — the same verdict as on the first surrogate. The
miss is the spec sheet as written: its load-step undershoot is SPICE-only,
and the candidate SPICE put closest undershot by 10.5 mV against ≤ 5. The same
spec sheet with a minimum loop bandwidth added (UGF ≥ 330 kHz) — a spec the
search *can* see — was met, at 13.2 µA (16.97 on the first surrogate). A
modelled proxy is how a SPICE-only spec is steered. Accuracy where the search
drives it: the eight metrics that converged stay near their random-point error
(quiescent current 0.44 %, loop gain 0.12 dB, phase margin 0.33°, load
regulation 0.034 mV/mA p90). The three hard ones, scored on their mixed
tolerances at the checked designs, improved with the rebuild — p90 in units of
tolerance, first surrogate → rebuilt: line regulation 3.1 → 1.3 (worst 10.4 →
2.9), dropout 1.7 → 1.3, PSRR 2.3 → 1.1 — but stay a little above 1, and PSRR
keeps one outlier near 10× (deep rejection). A tight spec on them should keep
its measured margin (`inverse.margin` in `projects/ldo/project.yaml`).

**cs-amp** ([report](../../../projects/cs-amp/results/inverse/report.md)) — minimise
power, three specs: 58.7 µW, gain 44.8 dB, GBW 100.7 MHz. Of the four candidates
the cheapest (58.4 µW) missed GBW in SPICE — the one-in-ten case a p90 margin
allows — and the next passed: checking several distinct candidates is what made
re-anchoring unnecessary.

**FDDA** ([report](../../../projects/fdda-ina/results/inverse/report.md)) — the
study's own specs, minimise power: **not all met, and the search says why.**
3000 screened + 9840 optimised designs on the surrogate (~15 min) found none
meeting every spec with its margin; the binding one is noise. The chosen design
(the candidate SPICE put closest): 39.9 µW, gain 73.6 dB, GBW 2.31 MHz, area
2238 µm², noise **357 nV/√Hz** against ≤ 250 (the study's drawn design: 777),
phase margin 58.9° against ≥ 60. Over the whole search the lowest noise any
realisable design reaches is ~320 nV/√Hz, at any power: at 1 kHz it is flicker
noise, and the pair cannot grow long enough — L > 0.8 µm raises its VSG until
the tail, at VCM = 0.9 V, loses its headroom. The study's own flow never
enforced its noise spec. Reaching 250 needs a different design space (a lower
input common mode, or a topology with more tail headroom), not more search.
CMRR and PSRR were checked in SPICE only: ~210 dB, the symmetric circuit's
numerical floor — they pass, and say nothing until mismatch is simulated.

**LDO** ([report](../../../projects/ldo/results/inverse/report.md)) — minimise
quiescent current, eight modelled specs and a SPICE-only load step, on the
rebuilt surrogate. Every modelled spec is met in SPICE at **3.38 µA** (the
drawn design: 9.7 µA; the first surrogate's answer: 5.36 µA): output 1.201 V,
load regulation 0.89 mV/mA, line regulation 5.9 mV/V, dropout 8.1 mV, PSRR
65.5 dB, phase margin 52.3° at 10 mA and 89.6° at no load — with the surrogate
within 0.2° and 0.2 % of SPICE on phase margin and current, 0.2 mV on dropout.
The load-step **undershoot misses: 8.7 mV against ≤ 5** (placeholder) — the
search cannot see it, and minimising current narrows the loop (UGF 215 kHz;
the first answer's 268 kHz gave 6.5 mV, the drawn design's 332 kHz 1.3 mV).
All four candidates missed only that spec, so the flow stopped after one
round and took the one SPICE put closest. With a minimum loop bandwidth added
as a modelled proxy, the campaign meets the same spec sheet, undershoot
included, at 13.2 µA — the price of the faster loop.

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
  `5t-ota-corners` (tt/ss/ff, the 5T OTA's specs) all 4 candidates passed in
  round 0 at 26.9 µW, GBW 24.8/20.2/29.9 MHz at tt/ss/ff; the single-corner
  design (21.3 µW) gives 14.0 MHz at ss and fails. `asz campaign` stays at the
  reference corner.
- **Mismatch** is not in the loop, nor temperature beyond what the testbenches
  sweep: sizing is at the nominal temperature in `conditions:`. Specs that only mismatch makes meaningful
  (CMRR, PSRR, offset) are checked in SPICE only, and a nominal SPICE run passes
  them trivially — a Monte Carlo testbench is what would test them.

## References

1. B. Murmann, "Practical Aspects of Script-Based Analog Design Using Precomputed
   Lookup Tables," *ISCAS*, 2024.
2. J. W. Bandler et al., "Space mapping: the state of the art," *IEEE Trans. MTT*, 2004.
