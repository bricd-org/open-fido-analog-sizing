# gm/ID sizing script for fdda (attempt 2)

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
- [ ] No prints, no file writes, no randomness.


---

# The circuit: fdda

Fully differential difference amplifier with its common-mode feedback loop. Two PMOS input pairs (V_PP/V_PN and V_NP/V_NN) share one folded-cascode output stage; the CMFB half of the circuit senses (V_OP+V_ON)/2 against the internal V_CM reference and drives V_CMFB, the gate of the PMOS current sources MP5/MP6. FDDA and CMFB are one circuit here -- the CMFB loop is closed inside the topology, so a testbench only ever sees signal ports and rails.

## Netlist

This is the circuit exactly as drawn, at its default sizes. Derive the sizing flow from it.

```spice
**.subckt fdda V_PP V_PN V_NP V_NN V_OP V_ON VDD VSS
*.iopin VDD
*.ipin V_PP
*.ipin V_PN
*.ipin V_NP
*.ipin V_NN
*.opin V_ON
*.opin V_OP
*.iopin VSS
XMP11 TAIL_P V_B1 VDD VDD sky130_fd_pr__pfet_01v8 L=0.5 W=3.17 nf=1 ad=0.9193 as=0.9193 pd=6.92 ps=6.92 nrd=0.0914826498422713
+ nrs=0.0914826498422713 sa=0 sb=0 sd=0 mult=1
XMP1 FOLD_N V_PP TAIL_P VDD sky130_fd_pr__pfet_01v8 L=0.3 W=285.21 nf=1 ad=82.7109 as=82.7109 pd=571 ps=571
+ nrd=0.00101679464254409 nrs=0.00101679464254409 sa=0 sb=0 sd=0 mult=1
XMP2 FOLD_P V_PN TAIL_P VDD sky130_fd_pr__pfet_01v8 L=0.3 W=285.21 nf=1 ad=82.7109 as=82.7109 pd=571 ps=571
+ nrd=0.00101679464254409 nrs=0.00101679464254409 sa=0 sb=0 sd=0 mult=1
XMP3 FOLD_P V_NP TAIL_N VDD sky130_fd_pr__pfet_01v8 L=0.3 W=285.21 nf=1 ad=82.7109 as=82.7109 pd=571 ps=571
+ nrd=0.00101679464254409 nrs=0.00101679464254409 sa=0 sb=0 sd=0 mult=1
XMP4 FOLD_N V_NN TAIL_N VDD sky130_fd_pr__pfet_01v8 L=0.3 W=285.21 nf=1 ad=82.7109 as=82.7109 pd=571 ps=571
+ nrd=0.00101679464254409 nrs=0.00101679464254409 sa=0 sb=0 sd=0 mult=1
XMP12 TAIL_N V_B1 VDD VDD sky130_fd_pr__pfet_01v8 L=0.5 W=3.17 nf=1 ad=0.9193 as=0.9193 pd=6.92 ps=6.92 nrd=0.0914826498422713
+ nrs=0.0914826498422713 sa=0 sb=0 sd=0 mult=1
XMP5 CASC_N V_CMFB VDD VDD sky130_fd_pr__pfet_01v8 L=3 W=9.45 nf=1 ad=2.7405 as=2.7405 pd=19.48 ps=19.48 nrd=0.0306878306878307
+ nrs=0.0306878306878307 sa=0 sb=0 sd=0 mult=1
XMP6 CASC_P V_CMFB VDD VDD sky130_fd_pr__pfet_01v8 L=3 W=9.45 nf=1 ad=2.7405 as=2.7405 pd=19.48 ps=19.48 nrd=0.0306878306878307
+ nrs=0.0306878306878307 sa=0 sb=0 sd=0 mult=1
XMP7 V_ON V_B4 CASC_N VDD sky130_fd_pr__pfet_01v8 L=0.5 W=0.81 nf=1 ad=0.2349 as=0.2349 pd=2.2 ps=2.2 nrd=0.358024691358025
+ nrs=0.358024691358025 sa=0 sb=0 sd=0 mult=1
XMP8 V_OP V_B4 CASC_P VDD sky130_fd_pr__pfet_01v8 L=0.5 W=0.81 nf=1 ad=0.2349 as=0.2349 pd=2.2 ps=2.2 nrd=0.358024691358025
+ nrs=0.358024691358025 sa=0 sb=0 sd=0 mult=1
XMN3 V_ON V_B3 FOLD_N VSS sky130_fd_pr__nfet_01v8 L=3 W=1.14 nf=1 ad=0.3306 as=0.3306 pd=2.86 ps=2.86 nrd=0.254385964912281
+ nrs=0.254385964912281 sa=0 sb=0 sd=0 mult=1
XMN4 V_OP V_B3 FOLD_P VSS sky130_fd_pr__nfet_01v8 L=3 W=1.14 nf=1 ad=0.3306 as=0.3306 pd=2.86 ps=2.86 nrd=0.254385964912281
+ nrs=0.254385964912281 sa=0 sb=0 sd=0 mult=1
XMN9 FOLD_N V_B2 VSS VSS sky130_fd_pr__nfet_01v8 L=2 W=3.53 nf=1 ad=1.0237 as=1.0237 pd=7.64 ps=7.64 nrd=0.0821529745042493
+ nrs=0.0821529745042493 sa=0 sb=0 sd=0 mult=1
XMN10 FOLD_P V_B2 VSS VSS sky130_fd_pr__nfet_01v8 L=2 W=3.53 nf=1 ad=1.0237 as=1.0237 pd=7.64 ps=7.64 nrd=0.0821529745042493
+ nrs=0.0821529745042493 sa=0 sb=0 sd=0 mult=1
XMN1 CM_D1 V_OP CM_TL1 VSS sky130_fd_pr__nfet_01v8 L=3 W=49.54 nf=1 ad=14.3666 as=14.3666 pd=99.66 ps=99.66
+ nrd=0.00585385547032701 nrs=0.00585385547032701 sa=0 sb=0 sd=0 mult=1
XMN2 V_CMFB V_CM CM_TL1 VSS sky130_fd_pr__nfet_01v8 L=3 W=49.54 nf=1 ad=14.3666 as=14.3666 pd=99.66 ps=99.66
+ nrd=0.00585385547032701 nrs=0.00585385547032701 sa=0 sb=0 sd=0 mult=1
XMN6 CM_D2 V_ON CM_TL2 VSS sky130_fd_pr__nfet_01v8 L=3 W=49.54 nf=1 ad=14.3666 as=14.3666 pd=99.66 ps=99.66
+ nrd=0.00585385547032701 nrs=0.00585385547032701 sa=0 sb=0 sd=0 mult=1
XMN5 V_CMFB V_CM CM_TL2 VSS sky130_fd_pr__nfet_01v8 L=3 W=49.54 nf=1 ad=14.3666 as=14.3666 pd=99.66 ps=99.66
+ nrd=0.00585385547032701 nrs=0.00585385547032701 sa=0 sb=0 sd=0 mult=1
XMN7 CM_TL1 V_B2 VSS VSS sky130_fd_pr__nfet_01v8 L=2 W=3.53 nf=1 ad=1.0237 as=1.0237 pd=7.64 ps=7.64 nrd=0.0821529745042493
+ nrs=0.0821529745042493 sa=0 sb=0 sd=0 mult=1
XMN8 CM_TL2 V_B2 VSS VSS sky130_fd_pr__nfet_01v8 L=2 W=3.53 nf=1 ad=1.0237 as=1.0237 pd=7.64 ps=7.64 nrd=0.0821529745042493
+ nrs=0.0821529745042493 sa=0 sb=0 sd=0 mult=1
XMP9 CM_D1 CM_D1 VDD VDD sky130_fd_pr__pfet_01v8 L=3 W=23.24 nf=1 ad=6.7396 as=6.7396 pd=47.06 ps=47.06 nrd=0.0124784853700516
+ nrs=0.0124784853700516 sa=0 sb=0 sd=0 mult=1
XMP13 V_CMFB V_CMFB VDD VDD sky130_fd_pr__pfet_01v8 L=3 W=46.48 nf=1 ad=13.4792 as=13.4792 pd=93.54 ps=93.54
+ nrd=0.00623924268502582 nrs=0.00623924268502582 sa=0 sb=0 sd=0 mult=1
XMP10 CM_D2 CM_D2 VDD VDD sky130_fd_pr__pfet_01v8 L=3 W=23.24 nf=1 ad=6.7396 as=6.7396 pd=47.06 ps=47.06 nrd=0.0124784853700516
+ nrs=0.0124784853700516 sa=0 sb=0 sd=0 mult=1
V1 V_B1 VSS 0.6978
V2 V_B2 VSS 0.7133
V3 V_B3 VSS 1.0602
V4 V_B4 VSS 0.3390
V5 V_CM VSS 0.9000
**.ends
.end
```

