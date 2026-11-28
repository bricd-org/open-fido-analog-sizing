r"""The report's prose, in LaTeX. The tables and figures are generated from the
result files by make_report.py; what is written here interprets them.
"""

METHOD = r"""
\section{The method, and what changed in this round}

Each case study is a circuit someone else designed and taped out, imported into
the framework from its own sources (Xschem schematics, or --- for CS5 --- the
published schematic drawing, checked against its LVS report), with testbenches
that measure what the original designer specified. Every case then goes through the same steps:

\begin{enumerate}\itemsep0pt
\item \textbf{SPICE baseline.} The drawn circuit through the framework's
  testbenches, against the designer's own numbers --- the check that the import
  is the circuit.
\item \textbf{Forward model.} Design variables (one gm/ID and one L per group of
  matched transistors, bias currents, resistor values) go in; the model solves the
  DC operating point from gm/ID lookup tables, builds the small-signal network and
  runs each testbench's own measurements on it. Each transistor is looked up at its
  own finger width through a per-device-type SPICE characterization (tier 1). The
  model is then scored pass by pass on \emph{fresh} SPICE points it has never seen,
  and a per-metric residual (tier 2) is refitted after each pass; it stops when
  every metric's 90th-percentile error is inside its tolerance.
\item \textbf{Inverse sizing.} The specs are searched on that surrogate (a
  global screen, then local optimisation, each spec designed to with the forward
  model's tolerance as margin); the best candidates are simulated in SPICE, and
  the chosen design is rerun through the project's testbenches.
\end{enumerate}

Four capabilities were added to make the set possible:
\begin{itemize}\itemsep0pt
\item \textbf{Device physics for 5\,V and low-current devices.} Capacitances
  interpolated per width rather than per amp; BSIM's non-reciprocal capacitance
  matrix stamped whole (CS1's phase-margin error fell from 11.5$^\circ$ to
  0.8$^\circ$); the drain-to-bulk current (CS1's PSRR error from 5 to 0.14\,dB);
  gm and gmb width factors (CS2's GBW error from 5 to 1.8\,\%).
\item \textbf{A finger plan.} Every transistor is drawn as $n_f$ fingers in $m$
  rows chosen for a square, matched layout (fingers 1--20\,$\mu$m, even counts,
  matched devices on one unit finger), decided before the final operating point;
  the model looks each transistor up at its finger width --- ngspice bins by
  $W/n_f$ --- with the junction its shared diffusions save, and every deck carries
  the same $n_f$ and $m$. On CS2's drawn OTA the model's GBW error fell from 11\,\%
  to 1.1\,\% and its PM error from 4.6$^\circ$ to 0.8$^\circ$; fingered drain and
  source capacitances match SPICE to 0.04\,\%.
\item \textbf{MOS temperature tables.} Each table's currents swept at
  $-55\ldots165^\circ$C and interpolated as a cubic in temperature; the width
  characterization measures each finger width's own drift (sky130's bins carry
  their own temperature coefficients), and resistors carry theirs --- including
  sky130's xhigh\_po, whose coefficients ngspice does not apply (CS5).
\item \textbf{A second PDK.} IHP SG13G2 (PSP\,103 through OSDI) alongside SKY130
  (BSIM4): instance units, finger parameter, model libraries, operating-point
  names and table composition are per PDK; SG13G2's tables come from DC sweeps
  alone, PSP reporting its noise in the operating point.
\end{itemize}
"""

CS3 = r"""
The study's 23-transistor fully differential FDDA with its CMFB was the first
circuit taken through the whole flow (5 November). Its forward model converged at
pass 1. Its own spec set is out of this design space's reach: the closest design
meets gain, GBW, CMRR, PSRR, power and area but misses phase margin by 1.1$^\circ$
and input noise by 43\,\% --- and the test campaign, 24 spec sets on the one
surrogate, recognised that set as impossible on the surrogate before SPICE did.
Of the 20 achievable spec sets in the campaign, \textbf{all 20 met every spec in
SPICE}, 4 SPICE designs per case, in 64 minutes in all.
"""

