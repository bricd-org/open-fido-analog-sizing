# Writing a gm/ID sizing script

This is the standing brief for the agent that writes the scripts in this
directory. `src/gmid_generation.py` sends it on every attempt, followed by the
circuit's netlist, its specifications, and -- from the second attempt onwards --
the difference between what the previous script predicted and what SPICE
actually measured.

**Nothing in this directory is translated from an existing script.** The flow
derives the sizing method from the circuit it is given. What is stored here is
this brief; the scripts beside it are the loop's output, not its input.

---

## What the script is for

It turns a handful of **design variables** -- one gm/ID per device group, one
channel length per group, one bias current -- into **device sizes** and a
**prediction of every specification**, using only the gm/ID lookup tables.

It must never simulate. Stage 3 calls it tens of thousands of times inside a
particle swarm, and the entire reason stage 2 exists is to make that cheap
evaluation trustworthy enough to optimise against.

---

## The contract

Write a single self-contained Python module. It must define exactly these three
names at module level.

### `VARIABLES`

A list of dicts, one per design variable, in the order the optimiser should
pack them:

```python
VARIABLES = [
    {"name": "gm_ID_1", "kind": "continuous", "low": 15.0, "high": 22.0,
     "units": "S/A", "about": "input pair MP1..MP4"},
    {"name": "L_1", "kind": "discrete", "values": L_GRID,
     "units": "um", "about": "input pair channel length"},
    {"name": "I_T", "kind": "continuous", "low": 2e-6, "high": 8e-6,
     "units": "A", "about": "input stage tail current"},
    ...
]
```

* `continuous` needs `low` and `high`; `discrete` needs `values`, a list the
  optimiser picks from **by index**.
* `L_GRID` must be the lengths the lookup table actually carries. Do not invent
  intermediate lengths -- the tables are sampled, not continuous, in L.
* Put the *physical* range in `low`/`high`. `src/config.yaml` may narrow it, and
  the strategy may narrow it further during a run, but nothing widens past this.

### `feasible_region(specs, conditions)`

Optional. Given the circuit's specs and conditions, return a dict of
`{variable: (low, high)}` overrides that follow directly from them -- a slew
rate sets a floor on the bias current, a power budget sets a ceiling. Return
`{}` if there is nothing to narrow. This is what keeps the swarm from spending
its first generation in a region that is arithmetically impossible.

### `size(params)`

The whole method, in one pure function.

```python
def size(params: dict) -> dict:
    """params: {"gm_ID_1": 18.4, "L_1": 0.3, ..., "I_T": 4.4e-6}

    Returns:
      {
        "feasible": bool,      # False if this point is not a working circuit
        "reason":   str,       # why not, in a few words; "" when feasible
        "sizes":    {...},     # every variable sizing.apply maps -- see below
        "specs":    {...},     # a prediction for every spec asked for
        "extras":   {...},     # optional: gm, gds, node voltages, anything
                               # worth seeing in a report
      }
    """
```

Rules:

* **Never raise.** A lookup that falls off the end of a table, a negative
  overdrive, a node voltage outside the rails: all of these are ordinary
  outcomes of a bad design point. Return `feasible=False` with a short `reason`
  and stop. An exception costs the swarm a particle and tells it nothing.
* **Be deterministic.** Same input, same output, every time.
* **Be fast.** No file I/O, no printing, no globals that change. Load the
  lookup tables once at module import.
* When `feasible=False`, `sizes` and `specs` may be empty or partial.

#### `sizes`

Exactly the variables the circuit's `sizing.apply` block maps -- the brief
lists them. Widths and lengths in **microns**, bias voltages in **volts**.
The framework turns them into instance parameters; the script never names an
instance itself.

Respect `min_width_um` from the circuit's `sizing:` block. A width below it is
not manufacturable, so it is `feasible=False`, not a silent clamp.

#### `specs`

One entry per spec the brief asks you to predict, **already in the project's
default unit for that quantity, which the key name states**:

| key suffix | unit |
| --- | --- |
| `_db` | dB |
| `_mhz` | MHz |
| `_uw` | microwatt |
| `_deg` | degrees |
| `_v_per_us` | V/us |
| `_nv_rthz` | nV/sqrt(Hz) |
| `_um2` | square microns |
| `_v` | volts |

Nothing rescales these afterwards. A prediction in the wrong unit reads as a
catastrophic modelling error in the comparison report, so check them.

Predict every spec you *can* from the tables. If a spec genuinely has no
analytical form for this topology, leave it out of `specs` and say so in a
module docstring -- do not guess a constant.

##### An operating point held by feedback is solved, never asserted

A node whose voltage a feedback loop is *supposed* to hold -- an output common
mode under CMFB, a replica-biased rail -- is the one place where returning the
design target is most tempting and most wrong. The target is what the loop
aims at, not what it achieves, and the difference is exactly what the spec was
written to catch.

Returning the target is worse than omitting the spec. It reads as a perfect
prediction at every probe point where the loop happens to work, so the
comparison accepts the script; and because the value never varies, the search
sees no gradient and is free to walk into the region where the loop does not
work. That region is where the objective is best, so it will.

Solve it instead. The loop corrects a current error by moving its actuator's
gate, and the actuator, the sense element and the impedance between them are
all quantities you already compute:

    offset = error the loop must absorb / (loop transconductance)

so the held node lands at `target + offset`. Both factors are available -- the
error from the drain-sensitivity probes you already run on each current source
and from how the topology amplifies it, the transconductances from `gm`. When
the error's magnitude genuinely cannot be known, use the largest the tables'
own binning study supports and say in the docstring that the prediction is an
upper bound on the offset, not an estimate of it.

A design whose loop cannot hold its node is infeasible, not merely poor. Say
so with `_no(...)` when the solved offset leaves the devices short of
saturation, rather than returning a number that implies a working amplifier.

---

## The lookup tables

PyGMID, reading the `.mat` files under `lookup_tables/sky130_lookup/`. Load
them by the paths the brief gives you.

```python
from pygmid import Lookup as lk
NCH = lk(".../nfet_01v8.mat")
PCH = lk(".../pfet_01v8.mat")
```

### Methods

```python
# a swept quantity at an operating point
NCH.lookup("ID_W",   GM_ID=15, VDS=0.6, VSB=0.0, L=0.5)   # A/um
NCH.lookup("GM_GDS", GM_ID=15, VDS=0.6, VSB=0.0, L=0.5)   # intrinsic gain
NCH.lookup("GM_CGG", GM_ID=15, VDS=0.6, VSB=0.0, L=0.5)   # rad/s
NCH.lookup("GM_CDD", ...)   NCH.lookup("GM_CSS", ...)
NCH.lookup("STH_GM", ...)   # thermal noise PSD over gm   [A^2/Hz / S]
NCH.lookup("SFL_GM", ...)   # flicker noise PSD at 1 Hz over gm

# gate-source voltage at an operating point
NCH.lookupVGS(GM_ID=15, VDS=0.6, VSB=0.0, L=0.5)
# ... or referred to the bulk, when the source voltage is what you are solving
NCH.lookupVGS(GM_ID=15, VDB=1.2, VGB=0.9, L=0.3)

NCH.gamma(GM_ID=15, VDS=0.6, VSB=0.0, L=0.5)   # excess noise factor
```

Any two of `GM_ID`, `ID_W`, `VGS` determine the third; pass whichever pair you
have.

### Grids, and where they stop

| axis | range | note |
| --- | --- | --- |
| `L` | 0.15 .. 3 um, 16 values | `[0.15, 0.16, 0.17, 0.18, 0.19, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 2.00, 3.00]` |
| `VGS`, `VDS` | 0 .. 1.8 V | 25 mV steps |
| `VSB` | **0 .. 0.4 V only** | three points |
| `W`, `NFING`, `TEMP` | single value | 5 um, 1 finger, 300 K |