## Ports

`V_PP, V_PN, V_NP, V_NN, V_OP, V_ON, VDD, VSS`

## Operating conditions

Reaching the testbenches as `.param` names.

```
VDD_V      = 1.8
VCM_V      = 0.9
CL_F       = 2p
temp       = 27
corner     = tt
```

## Specifications to predict

Every one of these has to come back in `specs`, already in the unit its key names.

```
gain_db          min 72
gbw_mhz          min 1
pm_deg           min 60
sr_v_per_us      min 1
cmrr_db          min 120   (not required -- see skip_specs)
psrr_db          min 60   (not required -- see skip_specs)
power_uw         max 250
vnoise_nv_rthz   max 100
vout_cm_v        min 0.75  max 1.05
vout_diff_v      min -0.1  max 0.1
area_um2         max 5000
```

## Sizes to return

`size()` must return exactly these keys under `sizes`. The framework maps each one onto the instances shown, so the script never names an instance itself. A group with several instances is a matched set; a `x0.5` is a device that carries half the current and is drawn half as wide.

```
W_1      -> MP1.W, MP2.W, MP3.W, MP4.W
L_1      -> MP1.L, MP2.L, MP3.L, MP4.L
W_2      -> MP5.W, MP6.W
L_2      -> MP5.L, MP6.L
W_3      -> MP7.W, MP8.W
L_3      -> MP7.L, MP8.L
W_4      -> MN3.W, MN4.W
L_4      -> MN3.L, MN4.L
W_5      -> MN9.W, MN10.W, MN7.W, MN8.W
L_5      -> MN9.L, MN10.L, MN7.L, MN8.L
W_6      -> MP11.W, MP12.W
L_6      -> MP11.L, MP12.L
W_7      -> MN1.W, MN2.W, MN5.W, MN6.W
L_7      -> MN1.L, MN2.L, MN5.L, MN6.L
W_8      -> MP13.W, MP9.W x0.5, MP10.W x0.5
L_8      -> MP13.L, MP9.L, MP10.L
V_B1     -> V1.value
V_B2     -> V2.value
V_B3     -> V3.value
V_B4     -> V4.value
V_CM     -> V5.value
```

