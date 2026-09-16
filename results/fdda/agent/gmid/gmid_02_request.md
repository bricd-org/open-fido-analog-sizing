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
power_uw         max 40
vnoise_nv_rthz   max 250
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
gm_ID_1    = 19.458
gm_ID_2    = 14.2447
gm_ID_3    = 12.2407
gm_ID_4    = 10.0232
gm_ID_5    = 11.8765
gm_ID_6    = 14.4425
L_1        = 0.2
L_2        = 3
L_3        = 0.6
L_4        = 3
L_5        = 0.3
L_6        = 0.15
L_7        = 0.17
I_T        = 4.42082e-06
```

Simulation failed here: *ConnectorError: fdda on dido_fdda_AC: no measurements came back (exit 1).
--- ngspice log ---
Note: Compatibility modes selected: hs a


Circuit: * fdda on dido_fdda_ac

option SCALE: Scale is set to 1e-06 for instance and model parameters
option SCALE: Scale is set to 1e-06 for instance and model parameters
option SCALE: Scale is set to 1e-06 for instance and model parameters
option SCALE: Scale is set to 1e-06 for instance and model parameters
Error on line 1204 or its substitute:
  m.x1.xdut.xmp11.msky130_fd_pr__pfet_01v8 x1.xdut.tail_p x1.xdut.v_b1 vdd vdd pshort_model l=    1.500000000000000e-01     w=    1.017550000000000e+03     ad=    2.950895000000000e+02     as=    2.950895000000000e+02     pd=    2.035680000000000e+03     ps=    2.035680000000000e+03     nrd=    2.849982801827920e-04     nrs=    2.849982801827920e-04     sa=    0.000000000000000e+00     sb=    0.000000000000000e+00     sd=    0.000000000000000e+00     nf=    1.000000000000000e+00     delvto=    0.000000000000000e+00   
could not find a valid modelname
    Simulation interrupted due to error!

******
** ngspice-47 : Circuit level simulation program
** Compiled with KLU Direct Linear Solver
** The U. C. Berkeley CAD Group
** Copyright 1985-1994, Regents of the University of California.
** Copyright 2001-2026, The ngspice team.
** Please get your ngspice manual from https://ngspice.sourceforge.io/docs.html
** Please file your bug-reports at http://ngspice.sourceforge.net/bugrep.html
** Creation Date: Tue Aug 25 10:03:38 UTC 2026
******

Batch mode

Simulation output goes to rawfile: /foss/designs/PROJECTS/llm-analog-sizing/results/fdda/dido_fdda_AC.raw
Comments and warnings go to log-file: /foss/designs/PROJECTS/llm-analog-sizing/results/fdda/dido_fdda_AC.log*

### Probe 2

Design point:

```
gm_ID_1    = 20.2282
gm_ID_2    = 13.1969
gm_ID_3    = 13.1758
gm_ID_4    = 14.2593
gm_ID_5    = 11.8265
gm_ID_6    = 12.644
L_1        = 0.4
L_2        = 0.5
L_3        = 0.7
L_4        = 3
L_5        = 0.9
L_6        = 0.18
L_7        = 0.16
I_T        = 4.15126e-06
```

Sizes it produced:

```
W_1        = 418.376
W_2        = 1.14842
W_3        = 1.36262
W_4        = 1.46038
W_5        = 1.62272
W_6        = 2.33675
W_7        = 28.3746
W_8        = 5.35418
L_1        = 0.4
L_2        = 0.5
L_3        = 0.7
L_4        = 3
L_5        = 0.9
L_6        = 0.18
L_7        = 0.16
L_8        = 0.5
V_B1       = 0.890062
V_B2       = 0.737919
V_B3       = 1.03587
V_B4       = 0.336578
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 73.78 dB | 73.36 dB | +0.4227 | ok |
| gbw_mhz | 3.288 MHz | 1.711 MHz | +1.577 (+92.2 %) | OFF |
| pm_deg | 65.16 deg | 64.93 deg | +0.2337 | ok |
| sr_v_per_us | 1.021 V/us | 1.271 V/us | -0.2501 (-19.7 %) | ok |
| power_uw | 37.36 uW | 35.16 uW | +2.203 (+6.3 %) | ok |
| vnoise_nv_rthz | 883.3 nV/sqrt(Hz) | 2270 nV/sqrt(Hz) | -1387 (-61.1 %) | OFF |
| vout_cm_v | 0.9 V | 0.9996 V | -0.09955 (-10.0 %) | ok |
| vout_diff_v | 0 V | -1.669e-08 V | +1.669e-08 (+100.0 %) | OFF |
| area_um2 | 711.4 um^2 | not measured | - | - |