CS5_IMPORT = r"""
devstdin's 10\,$\mu$A threshold-referenced current source at 3.3\,V. A 1.8\,V
NMOS, MVTH ($20\times9/5\,\mu$m), holds its own $V_{GS}$ across RREF1, an
xhigh\_po resistor of 59\,k$\Omega$, so the loop through MFB and a PMOS mirror
settles at $I = V_{GS}(\mathrm{MVTH})/R_\mathrm{REF1}$; a cascoded NMOS stack copies
it to a sink output and, through a PMOS mirror, to a source. RSU (406\,k$\Omega$),
a pd2nw diode and MSUL start it. No Xschem source is published, so the circuit was
drawn from devstdin's schematic drawing and checked against devstdin's LVS report
(17 devices, every class and parallel count: five 5\,V PMOS; five 5\,V NMOS
made of 14 parallel units and four 1.8\,V NMOS of 23; two resistors; one diode). One value had to be read rather than copied:
the startup diode carries the symbol's default area, $10^{12}$, which under
sky130's $1\,\mu$m scale is a 1\,m$^2$ junction that holds the startup node at
ground --- drawn as the 1\,$\mu$m$^2$ it stands for.

In SPICE at 27$^\circ$C the reference delivers 9.10\,$\mu$A to the sink and
9.11\,$\mu$A from the source, from 53.1\,$\mu$A of supply, 1.29\,\%/V of supply
sensitivity, and starts in 7.9\,$\mu$s of a 10\,$\mu$s supply ramp (devstdin's
limit: 20\,ms). devstdin's simulation shows the sink at 9.21--9.42\,$\mu$A over
$-40\ldots140^\circ$C.

\textbf{The resistor's temperature coefficient.} The reference is flat because
two drifts cancel: $V_{GS}$ falls by 20\,\% from $-40$ to $140^\circ$C, and so must
RREF1. sky130's model gives the xhigh\_po body a behavioural value (it depends on
the voltage across it) and puts the temperature coefficients on a
\texttt{.model} card, which ngspice~47 does not apply to a behavioural resistor:
in SPICE the resistor does not move at all, and the drawn reference drifts by
2.38\,$\mu$A --- out of its 1\,$\mu$A specification. A project can now ask for a
fix (\texttt{pdk\_fixes: [xhigh\_po\_tc]}): its decks load a copy of the PDK's
library, made from the PDK itself, in which body and contacts carry their
coefficients through \texttt{temper}, and the forward model applies the same ---
within 0.01\,\% of SPICE's resistor from $-40$ to $140^\circ$C. Which coefficient,
though, mattered: open\_pdks' library writes the body's as
$-1.47\cdot10^{-3} - 5\cdot10^{-7}\,r_s$, $-2.47\cdot10^{-3}$/$^\circ$C at
2\,k$\Omega$/sq, while SkyWater's source multiplies the $5\cdot10^{-7}$ by a
Monte Carlo deviation of mean zero --- $-1.47\cdot10^{-3}$ at nominal. With
SkyWater's coefficient the drawn reference drifts \textbf{0.194\,$\mu$A}, against
the $\approx 0.21\,\mu$A of devstdin's plot; with open\_pdks' it drifts 2.08\,$\mu$A
the other way. The fix uses SkyWater's.

\begin{center}\includegraphics[width=0.78\linewidth]{fig/cs5_drift.png}\end{center}

\textbf{The startup transient.} With ngspice's default tolerances (1\,pA,
1\,$\mu$V) the startup transient stalls near $V_{DD} \approx 0.8$\,V --- the startup
diode's nanoamps and the 406\,k$\Omega$ node it feeds chatter at the 1\,\% level and
the step collapses to picoseconds; 100\,$\mu$s ran for hours. At 1\,nA and
100\,$\mu$V it runs in 32\,s, and the startup time moves by 3\,\%.
"""