Drawn width must stay between **0.42 um** and **1010.0 um** -- that is the window the PDK model cards are binned over. A point that needs a device outside it is infeasible, not a device to clamp: above the maximum ngspice stops with "could not find a valid modelname" and there is no circuit to measure.

Active area, which stage 3 minimises, follows from that map:

```
area_um2 = 4*W_1*L_1 + 2*W_2*L_2 + 2*W_3*L_3 + 2*W_4*L_4 + 4*W_5*L_5 + 2*W_6*L_6 + 4*W_7*L_7 + 2*W_8*L_8
```

## Lookup tables

Load these once, at import, by absolute path.

```python
NCH = lk(r"C:\Users\acham\Documents\Open_Source_IC\PROJECTS\llm-analog-sizing\lookup_tables\sky130_lookup\nfet_01v8.mat")
PCH = lk(r"C:\Users\acham\Documents\Open_Source_IC\PROJECTS\llm-analog-sizing\lookup_tables\sky130_lookup\pfet_01v8.mat")
```

## When this is accepted

Every predicted spec must agree with SPICE within 30 % (relative), 4.0 dB (anything in dB) or 12.0 degrees (a phase), at 3 independent design points.


---

# What the last attempt did


## Attempt 1: predicted against simulated

### Probe 1

Design point:

```
gm_ID_1    = 17.9951
gm_ID_2    = 10.6491
gm_ID_3    = 16.796
gm_ID_4    = 13.9166
gm_ID_5    = 17.6681
gm_ID_6    = 14.2624
L_1        = 0.3
L_2        = 0.5
L_3        = 0.2
L_4        = 0.5
L_5        = 0.9
L_6        = 0.15
L_7        = 0.2
I_T        = 1.77665e-05
```

Sizes it produced:

```
W_1        = 586.739
W_2        = 2.51475
W_3        = 686.045
W_4        = 1.12425
W_5        = 25.1854
W_6        = 733.774
W_7        = 172.245
W_8        = 11.5406
L_1        = 0.3
L_2        = 0.5
L_3        = 0.2
L_4        = 0.5
L_5        = 0.9
L_6        = 0.15
L_7        = 0.2
L_8        = 0.5
V_B1       = 1.25277
V_B2       = 0.649647
V_B3       = 1.09072
V_B4       = 0.874853
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 61.69 dB | 54.62 dB | +7.076 | OFF |
| gbw_mhz | 10 MHz | 6.867 MHz | +3.132 (+45.6 %) | OFF |
| pm_deg | 65.55 deg | 75.5 deg | -9.948 | ok |
| sr_v_per_us | 3.491 V/us | 4.78 V/us | -1.288 (-27.0 %) | ok |
| power_uw | 159.9 uW | 170.3 uW | -10.4 (-6.1 %) | ok |
| vnoise_nv_rthz | 386.4 nV/sqrt(Hz) | 877.4 nV/sqrt(Hz) | -491 (-56.0 %) | OFF |
| vout_cm_v | 0.9 V | 0.8582 V | +0.04179 (+4.9 %) | ok |
| vout_diff_v | 0 V | 1.35e-12 V | -1.35e-12 (-0.0 %) | ok |
| area_um2 | 1442 um^2 | not measured | - | - |

### Probe 2

Design point:

```
gm_ID_1    = 14.4968
gm_ID_2    = 14.2165
gm_ID_3    = 15.5167
gm_ID_4    = 18.8712
gm_ID_5    = 15.2849
gm_ID_6    = 11.1993
L_1        = 0.4
L_2        = 0.18
L_3        = 0.2
L_4        = 0.8
L_5        = 0.17
L_6        = 0.5
L_7        = 0.19
I_T        = 7.63945e-06
```

Sizes it produced:

```
W_1        = 4.36272
W_2        = 1.55369
W_3        = 2.43648
W_4        = 2.3962
W_5        = 1.19741
W_6        = 4.89631
W_7        = 58.3668
W_8        = 7.29918
L_1        = 0.4
L_2        = 0.18
L_3        = 0.2
L_4        = 0.8
L_5        = 0.17
L_6        = 0.5
L_7        = 0.19
L_8        = 0.18
V_B1       = 0.693399
V_B2       = 0.783083
V_B3       = 1.0008
V_B4       = 0.573721
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 54.27 dB | 29.89 dB | +24.38 | OFF |
| gbw_mhz | 4.251 MHz | 0.3179 MHz | +3.933 (+1237.3 %) | OFF |
| pm_deg | 89.57 deg | 91.67 deg | -2.095 | ok |
| sr_v_per_us | 1.842 V/us | 3.561 V/us | -1.719 (-48.3 %) | OFF |
| power_uw | 68.76 uW | 54.17 uW | +14.59 (+26.9 %) | ok |
| vnoise_nv_rthz | 2897 nV/sqrt(Hz) | 5.11e+04 nV/sqrt(Hz) | -4.821e+04 (-94.3 %) | OFF |
| vout_cm_v | 0.9 V | 0.7089 V | +0.1911 (+27.0 %) | ok |
| vout_diff_v | 0 V | -8.649e-14 V | +8.649e-14 (+0.0 %) | ok |
| area_um2 | 65.05 um^2 | not measured | - | - |

