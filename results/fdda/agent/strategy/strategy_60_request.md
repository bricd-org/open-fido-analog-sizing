# Steer the swarm sizing fdda (iteration 60)

A particle swarm is sizing **fdda** against its specifications, minimising `area_um2`. Every candidate is judged by the gm/ID sizing script -- no simulation -- so an evaluation is cheap and the swarm can afford to move.

Decide what to do for the next few iterations: push the swarm out to explore, pull it in to exploit what it has found, scatter part of it to escape a collapse, or narrow the space around the incumbent. Say why, on this evidence.

## Where the search is

```
iteration          60 of 60
best area_um2       1349 um^2
mean of feasible   1360 um^2
feasible particles 1 of 20
diversity          1.000   (0 = every particle on one point, 1 = spread right across)
stagnation         22 iterations since the best improved
coefficients       w=1.00 c1=1.70 c2=1.40
evaluations        11820 evaluations (2290 of 14110 served from cache)
```

Over the last 12 iterations the best went 1349 -> 1349 (+0.00 %).

## The space right now

```
  gm_ID_1    continuous 15 .. 22 S/A  (input pairs MP1..MP4)   [narrowed from 14 .. 24]
  gm_ID_2    continuous 10 .. 18 S/A  (CMFB-controlled sources MP5/MP6, and MP13)   [narrowed from 8 .. 20]
  gm_ID_3    continuous 9 .. 17 S/A  (PMOS cascodes MP7/MP8)   [narrowed from 7 .. 20]
  gm_ID_4    continuous 9 .. 17 S/A  (NMOS cascodes MN3/MN4)   [narrowed from 7 .. 20]
  gm_ID_5    continuous 8 .. 16 S/A  (NMOS sinks MN7..MN10)   [narrowed from 6 .. 18]
  gm_ID_6    continuous 8 .. 16 S/A  (tail sources MP11/MP12)   [narrowed from 6 .. 18]
  L_1        discrete   16 values 0.15..3 um  (input pair length)
  L_2        discrete   16 values 0.15..3 um  (CMFB source length; MP13 takes the same)
  L_3        discrete   16 values 0.15..3 um  (PMOS cascode length)
  L_4        discrete   16 values 0.15..3 um  (NMOS cascode length)
  L_5        discrete   16 values 0.15..3 um  (NMOS sink length)
  L_6        discrete   16 values 0.15..3 um  (tail source length)
  L_7        discrete   16 values 0.15..3 um  (CMFB sense pair length)
  I_T        continuous 4e-06 .. 4.44444e-06 A  (input stage tail current)   [narrowed from 1e-06 .. 1.2e-05]
```

A window shown as narrowed has already been reduced from the script's declared range. Nothing may go outside that range.

## The incumbent

```
gm_ID_1    = 20.2572
gm_ID_2    = 18
gm_ID_3    = 17
gm_ID_4    = 17
gm_ID_5    = 16
gm_ID_6    = 16
L_1        = 0.4
L_2        = 0.4
L_3        = 0.8
L_4        = 2
L_5        = 3
L_6        = 0.5
L_7        = 0.18
I_T        = 4.44444e-06
```

What the script predicts for it, and the margin against each spec:

```
gain_db                     73.5 dB   min 72 (+2.1%)
gbw_mhz                   3.502 MHz   min 1 (+250.2%)
pm_deg                    66.03 deg   min 60 (+10.0%)
sr_v_per_us              1.086 V/us   min 1 (+8.6%)
power_uw                      40 uW   max 40 (+0.0% to spare)
vnoise_nv_rthz      250 nV/sqrt(Hz)   max 250 (+0.0% to spare)
vout_cm_v                     0.9 V   min 0.75 (+20.0%)  max 1.05 (+14.3% to spare)
vout_diff_v                     0 V   min -0.1 (+100.0%)  max 0.1 (+100.0% to spare)
area_um2                  1349 um^2   max 5000 (+73.0% to spare)
```

A spec sitting exactly on its limit is where the objective is being bought from -- that is the constraint worth relieving if the search has stalled.

## Why candidates are being rejected

Across every point evaluated so far:

```
   397  missed vnoise_nv_rthz
   377  missed gain_db
   257  missed pm_deg
   110  missed sr_v_per_us
     1  missed area_um2
   253  input pair needs VSB = 0.41 V, past the table's 0.4 V
   189  drawn width outside the PDK window
   132  input pair needs VSB = 0.42 V, past the table's 0.4 V
    76  device group 6 has only 0.115 V across it
    75  input pair needs VSB = 0.40 V, past the table's 0.4 V
    66  device group 6 has only 0.117 V across it
```

The specification rejected most often is the binding one; a window that relieves it is usually worth more than one that tightens around the incumbent.

## What the guard rails will allow

* a coefficient may move at most 0.6 in one step;
* a window may not shrink below 15 % of its original width;
* widening is allowed, but never past the declared range;
* anything outside these is clipped, not rejected -- so suggest what you mean and it will be applied as far as it is safe.

## What to write back

Answer with one JSON object and nothing else:

```json
{
  "mode": "explore" | "exploit" | "hold",
  "inertia": 0.7,
  "cognitive": 1.7,
  "social": 1.7,
  "perturb": 0.0,
  "narrow": {"<a continuous variable, named exactly as listed above>": [17.5, 19.5]},
  "reason": "one or two sentences: what in the evidence led here"
}
```

Every field is optional except `reason`. Omit a coefficient to leave it where it
is. `perturb` is the fraction of the swarm to scatter to fresh random points,
0 to 0.5; use it only when diversity has collapsed and the best has stopped
moving. `narrow` gives new [low, high] windows for continuous variables -- both
tightening and widening are allowed, but nothing goes past the script's declared
range, and a window that would collapse to almost nothing is refused.