### Probe 3

Design point:

```
gm_ID_1    = 17.3482
gm_ID_2    = 15.1555
gm_ID_3    = 15.5218
gm_ID_4    = 13.8923
gm_ID_5    = 15.4269
gm_ID_6    = 12.0511
L_1        = 0.2
L_2        = 0.3
L_3        = 0.7
L_4        = 3
L_5        = 0.2
L_6        = 3
L_7        = 0.8
I_T        = 4.30478e-06
```

Sizes it produced:

```
W_1        = 418.452
W_2        = 1.66729
W_3        = 3.0072
W_4        = 1.41079
W_5        = 0.788061
W_6        = 19.7601
W_7        = 28.5295
W_8        = 8.23616
L_1        = 0.2
L_2        = 0.3
L_3        = 0.7
L_4        = 3
L_5        = 0.2
L_6        = 3
L_7        = 0.8
L_8        = 0.3
V_B1       = 0.652036
V_B2       = 0.76957
V_B3       = 1.04103
V_B4       = 0.390571
V_CM       = 0.9
```

| spec | predicted | simulated | error | |
| --- | --- | --- | --- | --- |
| gain_db | 63.99 dB | 63.25 dB | +0.7401 | ok |
| gbw_mhz | 2.812 MHz | 1.85 MHz | +0.9629 (+52.1 %) | OFF |
| pm_deg | 73.71 deg | 76.73 deg | -3.019 | ok |
| sr_v_per_us | 1.019 V/us | 1.68 V/us | -0.6611 (-39.4 %) | OFF |
| power_uw | 38.74 uW | 33.69 uW | +5.053 (+15.0 %) | ok |
| vnoise_nv_rthz | 2868 nV/sqrt(Hz) | 5326 nV/sqrt(Hz) | -2458 (-46.2 %) | OFF |
| vout_cm_v | 0.9 V | 0.9253 V | -0.02532 (-2.7 %) | ok |
| vout_diff_v | 0 V | 4.214e-12 V | -4.214e-12 (-100.0 %) | OFF |
| area_um2 | 563.9 um^2 | not measured | - | - |

Worst disagreement per spec, in units of its tolerance (1.0 is exactly at the limit):

* `vout_diff_v` OFF 3.33x
* `gbw_mhz` OFF 3.07x
* `vnoise_nv_rthz` OFF 2.04x
* `sr_v_per_us` OFF 1.31x
* `power_uw` ok  0.50x
* `vout_cm_v` ok  0.33x
* `pm_deg` ok  0.25x
* `gain_db` ok  0.19x


Rewrite the script so these disagreements go away. Change the *model* -- a missing term, a lookup at the wrong operating point, a per-device versus per-pair factor. Do not add a correction factor to make one number line up.

## What to write back

Write the complete Python module and nothing else -- no prose around it, no
explanation before or after. The whole answer is the file.

It must define `VARIABLES`, `size(params)` and, if the specifications imply any
bounds, `feasible_region(specs, conditions)`, exactly as INSTRUCTIONS.md sets
out. Load the lookup tables at import, from the absolute paths given above.
