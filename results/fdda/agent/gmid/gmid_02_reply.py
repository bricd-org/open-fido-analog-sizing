"""gm/ID sizing for the fdda topology (FDDA + CMFB, folded cascode).

Attempt 2. Attempt 1's comparison report is the first real evidence about this
model, and almost all of it turned out to be one fault with several faces.


What attempt 1 got wrong, and why
---------------------------------
The report reads:

    gbw_mhz         +45 %, +1237 %, +75 %   always high
    gain_db         +7.1 dB, +24.4 dB, +0.3 dB
    vnoise_nv_rthz  -56 %, -94 %, -58 %     always low
    vout_cm_v       0.858, 0.709, 0.834     never the 0.900 that was predicted

The last line is the cause of the first three, and it is not a small effect.

The AC, OP and NOISE testbenches close a DC path from each output back to the
second gate of its input pair (V_PN <- V_OP, V_NN <- V_ON; only AC-broken, by
a 4 GH inductor). The signal gates sit at VCM = 0.9 V. So whenever the CMFB
loop settles the outputs away from 0.9 V, each input pair is driven with a
standing differential offset of exactly (vout_cm - VCM), and steers. A pair
whose two devices carry fractions x and 1-x of the tail has a differential
transconductance gm_ID*I_T*x*(1-x) instead of gm_ID*I_T/4, so

    Gm/Gm_balanced = 4*x*(1-x) = sech^2(dV/(2*n*Vt))

With 1/(n*Vt) about 25 /V for these devices, the measured offsets of 42, 191
and 66 mV give 0.77, 0.03 and 0.54 -- which is, to within the crudeness of an
exponential steering model, the whole of the GBW error at all three probe
points. No capacitance term has to be invented to explain it. The gain error
follows too (Gm is a factor of it), and so does the noise: the output noise is
referred to the input through that same shrinking Gm, and the branch current
that sets the dominant noise source is wrong by the same mechanism.

So why did vout_cm move? Two reasons, and both are model faults, not noise.

**1. The cascode branch current was a small difference of two large currents.**
The output branch carries I_X = I_MN9 - I_T: whatever the NMOS sink pulls out
of the folding node, less what the two input devices push into it. Attempt 1
fixed I_X = I_T/4, so I_MN9 = 1.25*I_T and I_X was 20 % of the sink current.
Let a and b be the fractional errors between what the tables say a device
carries at a given bias voltage and what BSIM actually delivers -- a for the
NMOS sink, b for the PMOS tail. Walking that through the CMFB loop (below)
gives the output offset, and hence

    Gm/Gm_balanced = sech^2((a - b)/k),        k = I_X/I_T

At k = 0.25 an ordinary 15 % nfet-vs-pfet disagreement costs 30 % of Gm; at
k = 1 it costs 2 %. The fix is to stop designing at a small k: k is now a
design variable with a floor of 0.8, and the whole family of points the
optimiser can reach is robust in a way attempt 1's was not. This is a change
of design, not a correction bolted onto a prediction.

**2. The CMFB mirror ratio was set from the wrong lookup.** MP13 is diode
connected at V_CMFB and MP5/MP6 take their gates from that node with their
sources on VDD, so MP13 and MP5 *share a Vsg*. Attempt 1 sized MP13 by asking
the table for its current density at the same gm/ID as MP5 but at MP13's own
(diode) VDS -- which is a different Vsg, so the ratio W_8/W_2 was not the
ratio of currents it was meant to be. MP13 is now sized at the Vsg MP5
actually has. That ratio is what decides where the loop parks the output
common mode, so getting it right matters more than it looks.


What else changed
-----------------
* **Slew rate.** Attempt 1 used 2*I_X/C, which has no derivation behind it.
  During a differential step both input pairs steer the same way, so one
  folding node receives 2*I_T and the other nothing. KCL then gives the falling
  output (I_MN9 - I') / C and the rising one I'/C, whatever the CMFB does with
  I' -- the sum is independent of it:

      SR_diff = (I_T + I_X) / C = I_MN9 / C

* **The slew testbench loads each output with an input-pair gate.** dido_fdda_SLEW
  wires V_PN straight to OUTP and V_NN to OUTN, with no inductor in the way, so
  MP2's and MP4's gate capacitance hangs on the outputs. The input devices are
  hundreds of microns wide here, so that is of the same order as the 2 pF load.
  The AC and NOISE benches AC-ground those gates through a 4 GF capacitor and
  do not see it. Two different load capacitances, for two different benches.
  Probe 2, whose devices are all a few microns wide and whose gate load is
  therefore nil, already agreed with I_MN9/C to 2 %: that is what says the
  formula is right and the load was what was missing.

* **Body effect in the cascodes.** MN3 sits on the folding node with its bulk
  at VSS and MP7 on the cascode node with its bulk at VDD, so both have
  |VSB| = 0.32 V. gmb adds about 20 % to the cascoding they do. Taken from the
  tables' GMB when they carry it, and dropped if they do not.

* **Thermal noise from STH_GM** rather than rebuilt out of 4kT*gamma*gm.
  STH_GM is what the model actually reported in the sweep.

* **Saturation is checked against 2/(gm/ID) + 50 mV**, not a flat 150 mV. A
  device biased at gm/ID = 6 needs 0.38 V and one at 18 needs 0.16 V, and
  pretending otherwise either lets a starved current source through or throws
  away a perfectly good weak-inversion point.


Still unexplained, deliberately left visible
--------------------------------------------
After the Gm correction above, attempt 1's noise is still low by about a
factor of 2 in amplitude at every probe point. Part of that is the branch
current being wrong (MP5/MP6 are small devices carrying I_X and their flicker
noise dominates, so an error in I_X shows up squared in the noise power), and
that part should go away now. If a residual factor survives into attempt 3's
report, the next thing to look at is whether the tables' CDD and CSS carry the
drain-bulk junction capacitance at all: the sweep deck saves capbd and capbs
separately from cdd, the .mat keeps neither, and the CDD the tables return for
a 550 um wide pfet works out at about 0.44 fF/um, which is too small for a
junction of that area and perimeter and too large for overlap alone. That is a
real question about the tables, but it is a question, and the coefficients to
answer it are not in this repo, so no junction term is being guessed here.

CMRR and PSRR are not predicted. For a matched fully differential stage the
classical expressions divide by a differential-to-common-mode conversion that
is zero by symmetry, so they have no analytical value here; the testbenches
report the simulator's own floor for the same reason, and the topology's
config marks both as skipped.


The circuit, as read off the netlist
------------------------------------
* MP11/MP12 are the two tail sources, drain -> TAIL_P / TAIL_N, gate V_B1.
* MP1..MP4 are the two input pairs: MP1/MP2 on TAIL_P, MP3/MP4 on TAIL_N.
  MP1 and MP4 both drain into FOLD_N, MP2 and MP3 into FOLD_P, so each folding
  node collects a full I_T from the two pairs together.
* MN9/MN10 sink the folding nodes to VSS, gate V_B2.
* MN3/MN4 cascode the folding nodes up to V_ON / V_OP, gate V_B3.
* MP5/MP6 are the CMFB-controlled sources into CASC_N / CASC_P; MP7/MP8
  cascode them down to the outputs, gate V_B4.
* MN1/MN2 and MN6/MN5 are the two CMFB sense pairs on tails MN7/MN8. MN1 and
  MN6 watch V_OP and V_ON, MN2 and MN5 watch the internal V_CM reference, and
  the MN2+MN5 drains land on V_CMFB against MP13's diode. MP9/MP10 are the
  matching diodes on the other side, each carrying half of MP13's current,
  which is why the framework draws them at half its width.

Node voltages, and where they come from
---------------------------------------
    V_A = 1.42 V   cascode node CASC_N / CASC_P -- a design choice, and a
                   tight one: MP7's bulk is on VDD, so VDD - V_A is its VSB
                   and the tables only reach 0.4 V. That leaves MP5 just
                   0.38 V of headroom, which is why gm_ID_2 starts at 6.5.
    V_B = 0.32 V   folding node FOLD_N / FOLD_P, and with it MN3's and the
                   CMFB sense pair's VSB. Same 0.4 V ceiling.
    V_C            tail node, solved: MP1's gate is at VCM and its drain at
                   V_B, both known against the bulk on VDD, so a
                   bulk-referenced lookup returns Vsg without knowing V_C
                   first, and V_C = VCM + Vsg.
    V_CMFB         = VDD - Vsg(MP5), and MP13 is then sized at that same Vsg.
    output CM      = V_CM = VCM, which is what makes the input pairs balanced
                   and is the whole point of the exercise.

The CMFB tail node is placed at V_B as well, so MN7/MN8 see exactly MN9/MN10's
drain voltage and carry exactly their current. The price is that the sense
pair's Vgs is then fixed at VCM - V_B = 0.58 V, so its gm/ID is read out of
the table rather than chosen, and it comes out weak-inversion and wide. That
is a good trade: a steep sense pair is what keeps a current error from turning
into an output common-mode error, and its own current comes from a source, not
from an absolute bias voltage.

Currents
--------
    I_T          tail current, one per input pair
    k            I_X / I_T, a design variable
    I_X = k*I_T  output branch current: MP5, MP7, MN3
    I_MN9 = I_T + I_X    each NMOS sink, and each CMFB tail

    ID_1 = I_T/2     ID_2 = ID_3 = ID_4 = I_X     ID_5 = I_T + I_X
    ID_6 = I_T       ID_7 = (I_T + I_X)/2         ID_8 = I_T + I_X

Supply current is 2*I_T (tails) + 2*I_X (MP5/6) + (I_T+I_X) (MP13) +
2*(I_T+I_X)/2 (MP9/MP10) = 4*(I_T + I_X) = 4*I_MN9, which is worth noticing:
the quiescent power is set by the sink alone.

Approximations
--------------
* The output resistance of each branch is the textbook cascode expression. The
  folding node is loaded by the sink conductance and by both input devices
  that drain into it; both tail nodes are differential virtual grounds.
* Noise counts the four input devices, the two sinks and the two
  CMFB-controlled sources. The tails and the CMFB devices are common-mode and
  cancel differentially; the cascodes are degenerated by what is under them.
* vout_cm_v is predicted as V_CM and vout_diff_v as zero: that is what the loop
  holds when the mirror ratio is right, and the point of this attempt is to
  make it right rather than to model its failure.
* The slew load uses the input device's small-signal Cgg. During a real edge
  the conducting one is driven hard and its gate capacitance is larger, so the
  slew rate is expected to read a little high.
"""

