"""gm/ID sizing for the fdda topology (FDDA + CMFB, folded cascode).

Attempt 3. Attempt 2 brought six of the eight predicted specs inside tolerance
and left two outside:

    vnoise_nv_rthz  -45.0 %, -27.9 %, -22.0 %   always LOW      1.50x tolerance
    sr_v_per_us     +23.0 %,  +1.9 %, +30.2 %   always HIGH     1.01x tolerance

and one more that is inside but leans the same way as the slew:

    power_uw        +14.6 %,  +0.8 %, +18.2 %   always HIGH


The slew error is the power error
---------------------------------
Those last two are the same fault seen twice. Probe by probe, the ratio
predicted/simulated is

    power   1.146   1.008   1.182
    slew    1.230   1.019   1.302

Slew is I/C and power is 4*I*VDD, and the two errors track each other to within
a few per cent at all three points. So the slew *formula* is not what is wrong:
the **current** is. SR = I_SINK/C stands, and the residual 2..8 % once the
current error is taken out is the load capacitance, which is small enough to
leave alone.

Where does the current error come from? Supply current is 4*I_SINK exactly
(below), and I_SINK is set by one absolute gate voltage, V_B2, on MN7..MN10.
The three probe points differ in how hard that is to predict:

    probe   L_5    gm_ID_5   Vdsat = 2/gm_ID   VDS = V_B   margin   power err
      1     0.3      8.29        0.241           0.32      0.079     +14.6 %
      2     0.8      9.03        0.221           0.32      0.099      +0.8 %
      3     0.4      8.19        0.244           0.32      0.076     +18.2 %

Attempt 2 nailed the folding node at V_B = 0.32 V as a module constant. That
leaves the device whose current *is* the supply current sitting 76..99 mV above
its own saturation voltage, on a short channel, where ID/W still moves fast
with VDS -- and the one probe with a long channel and the most margin is the
one that agreed to 0.8 %. The tables are not wrong about that device; they are
being read at the point where reading them accurately matters most and the real
node voltage is least certain, because the folding node is not held by an ideal
source. It is held by MN3 against MN9, and every millivolt of disagreement
between what the tables say those two carry moves it.

Two changes follow, and they are changes of design and of feasibility, not
corrections bolted onto a prediction:

* **V_B is now a design variable** over 0.28 .. 0.40 V (0.40 is where the
  tables stop sweeping VSB, and V_B *is* the VSB of MN3/MN4 and of the CMFB
  sense pair). The optimiser can buy the sinks headroom. It is not free: the
  sense pair's Vgs is VCM - V_B, so a higher folding node pushes group 7 deeper
  into weak inversion and makes it wider, which the area objective pays for.

* **Saturation is now decided by the tables, not by 2/(gm/ID).** For each of
  the three current-source groups the script reads the device's Vgs at its
  design point, then asks the table for ID/W at that same Vgs with the drain
  50 mV lower. If the current density falls by more than SAT_DROP_MAX, the
  point is thrown out. That is exactly the sensitivity that turned into the
  power error, it is measured rather than assumed, and a device with an
  intrinsic gain of 30 at gm/ID = 10 loses under 2 % over the same 50 mV, so
  the gate only bites on points that were never predictable.

* **V_A is 1.40 V, not 1.42.** MP7's bulk is on VDD so VDD - V_A is its VSB and
  1.40 is the lowest the 0.4 V sweep allows; MP5's headroom is the same
  VDD - V_A, so 1.40 is simply the best this topology can give the upper current
  source. MP7 still has V_A - 0.9 = 0.50 V across it, which is ample. There is
  nothing to trade here, so V_A stays a constant rather than becoming a
  variable.


The noise: what was checked, what changed, what is left
-------------------------------------------------------
Thermal noise is 2 % of the predicted total at these design points -- the
number is 100 % a flicker number -- so nothing about gamma or STH can be the
explanation. The rest was checked term by term against the benches.

**The referral gain is right.** dido_fdda_NOISE drives Vnsrc between INP and
INN with Vincm holding INN, so only the P pair sees a differential input:
MP1 delivers +gm/2 to FOLD_N and MP2 -gm/2 to FOLD_P, gm*v_n differentially.
dido_fdda_AC instead drives INP with ac 0.5 and INN with ac -0.5, so both pairs
are driven at half the amplitude and deliver gm/4 each, gm*v_id differentially
again. The two benches agree on Av = gm_1*Rout, and the AC bench measured it to
within 2.5 dB at every probe, so the divisor in the noise expression is sound.

**Nothing differential is missing.** In a matched fully differential stage the
tail sources, the CMFB sense pairs, MP13 and the two dummy diodes are all
common mode at v(OUTP,OUTN):

* MP11's noise splits equally between MP1 (-> FOLD_N) and MP2 (-> FOLD_P);
  MP12's between MP3 (-> FOLD_P) and MP4 (-> FOLD_N). Equal currents into both
  folding nodes is common mode.
* MN1's drain goes to the MP9 diode and dies there; what it does reach is
  V_CMFB, through the current its own tail no longer gives MN2. MN2, MN5, MN6,
  MN7, MN8, MP13, MP9 and MP10 all likewise land on V_CMFB, and V_CMFB drives
  MP5 and MP6 identically. Common mode again.

So the whole of the differential noise comes from the four input devices, the
two sinks, the two CMFB-controlled sources and the two cascodes -- which is
what this attempt now models, with the transfer factors derived rather than
assumed (see `_noise`). Adding the cascodes is a real term: at probe 3, MN3 was
sized 0.49 um x 0.18 um, a minimum-area device whose gate-referred flicker is
two orders above the input pair's, and only its degeneration by the folding
node keeps it small.

**What is left, and what would settle it.** Adding the cascodes does not close
a factor of 1.6..3.3 in noise *power*, and the residual cannot be a per-device
scaling error either: working back from the measurements, the correction the
three probes ask for is not constant for the nfets nor for the pfets, and the
probe that needs the most (probe 1, 3.3x) is the one whose predicted total is
most completely dominated by a single group. A factor that is not constant per
device type is an operating-point error, which is the same diagnosis the power
error gives, and which the two design changes above attack directly.

The other open question is the tables themselves, and it is worth writing down
precisely so the next attempt does not re-derive it. techsweep_nfet_01v8.spice
line 13 is

    .noise v(n) vg lin 1 1 1 1

-- a single-point noise analysis at exactly 1 Hz, with `Hn n 0 vd 1` turning
the drain current into a node voltage. So SFL is the flicker drain-current PSD
at 1 Hz and nothing else, and every use of it at the 1 kHz spot frequency is an
extrapolation over three decades that assumes a 1/f slope of exactly one. A
slope of 1/f^0.9 would put the real PSD 2x above the extrapolation, which is
the right order for what is missing. **No exponent is assumed here**, because
guessing one is a fudge factor wearing a physicist's hat. The measurement that
would settle it is already in the repository:
lookup_tables/sky130_lookup/noisetest_nfet_01v8_lvt.raw is a decade sweep from
1 Hz to 100 GHz of the same device's `1overf` contribution, and its slope is
the exponent. If attempt 4 still reports the noise low by a roughly constant
factor after the bias point has been fixed, that raw file is the next thing to
read.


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
    V_A = 1.40 V   cascode node CASC_N / CASC_P. VDD - V_A is both MP7's VSB
                   (capped at 0.4 V by the sweep) and MP5's headroom, so this
                   is the one value that serves both.
    V_B            folding node FOLD_N / FOLD_P, a design variable over
                   0.28 .. 0.40 V. It is also MN3's VSB and the CMFB sense
                   pair's VSB, hence the 0.4 V ceiling, and it fixes the sense
                   pair's Vgs at VCM - V_B.
    V_C            tail node, solved: MP1's gate is at VCM and its drain at
                   V_B, both known against the bulk on VDD, so a
                   bulk-referenced lookup returns Vsg without knowing V_C
                   first, and V_C = VCM + Vsg.
    V_CMFB         = VDD - Vsg(MP5), and MP13 is then sized at that same Vsg,
                   because MP13 and MP5 share a gate and a source and so share
                   a Vsg -- the ratio W_8/W_2 is then a ratio of currents,
                   which is what decides where the loop parks the output
                   common mode.
    output CM      = V_CM = VCM, which is what makes the input pairs balanced
                   and is the whole point of the exercise. Attempt 2's mirror
                   fix held it to 3, 16 and 10 mV at the three probes, so the
                   steering that wrecked attempt 1 is gone.

The CMFB tail node is placed at V_B as well, so MN7/MN8 see exactly MN9/MN10's
drain voltage and carry exactly their current.

Currents
--------
    I_T          tail current, one per input pair
    k            I_X / I_T, a design variable with a floor of 0.8
    I_X = k*I_T  output branch current: MP5, MP7, MN3
    I_MN9 = I_T + I_X    each NMOS sink, and each CMFB tail

    ID_1 = I_T/2     ID_2 = ID_3 = ID_4 = I_X     ID_5 = I_T + I_X
    ID_6 = I_T       ID_7 = (I_T + I_X)/2         ID_8 = I_T + I_X

Supply current is 2*I_T (tails) + 2*I_X (MP5/6) + (I_T+I_X) (MP13) +
2*(I_T+I_X)/2 (MP9/MP10) = 4*(I_T + I_X) = 4*I_MN9: the quiescent power is set
by the sink alone, which is why the sink's bias accuracy is the power spec's
accuracy.

Slew
----
During a differential step both input pairs steer the same way, so one folding
node receives 2*I_T and the other nothing. The CMFB does not move: its two
sense pairs steer in opposite directions, so the current into V_CMFB is
I_SINK/2 + I_SINK/2 before the edge and 0 + I_SINK during it -- the same. So
MP5 and MP6 hold I_X, the rising output gets I_X and the falling one
I_SINK - I_X = I_T, and the differential rate is their sum:

    SR_diff = (I_T + I_X) / C = I_MN9 / C

dido_fdda_SLEW wires V_PN straight to OUTP and V_NN to OUTN with no inductor,
so MP2's and MP4's gate capacitance is part of the load there and nowhere else;
AC and NOISE hold those gates at AC ground through a 4 GF capacitor.

Approximations
--------------
* The output resistance of each branch is the textbook cascode expression. The
  folding node is loaded by the sink conductance and by both input devices
  that drain into it; both tail nodes are differential virtual grounds.
* vout_cm_v is predicted as V_CM and vout_diff_v as zero.
* cmrr_db and psrr_db are not predicted: for a matched fully differential stage
  the classical expressions divide by a differential-to-common-mode conversion
  that is zero by symmetry, so the testbenches report the simulator's own
  floor and the topology's config marks both as skipped.
* The slew load uses the input device's small-signal Cgg. During a real edge
  the conducting device is driven hard and its gate capacitance is larger, so
  the slew rate is expected to read a little high.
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
V_A = 1.40         # cascode node. VDD - V_A is BOTH MP7's VSB (the tables stop
                   # at 0.4 V) and MP5's drain headroom, so 1.40 is at once the
                   # lowest the sweep allows and the most headroom the upper
                   # current source can be given. Nothing to trade, so it is a
                   # constant rather than a variable.
SAT_MARGIN = 0.05  # volts beyond 2/(gm/ID) demanded of every device, as a
                   # cheap pre-filter before the table-based test below
SAT_DROP_MAX = 0.10   # a current source whose ID/W falls by more than this
                      # when its drain drops 50 mV at fixed Vgs is not a device
                      # whose current these tables can predict
SAT_PROBE_DV = 0.05   # the drain step that test uses
VSB_MAX = 0.40     # the tables stop here; past it we would be extrapolating
MIN_W = 0.42       # the drawn-width window the PDK model cards are binned
MAX_W = 1010.0     # over; outside it ngspice finds no model at all

I_T_MIN = 1e-6
I_T_MAX = 30e-6
K_MIN = 0.8        # I_X / I_T. The floor is what makes the branch current
K_MAX = 3.0        # stop being a small difference of two large currents.
V_B_MIN = 0.28     # folding node. The ceiling is the VSB the tables were swept
V_B_MAX = 0.40     # over, since V_B is MN3's and the sense pair's VSB.

#: the lengths the tables actually carry -- do not interpolate between them
L_GRID = [0.15, 0.16, 0.17, 0.18, 0.19, 0.20, 0.30, 0.40,
          0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 2.00, 3.00]

# which table each device group is in
TABLE = {1: PCH, 2: PCH, 3: PCH, 4: NCH, 5: NCH, 6: PCH, 7: NCH, 8: PCH}

#: the groups that are current sources -- the ones whose absolute current is a
#: specification (power, slew) rather than a ratio, and so the ones the
#: table-based saturation test is applied to
SOURCE_GROUPS = (2, 5, 6)


VARIABLES = [
    {"name": "gm_ID_1", "kind": "continuous", "low": 12.0, "high": 20.0,
     "units": "S/A", "about": "input pairs MP1..MP4"},
    {"name": "gm_ID_2", "kind": "continuous", "low": 7.0, "high": 12.0,
     "units": "S/A", "about": "CMFB-controlled sources MP5/MP6 (and MP13, "
                              "which mirrors them)"},
    {"name": "gm_ID_3", "kind": "continuous", "low": 7.0, "high": 18.0,
     "units": "S/A", "about": "PMOS cascodes MP7/MP8"},
    {"name": "gm_ID_4", "kind": "continuous", "low": 7.0, "high": 18.0,
     "units": "S/A", "about": "NMOS cascodes MN3/MN4"},
    {"name": "gm_ID_5", "kind": "continuous", "low": 8.0, "high": 16.0,
     "units": "S/A", "about": "NMOS sinks MN7..MN10. Their current is the "
                              "whole supply current, so the upper end is there "
                              "to let a design buy saturation margin with "
                              "inversion level instead of with node voltage."},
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
    {"name": "V_B", "kind": "continuous", "low": V_B_MIN, "high": V_B_MAX,
     "units": "V", "about": "the folding node FOLD_N/FOLD_P. It is the drain "
                            "headroom of MN7..MN10, whose current is the entire "
                            "supply current; it is also MN3's and the CMFB "
                            "sense pair's VSB, which caps it at the 0.4 V the "
                            "tables were swept over, and it fixes the sense "
                            "pair's Vgs at VCM - V_B, so raising it widens "
                            "group 7 and costs area."},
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
    V_B = float(params.get("V_B", 0.32))
    if not (I_T > 0.0 and k > 0.0):
        return _no("the tail current or the branch ratio is not positive")
    if not 0.0 < V_B <= VSB_MAX:
        return _no(f"the folding node is at {V_B:.3f} V, which is either "
                   f"non-physical or past the {VSB_MAX} V VSB sweep")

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

    # -- can the tables actually predict the current sources? -------------
    # The power spec is 4*I_SINK*VDD and the slew spec is I_SINK/C, so the
    # absolute current of groups 2, 5 and 6 is what those two specs are. Their
    # drains are held by other devices, not by ideal sources, so ask the table
    # how far the current moves if the drain is 50 mV off.
    drop = {}
    for n in SOURCE_GROUPS:
        value = _drain_sensitivity(TABLE[n], at[n])
        if value is None:
            return _no(f"group {n} falls off the table when its drain is "
                       f"probed {SAT_PROBE_DV * 1e3:.0f} mV lower")
        drop[n] = value
        if value > SAT_DROP_MAX:
            return _no(f"group {n} loses {value * 100:.0f} % of its current "
                       f"for {SAT_PROBE_DV * 1e3:.0f} mV at the drain -- it is "
                       f"too close to triode for its current to be predicted")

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
        # sources are V_B off their bulks. Dropped if the table lacks it.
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
    g_casc = gds[2]                       # what holds CASC_N, i.e. MP5's gds
    noise = _noise(at, gm, gmb, gds, g_fold, g_casc)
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
            "V_B": V_B, "V_C": V_C, "V_CMFB": V_CMFB,
            "I_X": I_X, "I_sink": I_SINK,
            "gm_1": gm[1], "rout": rout, "r_up": r_up, "r_dn": r_dn,
            "c_out": c_out, "c_slew": c_slew, "cgg_in": cgg_1,
            "gm_ID_7": gm_id[7], "gm_ID_8": gm_id[8],
            "W_mirror_ratio": W[8] / W[2],
            "p2_mhz": p2_rad / 2.0 / math.pi / 1e6,
            "p3_mhz": p3_rad / 2.0 / math.pi / 1e6,
            # how much current each source loses for 50 mV at its drain: the
            # measure the power and slew errors turned out to be about
            "drain_drop_2": drop[2], "drain_drop_5": drop[5],
            "drain_drop_6": drop[6],
            # the two folding/cascode current dividers the noise model uses
            "fold_transfer": (gm[4] + gmb[4] + gds[4])
                             / (g_fold + gm[4] + gmb[4] + gds[4]),
            "casc_transfer": (gm[3] + gmb[3] + gds[3])
                             / (g_casc + gm[3] + gmb[3] + gds[3]),
        },
    }


# ----------------------------------------------------------------------
def _drain_sensitivity(table, point):
    """Fractional loss of ID/W when the drain drops SAT_PROBE_DV at fixed Vgs.

    A current source in this circuit does not have its drain held by an ideal
    voltage: MN9's drain is the folding node, which MN3 places, and MP5's drain
    is the cascode node, which MP7 places. So the question that matters is not
    "is VDS above some formula for Vdsat" but "how much current does this
    device lose if its drain ends up a little lower than planned". The table
    can answer that directly, and it is the same question the power and slew
    errors of attempt 2 were asking.

    Returns the fraction lost, or None if either lookup falls off the table.
    """
    vgs = _f(table.lookupVGS(**point))
    if vgs is None or vgs <= 0.0:
        return None
    low = {k: v for k, v in point.items() if k != "GM_ID"}
    low["VGS"] = vgs
    high = dict(low)
    low["VDS"] = point["VDS"] - SAT_PROBE_DV
    if low["VDS"] <= 0.0:
        return 1.0
    j_high = _q(table, "ID_W", **high)
    j_low = _q(table, "ID_W", **low)
    if j_high is None or j_low is None or j_high <= 0.0:
        return None
    return max(0.0, (j_high - j_low) / j_high)


def _noise(at, gm, gmb, gds, g_fold, g_casc):
    """Input-referred differential voltage noise at FSPOT, in V/sqrt(Hz).

    Only ten devices reach v(OUTP,OUTN) differentially. The tail sources split
    their noise equally between the two folding nodes; the CMFB sense pairs,
    their tails, MP13 and the MP9/MP10 diodes all land on V_CMFB, which drives
    MP5 and MP6 identically. All of that is common mode in a matched circuit
    and is rejected by the measurement. What is left is the four input devices,
    the two sinks, the two CMFB-controlled sources and the two cascodes.

    Two current dividers, both from KCL at the degenerated node:

      * a noise current injected INTO the folding node (a sink, an input
        device) reaches the output through MN3 in the ratio
            T_F = G_4 / (g_fold + G_4),      G_4 = gm_4 + gmb_4 + gds_4
        the rest being shunted by the folding node's own conductance;
      * the cascode's OWN noise is degenerated by that same node in the
        complementary ratio 1 - T_F = g_fold / (g_fold + G_4).

    The upper branch is identical with g_casc = gds_2 and G_3.

    An input device's noise is not delivered whole to one node: its source is
    the tail, whose conductance is negligible next to the two devices on it, so
    a noise current i appears as +i/2 at one folding node and -i/2 at the
    other. Differentially those halves add back to i, which is why the four
    input devices enter with weight 1 each, exactly as if they were
    independent per-node sources.

        S_v,in = [ 4*S_1*T_F^2 + 2*S_5*T_F^2 + 2*S_4*(1-T_F)^2
                 + 2*S_2*T_C^2 + 2*S_3*(1-T_C)^2 ] / gm_1^2

    S_n is one device's drain-current noise PSD, thermal plus flicker. SFL is
    the flicker PSD at 1 Hz -- techsweep_*.spice runs `.noise ... lin 1 1 1 1`
    -- so the spot value is SFL/FSPOT, a three-decade extrapolation that
    assumes a 1/f slope of exactly one. See the module docstring.
    """
    g4 = gm[4] + gmb[4] + gds[4]
    g3 = gm[3] + gmb[3] + gds[3]
    if g4 <= 0.0 or g3 <= 0.0:
        return None
    t_fold = g4 / (g_fold + g4)
    t_casc = g3 / (g_casc + g3)

    weights = (
        (1, 4.0, t_fold),              # MP1..MP4, through the folding nodes
        (5, 2.0, t_fold),              # MN9/MN10, the sinks
        (4, 2.0, 1.0 - t_fold),        # MN3/MN4, degenerated by the fold node
        (2, 2.0, t_casc),              # MP5/MP6, the CMFB-controlled sources
        (3, 2.0, 1.0 - t_casc),        # MP7/MP8, degenerated by CASC
    )

    total = 0.0
    for group, count, transfer in weights:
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
        s_id = (sth + sfl / FSPOT) * gm[group]      # one device, A^2/Hz
        total += count * s_id * transfer ** 2 / gm[1] ** 2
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
