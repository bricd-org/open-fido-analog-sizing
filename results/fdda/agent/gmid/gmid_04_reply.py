"""gm/ID sizing for the fdda topology (FDDA + CMFB, folded cascode).

Attempt 4. Attempt 3 produced no feasible point anywhere in its declared
bounds: 200 draws were all rejected. This attempt is a rewrite of the bias
plan, and of two model terms whose evidence turned up while chasing that.


Why attempt 3 had no feasible region
------------------------------------
Three of its choices each cut most of the space away, and together they cut
all of it.

**It solved the tail node with a lookup that does not work.** The tail node
came from ``PCH.lookupVGS(GM_ID=..., VDB=..., VGB=..., L=...)``.  Swept over
the declared box, that bulk-referenced inversion returns garbage for the pfet
over most of the (gm/ID, L) plane -- -2230 V at L = 0.5, gm/ID = 8; +96 V at
L = 0.15, gm/ID = 22; a sign change between two adjacent lengths.  Anything
downstream of it is arbitrary.

**Its input-pair range was in the wrong place, and gm/ID is the wrong knob
for that pair anyway.**  MP1's gate sits at VCM and its bulk at VDD, so the
supply alone fixes its Vsg once the tail node is chosen: Vsg = VDD - VCM - h_T
and VSB = h_T, where h_T is what the tail source MP11 keeps for itself out of
VDD - VCM = 0.9 V.  Choosing gm/ID instead leaves Vsg to the table, and the
pfet's Vsg does not fall below 0.7 V until gm/ID is past about 16:

    L      gm/ID 10   12    14    16    18    20     (Vsg, V, solved)
    0.20     0.98   0.92  0.87  0.75  0.57  0.53
    0.30     1.08   1.02  0.97  0.89  0.75  0.71
    1.00     1.17   1.13  1.08  1.03  0.87  0.82

Below gm/ID = 16, most of the box attempt 3 declared, the tail source is
handed a negative headroom and the point is dead.  **h_T is the variable
here**, its inversion level is the consequence, and every draw leaves MP11
somewhere to stand.  It also removes the fixed point: both the input pair's
operating point and the tail source's are known the moment h_T is picked.
The reference design runs h_T = 0.18 V, which puts its input pair at
gm/ID = 19.3 -- weak inversion, as this topology requires -- and that is
exactly where SPICE puts TAIL_P.

**Its saturation rule was stricter than the circuit it describes.**
``VDS >= 2/(gm/ID) + 50 mV`` is a square-law rule, wrong in weak inversion,
and it excludes the reference design's own tail source (0.18 V of headroom at
gm/ID = 11).  Saturation is now decided the way attempt 3's own diagnosis
suggested -- by asking the table how much current the device loses if its
drain lands 50 mV low -- but with a threshold (20 %) that admits the reference
design rather than one that excludes it.  Every device is *sized* at its true
VDS anyway, so a device near the edge is still sized correctly; the test is
about how predictable it is, not about whether it conducts.

Two more changes of the same kind:

* **k = I_X / I_T had a floor of 0.8.**  The reference design runs k = 0.24
  (I_T = 4.5 uA, I_X = 1.0 uA).  A high k is the expensive way to build this
  circuit: it spends supply current on the output branch, where a small
  current is what buys the output resistance the 72 dB spec needs.  The floor
  is now 0.15.
* **The CMFB tail node was pinned to the folding node.**  It is not a free
  node: MN2's gate is the internal V_CM reference, so CM_TL sits at
  V_CM - Vgs(sense pair), and pinning it at V_B forced Vgs = 0.58, deep
  subthreshold, which is what made attempt 2's sense pairs 150 .. 470 um wide
  and would push them past the 1010 um bin limit for any V_B above ~0.35.  The
  node is now placed directly (`m_C`) and the pair's inversion level follows
  from it.


The circuit, as read off the netlist
------------------------------------
* MP11/MP12 are the two tail sources, drains TAIL_P / TAIL_N, gate V_B1.
* MP1..MP4 are the two input pairs: MP1/MP2 on TAIL_P, MP3/MP4 on TAIL_N.
  MP1 and MP4 drain into FOLD_N, MP2 and MP3 into FOLD_P, so each folding node
  collects I_T from the two pairs together.
* MN9/MN10 sink the folding nodes to VSS, gate V_B2.
* MN3/MN4 cascode the folding nodes up to V_ON / V_OP, gate V_B3.
* MP5/MP6 are the CMFB-controlled sources into CASC_N / CASC_P; MP7/MP8
  cascode them down to the outputs, gate V_B4.
* MN1/MN2 and MN6/MN5 are the two CMFB sense pairs, on tails MN7/MN8 -- the
  same device as MN9/MN10, same gate.  MN1 and MN6 watch V_OP and V_ON, MN2
  and MN5 watch V_CM, and the MN2+MN5 drains land on V_CMFB against MP13's
  diode.  MP9/MP10 are the matching diodes on the other side, each carrying
  half of MP13's current, which is why the map draws them at half its width.
  That half width is what makes the loop settle with the sense pairs split
  50/50, i.e. with the output common mode at V_CM.

Node voltages, and where they come from
---------------------------------------
    V_A  = 1.40 V   cascode node CASC_N / CASC_P.  VDD - V_A is both MP7's VSB
                    (the tables stop sweeping VSB at 0.4 V) and MP5's drain
                    headroom, so 1.40 is at once the lowest the sweep allows
                    and the most headroom the upper source can be given.
                    SPICE puts CASC at 1.414 V at attempt 2's probe 3, so
                    there is nothing here to trade and it stays a constant.
    V_B             folding node = Vdsat(sink) + m_B.  Placed as a margin over
                    the sink's own saturation so that every draw satisfies the
                    sink's headroom by construction; m_B is the variable.  V_B
                    is also MN3's VSB, which is why the margin is capped so
                    that V_B stays inside the 0.4 V VSB sweep.
    V_CMTL          CMFB tail node = Vdsat(sink) + m_C, placed the same way.
                    The sense pair's Vgs is then V_CM - V_CMTL, and its
                    inversion level is a consequence, not a choice.
    V_C  = VDD-h_T  tail node.  h_T is the variable; the input pair's Vsg and
                    VSB both follow from it, and so does its gm/ID.
    V_CMFB          = VDD - Vsg(MP5).  MP13 shares MP5's gate and source and so
                    its Vsg, which makes W_8/W_2 a ratio of currents.
    output CM       = V_CM = VCM, which is what balances the input pairs.

Currents
--------
    I_T              tail current, one per input pair
    I_X = k*I_T      output branch current: MP5, MP7, MN3
    I_SINK = I_T+I_X each folding-node sink MN9/MN10
    I_C              what MN7/MN8 deliver at *their* drain voltage V_CMTL.
                     Same device, same gate as MN9, but a different drain, so
                     it is read off the table at V_CMTL rather than assumed
                     equal to I_SINK.  MP13 carries I_C, MP9/MP10 carry I_C/2.

    supply current = 2*I_T + 2*I_X + 2*I_C

    ID_1 = I_T/2   ID_2 = ID_3 = ID_4 = I_X   ID_5 = I_SINK
    ID_6 = I_T     ID_7 = I_C/2               ID_8 = I_C

Slew
----
Both pairs steer the same way, so one folding node receives 2*I_T and the
other nothing.  The starved side's sink pulls I_SINK through its cascode while
the upper source still delivers I_X, so that output falls at (I_SINK - I_X)/C
= I_T/C; the other rises at I_X/C, and the common-mode loop shares the
difference between them.  Differentially,

    SR = (I_T + I_X) / C = I_SINK / C

dido_fdda_SLEW wires V_PN to OUTP and V_NN to OUTN, so an input device's gate
capacitance is part of the load there and nowhere else -- AC and NOISE hold
those gates at AC ground through a 4 GF capacitor.

Flicker noise: the exponent is not 1
------------------------------------
Attempt 2 predicted the input-referred noise 22 .. 45 % low at all three
probes, and attempt 3 flagged the extrapolation of SFL (a *1 Hz* PSD, from a
``.noise ... lin 1 1 1 1`` sweep) out to the 1 kHz spot as the thing to check.
It is the thing.  The sky130 model cards give each flavour its own flicker
exponent:

    sky130_fd_pr__nfet_01v8       ef = 0.84
    sky130_fd_pr__pfet_01v8       ef = 1
    sky130_fd_pr__nfet_01v8_lvt   ef = 1.2

so the spot value is SFL*gm / f**ef, not SFL*gm / f.  Two independent checks:
lookup_tables/sky130_lookup/noisetest_nfet_01v8_lvt.raw is a decade sweep of
that last device and its flicker amplitude falls at exactly f**-0.6, i.e. a
PSD at f**-1.2, matching its card; and results/fdda/dido_fdda_NOISE.raw (this
circuit, attempt 2 probe 3) falls at f**-0.425 in amplitude, a PSD slope of
-0.85, which is the nfet exponent because the nfet sinks dominate.  At 1 kHz
the correction is 1000**0.16 = 3.0x in power for every nfet.

Applied to the reference design -- whose drawn sizes measure 777 nV/rtHz --
the model gives 740 nV/rtHz, where the 1/f assumption gave 432.

The absolute currents, and the width the tables were swept at
-------------------------------------------------------------
Attempt 2's other one-sided error was in the currents: power +14.6 %, +0.8 %,
+18.2 % and slew +23.0 %, +1.9 %, +30.2 % -- one fault seen twice, since both
are proportional to the sink current.  It is not the bias plan.  Simulating
this attempt's own probe 3 and reading the operating point back gives

    node      TAIL 1.522   FOLD 0.183   CM_TL 0.250   CASC 1.412   V_CMFB 0.938
    placed    TAIL 1.523   FOLD 0.188   CM_TL 0.258   CASC 1.400   V_CMFB 0.955

-- every internal node within about 10 mV of where it was put.  The sink
simply delivers a different current from the one the table quotes, and the
variable it depends on is the drawn width; the table above MIN_W_SOURCE is
that measurement.  At probe 1, whose sink came out 0.54 um wide, the
simulated supply current was 63 % of the predicted one; at probe 2, whose sink
is 3.8 um, it was within 1 %.  So the rule is a width floor on the devices
whose current is a specification, not a correction factor on the current.

Approximations
--------------
* The output resistance of each branch is the textbook cascode expression; the
  folding node is loaded by the sink and by both input devices draining into
  it, and both tail nodes are differential virtual grounds.
* vout_cm_v is predicted as V_CM and vout_diff_v as zero.  Measured output
  common modes run 3 .. 50 mV above V_CM, because MP9/MP10 at half width do
  not bin identically to MP13.
* cmrr_db and psrr_db are not predicted: for a matched fully differential
  stage the classical expressions divide by a conversion that is zero by
  symmetry, so the benches report the simulator's own floor.  The circuit's
  config marks both skipped.
* **The slew rate is predicted at the operating point, and the bench measures
  an average over a swing that leaves it.**  SR = I_SINK/C is the differential
  rate while both branches carry what they were biased to.  The bench steps
  the input from one rail to the other, so the outputs start at one clipping
  limit and end at the other and are never at the quiescent point during the
  transition; it then takes the average slope over the middle 80 %.  How much
  that costs depends on the design.  At the reference design, whose branch
  current is a quarter of its tail current, it costs 17 %.  At probe 3 of this
  attempt, where I_X is twice I_T, the simulated branch currents at mid-swing
  are 16 uA falling (against I_T = 23 uA, the folding node having collapsed
  onto the sink's saturation voltage) and 25 uA rising (against I_X = 60 uA,
  the upper branch having run out of compliance at V_A - Vdsat) -- a factor of
  two, and the prediction reads that much high.  Modelling it needs a
  large-signal model of both branches against the output swing, which the
  tables cannot give; `extras` reports the upper branch's compliance ceiling
  so the disagreement can be read against it.  No factor is applied, since a
  constant that fixed probe 3 would wreck the reference design.
"""