CS5 = CS5_IMPORT + r"""
\textbf{The forward model, and the dead state.} The first forward run converged
at pass 0, but on a baseline with every current near zero: from its DC walk,
Newton settles on the reference's other state, the one the startup diode exists
to remove. Where every transistor is deep in subthreshold, the nodes between them
all but float and the Jacobian is singular; source stepping stalls there too
(at $V_{DD} \approx 0.6$\,V). The fix is SPICE's own: \textbf{gmin stepping} ---
a conductance from every node to ground, cut from 1\,mS to 1\,pS step by step
(by $10\times$ where a step converges, by its square root where it does not), each
step started from the last, then removed. It replaces source stepping as the
last retry, for every project. With it the drawn reference is within 0.1\,\% of
SPICE on all three currents (9.095 against 9.102\,$\mu$A sink), 0.001\,\%/V on
line sensitivity, and its drift reads 0.205 against 0.194\,$\mu$A. The second run
converged at pass 0 on the width characterization alone: p90 on 40 fresh points
0.15\,\% on the currents, 0.026\,\%/V on line sensitivity and 3.2\,\% on drift
(bare tables: 0.86\,\%, 0.10\,\%/V, 5.7\,\%); the metric calibration fitted
nothing.

\textbf{Inverse sizing.} Minimising the sink current's drift within devstdin's
specs (9--11\,$\mu$A from both outputs, drift $\leq 1\,\mu$A, startup $\leq 20$\,ms),
\textbf{all four SPICE candidates met every spec SPICE measured}, but the search
found \textbf{no design that drifts less than the taped-out one}: the chosen
design drifts 0.197\,$\mu$A against 0.194, at 9.23 and 9.29\,$\mu$A, 53.8\,$\mu$A of
supply and 2.03\,\%/V of line sensitivity (taped out: 1.29, not specified). The
four candidates differ in every group's density and by $2\times$ in gate area, yet
drift 0.195--0.199\,$\mu$A in SPICE (0.185 predicted for each). The drift is set by
how $V_{GS}$(MVTH) and RREF1's coefficient cancel, which sizing within this design
space barely moves, and the differences between designs are below the
surrogate's resolution (its tolerance on drift: 15\,\% + 0.1\,$\mu$A). The surrogate
was within 0.1\,\% of SPICE on the three currents, 0.03\,\%/V on line sensitivity
and 6.5\,\% low on drift.

\textbf{Startup is unverified, not met.} For every candidate, ngspice's startup
transient stalls while the supply ramps through about 1--1.5\,V: after 75 minutes
the four had reached 2.9--4.7\,$\mu$s of 100. Gear integration, looser tolerances,
100 Newton iterations per time point, a 20\,ns step limit, a 1\,T$\Omega$ shunt, a
larger gmin and the PDK's own library all stall at the same place; the
taped-out design passes through it on the same testbench and starts in
7.9\,$\mu$s. The runs were stopped, so the flow records the startup spec as
missed. The inverse search itself, with a fix made for this run, took
36 minutes: points whose operating point never converged are no longer swept
over temperature or solved on the other testbenches (they are invalid whatever
those say), which made CS5's evaluation 12 times faster with every valid
point's numbers unchanged.
"""

LIMITS = r"""
\section{Limits, and what comes next}
\begin{itemize}\itemsep0pt
\item \textbf{Offset in bandgaps.} A bandgap's OTA offset reaches its output
  multiplied by the resistor ratio (about $10\times$ in CS4a): a fraction of a
  millivolt of offset error is millivolts of reference. The model is exact for a
  symmetric circuit's nominal operating point, but the systematic offset depends on
  small output-conductance and current differences, and its error dominates CS4a's
  over the design space. A mismatch-aware small-signal analysis (Pelgrom
  $\sigma$ per device, through the same network) would also give the
  statistical offset.
\item \textbf{Temperature is DC-only.} The small-signal ratios stay at
  27$^\circ$C; an AC or noise testbench run hot or cold is approximate.
\item \textbf{The temperature coefficient at the peak.} A reference's slope near
  the top of its curve swings by tens of $\mu$V/$^\circ$C for a fraction of a
  millivolt of output; the tolerance on such a metric should follow the output's.
\item \textbf{No transient analysis} (CS1's load and line steps, the references'
  startup): checked in SPICE only.
\item \textbf{The finger plan is a rule, not a layout}: it knows a finger's pitch,
  not guard rings, dummies or routing, and does not search for a better plan.
\item \textbf{Layout} of every sized design, and comparison with the taped-out
  layouts, through \texttt{bricd-org/llm-automated-layout}.
\end{itemize}
"""