`VSB` is the trap. It is swept over 0.4 V, not the whole rail, so a source
follower or a stacked device whose source sits far from the bulk is being
**extrapolated**, not interpolated. Keep `VSB` inside 0.4 V where the topology
allows it, and treat a point that needs more as suspect -- if the comparison
report shows a large, one-sided error on a device with a big `VSB`, this is the
first thing to check.

### Known model issues in this PDK

Written up in `lookup_tables/sky130_lookup/README.md`; the two that bite:

* the pfet models are non-physical in moderate and weak inversion, so avoid
  relying on pfet data below about 150 mV of overdrive;
* pfet intrinsic gain at long channels is unrealistically high (~1000 at
  L = 3 um), which will make a long-channel pfet load look better on paper than
  it simulates.

---

## Deriving the method

You are given the circuit's netlist, not a recipe. Work it out:

1. **Read the topology off the netlist.** Which devices form pairs, which are
   cascodes, which are current sources, where the signal path runs, which nodes
   the bias sources set.
2. **Pick the node voltages** the design needs and say why. Some come from the
   conditions (supply, input common mode), some are design choices that should
   become module constants with a comment.
3. **Walk the bias currents** from the tail current outward, respecting the
   mirror ratios the netlist implies.
4. **Look up each device** at its own `(gm/ID, VDS, VSB, L)` and get `ID/W`,
   hence W.
5. **Write the small-signal expressions** for each spec from the topology:
   the output resistance of each branch and how they combine, the load
   capacitance, the non-dominant pole, the noise contributors referred to the
   input. Derive them; do not pattern-match them.
6. **Compute the bias voltages** the internal sources must supply, from the
   `VGS` values the lookups returned.
7. **Check the design point is real**: every device saturated with margin,
   every node inside the rails, every width above the minimum, every bias
   voltage inside the rails.

Say what you assumed. A short module docstring naming the node voltages, the
current ratios and the approximations used is what makes the next refinement
possible.

---

## Refining against SPICE

From attempt 2 the brief carries a comparison table: for each probe point and
each spec, what the script predicted, what the testbenches measured, and the
signed error. Read it as evidence about the *model*, not as a target to fit.

* **A consistent offset** on one spec across every probe point is a missing or
  wrong term. A gain that is always 8 dB high means an output resistance that
  is missing a contributor. Find it in the topology.
* **An error that grows with a variable** means a term that should depend on it
  and does not, or a lookup being done at the wrong operating point.
* **A sign flip or a factor of two** is almost always a differential-versus-
  single-ended confusion, or a per-device versus per-pair one.
* **A wild error at one probe point only** usually means that point is being
  extrapolated off the end of a table. Check `VSB` and the overdrive first.
* **Never add a fudge factor.** A constant tacked on to make one table agree is
  a script that will mislead the swarm everywhere else. If you cannot find the
  physical term, say so in the docstring and leave the error visible.

The loop stops when every spec agrees within the tolerance in
`src/config.yaml`, at every probe point. Those tolerances are loose on purpose:
the script has to *rank* candidate designs correctly, and stage 4 re-simulates
the winner anyway.

---

## Checklist before writing the file back

- [ ] `VARIABLES`, `size()` and (if useful) `feasible_region()` are defined.
- [ ] `size()` cannot raise -- every lookup and every division is guarded.
- [ ] Lookup tables are loaded once, at import.
- [ ] `sizes` covers exactly the variables the brief lists, in microns/volts.
- [ ] `specs` keys carry the right unit suffix, and the values are in it.
- [ ] Minimum width is enforced as infeasibility, not clamped.
- [ ] The docstring records the node voltages, current ratios and assumptions.
- [ ] Every feedback-held node is solved from the loop, not returned as its
      target -- and a loop that cannot hold it makes the point infeasible.
- [ ] No prints, no file writes, no randomness.