from __future__ import annotations

import math

from pygmid import Lookup as lk

NCH = lk(r"C:\Users\acham\Documents\Open_Source_IC\PROJECTS\llm-analog-sizing\lookup_tables\sky130_lookup\nfet_01v8.mat")
PCH = lk(r"C:\Users\acham\Documents\Open_Source_IC\PROJECTS\llm-analog-sizing\lookup_tables\sky130_lookup\pfet_01v8.mat")

# -- operating conditions, from the circuit's config.yaml ----------------
VDD = 1.8          # supply
VCM = 0.9          # input common mode, and the output common-mode target
CL = 2e-12         # load on EACH output
FSPOT = 1e3        # the frequency the noise spec is quoted at

# -- the PDK's own flicker exponents, read off the model cards -----------
#: S_fl(f) = SFL_GM * gm / f**EF.  `ef` in
#: libs.tech/combined/continuous/models_fet/sky130_fd_pr__{n,p}fet_01v8.spice.
EF_N = 0.84
EF_P = 1.00

#: Gate oxide capacitance per square micron, from the same cards:
#: epsrox = 3.9, toxe = 4.23 nm for the pfet the input pair is made of.
COX_P = 3.9 * 8.8541878e-12 / 4.23e-9 * 1e-12    # F per um^2