### Probe 3

Design point:

```
gm_ID_1    = 18.2158
gm_ID_2    = 13.067
gm_ID_3    = 16.6234
gm_ID_4    = 15.3283
gm_ID_5    = 9.96017
gm_ID_6    = 15.5226
L_1        = 0.3
L_2        = 0.15
L_3        = 0.2
L_4        = 2
L_5        = 0.5
L_6        = 0.3
L_7        = 0.16
I_T        = 1.57628e-05
```

Sizes it produced:

```
W_1        = 595.81
W_2        = 2.1566
W_3        = 550.767
W_4        = 4.38723
W_5        = 2.4159
W_6        = 32.1014
W_7        = 81.7909
W_8        = 9.8589
L_1        = 0.3
L_2        = 0.15
L_3        = 0.2
L_4        = 2
L_5        = 0.5
L_6        = 0.3
L_7        = 0.16
L_8        = 0.15
V_B1       = 0.851375
V_B2       = 0.800274
V_B3       = 1.03301
V_B4       = 0.868781
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 52.69 dB | 52.4 dB | +0.2893 | ok |
| gbw_mhz | 9.706 MHz | 5.558 MHz | +4.148 (+74.6 %) | OFF |
| pm_deg | 65.58 deg | 73.23 deg | -7.651 | ok |
| sr_v_per_us | 3.348 V/us | 3.274 V/us | +0.07351 (+2.2 %) | ok |
| power_uw | 141.9 uW | 127.5 uW | +14.38 (+11.3 %) | ok |
| vnoise_nv_rthz | 853.6 nV/sqrt(Hz) | 2043 nV/sqrt(Hz) | -1189 (-58.2 %) | OFF |
| vout_cm_v | 0.9 V | 0.8343 V | +0.06572 (+7.9 %) | ok |
| vout_diff_v | 0 V | -5.218e-12 V | +5.218e-12 (+0.0 %) | ok |
| area_um2 | 1033 um^2 | not measured | - | - |

Worst disagreement per spec, in units of its tolerance (1.0 is exactly at the limit):

* `gbw_mhz` OFF 41.24x
* `gain_db` OFF 6.09x
* `vnoise_nv_rthz` OFF 3.14x
* `sr_v_per_us` OFF 1.61x
* `vout_cm_v` ok  0.90x
* `power_uw` ok  0.90x
* `pm_deg` ok  0.83x
* `vout_diff_v` ok  0.00x


Rewrite the script so these disagreements go away. Change the *model* -- a missing term, a lookup at the wrong operating point, a per-device versus per-pair factor. Do not add a correction factor to make one number line up.

## What to write back

Write the complete Python module and nothing else -- no prose around it, no
explanation before or after. The answer is the module itself, never a
description of it.

It must define `VARIABLES`, `size(params)` and, if the specifications imply any
bounds, `feasible_region(specs, conditions)`, exactly as INSTRUCTIONS.md sets
out. Load the lookup tables at import, from the absolute paths given above.

Print that as your entire reply.

If writing a file suits your tools better, write it instead to exactly

    results/fdda/agent/gmid/gmid_02_reply.py

with the same content and no prose. Do one or the other. A printed reply that
describes the artifact rather than being it is discarded in favour of that file.