APPENDIX = r"""
\appendix
\section{Reproducing these results}
Each project's files are under \texttt{projects/<name>/}; the forward model's
report is \texttt{results/forward/report.md}, the inverse result
\texttt{results/inverse/report.md}. With the IIC-OSIC-TOOLS container running:
\begin{verbatim}
asz run <project>          # SPICE baseline of the drawn circuit
asz forward <project>      # forward model, scored on fresh SPICE points
asz inverse <project>      # specs in, sizes out, confirmed in SPICE
asz tables <device> --temperatures   # a table's currents over temperature
python docs/report/make_report.py    # this report
\end{verbatim}
The imports: \texttt{python projects/<name>/source/make\_drawings.py} (CS1, CS2,
CS4a from devstdin's Xschem sources; CS4b from IHP's; CS5 from devstdin's
schematic drawing). CS5's figure: \texttt{python docs/report/cs5\_drift.py}.
"""

CS2 = r"""
devstdin's two-stage Miller OTA (PMOS input pair $8\times20\,\mu$m, NMOS mirror
load, NMOS second stage, $5\,\mu$m unit mirrors) at 3.3\,V. The drawn circuit in
SPICE matches devstdin's figures at their conditions (96.4\,dB, 97$^\circ$); at
this project's conditions it reads 89.7\,dB --- just under devstdin's own 90\,dB
specification.

The forward model, with every point drawn by the finger plan, \textbf{converged
at pass 0 on the physics model alone}: no metric needed calibration. Drawn at its
own fingers ($8\times20\,\mu$m as eight 20\,$\mu$m transistors) it is within
1.1\,\% of SPICE in GBW and 0.8$^\circ$ in phase margin; drawn as one 160\,$\mu$m
transistor, as the model had it before the finger plan, it was 11\,\% and
4.6$^\circ$ off. PSRR, above 80\,dB a near-cancellation in a symmetric circuit,
is checked in SPICE only.

The inverse flow, minimising power, met \textbf{every spec in SPICE in its first
round} --- including PSRR and both slew rates, which the model does not predict.
The design draws 104\,$\mu$W against the taped-out design's 197\,$\mu$W, 47\,\%
less, with 92.0\,dB of gain where the taped-out design has 89.7\,dB; the
surrogate's predictions were within 0.04\,dB, 1.2\,\% and 0.13$^\circ$ of SPICE.
"""

CS1 = r"""
devstdin's LDO: a symmetrical OTA (NMOS pair, PMOS loads mirrored 1:5) drives a
PMOS pass device (20 units of $20\times0.5\,\mu$m), a Miller RC compensates the
loop, and a divider sets 1.8\,V out of 3.3\,V with 50\,pF on the output; every
transistor is a 5\,V device. The SPICE baseline reproduces devstdin's figures at
3.3\,V.

The forward model --- rebuilt with the finger plan --- \textbf{converged at pass
0, before any metric calibration}: on 60 fresh points every metric is inside its
tolerance, the phase margin to 0.78$^\circ$, the supply rejection to 0.18\,dB, the
loop's unity-gain frequency to 1.7\,\%. Two physics corrections made this
possible: BSIM's non-reciprocal capacitances (a 1\,mm input pair at a few
$\mu$A had put SPICE's phase margin 30$^\circ$ below a reciprocal model's) and the
drain-to-bulk current of 5\,V devices, whose slope at 2.5\,V is twice $g_{ds}$.

The inverse flow minimised gate area. Its first run met seven of the eight
specs in SPICE at about 40\,$\mu$m$^2$ but missed the 1\,V line-step dip --- 102\,mV
against 50 --- a transient the model does not predict: minimum area had slowed
the loop to 0.71\,MHz from the taped-out design's 3.85. (The same run exposed a
fault in the flow's re-anchoring, which widened margins by the worst candidate's
shortfall until they passed the specs; it now uses the candidates' median.) With
the loop's bandwidth as a modelled proxy for the step ($\geq 2$\,MHz; the dip
scales roughly as its inverse), the second run met \textbf{every spec in SPICE
with all four of its first-round candidates}: a 31.7\,mV line step, a 6.4\,mV load
step, 66$^\circ$ of phase margin, 44.8\,dB of PSRR --- at 67\,$\mu$m$^2$ of gate area
against the taped-out design's roughly 1400\,$\mu$m$^2$ (it is drawn in
$20\times2\,\mu$m units throughout).
"""