# -- design choices ------------------------------------------------------
V_A = 1.40         # cascode node CASC_N/CASC_P; see the docstring
VSB_MAX = 0.40     # the tables stop sweeping VSB here
MIN_W = 0.42       # the drawn-width window the PDK model cards are binned
MAX_W = 1010.0     # over; outside it ngspice finds no model at all

#: The tables carry ONE width, 5 um at nf = 1, and sky130's cards are binned
#: in W on top of a real narrow-width effect, so ID/W is not the width
#: invariant the method assumes it is. Measured against the tables' own value
#: at W = 5 um, at Vgs = 0.8, Vds = 0.3:
#:
#:   W/um    0.42  0.7  1.0  1.5  2.5  3.5  5   8    15   50   200
#:   L=0.15  0.58 0.64 0.63 0.78 0.90 0.97 1  1.17 1.17 1.18 1.18
#:   L=0.20  0.99 0.93 0.70 0.81 0.87 0.94 1  1.03 1.04 1.04 1.05
#:   L=0.40  0.98 0.87 0.80 0.85 0.89 0.94 1  1.04 1.05 1.06 1.06
#:   L=1.00  0.96 0.86 0.86 0.92 0.96 0.99 1  1.06 1.07 1.07 1.08
#:   L=3.00  0.83 0.81 0.82 0.87 0.92 0.95 1  1.04 1.04 1.05 1.05
#:
#: Above 2.5 um the tables are within about 10 % everywhere; below it they run
#: 20 .. 40 % high, and not monotonically, because the bins step. A device
#: whose ABSOLUTE current is a specification -- the sinks, the tail sources,
#: the CMFB mirror -- drawn narrower than this is being extrapolated off the
#: single width the tables were swept at, exactly as a VSB past 0.4 V would
#: be. That is infeasibility, not something to correct with a factor.
MIN_W_SOURCE = 2.5
#: the groups that rule applies to: every device whose own current density
#: sets a current the specifications are written against. The rest take their
#: current from one of these, so a width error there shifts their gm/ID a
#: little (3 % at W = 0.54 um) instead of moving a current.
SOURCE_GROUPS = (2, 5, 6, 8)