from __future__ import annotations

import math

from pygmid import Lookup as lk

NCH = lk(r"C:\Users\acham\Documents\Open_Source_IC\PROJECTS\llm-analog-sizing\lookup_tables\sky130_lookup\nfet_01v8.mat")
PCH = lk(r"C:\Users\acham\Documents\Open_Source_IC\PROJECTS\llm-analog-sizing\lookup_tables\sky130_lookup\pfet_01v8.mat")

# -- operating conditions, from the circuit's config.yaml ---------------
VDD = 1.8          # supply
VCM = 0.9          # input common mode, and the output common mode target
CL = 2e-12         # load on EACH output
FSPOT = 1e3        # the frequency the noise spec is quoted at
TEMP_K = 300.15    # 27 C
KB = 1.380649e-23

# -- design choices -----------------------------------------------------
V_A = 1.42         # cascode node: VDD - V_A is MP7's VSB, capped by the table
V_B = 0.32         # folding node: V_B is MN3's and the sense pair's VSB
SAT_MARGIN = 0.05  # volts of room beyond 2/(gm/ID) demanded for saturation
VSB_MAX = 0.40     # the tables stop here; past it we would be extrapolating
MIN_W = 0.42       # the drawn-width window the PDK model cards are binned
MAX_W = 1010.0     # over; outside it ngspice finds no model at all

