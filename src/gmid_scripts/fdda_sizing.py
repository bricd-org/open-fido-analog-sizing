"""gm/ID sizing for the fdda topology (FDDA + CMFB, folded cascode).

Attempt 6. Attempt 5 left one spec outside tolerance -- the DC gain, over-
predicted by +3.29, +2.97 and +5.53 dB, the last of them 1.38x the 4 dB limit.
Attempt 5's own docstring narrowed it to the output resistance and said it could
not find the term. The term is found, and it is not in the output resistance at
all: it is a current divider in the *forward* path that attempt 5 omitted while
its own noise model already used it.


The missing term: the folding node divides the input current
------------------------------------------------------------
Attempt 5 wrote `gain = gm_1 * rout`, i.e. it delivered the whole input-pair
current to the output. The input devices do not drain into the output. They
drain into the folding node, and only the fraction of that current which the
cascode MN3 carries upward reaches the output. Solving the two nodes exactly,
with i_in injected at FOLD_N, r_up the upper branch and G_4 = gm_4+gmb_4+gds_4:

    v_f = (i_in + gds_4 v_o) / (g_fold + G_4)                  [KCL at FOLD_N]
    v_o (gds_4 + 1/r_up) = G_4 v_f                             [KCL at V_ON]

  =>  v_o = T_F * i_in / ( gds_4 (1 - T_F) + 1/r_up ),   T_F = G_4/(g_fold+G_4)

and gds_4 (1 - T_F) is exactly 1/r_dn, attempt 5's cascoded branch resistance:

    1/r_dn = gds_4 g_fold / (g_fold + G_4)
           = 1 / [ 1/gds_4 + r_fold + (gm_4+gmb_4)/gds_4 * r_fold ]

So the branch resistances were right and the forward path was short by T_F:

    gain = gm_1 * T_F * (r_up || r_dn)

The two limits check: g_fold -> 0 gives T_F -> 1 and r_dn -> infinity, so
v_o = i_in r_up, the ideal folded cascode; g_fold -> infinity shunts everything
and gives zero. In a textbook folded cascode T_F is 0.99 and nobody writes it
down, because the sink is a long device and the input pair's drains are stiff.
Here it runs 0.87 .. 0.97, and at the low end it is `2*gds_1` that dominates
`g_fold` -- the input pair sits at L = 0.15 .. 0.20 um with 1.2 V across it, and
at attempt 5's third probe it contributed 15.1 nS of the folding node's 18.2 nS.
`extras` reports `t_fold` and `fold_share_input_pair` so the next comparison can
see both.

The same factor belongs in three other places, and putting it in all four is
what makes the model consistent rather than what makes one number agree:

* **the unity-gain frequency.** Above the dominant pole the output impedance is
  1/(s c_out) but the divider is still resistive (p2 is 300 .. 400 MHz against a
  gbw of 3 .. 16 MHz), so gbw = gm_1 * T_F / c_out.
* **the noise referral.** The input-referred noise divides by the forward
  transfer, which is now gm_1*T_F, not gm_1. The input devices and the sinks
  inject at the folding node and carry T_F themselves, so their terms are
  unchanged -- a good check on the algebra. What rises by 1/T_F^2 is exactly
  what does not pass through the divider: MN3's own noise and the whole upper
  branch.
* **the phase margin**, through gbw_rad.

### Verified against SPICE's own small-signal parameters

An `op` run on each of attempt 5's three probe decks, reading gm, gds, gmbs per
device out of the BSIM4 operating point and putting them through the expression
above:

    probe                    1        2        3
    measured gain        29.45    52.97    45.69   dB
    this expression      28.55    52.69    45.71
    without T_F          30.63    53.48    47.19

With T_F the residual is -0.90, -0.28, +0.02 dB and changes sign; without it,
+1.18, +0.51, +1.50 dB and always positive. The topology model is therefore
settled, and everything left is the accuracy of the lookup tables themselves.


### This script, simulated

The three probe points this script's own declared bounds produce, put through
every testbench (predicted / simulated):

    spec                probe 1            probe 2            probe 3
    gain_db          51.27 / 49.67      48.51 / 48.07      51.91 / 49.51
                        +1.60 dB           +0.44 dB           +2.40 dB
    gbw_mhz           7.78 / 8.08       16.75 / 13.74      10.42 / 8.64
                          -3.7 %            +21.9 %            +20.6 %
    pm_deg           88.35 / 89.44      83.98 / 83.15      81.93 / 81.75
                        -1.09 deg          +0.83 deg          +0.19 deg
    sr_v_per_us      11.29 / 13.46      19.54 / 17.70      10.43 / 11.70
                         -16.1 %            +10.4 %            -10.9 %
    power_uw        265.7 / 283.1      674.5 / 712.3      419.7 / 442.2
                          -6.1 %             -5.3 %             -5.1 %
    vnoise_nv_rthz  1066 / 1174         565 / 731         1084 / 1429
                          -9.2 %            -22.7 %            -24.1 %
    vout_cm_v        0.900 / 0.890      0.900 / 0.886      0.900 / 0.877
                          +1.2 %             +1.6 %             +2.7 %

Worst disagreement per spec, in units of its tolerance: gbw 0.73x, noise 0.80x,
gain 0.60x, slew 0.54x, power 0.20x, phase 0.09x.


What is left, and why it is a width bin
---------------------------------------
Feeding the expression the *tables'* parameters instead of SPICE's leaves
+2.22, +2.25 and +4.31 dB -- probe 3 still marginally out. Looking each device
up at the operating point SPICE actually gave it, gm/gds agrees within 12 %
everywhere except one device: probe 3's MN3, W = 1.39 um, where the table says
75 and SPICE says 51.

That device is narrow, and sky130's model cards are **binned in W**. From
`models_fet/sky130_fd_pr__nfet_01v8.spice` the edges are

    0.42  0.55  1.0  3.0  5.0  7.0  1010   um

and the lookup tables were swept at **W = 5 um**, which selects the
`wmin=5e-6 wmax=7e-6` bin. Sweeping W in ngspice at MN3's own probe-3 bias
(VGS 0.971, VDS 0.629, VSB 0.271, L = 1 um) and reading gm/gds:

    W/um     0.42  0.81  1.14  1.39  2.0   2.5   3.5   5.0   8.0   15    50
    gm/gds   42.1  50.7  51.4  50.7  49.7  49.2  55.1  74.6  72.7  72.6  72.5

The step is a bin edge, not a trend: everything from 0.81 to 2.5 um reads ~50,
the 3-5 um bin reads 55, and 5 um and every wider device read 72 .. 75. The
tables can speak for the bin they were swept in and for the one above it, which
agree to 3 %; they cannot speak for the bins below 3 um, which are out by 1.4x,
and a cascode squares that into 4 dB of gain.

So the width rule is no longer two thresholds about current accuracy but **one
threshold about which model card the table sampled**: every drawn device must be
at least 5 um wide. Attempt 5's 2.5 um floor on the current-defining groups is
subsumed -- it was the same effect seen through ID/W instead of through gds --
and the floor now applies to every group, because the gain depends on every
device's gds and not only on the sources' current density.

This is a real loss. The reference design draws MP7/MP8 at 0.81 um and MN3/MN4
at 1.14 um, so it is outside what this script will propose. That is the right
way round: a design the tables cannot rank is worse than a smaller design space,
and the brief's own instruction is that a size the tables cannot predict is
infeasibility rather than something to correct with a factor. Where the bins
happen to agree it costs accuracy for nothing -- measured at L = 3 um the same
sweep reads 194 .. 228 from 0.81 um up, and a pfet at L = 0.5 um reads 100 .. 104
from 1.39 um up -- but the script cannot know which (flavour, L, bias) those are
without simulating, which is the one thing it may not do.

The residual stays visible and is not corrected: the tables' 5 um sample is
*itself* on a bin edge, so it is not always the best estimate of a wide device
either. A pfet at L = 0.15 um reads gm/gds 8.67 at W = 5 um and 7.79 at every
width above 15 um -- 11 % optimistic, and that is most of what is left in the
input pair's contribution to `g_fold`. The same binning shows in ID/W: at
W = 15 um the table reads 7 .. 37 % high for the pfet and 5 % low for the nfet,
across every length. A source is therefore expected to come out a few per cent
off its designed current, and the two flavours pull opposite ways.


How the CMFB loop fails, and the guard that keeps it out of the way
-------------------------------------------------------------------
Every bench except SLEW ties the second input pair's gates to the outputs
through the 4 GH inductors, so at DC those gates sit at the output common mode
while the first pair's sit at VCM. The whole model assumes those are the same
voltage, because it assumes the CMFB loop holds the output at V_CM.

When the loop misses, a pair whose two gates differ by dV does not split its
tail evenly, and the differential current it injects is not gm(I_T/2)/2 per
folding node. Writing KCL at the tail with the driven device at gm_a and its
partner at gm_b gives an injection of gm_a*gm_b/(gm_a+gm_b) -- the *series*
combination, which the smaller of the two dominates. The effective input
transconductance is therefore the harmonic mean 2*gm_a*gm_b/(gm_a+gm_b), which
falls off fast: at gm/ID = 15 a 60 mV offset already costs 18 %.

An earlier draw of this attempt's third probe put the output common mode at
0.8245 V, 75 mV low, and SPICE split that pair 5.36 uA against 16.82 uA. The
harmonic mean of its two gm is 123 uS where the balanced assumption says
179 uS -- a ratio of 0.69 against a measured gbw ratio of 0.71. The noise came
out -40 % for the same reason.

The chain that put it there is worth naming, because it is what the guard
watches. I_X = I_SINK - I_T is a difference of two larger currents, so a
fractional error e on each becomes e*(2+k)/k on I_X -- 3.9x at that probe. MP5
has to make up the difference, so V_CMFB moves; MP13 shares that gate, so its
current moves with it, and the sense pair must then go out of balance by
whatever it takes to sink the new MP13 current from a fixed tail. The output
common mode is that imbalance expressed as a gate voltage.

The script cannot predict the offset -- it would have to know its own current
error first. What it can do is refuse a design whose *actuator* is soft. If MP5
is stiff, a current error costs only a small move of V_CMFB and MP13 barely
notices; if it is not, V_CMFB has to travel a long way and MP13 amplifies the
trip into the sense pair. That is what `SAT_DROP_CMFB` is: the same drain
sensitivity test the other current sources already take, at 5 % instead of
20 %. The probe that failed read 8.6 %; the two that behaved read 1.2 % and
0.5 %, and the reference design's MP5 at L = 3 um reads a fraction of a per
cent. The test costs nothing else -- it rejects soft, minimum-length CMFB
sources and leaves the rest of the space alone.


Solving the output common mode
------------------------------
The section above ends by saying the script cannot predict the offset because
it would have to know its own current error first. That is true of the error's
*sign* and not of its size, and the size is enough.

The loop has to absorb `i_err`, the error on I_X. Because I_X = I_SINK - I_T is
a difference of two larger currents, the sink's error and the tail's add there
rather than cancelling -- at equal fractional error e that is e*I_X*(2+k)/k,
which is 3.9x at k = 0.68 and 14.3x at k = 0.15. Each source's fractional error
is what its own drain placement costs (`drop[n]`, scaled from the 50 mV the
sensitivity is probed at to the ~30 mV the tables place a node to) plus
`BIN_ERR`, the floor the W-binning study leaves behind.

What the loop can push back with is a chain of three transconductances already
computed here. MP5 supplies the error, so its gate moves i_err/gm_5; MP13
shares that gate and carries gm_8 of the move into the V_CMFB node; the sense
pair answers only by unbalancing, which costs gm_7 per volt at its gates --
and its gates are the outputs. So

    v_off = gm_8 * i_err / (gm_5 * gm_7)

and the outputs settle at V_CM - |v_off|. The magnitude is an upper bound
rather than an estimate, and it is applied downwards because every measured
offset in the comparison table is negative (-10, -14, -23 mV).

Two things follow that the asserted constant could not give. The search now
sees a gradient: a soft actuator, a weak sense pair or a small k all widen the
offset, and all of them used to be free. And a loop that cannot hold the output
clear of the lower cascode's saturation is now infeasible rather than a
design reporting 60 dB of gain it does not have -- which is what the k = 0.15
corner of the previous search turned out to be.


Slewing drives the cascodes into triode
---------------------------------------
`GM_CDD` is the intrinsic saturated drain capacitance, which is almost nothing,
and for the AC benches that is right -- the devices stay saturated and gbw and
the phase margin agree without any addition. SLEW swings the output nearly rail
to rail, and for the part of that edge where a cascode is in triode its gate --
an ideal bias source, hence an AC ground -- couples to the output through about
half its oxide capacitance. That is negligible for a small cascode and is not
for a large one: `0.5*Cox*(W_3*L_3 + W_4*L_4)` is 0.12 pF, 0.03 pF and 1.09 pF
at this attempt's three probes, and the third of those is an 89 x 3 um MN3
against a 2 pF load. Inverting the slew expression against the measured rate
there said 1.01 pF was missing. With the term in, the slew rate reads -16 %,
+10 % and -11 %; without it, -13 %, +12 % and +38 %.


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
  same device as MN9/MN10, same gate. MN1 and MN6 watch V_OP and V_ON, MN2
  and MN5 watch V_CM, and the MN2+MN5 drains land on V_CMFB against MP13's
  diode. MP9/MP10 are the matching diodes on the other side, each carrying
  half of MP13's current, which is why the map draws them at half its width.
  That half width is what makes the loop settle with the sense pairs split
  50/50, i.e. with the output common mode at V_CM, and it is also what puts
  CM_D1/CM_D2 at the same voltage as V_CMFB: same current density, same Vsg.

Where the differential signal goes
----------------------------------
The AC bench drives V_PP = +1/2 and V_NP = -1/2 and holds V_PN and V_NN at AC
ground, so neither pair is driven differentially on its own. Both tails move.
Writing KCL at TAIL_P with gate 1 at v_p, gate 2 at ground and the two drains
at +-v_f gives v_t = gm v_p / (2(gm+gmb+gds) + gds_6) -- not v_p/2 -- but the
current the pair injects splits into a differential part gm v_p / 2 that is
independent of the tail impedance and a common-mode part gm v_p gds_6 / (2D)
that the CMFB loop absorbs. The second pair adds the same differential part,
so the two folding nodes see +-gm_1 * vid / 2 and the differential input
amplitude of 1 that the bench applies makes `gain = gm_1 * T_F * rout` exactly.

The CMFB loop is differentially inert. A differential output moves MN1 and MN6
in opposite directions; their partners MN2 and MN5 both drain into V_CMFB and
deliver equal and opposite currents there, so V_CMFB does not move and MP5/MP6
see no signal. Its devices reach the outputs only as the gate capacitance
cgg_7.

Node voltages, and where they come from
---------------------------------------
    V_A  = 1.40 V   cascode node CASC_N / CASC_P.  VDD - V_A is both MP7's VSB
                    (the tables stop sweeping VSB at 0.4 V) and MP5's drain
                    headroom, so 1.40 is at once the lowest the sweep allows
                    and the most headroom the upper source can be given.
                    SPICE puts CASC at 1.411 .. 1.427 V at the three probes, so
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
                    VSB both follow from it, and so does its gm/ID.  MP1's gate
                    is at VCM and its bulk at VDD, so Vsg = VDD - VCM - h_T and
                    VSB = h_T: one number fixes both, with no fixed point to
                    solve and no bulk-referenced lookup.  The reference design
                    runs h_T = 0.18 V, which puts its input pair in weak
                    inversion, as this topology requires.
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

Slew rate: the fed-side cascode does not cut off
------------------------------------------------
dido_fdda_SLEW wires the circuit as unity gain through the second pair, so
V_PP = INP, V_PN = V_OP, V_NP = INN, V_NN = V_ON. INP steps up while INN steps
down, MP1 turns off and MP3 turns hard on, and the feedback gates follow: both
pairs steer the same way, so one folding node collects 2*I_T and the other
nothing.

* **Starved side.** FOLD_N receives nothing while MN9 still sinks I_SINK, so
  MN3 pulls all of I_SINK out of V_ON while MP7 delivers I_X into it: the
  output falls at (I_SINK - I_X)/C = I_T/C.
* **Fed side.** FOLD_P receives 2*I_T against a sink that takes I_SINK, so MN4
  must still carry I_SINK - 2*I_T = I_X - I_T downwards. For I_X > I_T it stays
  in conduction and steals that back out of the output, which then rises at
  I_T/C and not at I_X/C; for I_X < I_T the folding node rises, MN4 cuts off,
  and the output rises at I_X/C.

Either way the fed side moves at min(I_T, I_X)/C, so

    SR = (I_T + min(I_T, I_X)) / C

The bench measures the slope of v(OUTP)-v(OUTN), so it is the sum of the two
rates. For k < 1 this collapses to I_SINK/C. Against attempt 5's probes it read
+15 %, -12 % and +4 %; against this attempt's, with the triode term below in
the load, -16 %, +10 % and -11 %.

Flicker noise: the exponent is not 1
------------------------------------
The sky130 model cards give each flavour its own flicker exponent, so the spot
value is SFL*gm / f**ef, not SFL*gm / f:

    sky130_fd_pr__nfet_01v8       ef = 0.84
    sky130_fd_pr__pfet_01v8       ef = 1
    sky130_fd_pr__nfet_01v8_lvt   ef = 1.2

Two independent checks: lookup_tables/sky130_lookup/noisetest_nfet_01v8_lvt.raw
is a decade sweep of that last device and its flicker amplitude falls at exactly
f**-0.6, i.e. a PSD at f**-1.2, matching its card; and a NOISE run of this
circuit falls at f**-0.425 in amplitude, a PSD slope of -0.85, which is the nfet
exponent because the nfet sinks dominate.

Approximations
--------------
* The output resistance of each branch is the textbook cascode expression; the
  folding node is loaded by the sink and by both input devices draining into
  it, and both tail nodes are differential virtual grounds.
* vout_cm_v is solved, not asserted -- see below. vout_diff_v is zero, which
  symmetry does guarantee.
* cmrr_db and psrr_db are not predicted: for a matched fully differential stage
  the classical expressions divide by a conversion that is zero by symmetry, so
  the benches report the simulator's own floor. The circuit's config marks both
  skipped.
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
#: epsrox = 3.9, toxe = 4.23 nm for the pfet and 4.148 nm for the nfet.
COX_P = 3.9 * 8.8541878e-12 / 4.23e-9 * 1e-12    # F per um^2
COX_N = 3.9 * 8.8541878e-12 / 4.148e-9 * 1e-12   # F per um^2

# -- design choices ------------------------------------------------------
V_A = 1.40         # cascode node CASC_N/CASC_P; see the docstring
VSB_MAX = 0.40     # the tables stop sweeping VSB here
MAX_W = 1010.0     # above it ngspice finds no model card at all

#: The drawn-width floor, and the one rule that replaces attempt 5's two.
#:
#: sky130's model cards are binned in W. From
#: models_fet/sky130_fd_pr__nfet_01v8.spice the edges are
#:
#:     0.42   0.55   1.0   3.0   5.0   7.0   1010    um
#:
#: and the lookup tables were swept at W = 5 um, which selects the
#: `wmin=5e-6 wmax=7e-6` card. Sweeping W in ngspice at one fixed bias
#: (nfet, L = 1 um, VGS 0.971, VDS 0.629, VSB 0.271) and reading gm/gds:
#:
#:   W/um     0.42  0.81  1.14  1.39  2.0   2.5   3.5   5.0   8.0   15    50
#:   gm/gds   42.1  50.7  51.4  50.7  49.7  49.2  55.1  74.6  72.7  72.6  72.5
#:
#: That is a bin edge, not a trend. The table's card and the one above it agree
#: to 3 %, so any width from 5 um to the 1010 um limit is something the tables
#: can speak for; the cards below 3 um are out by 1.4x, and a cascode squares
#: that into 4 dB of gain. A device drawn there is being extrapolated in
#: geometry exactly as a VSB past 0.4 V is extrapolated in bias, so it is
#: infeasibility and not something to correct with a factor.
#:
#: This subsumes the 2.5 um floor attempt 5 put on the current-defining groups
#: -- the same binning seen through ID/W instead of through gds -- and it now
#: applies to every group, because the gain depends on every device's gds.
MIN_W = 5.0

#: In weak inversion a device saturates a few kT/q above its source, not at
#: 2/(gm/ID) -- which would claim 0.08 V at gm/ID = 25 and 0.33 V at 6. The
#: floor keeps the estimate physical at the weak end; the table-based test
#: below is what actually decides.
VDSAT_FLOOR = 0.10
SAT_PROBE_DV = 0.05   # the drain step the saturation test uses
SAT_DROP_MAX = 0.20   # a source that loses more than this much current for
                      # that step is not one these tables can predict.  The
                      # reference design's own tail source loses 8 %.

#: The same test, but stricter, for MP5/MP6 alone -- see "How the CMFB loop
#: fails" in the docstring. MP5 is the loop's actuator and MP13 is its replica
#: at a different drain, so a soft MP5 turns a small current error into a large
#: move of V_CMFB, which MP13 amplifies into the sense pair and which comes out
#: as an output common-mode offset that unbalances the input pairs. The tables
#: place CASC_N to within about 30 mV, so at 5 % per 50 mV the actuator's own
#: drain contributes under 3 % of current error -- small next to the 5 .. 8 %
#: the sink and the tail source already carry. Attempt 6's third probe read
#: 8.6 % here, against 1.2 % and 0.5 % at the two that behaved.
SAT_DROP_CMFB = 0.05

#: The most of its own current MP5 may be asked to move to hold the output.
#: `v_off` below linearises the loop around its design point, which is only
#: meaningful while the actuator stays near it -- and the actuator's whole
#: range is I_X, because that is the current it carries. Attempt 6's three
#: probes, whose loops held, needed 0.37, 0.26 and 0.15 of I_X; the k_I = 0.15
#: corner the search settled on needed 1.09, i.e. MP5 had to switch off
#: entirely to cancel the error, and SPICE put its output at 0.107 V instead
#: of 0.9. Half is comfortably clear of both.
CMFB_AUTHORITY_MAX = 0.5

#: How far the tables place a node the script solves for, as a fraction of
#: SAT_PROBE_DV. The docstring's comparison puts CASC_N to within about 30 mV
#: against the 50 mV the sensitivity is probed at.
NODE_DV_FRAC = 30.0 / (SAT_PROBE_DV * 1e3)

#: The current error left after the drain is placed correctly: the W-binning
#: study in the docstring reads ID/W 7 .. 37 % high for the pfet and 5 % low
#: for the nfet at W = 15 um. The two flavours pull opposite ways, which is
#: what makes them add on I_X = I_SINK - I_T rather than cancel. This is the
#: conservative end of the nfet figure and the low end of the pfet's, used as
#: a floor under every source's error -- see "Solving the output common mode".
BIN_ERR = 0.07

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
    {"name": "gm_ID_2", "kind": "continuous", "low": 6.0, "high": 18.0,
     "units": "S/A", "about": "CMFB-controlled sources MP5/MP6, and MP13, "
                              "which shares their gate and source. A pfet, so "
                              "the ceiling stops short of the weak inversion "
                              "the PDK's pfet cards model badly."},
    {"name": "gm_ID_3", "kind": "continuous", "low": 6.0, "high": 18.0,
     "units": "S/A", "about": "PMOS cascodes MP7/MP8"},
    {"name": "gm_ID_4", "kind": "continuous", "low": 6.0, "high": 24.0,
     "units": "S/A", "about": "NMOS cascodes MN3/MN4. The ceiling is high "
                              "because the 5 um width floor has to be reachable "
                              "at a small branch current, and that means a low "
                              "current density."},
    {"name": "gm_ID_5", "kind": "continuous", "low": 8.0, "high": 24.0,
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
                            "design runs 0.24. Past k = 1 the slew rate stops "
                            "improving, because the fed-side cascode keeps "
                            "conducting and returns the excess to the folding "
                            "node."},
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
    so the power budget caps I_T; the slew rate is (I_T + min(I_T, I_X))/C,
    which can never exceed 2*I_T/C whatever k is, so it puts a floor under it.
    Each uses the k that makes it a necessary condition rather than a guess at
    the operating point, and the floor uses the bare load capacitance because
    the real slew load is larger and would make the bound cut too deep.
    """
    try:
        out = {}
        specs = specs or {}
        conditions = conditions or {}
        vdd = _number(conditions.get("VDD_V"), VDD)
        c_load = _number(conditions.get("CL_F"), CL)
        k_lo, _ = _bounds_of("k_I")

        low, high = I_T_MIN, I_T_MAX
        power = (specs.get("power_uw") or {}).get("max")
        if power:
            high = min(high, float(power) * 1e-6 / (4.0 * vdd * (1.0 + k_lo)))
        slew = (specs.get("sr_v_per_us") or {}).get("min")
        if slew:
            low = max(low, float(slew) * 1e6 * c_load / 2.0)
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
    # its drain is CM_D1, which the half-width diode MP9 holds at the same
    # voltage as V_CMFB: half the current through half the width is the same
    # current density, hence the same Vsg.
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
    for n, tag, limit in ((2, "the CMFB source", SAT_DROP_CMFB),
                          (5, "the sink", SAT_DROP_MAX),
                          (6, "the tail source", SAT_DROP_MAX)):
        value = _drain_sensitivity(TABLE[n], at[n])
        if value is None:
            return _no(f"{tag} falls off the table when its drain is probed "
                       f"{SAT_PROBE_DV * 1e3:.0f} mV lower")
        drop[n] = value
        if value > limit:
            return _no(f"{tag} loses {value * 100:.0f} % of its current for "
                       f"{SAT_PROBE_DV * 1e3:.0f} mV at the drain, over the "
                       f"{limit * 100:.0f} % it is allowed -- "
                       + ("the CMFB loop's actuator has to be stiff enough "
                          "that V_CMFB does not have to move far to correct a "
                          "current error, because MP13 shares that gate"
                          if n == 2 else
                          "too close to triode for its current to be "
                          "predicted"))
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
        # else's -- the drawn device is what has to be in the table's W bin.
        floor = MIN_W * 2.0 if n == 8 else MIN_W
        if W[n] < floor:
            return _no(f"W_{n} would be {W[n]:.4g} um, under {floor} um -- "
                       f"a lower W bin than the {MIN_W} um the tables were "
                       f"swept at, whose model card they cannot speak for")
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

    # -- solving the output common mode -------------------------------------
    # The CMFB loop aims the outputs at V_CM; where it lands is V_CM plus
    # whatever offset it needs to cancel the current error it is fed. That
    # offset is the whole reason vout_cm_v is a spec, so it is solved here
    # rather than asserted -- see "Solving the output common mode" above.
    #
    # The error: I_X = I_SINK - I_T is a difference of two larger currents, so
    # the sink's and the tail's errors add on it instead of cancelling. Each
    # source carries what its own drain placement costs plus the binning floor.
    e_sink = drop[5] * NODE_DV_FRAC + BIN_ERR
    e_tail = drop[6] * NODE_DV_FRAC + BIN_ERR
    i_err = e_sink * I_SINK + e_tail * I_T        # = e*I_X*(2+k)/k at equal e

    # The correction: MP5 must supply i_err, so its gate moves i_err/gm_5.
    # MP13 shares that gate and carries gm_8 of the move to the V_CMFB node,
    # and the sense pair can only answer that by going out of balance, which
    # takes gm_7 per volt at its gates -- which are the outputs.
    loop_gm = gm[2] * gm[7]
    if loop_gm <= 0.0:
        return _no("the CMFB loop has no transconductance to correct with")
    v_off = gm[8] * i_err / loop_gm

    # Direction: the measured offsets in the comparison table are -10, -14 and
    # -23 mV, all of one sign, so the magnitude is applied downwards. It is an
    # upper bound on the offset, not an estimate of it: the script cannot know
    # the sign of its own current error, only how much of one the loop has to
    # absorb and how hard it is able to push back.
    vout_cm = VCM - abs(v_off)

    # Before trusting v_off at all: it is a small-signal step around the design
    # point, and MP5 only has I_X of current to give. Asking for a correction
    # comparable to that is asking the actuator to leave its operating point
    # entirely, where neither this expression nor the gain above means
    # anything.
    authority = i_err / I_X
    if authority > CMFB_AUTHORITY_MAX:
        return _no(
            f"the CMFB loop would have to move MP5 by {authority * 100:.0f} % "
            f"of its own {I_X * 1e6:.2f} uA to absorb a {i_err * 1e6:.2f} uA "
            f"error, past the {CMFB_AUTHORITY_MAX * 100:.0f} % it has authority "
            f"for -- at k_I this low the sink's and the tail's errors add on "
            f"I_X = I_SINK - I_T faster than the branch current grows"
        )

    # A loop that cannot hold the output above the lower cascode's saturation
    # has not produced a poor amplifier, it has produced none -- MN3's source
    # is the folding node, so its drain has to clear V_B by a saturation
    # voltage before any of the gain above is meaningful.
    v_dsat4 = max(2.0 / gm_id[4], VDSAT_FLOOR)
    if vout_cm <= V_B + v_dsat4:
        return _no(
            f"the CMFB loop settles at {vout_cm:.3f} V, at or below the "
            f"{V_B + v_dsat4:.3f} V the lower cascode needs to stay saturated: "
            f"it has to absorb {i_err * 1e6:.2f} uA with only "
            f"{loop_gm / gm[8] * 1e6:.2f} uA/V of authority"
        )

    def cap(kind, n):
        ratio = _q(TABLE[n], f"GM_{kind}", **at[n])
        return None if ratio is None or ratio <= 0.0 else gm[n] / ratio

    cdd_1, cdd_2, cdd_3 = cap("CDD", 1), cap("CDD", 2), cap("CDD", 3)
    cdd_4, cdd_5 = cap("CDD", 4), cap("CDD", 5)
    css_3, css_4 = cap("CSS", 3), cap("CSS", 4)
    cgg_1, cgg_7 = cap("CGG", 1), cap("CGG", 7)
    if None in (cdd_1, cdd_2, cdd_3, cdd_4, cdd_5, css_3, css_4, cgg_1, cgg_7):
        return _no("a capacitance lookup fell off the table")

    # -- the two branches, and the divider between them ---------------------
    # Upper branch: MP7 cascoding MP5. Lower branch: MN3 cascoding the folding
    # node, which is held by the sink and by both input devices draining into
    # it. Both tail nodes are differential virtual grounds, so each input
    # device contributes only its own gds there.
    r_up = 1.0 / gds[3] + 1.0 / gds[2] + (gm[3] + gmb[3]) / gds[3] / gds[2]
    g_fold = gds[5] + 2.0 * gds[1]        # sink, and both input devices
    r_fold = 1.0 / g_fold
    r_dn = 1.0 / gds[4] + r_fold + (gm[4] + gmb[4]) / gds[4] * r_fold
    rout = r_up * r_dn / (r_up + r_dn)

    # The input devices inject into the FOLDING node, not into the output, so
    # only the share MN3 carries upward arrives. Solving the two nodes exactly
    # (see the docstring) leaves the branch resistances alone and puts this one
    # factor in front of everything the input pair drives.
    G_4 = gm[4] + gmb[4] + gds[4]
    t_fold = G_4 / (g_fold + G_4)
    G_3 = gm[3] + gmb[3] + gds[3]
    t_casc = G_3 / (gds[2] + G_3)         # the same divider, upper branch

    # -- DC gain -----------------------------------------------------------
    # Both pairs drive both folding nodes and the bench's differential input
    # amplitude is 1, so the differential current into each node is gm_1/2 and
    # the differential output is gm_1 * t_fold * rout. The CMFB loop
    # contributes nothing differentially.
    gain = gm[1] * t_fold * rout
    if gain <= 1.0:
        return _no("the stage has no gain at this design point")

    # -- bandwidth and phase margin -----------------------------------------
    # Above the dominant pole the output impedance is c_out, but the folding
    # node's divider is still resistive -- p2 is two orders above gbw -- so the
    # same t_fold scales the unity-gain frequency.
    c_out = CL + cdd_3 + cdd_4 + cgg_7
    gbw_rad = gm[1] * t_fold / c_out

    c_fold = css_4 + cdd_5 + 2.0 * cdd_1
    p2_rad = (gm[4] + gmb[4] + g_fold) / c_fold
    c_casc = css_3 + cdd_2
    p3_rad = (gm[3] + gmb[3] + gds[2]) / c_casc
    pm = (90.0
          - math.degrees(math.atan(gbw_rad / p2_rad))
          - math.degrees(math.atan(gbw_rad / p3_rad)))

    # -- slew, power --------------------------------------------------------
    # SLEW closes each output onto the second gate of an input pair, so that
    # gate capacitance is part of the load there and of no other bench's. That
    # gate is driven from cut-off to full conduction during the edge, so the
    # capacitance it presents is its oxide capacitance, not the small-signal
    # Cgg of a device sitting in weak inversion.
    #
    # The same argument applies to the two cascodes' own drains. `GM_CDD` is
    # the intrinsic saturated Cdd, which is almost nothing; the bench swings
    # the output nearly rail to rail, and for the part of that edge where a
    # cascode is in triode its gate -- an ideal bias source, so an AC ground --
    # is coupled to the output through about half its oxide capacitance. That
    # is negligible for a small cascode and is not for a large one: it is
    # 1.09 pF against a 2 pF load for an 89 x 3 um MN3, which is the whole of
    # the 1.01 pF the measured slew rate said was missing there.
    c_slew = (c_out + max(cgg_1, W[1] * L[1] * COX_P)
              + 0.5 * (W[3] * L[3] * COX_P + W[4] * L[4] * COX_N))

    # Both pairs steer together, so one folding node collects 2*I_T and the
    # other nothing; the fed side moves at min(I_T, I_X)/C because its cascode
    # only cuts off once I_X < I_T. See the docstring.
    sr_dn = I_T / c_slew
    sr_up = min(I_T, I_X) / c_slew
    sr = sr_dn + sr_up
    power = 2.0 * (I_T + I_X + I_C) * VDD

    # -- input-referred noise at FSPOT --------------------------------------
    noise = _noise(at, gm, t_fold, t_casc)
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
        "vout_cm_v": vout_cm,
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
            "cmfb_i_err_ua": i_err * 1e6,
            "cmfb_v_offset_mv": -abs(v_off) * 1e3,
            "cmfb_authority_ua_per_v": loop_gm / gm[8] * 1e6,
            "cmfb_authority_used": authority,
            "gm_1": gm[1], "rout": rout, "r_up": r_up, "r_dn": r_dn,
            # how much of the input current the folding node keeps. Near 1 in a
            # textbook folded cascode; here 0.87 .. 0.92, because the input
            # pair's own gds is most of g_fold.
            "t_fold": t_fold, "t_casc": t_casc,
            "fold_share_input_pair": 2.0 * gds[1] / g_fold,
            # which branch sets the output resistance: 1 is all upper (pfet
            # cascode), 0 is all lower (folding node).
            "branch_share": r_dn / (r_up + r_dn),
            "c_out": c_out, "c_slew": c_slew,
            "sr_up_v_per_us": sr_up / 1e6, "sr_dn_v_per_us": sr_dn / 1e6,
            # False means the fed-side cascode cuts off during the edge and the
            # output gets the whole branch current
            "fed_cascode_conducts": I_X > I_T,
            "gm_ID_1": gm_id[1], "gm_ID_7": gm_id[7], "gm_ID_8": gm_id[8],
            "W_mirror_ratio": W[8] / W[2],
            "p2_mhz": p2_rad / 2.0 / math.pi / 1e6,
            "p3_mhz": p3_rad / 2.0 / math.pi / 1e6,
            "drain_drop_cmfb_source": drop[2], "drain_drop_sink": drop[5],
            "drain_drop_tail": drop[6], "drain_drop_cmfb_tail": drop[7],
            # the tables were swept at W = 5 um, on a model bin edge, so the
            # narrowest and the widest device are the measure of how far this
            # point is from the card they sampled
            "min_width_um": min(W.values()),
            "max_width_um": max(W.values()),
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