#: In weak inversion a device saturates a few kT/q above its source, not at
#: 2/(gm/ID) -- which would claim 0.08 V at gm/ID = 25 and 0.33 V at 6.  The
#: floor keeps the estimate physical at the weak end; the table-based test
#: below is what actually decides.
VDSAT_FLOOR = 0.10
SAT_PROBE_DV = 0.05   # the drain step the saturation test uses
SAT_DROP_MAX = 0.20   # a source that loses more than this much current for
                      # that step is not one these tables can predict.  The
                      # reference design's own tail source loses 8 %.

I_T_MIN = 0.5e-6
I_T_MAX = 30e-6

#: the lengths the tables actually carry -- do not interpolate between them
L_GRID = [0.15, 0.16, 0.17, 0.18, 0.19, 0.20, 0.30, 0.40,
          0.50, 0.60, 0.70, 0.80, 0.90, 1.00, 2.00, 3.00]

# which table each device group is in
TABLE = {1: PCH, 2: PCH, 3: PCH, 4: NCH, 5: NCH, 6: PCH, 7: NCH, 8: PCH}
EF = {1: EF_P, 2: EF_P, 3: EF_P, 4: EF_N, 5: EF_N, 6: EF_P, 7: EF_N, 8: EF_P}


VARIABLES = [
    {"name": "h_T", "kind": "continuous", "low": 0.12, "high": 0.40,
     "units": "V", "about": "the headroom left to the tail source MP11, and "
                            "with it the input pair's operating point. The "
                            "pair's gate is at VCM and its source is the tail "
                            "node, so Vsg = VDD - VCM - h_T and VSB = h_T: "
                            "one number fixes both, and the pair's gm/ID "
                            "follows from it and L_1 rather than being chosen. "
                            "The ceiling is the 0.4 V the tables sweep VSB "
                            "over; the reference design runs 0.18."},
    {"name": "gm_ID_2", "kind": "continuous", "low": 6.0, "high": 16.0,
     "units": "S/A", "about": "CMFB-controlled sources MP5/MP6, and MP13, "
                              "which shares their gate and source"},
    {"name": "gm_ID_3", "kind": "continuous", "low": 6.0, "high": 20.0,
     "units": "S/A", "about": "PMOS cascodes MP7/MP8"},
    {"name": "gm_ID_4", "kind": "continuous", "low": 6.0, "high": 20.0,
     "units": "S/A", "about": "NMOS cascodes MN3/MN4"},
    {"name": "gm_ID_5", "kind": "continuous", "low": 8.0, "high": 20.0,
     "units": "S/A", "about": "NMOS sinks MN7..MN10. Their current is the "
                              "whole supply current, and their saturation "
                              "voltage places both internal low nodes."},
    {"name": "gm_ID_6", "kind": "continuous", "low": 6.0, "high": 18.0,
     "units": "S/A", "about": "tail sources MP11/MP12"},
    {"name": "L_1", "kind": "discrete", "values": L_GRID, "units": "um",
     "about": "input pair length"},
    {"name": "L_2", "kind": "discrete", "values": L_GRID, "units": "um",
     "about": "CMFB source length; MP13 takes the same, so the mirror is made "
              "of devices with one channel length"},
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
    {"name": "k_I", "kind": "continuous", "low": 0.15, "high": 2.5,
     "units": "1", "about": "I_X / I_T -- the output branch current as a "
                            "fraction of the tail current. Small k is how this "
                            "topology buys output resistance; the reference "
                            "design runs 0.24."},
    {"name": "m_B", "kind": "continuous", "low": 0.02, "high": 0.20,
     "units": "V", "about": "how far the folding node sits above the sink's "
                            "own saturation voltage. V_B = Vdsat_5 + m_B, so "
                            "the sink always has headroom; more of it costs "
                            "the cascode MN3 its own. The reference design "
                            "runs 0.17."},
    {"name": "m_C", "kind": "continuous", "low": 0.02, "high": 0.20,
     "units": "V", "about": "the same margin for the CMFB tail node. It fixes "
                            "the sense pair's Vgs at V_CM - V_CMTL, hence its "
                            "inversion level and its width."},
]