I_T_MIN = 1e-6
I_T_MAX = 30e-6
K_MIN = 0.8        # I_X / I_T. The floor is what makes the branch current
K_MAX = 3.0        # stop being a small difference of two large currents.

#: the lengths the tables actually carry -- do not interpolate between them
L_GRID = [0.15, 0.16, 0.17, 0.18, 0.19, 0.20, 0.30, 0.40,
          0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 2.00, 3.00]

# which table each device group is in
TABLE = {1: PCH, 2: PCH, 3: PCH, 4: NCH, 5: NCH, 6: PCH, 7: NCH, 8: PCH}


VARIABLES = [
    {"name": "gm_ID_1", "kind": "continuous", "low": 12.0, "high": 20.0,
     "units": "S/A", "about": "input pairs MP1..MP4"},
    {"name": "gm_ID_2", "kind": "continuous", "low": 6.5, "high": 12.0,
     "units": "S/A", "about": "CMFB-controlled sources MP5/MP6 (and MP13, "
                              "which mirrors them)"},
    {"name": "gm_ID_3", "kind": "continuous", "low": 7.0, "high": 18.0,
     "units": "S/A", "about": "PMOS cascodes MP7/MP8"},
    {"name": "gm_ID_4", "kind": "continuous", "low": 7.0, "high": 18.0,
     "units": "S/A", "about": "NMOS cascodes MN3/MN4"},
    {"name": "gm_ID_5", "kind": "continuous", "low": 7.5, "high": 12.0,
     "units": "S/A", "about": "NMOS sinks MN7..MN10"},
    {"name": "gm_ID_6", "kind": "continuous", "low": 7.0, "high": 12.0,
     "units": "S/A", "about": "tail sources MP11/MP12"},
    {"name": "L_1", "kind": "discrete", "values": L_GRID, "units": "um",
     "about": "input pair length"},
    {"name": "L_2", "kind": "discrete", "values": L_GRID, "units": "um",
     "about": "CMFB source length; MP13 takes the same, so the mirror is "
              "made of devices with the same channel length"},
    {"name": "L_3", "kind": "discrete", "values": L_GRID, "units": "um",
     "about": "PMOS cascode length"},
    {"name": "L_4", "kind": "discrete", "values": L_GRID, "units": "um",
     "about": "NMOS cascode length"},
    {"name": "L_5", "kind": "discrete", "values": L_GRID, "units": "um",
     "about": "NMOS sink length"},
    {"name": "L_6", "kind": "discrete", "values": L_GRID, "units": "um",
     "about": "tail source length"},
    {"name": "L_7", "kind": "discrete", "values": L_GRID, "units": "um",
     "about": "CMFB sense pair length"},
    {"name": "I_T", "kind": "continuous", "low": I_T_MIN, "high": I_T_MAX,
     "units": "A", "about": "tail current of one input pair"},
    {"name": "k_I", "kind": "continuous", "low": K_MIN, "high": K_MAX,
     "units": "1", "about": "I_X / I_T -- the output branch current as a "
                            "fraction of the tail current. The NMOS sink then "
                            "carries (1+k)*I_T, and the branch current is the "
                            "difference, so small k makes the whole bias plan "
                            "sensitive to model error."},
]


