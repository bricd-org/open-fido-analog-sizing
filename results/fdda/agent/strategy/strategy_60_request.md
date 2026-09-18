# Steer the swarm sizing fdda (iteration 60)

A particle swarm is sizing **fdda** against its specifications, minimising `area_um2`. Every candidate is judged by the gm/ID sizing script -- no simulation -- so an evaluation is cheap and the swarm can afford to move.

Decide what to do for the next few iterations: push the swarm out to explore, pull it in to exploit what it has found, scatter part of it to escape a collapse, or narrow the space around the incumbent. Say why, on this evidence.

## Where the search is

```
iteration          60 of 60
best area_um2       2788 um^2
mean of feasible   none
feasible particles 0 of 20
diversity          0.969   (0 = every particle on one point, 1 = spread right across)
stagnation         16 iterations since the best improved
coefficients       w=0.50 c1=1.30 c2=2.10
evaluations        16623 evaluations (412 of 17035 served from cache)
```

Over the last 12 iterations the best went 2788 -> 2788 (+0.00 %).

## The space right now

```
  h_T        continuous 0.34 .. 0.4 V  (the headroom left to the tail source MP11, and with it the input pair's operating point. The pair's gate is at VCM and its source is the tail node, so Vsg = VDD - VCM - h_T and VSB = h_T: one number fixes both, and the pair's gm/ID follows from it and L_1 rather than being chosen. The ceiling is the 0.4 V the tables sweep VSB over; the reference design runs 0.18.)   [narrowed from 0.12 .. 0.4]
  gm_ID_2    continuous 6 .. 9 S/A  (CMFB-controlled sources MP5/MP6, and MP13, which shares their gate and source. A pfet, so the ceiling stops short of the weak inversion the PDK's pfet cards model badly.)   [narrowed from 6 .. 18]
  gm_ID_3    continuous 6 .. 18 S/A  (PMOS cascodes MP7/MP8)
  gm_ID_4    continuous 6 .. 24 S/A  (NMOS cascodes MN3/MN4. The ceiling is high because the 5 um width floor has to be reachable at a small branch current, and that means a low current density.)
  gm_ID_5    continuous 8 .. 11.5 S/A  (NMOS sinks MN7..MN10. Their current is the whole supply current, and their saturation voltage places both internal low nodes.)   [narrowed from 8 .. 24]
  gm_ID_6    continuous 6 .. 18 S/A  (tail sources MP11/MP12)
  L_1        discrete   16 values 0.15..3 um  (input pair length)
  L_2        discrete   16 values 0.15..3 um  (CMFB source length; MP13 takes the same, so the mirror is made of devices with one channel length)
  L_3        discrete   16 values 0.15..3 um  (PMOS cascode length)
  L_4        discrete   16 values 0.15..3 um  (NMOS cascode length)
  L_5        discrete   16 values 0.15..3 um  (NMOS sink length)
  L_6        discrete   16 values 0.15..3 um  (tail source length)
  L_7        discrete   16 values 0.15..3 um  (CMFB sense pair length)
  I_T        continuous 1.5e-05 .. 3e-05 A  (tail current of one input pair)   [narrowed from 5e-07 .. 3e-05]
  k_I        continuous 0.15 .. 0.51 1  (I_X / I_T -- the output branch current as a fraction of the tail current. Small k is how this topology buys output resistance; the reference design runs 0.24. Past k = 1 the slew rate stops improving, because the fed-side cascode keeps conducting and returns the excess to the folding node.)   [narrowed from 0.15 .. 2.5]
  m_B        continuous 0.02 .. 0.2 V  (how far the folding node sits above the sink's own saturation voltage. V_B = Vdsat_5 + m_B, so the sink always has headroom; more of it costs the cascode MN3 its own. The reference design runs 0.17.)
  m_C        continuous 0.02 .. 0.2 V  (the same margin for the CMFB tail node. It fixes the sense pair's Vgs at V_CM - V_CMTL, hence its inversion level and its width.)
```

A window shown as narrowed has already been reduced from the script's declared range. Nothing may go outside that range.

## The incumbent

```
h_T        = 0.303419
gm_ID_2    = 12.123
gm_ID_3    = 11.2864
gm_ID_4    = 24
gm_ID_5    = 13.8827
gm_ID_6    = 6
L_1        = 0.18
L_2        = 2
L_3        = 0.7
L_4        = 0.7
L_5        = 3
L_6        = 1
L_7        = 0.8
I_T        = 3e-05
k_I        = 0.536599
m_B        = 0.02
m_C        = 0.02
```

What the script predicts for it, and the margin against each spec:

```
gain_db                     57.8 dB   min 72 (-19.7%)
gbw_mhz                   14.78 MHz   min 1 (+1377.7%)
pm_deg                    71.13 deg   min 60 (+18.5%)
sr_v_per_us              10.09 V/us   min 1 (+908.7%)
power_uw                     333 uW   max 250 (-33.2% to spare)
vnoise_nv_rthz    229.2 nV/sqrt(Hz)   max 100 (-129.2% to spare)
vout_cm_v                  0.8314 V   min 0.75 (+10.9%)  max 1.05 (+20.8% to spare)
vout_diff_v                     0 V   min -0.1 (+100.0%)  max 0.1 (+100.0% to spare)
area_um2                  2788 um^2   max 5000 (+44.2% to spare)
```

A spec sitting exactly on its limit is where the objective is being bought from -- that is the constraint worth relieving if the search has stalled.

## Why candidates are being rejected

Across every point evaluated so far:

```
   570  missed gain_db
   570  missed vnoise_nv_rthz
   511  missed power_uw
    22  missed area_um2
    16  missed pm_deg
     1  missed gbw_mhz
   378  the CMFB source loses 6 % of its current for 50 mV at the dr
   361  W_1 would be 2059 um, above the 1010.0 um the models are bin
   278  the CMFB source loses 7 % of its current for 50 mV at the dr
   211  the CMFB source loses 5 % of its current for 50 mV at the dr
   145  W_1 would be 8314 um, above the 1010.0 um the models are bin
   140  the CMFB source loses 8 % of its current for 50 mV at the dr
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

Print that as your entire reply.

If writing a file suits your tools better, write it instead to exactly

    results/fdda/agent/strategy/strategy_60_reply.json

with the same content and no prose. Do one or the other. A printed reply that
describes the artifact rather than being it is discarded in favour of that file.