def feasible_region(specs, conditions):
    """Bounds that follow arithmetically from the specifications.

    The supply current is 2*(I_T + I_X + I_C) and I_C is at most about I_SINK,
    so the power budget caps I_T; the slew rate is (1+k)*I_T/C, so it puts a
    floor under it. Each uses the k that makes it a necessary condition rather
    than a guess at the operating point.
    """
    try:
        out = {}
        specs = specs or {}
        conditions = conditions or {}
        vdd = _number(conditions.get("VDD_V"), VDD)
        c_load = _number(conditions.get("CL_F"), CL)
        k_lo, k_hi = _bounds_of("k_I")

        low, high = I_T_MIN, I_T_MAX
        power = (specs.get("power_uw") or {}).get("max")
        if power:
            high = min(high, float(power) * 1e-6 / (4.0 * vdd * (1.0 + k_lo)))
        slew = (specs.get("sr_v_per_us") or {}).get("min")
        if slew:
            low = max(low, float(slew) * 1e6 * c_load / (1.0 + k_hi))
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
    gm_id = {n: float(params[f"gm_ID_{n}"]) for n in range(2, 7)}
    L = {n: float(params[f"L_{n}"]) for n in range(1, 8)}
    I_T = float(params["I_T"])
    k = float(params["k_I"])
    h_T = float(params["h_T"])
    m_B = float(params["m_B"])
    m_C = float(params["m_C"])
    if not (I_T > 0.0 and k > 0.0):
        return _no("the tail current or the branch ratio is not positive")

    I_X = k * I_T                 # MP5, MP7, MN3
    I_SINK = I_T + I_X            # MN9/MN10

    # -- the two low nodes, placed over the sink's own saturation voltage --
    v_dsat5 = max(2.0 / gm_id[5], VDSAT_FLOOR)
    V_B = v_dsat5 + m_B           # folding node, and MN3's VSB
    V_CMTL = v_dsat5 + m_C        # CMFB tail node, and the sense pair's VSB
    for name, value in (("the folding node", V_B),
                        ("the CMFB tail node", V_CMTL)):
        if value > VSB_MAX:
            return _no(f"{name} would sit at {value:.3f} V, past the "
                       f"{VSB_MAX} V the tables sweep VSB over")

    # -- the tail node, which is what h_T names -----------------------------
    # MP1's gate is at VCM and its bulk at VDD, so choosing how much drain
    # voltage the tail source keeps fixes the input pair's Vsg and its VSB at
    # once, with no fixed point to solve and no bulk-referenced lookup.
    if not 0.0 < h_T <= VSB_MAX:
        return _no(f"the tail source headroom of {h_T:.3f} V is either "
                   f"non-physical or past the {VSB_MAX} V VSB sweep")
    V_C = VDD - h_T                 # tail node
    vsg_1 = V_C - VCM               # input pair Vsg
    vds_6 = h_T                     # tail source VDS
    if vsg_1 <= 0.05:
        return _no(f"the input pair would need Vsg = {vsg_1:.3f} V")

    # -- the CMFB mirror: MP13 and MP5 share a gate and a source -----------
    vsg_2 = _vgs(PCH, GM_ID=gm_id[2], VDS=VDD - V_A, VSB=0.0, L=L[2])
    if vsg_2 is None:
        return _no("the CMFB source has no operating point at this gm/ID")
    V_CMFB = VDD - vsg_2
    if not 0.0 < V_CMFB < VDD:
        return _no(f"V_CMFB lands at {V_CMFB:.3f} V, outside the rails")
    L[8] = L[2]

    # -- the sense pair's Vgs is what the CMFB tail node leaves it ---------
    vgs_7 = VCM - V_CMTL
    vds_7 = V_CMFB - V_CMTL
    if vds_7 < 0.1:
        return _no(f"the CMFB sense pair has only {vds_7:.3f} V across it")

    vds = {1: V_C - V_B, 2: VDD - V_A, 3: V_A - VCM, 4: VCM - V_B,
           5: V_B, 6: vds_6, 7: vds_7, 8: vsg_2}
    vsb = {1: h_T, 2: 0.0, 3: VDD - V_A, 4: V_B,
           5: 0.0, 6: 0.0, 7: V_CMTL, 8: 0.0}
    for n, value in vsb.items():
        if value > VSB_MAX + 1e-9:
            return _no(f"group {n} needs VSB = {value:.2f} V, past the "
                       f"{VSB_MAX} V the tables were swept over")
    for n in (1, 3, 4):
        if vds[n] <= 0.05:
            return _no(f"group {n} has only {vds[n]:.3f} V across it")

    at = {n: {"GM_ID": gm_id[n], "VDS": vds[n], "VSB": vsb[n], "L": L[n]}
          for n in range(2, 7)}
    at[1] = {"VGS": vsg_1, "VDS": vds[1], "VSB": vsb[1], "L": L[1]}
    at[7] = {"VGS": vgs_7, "VDS": vds[7], "VSB": vsb[7], "L": L[7]}
    at[8] = {"VGS": vsg_2, "VDS": vds[8], "VSB": 0.0, "L": L[8]}

    # the input pair's inversion level is a consequence of h_T, not a choice
    ratio = _q(PCH, "GM_ID", **at[1])
    if ratio is None or ratio <= 0.0:
        return _no(f"the input pair has no operating point at Vsg = "
                   f"{vsg_1:.3f} V and L = {L[1]} um")
    gm_id[1] = ratio

    # -- the sink, and what the same device gives the CMFB branch ----------
    # MN7/MN8 are MN9/MN10: same width, same length, same gate. Only their
    # drain is different, so their current is read off the table at V_CMTL
    # rather than assumed equal to I_SINK.
    j5 = _q(NCH, "ID_W", **at[5])
    vgs_5 = _vgs(NCH, **at[5])
    if j5 is None or j5 <= 0.0 or vgs_5 is None:
        return _no("the sink has no operating point at this gm/ID and length")
    W_5 = I_SINK / j5
    j5_cmfb = _q(NCH, "ID_W", VGS=vgs_5, VDS=V_CMTL, VSB=0.0, L=L[5])
    if j5_cmfb is None or j5_cmfb <= 0.0:
        return _no("the CMFB tail falls off the table at its own drain voltage")
    I_C = W_5 * j5_cmfb
    if I_C <= 0.0:
        return _no("the CMFB branch carries no current")

    ID = {1: I_T / 2.0, 2: I_X, 3: I_X, 4: I_X, 5: I_SINK,
          6: I_T, 7: I_C / 2.0, 8: I_C}

    # -- the two groups whose inversion level is a consequence -------------
    for n in (7, 8):
        ratio = _q(TABLE[n], "GM_ID", **at[n])
        if ratio is None or ratio <= 0.0:
            return _no(f"group {n} has no operating point at Vgs = "
                       f"{at[n]['VGS']:.3f} V")
        gm_id[n] = ratio

    # -- can the tables predict the current sources? -----------------------
    # Every absolute current in the circuit comes from one of these three
    # groups, and none of their drains is held by an ideal source. Ask the
    # table what each loses if its drain lands SAT_PROBE_DV low.
    drop = {}
    for n, tag in ((2, "the CMFB source"), (5, "the sink"),
                   (6, "the tail source")):
        value = _drain_sensitivity(TABLE[n], at[n])
        if value is None:
            return _no(f"{tag} falls off the table when its drain is probed "
                       f"{SAT_PROBE_DV * 1e3:.0f} mV lower")
        drop[n] = value
        if value > SAT_DROP_MAX:
            return _no(f"{tag} loses {value * 100:.0f} % of its current for "
                       f"{SAT_PROBE_DV * 1e3:.0f} mV at the drain -- too close "
                       f"to triode for its current to be predicted")
    value = _drain_sensitivity(NCH, {"VGS": vgs_5, "VDS": V_CMTL,
                                     "VSB": 0.0, "L": L[5]})
    if value is None or value > SAT_DROP_MAX:
        return _no("the CMFB tail is too close to triode at "
                   f"{V_CMTL:.3f} V for its current to be predicted")
    drop[7] = value

    # -- widths, transconductances, output conductances --------------------
    W, gm, gds, gmb = {5: W_5}, {}, {}, {}
    for n in range(1, 9):
        if n != 5:
            jd = _q(TABLE[n], "ID_W", **at[n])
            if jd is None or jd <= 0.0:
                return _no(f"no current density for group {n}")
            W[n] = ID[n] / jd
        # MP9/MP10 are drawn at half of W_8, so W_8's floor is twice everyone
        # else's -- the drawn device is what has to be inside the window.
        floor = MIN_W_SOURCE if n in SOURCE_GROUPS else MIN_W
        if n == 8:
            floor *= 2.0
        if W[n] < floor:
            return _no(
                f"W_{n} would be {W[n]:.4g} um, under {floor} um -- "
                + ("narrower than the models are binned for"
                   if floor <= MIN_W else
                   "too far from the one width the tables were swept at for "
                   "a device whose current is a specification"))
        if W[n] > MAX_W:
            return _no(f"W_{n} would be {W[n]:.4g} um, above the {MAX_W} um "
                       f"the models are binned over")
        gm[n] = gm_id[n] * ID[n]

        gain_i = _q(TABLE[n], "GM_GDS", **at[n])
        if gain_i is None or gain_i <= 0.0:
            return _no(f"no intrinsic gain for group {n}")
        gds[n] = gm[n] / gain_i
        share = _q(TABLE[n], "GMB_GM", **at[n])
        gmb[n] = gm[n] * share if (share is not None and share > 0.0) else 0.0

    def cap(kind, n):
        ratio = _q(TABLE[n], f"GM_{kind}", **at[n])
        return None if ratio is None or ratio <= 0.0 else gm[n] / ratio

    cdd_1, cdd_2, cdd_3 = cap("CDD", 1), cap("CDD", 2), cap("CDD", 3)
    cdd_4, cdd_5 = cap("CDD", 4), cap("CDD", 5)
    css_3, css_4 = cap("CSS", 3), cap("CSS", 4)
    cgg_1, cgg_7 = cap("CGG", 1), cap("CGG", 7)
    if None in (cdd_1, cdd_2, cdd_3, cdd_4, cdd_5, css_3, css_4, cgg_1, cgg_7):
        return _no("a capacitance lookup fell off the table")

    # -- DC gain -----------------------------------------------------------
    r_up = 1.0 / gds[3] + 1.0 / gds[2] + (gm[3] + gmb[3]) / gds[3] / gds[2]
    g_fold = gds[5] + 2.0 * gds[1]        # sink, and both input devices
    r_fold = 1.0 / g_fold
    r_dn = 1.0 / gds[4] + r_fold + (gm[4] + gmb[4]) / gds[4] * r_fold
    rout = r_up * r_dn / (r_up + r_dn)
    gain = gm[1] * rout
    if gain <= 1.0:
        return _no("the stage has no gain at this design point")

    # -- bandwidth and phase margin -----------------------------------------
    c_out = CL + cdd_3 + cdd_4 + cgg_7
    gbw_rad = gm[1] / c_out

    c_fold = css_4 + cdd_5 + 2.0 * cdd_1
    p2_rad = (gm[4] + gmb[4] + g_fold) / c_fold
    c_casc = css_3 + cdd_2
    p3_rad = (gm[3] + gmb[3] + gds[2]) / c_casc
    pm = (90.0
          - math.degrees(math.atan(gbw_rad / p2_rad))
          - math.degrees(math.atan(gbw_rad / p3_rad)))

    # -- slew, power --------------------------------------------------------
    # SLEW ties V_PN to OUTP, so one input device's gate is part of that load
    # and of no other bench's. That gate is driven from cut-off to full
    # conduction during the edge, so the capacitance it presents is its oxide
    # capacitance, not the small-signal Cgg of a device sitting in weak
    # inversion -- which at the reference design is 0.3 pF against 0.7 pF of
    # oxide.
    c_slew = c_out + max(cgg_1, W[1] * L[1] * COX_P)
    sr = I_SINK / c_slew
    power = 2.0 * (I_T + I_X + I_C) * VDD

    # -- input-referred noise at FSPOT --------------------------------------
    noise = _noise(at, gm, gmb, gds, g_fold, gds[2])
    if noise is None:
        return _no("a noise lookup fell off the table")

    # -- the bias the internal sources must supply ---------------------------
    vgs = {5: vgs_5, 6: _vgs(PCH, **at[6])}
    for n in (3, 4):
        vgs[n] = _vgs(TABLE[n], **at[n])
    if any(v is None or v <= 0.0 for v in vgs.values()):
        return _no("a bias lookup has no Vgs at its operating point")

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
            "V_B": V_B, "V_CMTL": V_CMTL, "V_C": V_C, "V_CMFB": V_CMFB,
            "vdsat_sink": v_dsat5,
            "I_X": I_X, "I_sink": I_SINK, "I_cmfb": I_C,
            "cmfb_current_ratio": I_C / I_SINK,
            "gm_1": gm[1], "rout": rout, "r_up": r_up, "r_dn": r_dn,
            "c_out": c_out, "c_slew": c_slew,
            "gm_ID_7": gm_id[7], "gm_ID_8": gm_id[8],
            "W_mirror_ratio": W[8] / W[2],
            "p2_mhz": p2_rad / 2.0 / math.pi / 1e6,
            "p3_mhz": p3_rad / 2.0 / math.pi / 1e6,
            "drain_drop_cmfb_source": drop[2], "drain_drop_sink": drop[5],
            "drain_drop_tail": drop[6], "drain_drop_cmfb_tail": drop[7],
            # how far the rising output may go before the upper branch runs
            # out of compliance -- the measure of how optimistic the slew
            # prediction is on this design point
            "vout_ceiling_v": V_A - 2.0 / gm_id[3],
            # the tables are swept at W = 5 um, so the narrowest device is the
            # measure of how far this point is from what they can predict
            "min_width_um": min(W.values()),
        },
    }