def feasible_region(specs, conditions):
    """Bounds that follow arithmetically from the specifications.

    The power budget caps the tail current and the slew rate puts a floor
    under it. Both have to hold for every k the optimiser may pick, so the
    cap uses the smallest k and the floor the largest, which makes each a
    necessary condition rather than a guess at the operating point.
    """
    try:
        out = {}
        vdd = float(conditions.get("VDD_V", VDD)) if conditions else VDD
        c_load = _farads(conditions.get("CL_F", CL)) if conditions else CL
        specs = specs or {}

        low, high = I_T_MIN, I_T_MAX
        power = (specs.get("power_uw") or {}).get("max")
        if power:
            # P = 4*(1+k)*I_T*VDD
            high = min(high, float(power) * 1e-6 / (4.0 * vdd * (1.0 + K_MIN)))
        slew = (specs.get("sr_v_per_us") or {}).get("min")
        if slew:
            # SR = (1+k)*I_T / C, and C is at least the explicit load
            low = max(low, float(slew) * 1e6 * c_load / (1.0 + K_MAX))
        if high > low:
            out["I_T"] = (low, high)
        return out
    except Exception:
        return {}


# ----------------------------------------------------------------------
def size(params):
    """Size the circuit at one design point and predict every spec."""
    try:
        return _size(params)
    except Exception as exc:                      # never propagate
        return {"feasible": False, "reason": f"{type(exc).__name__}: {exc}"}