def _noise(at, gm, t_fold, t_casc):
    """Input-referred differential voltage noise at FSPOT, in V/sqrt(Hz).

    Only ten devices reach v(OUTP,OUTN) differentially. The tail sources split
    their noise equally between the two folding nodes; the CMFB sense pairs,
    their tails, MP13 and the MP9/MP10 diodes all land on V_CMFB, which drives
    MP5 and MP6 identically. All of that is common mode in a matched circuit.
    What is left is the four input devices, the two sinks, the two
    CMFB-controlled sources and the two cascodes.

    Two current dividers, both from KCL at a degenerated node, and both the
    same ones the gain uses:

      * a noise current injected INTO the folding node (a sink, an input
        device) reaches the output through MN3 in the ratio t_fold, the rest
        being shunted by the folding node's own conductance;
      * the cascode's OWN noise is degenerated by that node in the
        complementary ratio 1 - t_fold.

    The upper branch is the same with t_casc.

    An input device's noise is not delivered whole to one node: its source is
    the tail, whose conductance is negligible next to the two devices on it, so
    a noise current i appears as +i/2 at one folding node and -i/2 at the
    other. Differentially those halves add back to i, which is why the four
    input devices enter with weight 1 each.

    The referral divides by the FORWARD transfer, which is gm_1 * t_fold and
    not gm_1 -- see the module docstring. That leaves the input devices and the
    sinks exactly where they were, since they are injected at the same node as
    the signal and carry t_fold themselves; what rises by 1/t_fold^2 is what
    does not pass the divider at all, MN3's own noise and the upper branch.

        S_v,in = [ 4*S_1*T_F^2 + 2*S_5*T_F^2 + 2*S_4*(1-T_F)^2
                 + 2*S_2*T_C^2 + 2*S_3*(1-T_C)^2 ] / (gm_1*T_F)^2

    S_n is one device's drain-current PSD: STH_GM*gm for thermal, and
    SFL_GM*gm / FSPOT**ef for flicker, where SFL is the 1 Hz PSD the techsweep
    measured and `ef` is the flavour's own exponent from the model card --
    0.84 for the nfet, 1 for the pfet. See the module docstring.
    """
    forward = gm[1] * t_fold
    if forward <= 0.0 or t_fold <= 0.0 or t_casc <= 0.0:
        return None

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
        total += count * s_id * transfer ** 2 / forward ** 2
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