# ----------------------------------------------------------------------
def _drain_sensitivity(table, point):
    """Fractional loss of ID/W when the drain drops SAT_PROBE_DV at fixed Vgs.

    None of the current sources here has its drain held by an ideal voltage:
    MN9's drain is the folding node, MP5's is the cascode node, MP11's is the
    tail. So the question is not whether VDS clears some formula for Vdsat but
    how much current the device loses if its drain lands a little low. The
    table answers that directly, and in the same units the error shows up in.

    The point may be given by gm/ID or, for a device whose gate voltage is set
    elsewhere, by VGS.

    Returns the fraction lost, or None if either lookup falls off the table.
    """
    vgs = point.get("VGS") if "VGS" in point else _vgs(table, **point)
    if vgs is None:
        return None
    high = {key: value for key, value in point.items() if key != "GM_ID"}
    high["VGS"] = vgs
    low = dict(high)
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
    MP5 and MP6 identically. All of that is common mode in a matched circuit.
    What is left is the four input devices, the two sinks, the two
    CMFB-controlled sources and the two cascodes.

    Two current dividers, both from KCL at a degenerated node:

      * a noise current injected INTO the folding node (a sink, an input
        device) reaches the output through MN3 in the ratio
            T_F = G_4 / (g_fold + G_4),      G_4 = gm_4 + gmb_4 + gds_4
        the rest being shunted by the folding node's own conductance;
      * the cascode's OWN noise is degenerated by that node in the
        complementary ratio 1 - T_F.

    The upper branch is the same with g_casc = gds_2 and G_3.

    An input device's noise is not delivered whole to one node: its source is
    the tail, whose conductance is negligible next to the two devices on it, so
    a noise current i appears as +i/2 at one folding node and -i/2 at the
    other. Differentially those halves add back to i, which is why the four
    input devices enter with weight 1 each.

        S_v,in = [ 4*S_1*T_F^2 + 2*S_5*T_F^2 + 2*S_4*(1-T_F)^2
                 + 2*S_2*T_C^2 + 2*S_3*(1-T_C)^2 ] / gm_1^2

    S_n is one device's drain-current PSD: STH_GM*gm for thermal, and
    SFL_GM*gm / FSPOT**ef for flicker, where SFL is the 1 Hz PSD the techsweep
    measured and `ef` is the flavour's own exponent from the model card --
    0.84 for the nfet, 1 for the pfet. See the module docstring.
    """
    g4 = gm[4] + gmb[4] + gds[4]
    g3 = gm[3] + gmb[3] + gds[3]
    if g4 <= 0.0 or g3 <= 0.0 or gm[1] <= 0.0:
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
            return None
        sfl = _q(TABLE[group], "SFL_GM", **point)
        if sfl is None or sfl < 0.0:
            return None
        s_id = (sth + sfl / FSPOT ** EF[group]) * gm[group]   # one device
        total += count * s_id * transfer ** 2 / gm[1] ** 2
    return math.sqrt(total) if total > 0.0 else None


def _q(table, name, **point):
    """One lookup, as a finite float, or None if the table had nothing."""
    try:
        return _f(table.lookup(name, **point))
    except Exception:
        return None


def _vgs(table, **point):
    """Vgs at an operating point, as a positive finite float, or None."""
    try:
        value = _f(table.lookupVGS(**point))
    except Exception:
        return None
    return value if value is not None and value > 0.0 else None


def _f(value):
    """A lookup result as a finite float, or None."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return number if math.isfinite(number) else None


def _bounds_of(name):
    for entry in VARIABLES:
        if entry["name"] == name:
            return entry["low"], entry["high"]
    return 0.0, 1.0


def _number(value, default):
    """Accept 2e-12, '2p' or None for a condition."""
    if value is None:
        return default
    try:
        return float(value)
    except (TypeError, ValueError):
        pass
    text = str(value).strip().lower()
    for suffix, scale in (("f", 1e-15), ("p", 1e-12), ("n", 1e-9),
                          ("u", 1e-6), ("m", 1e-3), ("k", 1e3),
                          ("meg", 1e6), ("g", 1e9)):
        if text.endswith(suffix):
            try:
                return float(text[:-len(suffix)]) * scale
            except ValueError:
                break
    return default


def _no(reason):
    return {"feasible": False, "reason": reason}