def _size(params):
    gm_id = {n: float(params[f"gm_ID_{n}"]) for n in range(1, 7)}
    L = {n: float(params[f"L_{n}"]) for n in range(1, 8)}
    I_T = float(params["I_T"])
    k = float(params["k_I"])
    if not (I_T > 0.0 and k > 0.0):
        return _no("the tail current or the branch ratio is not positive")

    I_X = k * I_T                 # MP5, MP7, MN3
    I_SINK = I_T + I_X            # MN7..MN10, and MP13

    # -- solve the tail node -------------------------------------------
    # MP1's gate sits at VCM and its drain at V_B, both known against the bulk
    # on VDD, so the bulk-referenced lookup gives Vsg without the source.
    vsg_1 = _f(PCH.lookupVGS(GM_ID=gm_id[1], VDB=VDD - V_B,
                             VGB=VDD - VCM, L=L[1]))
    if vsg_1 is None or vsg_1 <= 0.0:
        return _no("no input-pair operating point at this gm/ID and length")
    V_C = VCM + vsg_1
    if not 0.0 < V_C < VDD:
        return _no(f"the tail node lands at {V_C:.3f} V, outside the rails")

    # -- the CMFB mirror: MP13 and MP5 share a gate and a source --------
    vsg_2 = _f(PCH.lookupVGS(GM_ID=gm_id[2], VDS=VDD - V_A, VSB=0.0, L=L[2]))
    if vsg_2 is None or vsg_2 <= 0.0:
        return _no("the CMFB source has no operating point at this gm/ID")
    V_CMFB = VDD - vsg_2
    if not 0.0 < V_CMFB < VDD:
        return _no(f"V_CMFB lands at {V_CMFB:.3f} V, outside the rails")
    L[8] = L[2]

    # -- the CMFB sense pair: its Vgs is fixed by the two node choices ---
    vgs_7 = VCM - V_B
    vds_7 = V_CMFB - V_B

    vds = {1: V_C - V_B, 2: VDD - V_A, 3: V_A - VCM, 4: VCM - V_B,
           5: V_B, 6: VDD - V_C, 7: vds_7, 8: vsg_2}
    vsb = {1: VDD - V_C, 2: 0.0, 3: VDD - V_A, 4: V_B,
           5: 0.0, 6: 0.0, 7: V_B, 8: 0.0}
    ID = {1: I_T / 2.0, 2: I_X, 3: I_X, 4: I_X, 5: I_SINK,
          6: I_T, 7: I_SINK / 2.0, 8: I_SINK}

    # -- is every device actually saturated, and every lookup in range? --
    for n in range(1, 7):
        need = 2.0 / gm_id[n] + SAT_MARGIN
        if vds[n] < need:
            return _no(f"group {n} has {vds[n]:.3f} V across it but needs "
                       f"{need:.3f} V at gm/ID = {gm_id[n]:.1f}")
    if vds[7] < 0.1:
        return _no(f"the CMFB sense pair has only {vds[7]:.3f} V across it")
    for n, value in vsb.items():
        if value > VSB_MAX:
            return _no(f"group {n} needs VSB = {value:.2f} V, past the "
                       f"{VSB_MAX} V the tables were swept over")

    # -- operating point of every group ----------------------------------
    # Groups 1..6 are placed by their gm/ID. Group 7 is placed by the Vgs the
    # node choices force on it, and group 8 by the Vsg MP5 hands it -- neither
    # gets to pick its own gm/ID, because a shared gate does not allow it.
    at = {}
    for n in range(1, 7):
        at[n] = {"GM_ID": gm_id[n], "VDS": vds[n], "VSB": vsb[n], "L": L[n]}
    at[7] = {"VGS": vgs_7, "VDS": vds[7], "VSB": vsb[7], "L": L[7]}
    at[8] = {"VGS": vsg_2, "VDS": vds[8], "VSB": 0.0, "L": L[8]}

    for n in (7, 8):
        ratio = _q(TABLE[n], "GM_ID", **at[n])
        if ratio is None or ratio <= 0.0:
            return _no(f"group {n} has no operating point at Vgs = "
                       f"{at[n]['VGS']:.3f} V")
        gm_id[n] = ratio

    # -- widths, transconductances, output conductances -------------------
    W, gm, gds, gmb = {}, {}, {}, {}
    for n in range(1, 9):
        jd = _q(TABLE[n], "ID_W", **at[n])
        if jd is None or jd <= 0.0:
            return _no(f"no current density for group {n}")
        W[n] = ID[n] / jd
        floor = 2.0 * MIN_W if n == 8 else MIN_W   # MP9/MP10 are drawn at W_8/2
        if not floor <= W[n] <= MAX_W:
            return _no(f"W_{n} would be {W[n]:.4g} um, outside the "
                       f"{floor}..{MAX_W} um the models are binned over")
        gm[n] = gm_id[n] * ID[n]

        gain_i = _q(TABLE[n], "GM_GDS", **at[n])
        if gain_i is None or gain_i <= 0.0:
            return _no(f"no intrinsic gain for group {n}")
        gds[n] = gm[n] / gain_i
        # The bulk transconductance matters for the two cascodes, whose
        # sources are 0.32 V off their bulks. Dropped if the table lacks it.
        share = _q(TABLE[n], "GMB_GM", **at[n])
        gmb[n] = gm[n] * share if (share is not None and share > 0.0) else 0.0

    def cap(kind, n):
        ratio = _q(TABLE[n], f"GM_{kind}", **at[n])
        return None if ratio is None or ratio <= 0.0 else gm[n] / ratio

    cdd_1, cdd_3, cdd_4, cdd_5, cdd_2 = (cap("CDD", 1), cap("CDD", 3),
                                         cap("CDD", 4), cap("CDD", 5),
                                         cap("CDD", 2))
    css_3, css_4 = cap("CSS", 3), cap("CSS", 4)
    cgg_1, cgg_7 = cap("CGG", 1), cap("CGG", 7)
    if None in (cdd_1, cdd_2, cdd_3, cdd_4, cdd_5, css_3, css_4, cgg_1, cgg_7):
        return _no("a capacitance lookup fell off the table")

    # -- DC gain ----------------------------------------------------------
    # upper branch: MP7 cascoding MP5
    r_up = 1.0 / gds[3] + 1.0 / gds[2] + (gm[3] + gmb[3]) / gds[3] / gds[2]
    # lower branch: MN3 cascoding the folding node, which is held by the sink
    # and by both input devices that drain into it
    g_fold = gds[5] + 2.0 * gds[1]
    r_fold = 1.0 / g_fold
    r_dn = 1.0 / gds[4] + r_fold + (gm[4] + gmb[4]) / gds[4] * r_fold
    rout = r_up * r_dn / (r_up + r_dn)
    gain = gm[1] * rout
    if gain <= 1.0:
        return _no("the stage has no gain at this design point")

    # -- bandwidth and phase margin ----------------------------------------
    # AC / NOISE: the second gate of each pair is held at AC ground by the
    # bench's 4 GF capacitor, so only the branch devices and the CMFB sense
    # gate load the output.
    c_out = CL + cdd_3 + cdd_4 + cgg_7
    gbw_rad = gm[1] / c_out

    c_fold = css_4 + cdd_5 + 2.0 * cdd_1
    p2_rad = (gm[4] + gmb[4] + g_fold) / c_fold
    c_casc = css_3 + cdd_2
    p3_rad = (gm[3] + gmb[3] + gds[2]) / c_casc
    pm = (90.0
          - math.degrees(math.atan(gbw_rad / p2_rad))
          - math.degrees(math.atan(gbw_rad / p3_rad)))

    # -- slew --------------------------------------------------------------
    # SLEW wires each output straight to the second gate of an input pair, so
    # that gate capacitance is part of the load there and nowhere else.
    c_slew = c_out + cgg_1
    sr = I_SINK / c_slew

    # -- power -------------------------------------------------------------
    power = 4.0 * I_SINK * VDD

    # -- input-referred noise at FSPOT --------------------------------------
    noise = _noise(at, gm, gm_id)
    if noise is None:
        return _no("a noise lookup fell off the table")

    # -- the bias the internal sources must supply ---------------------------
    vgs = {}
    for n in (3, 4, 5, 6):
        value = _f(TABLE[n].lookupVGS(GM_ID=gm_id[n], VDS=vds[n],
                                      VSB=vsb[n], L=L[n]))
        if value is None or value <= 0.0:
            return _no(f"no Vgs for group {n}")
        vgs[n] = value

    bias = {
        "V_B1": VDD - vgs[6],        # MP11/MP12 gate, source on VDD
        "V_B2": vgs[5],              # MN9/MN10 gate, source on VSS
        "V_B3": V_B + vgs[4],        # MN3/MN4 gate, source on the fold node
        "V_B4": V_A - vgs[3],        # MP7/MP8 gate, source on the cascode node
        "V_CM": VCM,                 # what the CMFB holds the outputs at
    }
    for name, value in bias.items():
        if not 0.0 < value < VDD:
            return _no(f"{name} would be {value:.3f} V, outside the rails")

    sizes = {f"W_{n}": W[n] for n in range(1, 9)}
    sizes.update({f"L_{n}": L[n] for n in range(1, 9)})
    sizes.update(bias)

    area = (4 * W[1] * L[1] + 2 * W[2] * L[2] + 2 * W[3] * L[3]
            + 2 * W[4] * L[4] + 4 * W[5] * L[5] + 2 * W[6] * L[6]
            + 4 * W[7] * L[7] + 2 * W[8] * L[8])

    specs = {
        "gain_db": 20.0 * math.log10(gain),
        "gbw_mhz": gbw_rad / (2.0 * math.pi) / 1e6,
        "pm_deg": pm,
        "sr_v_per_us": sr / 1e6,
        "power_uw": power * 1e6,
        "vnoise_nv_rthz": noise * 1e9,
        "vout_cm_v": VCM,
        "vout_diff_v": 0.0,
        "area_um2": area,
    }

    return {
        "feasible": True,
        "reason": "",
        "sizes": sizes,
        "specs": specs,
        "extras": {
            "V_C": V_C, "V_CMFB": V_CMFB, "I_X": I_X, "I_sink": I_SINK,
            "gm_1": gm[1], "rout": rout, "r_up": r_up, "r_dn": r_dn,
            "c_out": c_out, "c_slew": c_slew, "cgg_in": cgg_1,
            "gm_ID_7": gm_id[7], "gm_ID_8": gm_id[8],
            "W_mirror_ratio": W[8] / W[2],
            "p2_mhz": p2_rad / 2.0 / math.pi / 1e6,
            "p3_mhz": p3_rad / 2.0 / math.pi / 1e6,
        },
    }