CS4a = r"""
devstdin's bandgap, with CS2's OTA inside: three equal PMOS sources on the
OTA's output feed one substrate PNP and eight in parallel; the OTA holds their
emitters equal, so a 10\,k$\Omega$ resistor carries a PTAT current that a fourth
source copies into a 99\,k$\Omega$ resistor over a third PNP. The SPICE baseline
reproduces devstdin's figures (1.226\,V, $-3.1\,\mu$V/$^\circ$C, 7.4\,mV over
$-40\ldots140^\circ$C).

This is the case that needed MOS tables over temperature. With them, and each
finger width's own drift measured at every temperature, the drawn circuit is
exact: every core node within 0.1\,mV of SPICE from $-40$ to $140^\circ$C, the
reference within 1.6\,mV. Its temperature coefficient at 20$^\circ$C reads
$+28.7$ against SPICE's $-3.1\,\mu$V/$^\circ$C --- but 20$^\circ$C is the top of the
curve, where half a millivolt of reference moves the slope by 30\,$\mu$V/$^\circ$C,
so that error is the 0.5\,mV the curve is off by, not a missing physics.

Over the design space the model does \textbf{not converge} in four passes:
supply current is inside its tolerance, but the reference is 6\,mV off at the
90th percentile (2\,mV allowed), the curvature 21\,\% (15) and line sensitivity
3.4\,mV/V (0.5). The cause is the OTA's systematic offset, which reaches the
reference multiplied by the resistor ratio (about 10$\times$): a fraction of a
millivolt of offset error, from small output-conductance and current errors in
the OTA, is millivolts of reference. The tolerances are a precision reference's;
devstdin's specs are a hundred times looser.

The inverse flow, minimising the curvature within devstdin's specs, met
\textbf{every spec in SPICE with three of its four candidates} (the fourth did
not start up in SPICE). The chosen design's curvature is \textbf{1.69\,mV against
the taped-out design's 7.41\,mV}, 4.4 times flatter, at 73.0\,$\mu$A against
80.1, with 49.7\,dB of PSRR and a 4.5\,$\mu$s startup. A model that has not
converged by its own tolerances still found, and SPICE confirmed, a better
reference than the taped-out one.
"""

CS4b_FORWARD = r"""
IHP's all-CMOS reference from its analog academy, on SG13G2 at 1.2\,V --- the
case that needed a second PDK. Its OTA holds two nodes equal; M1 (4 fingers,
$7.14\times5\,\mu$m) and the diode M2 (8 fingers, $21\times5\,\mu$m, under a
101\,k$\Omega$ rppd resistor) run in weak inversion at different densities, so the
resistor carries a PTAT current $\Delta V_{GS}/R$ while another carries a CTAT one
$V_{GS}/R$; a PMOS copies their sum into a third resistor for a reference near
$V_{DD}/2$. It was imported from IHP's own schematics, checked device by device
(IHP drew every NMOS turned through 180$^\circ$; PSP is symmetric, so they are
drawn here the usual way round). Through the framework on SG13G2 it measures
0.602\,V, 1.94\,mV over $-50\ldots100^\circ$C, 19.2\,$\mu$V/$^\circ$C at 20$^\circ$C,
5.0\,mV/V and 46.4\,dB at 184\,$\mu$A. IHP's text states no limits, so its own
design in SPICE is the reference. One finding: in a startup transient IHP's
design does not settle --- a relaxation of about 60\,$\mu$s after a 10\,$\mu$s
supply ramp, and a 10\,ms ramp ends in a non-converging transient.

On the bare SG13G2 tables the drawn reference reads 0.573\,V: its narrow fingers
(1.8 and 2.6\,$\mu$m against the tables' 5) sit 15--20\,mV higher in threshold.
The width characterization measures exactly that, and with it the drawn reference
is within 0.6\,mV of SPICE, its supply current within 0.13\,\% and its PSRR
0.03\,dB. Over the design space the model does not converge in four passes: the
reference (2\,mV), supply current, PSRR and curvature are inside their
tolerances, line sensitivity (2.4\,mV/V against 0.5) and the slope at the curve's
top (39\,$\mu$V/$^\circ$C against 5) are not. The first forward run had to be
stopped: its design space gave the OTA's tail transistor a gm/ID of its own,
although it mirrors the bias diode from the same gate --- an equation no DC
solution meets, so one point in 24 was realisable. Folded into the diode's group
as a ratio, 11 in 24 were.
"""