# ----------------------------------------------------------------------
def _noise(at, gm, gm_id):
    """Input-referred differential voltage noise at FSPOT, in V/sqrt(Hz).

    Each output node carries the drain-current noise of the two input devices
    that feed its folding node, of the sink that holds it, and of the CMFB
    source above it. The two nodes are uncorrelated, so the differential
    output noise is twice one branch, and referring it to the input divides by
    the differential transconductance gm_1 squared:

        S_v,in = 2 * (2*S_MP1 + S_MN9 + S_MP5) / gm_1^2

    The tails and the CMFB devices are common-mode and cancel; the cascodes
    are degenerated by what sits under them.
    """
    total = 0.0
    for group, count in ((1, 4), (5, 2), (2, 2)):
        point = at[group]
        sth = _q(TABLE[group], "STH_GM", **point)
        if sth is None or sth <= 0.0:
            # fall back on the excess noise factor if the table lacks STH
            gamma = _f(TABLE[group].gamma(**point))
            if gamma is None or gamma <= 0.0:
                return None
            sth = 4.0 * KB * TEMP_K * gamma
        sfl = _q(TABLE[group], "SFL_GM", **point)
        if sfl is None or sfl < 0.0:
            return None
        # drain-current noise of one device, referred to the input
        total += count * (sth + sfl / FSPOT) * gm[group] / gm[1] ** 2
    return math.sqrt(total) if total > 0.0 else None


def _q(table, name, **point):
    """One lookup, as a finite float, or None if the table had nothing."""
    try:
        return _f(table.lookup(name, **point))
    except Exception:
        return None


def _f(value):
    """A lookup result as a finite float, or None."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _farads(value):
    """Accept 2e-12 or '2p' for a capacitance."""
    try:
        return float(value)
    except (TypeError, ValueError):
        pass
    text = str(value).strip().lower()
    for suffix, scale in (("p", 1e-12), ("n", 1e-9), ("u", 1e-6), ("f", 1e-15)):
        if text.endswith(suffix):
            try:
                return float(text[:-1]) * scale
            except ValueError:
                break
    return CL


def _no(reason):
    return {"feasible": False, "reason": reason}