CS4b = CS4b_FORWARD + r"""

The inverse flow minimised the supply current within limits set around IHP's
design (its text states none): reference 0.57--0.63\,V, curvature $\leq 4$\,mV,
$|$TC$_{20}| \leq 50\,\mu$V/$^\circ$C, $|$line$| \leq 10$\,mV/V, PSRR $\geq 40$\,dB.
\textbf{All four SPICE candidates met every spec}; the chosen design draws
\textbf{128.3\,$\mu$A against IHP's 183.5\,$\mu$A} (30\,\% less), with 0.618\,V,
3.29\,mV of curvature over $-50\ldots100^\circ$C, 33.7\,$\mu$V/$^\circ$C, 4.3\,mV/V and
47.8\,dB. (The run also caught the inverse flow writing a sized IHP schematic in
SKY130's attribute names and units; the confirmation is now drawn per PDK.)
"""

SUMMARY = r"""
\section{Summary}

Six case studies --- five circuits, the bandgap in both PDKs --- each a design
someone else drew and taped out, were taken through the same flow: import, SPICE
baseline against the designer's numbers, a forward model scored on fresh SPICE
points, inverse sizing against the designer's specifications, and SPICE
confirmation of the sized design. Every number in this report is read from the
projects' result files.

\begin{itemize}\itemsep0pt
\item \textbf{Forward models.} The amplifier, regulator and current-source cases
  converged on the physics model alone --- CS1, CS2 and CS5 at pass 0, before any
  metric calibration, CS3 at pass 1. The two bandgaps model their drawn circuits to within a
  millivolt of reference but do not converge over their design spaces, by
  tolerances 10 to 200 times tighter than the specifications they were sized to.
\item \textbf{Inverse sizing.} Every case with a forward model produced a design
  that \textbf{met every one of its specifications in SPICE} (the designer's;
  for CS4b, whose source states none, limits set around IHP's own design) --- CS1
  (with a loop-bandwidth proxy for its line-step transient), CS2, CS4a and CS4b
  in their first SPICE round --- except CS3, whose own spec set lies outside its
  design space (as its campaign had shown), and CS5, whose startup SPICE could not
  simulate (every spec it measured was met). Against the taped-out designs: CS2 at
  47\,\% less power, CS4a with 4.4$\times$ less curvature and 9\,\% less current,
  CS4b at 30\,\% less current, CS1 at 1/20 of the gate area.
\item \textbf{CS5}, a threshold-referenced current source drawn from its published
  schematic, needed gmin stepping to find its working state in the model, then
  converged at pass 0. Its inverse design met every spec SPICE measured but drifts
  no less than the taped-out design (0.197 against 0.194\,$\mu$A): the drift is set
  by a cancellation sizing in this design space barely moves. Its startup could not
  be simulated for the sized candidates (SPICE's transient stalls) and is
  unverified.
\end{itemize}
"""

FINDINGS = r"""
\textbf{What the case studies changed in the framework}, each verified on the
5T-OTA regression anchors (unchanged to four digits):
\begin{itemize}\itemsep0pt
\item a \textbf{finger plan} --- the layout's fingers decided before the final
  solve, and modelled (CS2's drawn OTA: GBW error 11\,\% $\rightarrow$ 1.1\,\%);
\item \textbf{MOS temperature tables} and per-width temperature drift (CS4a's
  drawn bandgap exact over $-40\ldots140^\circ$C);
\item a \textbf{second PDK}, IHP SG13G2 with PSP through OSDI (CS4b: VREF on the
  bare tables 29\,mV off, with the width characterization 0.6\,mV);
\item two \textbf{inverse-flow fixes}: margins re-anchored by the candidates'
  median shortfall rather than the worst one's, and the confirmation drawn in the
  project's PDK.
\end{itemize}
"""
