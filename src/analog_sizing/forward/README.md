# The forward model

`asz forward <project>` turns a drawn topology into a **calibrated surrogate**: a
model that takes a design point in the gm/ID domain and returns, in milliseconds,
the transistor sizes that realise it and the metrics SPICE would measure on them.
It is the first half of Murmann's suggested design flow — *baselining*: find a
model that describes the key metrics with reasonable accuracy, and calibrate it
against SPICE — and the thing the inverse step ([sizing for specs](../inverse/README.md)) searches.

![The forward flow at a glance](../../../docs/figures/forward-workflow.png)

- [What the model is](#what-the-model-is)
- [Level by level](#level-by-level)
- [Calibration](#calibration)
- [The loop](#the-loop)
- [What it produces, and how to use it](#what-it-produces-and-how-to-use-it)
- [Measured on the 5T OTA](#measured-on-the-5t-ota)
- [Limits, and what comes next](#limits-and-what-comes-next)
- [References](#references)

## What the model is

Textbook design equations are written per topology, by hand, and are often
quietly wrong in modern processes — Murmann's two-stage example predicts 83.6°
of phase margin with the first-order equations against 76.4° in SPICE [1]. Two
things make hand equations inaccurate: the transistor model, and the circuit
approximations. This model removes both by construction, for any topology:

- **the transistor** is the lookup table — every small-signal quantity tabulated
  by ngspice from the PDK's own BSIM models, used as ratios to the drain current
  (gm/ID, gds/ID, Cgg/ID, ...) [2];
- **the circuit** is not approximated at all: the model reads *the same deck SPICE
  simulates* — testbench and topology together — and solves its DC operating
  point and its small-signal network exactly, with the tables standing in for BSIM.

What remains between the model and SPICE is what the tables do not know — chiefly
that they were swept at one width (5 µm), while sky130's model cards are binned by
width and length. Calibration closes that in two tiers: the first measures it, the
second fits whatever is left.

The model's **inputs are the gm/ID-domain design variables** declared in
`project.yaml` — one gm/ID and one L per group of matched transistors, and the
bias currents — the knobs of Jespers & Murmann's sizing method [2] and of the
"forward evaluation" in [1]. Widths, bias voltages and every node voltage are
solved, not chosen. Where gm/ID cannot tell a bias apart — sky130's 5 V nfet has
a flat 17–19 S/A across all of weak inversion — a group is placed by its current
density ID/W instead (`id_w:`); where the bias current comes from outside the
circuit, its currents are mirror ratios (`ratios:`); and a resistor that sets a
circuit's behaviour (a bandgap's) can be a variable too (`resistors:`), its value
turned into the PDK resistor's length for SPICE. So can a sky130 MIM capacitor
(`capacitors:`, e.g. a Miller capacitor), drawn for SPICE as the square of its value.

**Bipolar transistors** are level 0 the same way: a table swept in SPICE
([bjtsweep.py](bjtsweep.py), read by [bjt.py](bjt.py)) of IC, IB and every
small-signal quantity over VBE, VBC and *temperature*, so a testbench's
`dc temp` sweep (a bandgap's curvature and drift) runs on the model too — the
bipolars at each temperature, the MOS tables at the deck's.

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":300}}}%%
flowchart TB
    subgraph PAGE[" "]
    direction TB
        IN["`**design point**
gm/ID and L per group · bias currents`"]
        L0["`**level 0 · device** — lut.py, characterize.py
lookup tables, shifted to each transistor's W`"]
        L1["`**level 1 · bias** — dc.py
DC solve: widths, bias sources, node voltages`"]
        L2["`**level 2 · small signal** — smallsignal.py
gm, gds, C, noise of every device → AC, noise`"]
        L3["`**level 3 · metrics** — control.py, measure.py
each testbench's own measurement code`"]
        L4["`**level 4 · calibration** — calibrate.py
per-metric residual, refitted every pass`"]
        OUT["`**sizes + metrics**
W, L, bias values · gain, GBW, PM, ...`"]
        IN --> L1
        L0 --> L1
        L1 --> L2 --> L3 --> L4 --> OUT
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef input fill:#dcfce7,stroke:#15803d,stroke-width:1.5px,color:#000000
    classDef work fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef out fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    class IN input
    class L0,L1,L2,L3,L4 work
    class OUT out
```

## Level by level

| Level | Module | What it does |
| --- | --- | --- |
| deck | [circuit.py](circuit.py) | Flattens a testbench deck — PDK transistors, PDK xhigh_po resistors and MIM capacitors (as an ideal R or C of the model's nominal value, within 0.01 % of SPICE; a resistor with its temperature coefficients about its tnom — IHP's rppd always, xhigh_po under `pdk_fixes: [xhigh_po_tc]`), V/I sources, R, C, L, the XSPICE `limit` servo — with every DUT element keeping its schematic name (`XM1` → `M1`). Also reads the deck's `.control` block: sweeps, output probe (a node, or `v(OP) - v(ON)`), `fspot`, MEAS keys |
| 0 · device | [lut.py](lut.py) | The tables (`lookup_tables/sky130_lookup/*.mat`, W = 5 µm). Current density as `exp` of a bilinear interpolation of log(ID/W) in (VGS, VSB), linear in VDS; every ratio in the form that is smooth in (VGS, VSB) — gm/ID, gds/ID and thermal noise as they stand, a capacitance per width (C/W), flicker noise as SFL/ID ÷ ID/W (`DENSITY_POWER`) — then linear in VDS. Lengths are never interpolated — a design's L is one of the table's own. Also reads each model card's flicker exponent `ef` from the PDK |
| 0 · the tables themselves | [techsweep.py](techsweep.py) | Sweeps a transistor type in SPICE into a table of the same format (`asz tables`): one ngspice run per length, a one-point noise analysis at each (VGS, VDS, VSB). Matches the original 1.8 V tables to their 4-digit rounding; it made the 5 V tables (`nfet_g5v0d10v5`, `pfet_g5v0d10v5`), which also hold the transcapacitances (CDG, CSG, CDS, CSD) and the drain-to-bulk current (ISUB). `asz tables <device> --temperatures` sweeps an existing table's currents (ID, ISUB) on its own grid at −55 … 165 °C into `<device>_temp.npz`, which `lut.table_at` reads: the transistor at any temperature, as a cubic through the four nearest |
| 0 · device, at its width | [characterize.py](characterize.py) | Tier 1 of the calibration, below: the measured VGS shift and gm, gmb, gds and capacitance factors of every transistor at its own finger width, L, VDS and VSB, and the share of Cdd and Css one diffusion strip carries |
| the finger plan | [fingers.py](fingers.py) | How each transistor is drawn — nf fingers to an instance, m rows — from its total W and L: the most nearly square block, finger width in range, even counts, matched devices on one unit finger. Every transistor is looked up at its finger width, its Cdd and Css less what its shared strips save; every deck carries the same nf and m |
| 1 · bias | [dc.py](dc.py) | Newton on KCL with table currents — MOS and bipolar — vectorised over design points. **Design mode**: unknowns are node voltages, one width per group and every solved bias source; equations add "the group's first transistor is at its gm/ID", "each solved current is met" and "each pinned node is at its voltage". **Analysis mode**: widths and sources given (the drawn circuit, or a SPICE point). The Jacobian is stamped as SPICE stamps it — each transistor differentiated at its own terminals, all of one device type in one table read — so an iteration costs five table reads whatever the circuit's size |
| 2 · small signal | [smallsignal.py](smallsignal.py) | At the operating point, every transistor's gm, gmb, gds, Cgs, Cgd, Cgb, Cdb, Csb — or, where the table has the transcapacitances, BSIM's whole non-reciprocal capacitance matrix — the drain-to-bulk current's conductances, and noise (Sth + Sfl/f^ef) from the tables; the rest of the deck stamped as SPICE would. One complex MNA solve per frequency for AC; one adjoint solve per frequency for noise |
| 3 · metrics | [control.py](control.py) | An `op`, `ac` or `dc temp` testbench's own `.control` code — `let`, `meas ac/dc ... find/when`, `maximum`/`minimum`/`deriv`, `echo MEAS` — run on the model's operating point, AC solution or temperature sweep, interpolating as ngspice does. Any measurement a testbench writes is measured on the model the same way, with nothing to register |
| 3 · metrics | [measure.py](measure.py) | A noise testbench: its sweep, output (a node or a differential pair), input source and `fspot` read from the deck; the density at `fspot` and the integral as a power law between points, as ngspice integrates |
| 4 · calibration | [calibrate.py](calibrate.py) | Tier 2, below: the per-metric residual, and the `Surrogate` |
| | [model.py](model.py) | `ForwardModel`: the levels in order, design and analysis mode, validity checks |
| | [spice.py](spice.py) | The reference: the same decks at a point's sizes, run in parallel in the container, with every transistor's SPICE operating point probed |
| | [flow.py](flow.py) · [report.py](report.py) | The loop, `surrogate.json`, `samples.csv`, `report.md` and its plots |

Three details that matter more than they look:

- **The finger plan comes before the final solve.** Design mode solves each
  point with one finger per transistor, plans the fingers from the widths that
  gives, and solves again from there with them (twice more if the plan moves;
  `FINGER_ROUNDS`). The finger width matters: ngspice bins and scales a
  multi-finger transistor by W/nf, so a 160 µm pair drawn as 8 × 20 µm is eight
  20 µm transistors — against one 160 µm instance, CS1's drawn OTA came out 11 %
  low in GBW, 4.6° high in PM; looked up at its drawn finger, 1.1 % and 0.8°.
  And fingers share diffusion: an inner strip serves two gates, so at 8 fingers
  the drain junction falls to 40 % of 8 separate fingers', the source's to 60 %.
  A junction is `strips × S + fingers × G` (S: a strip's area and outer
  sidewall, G: the gate-edge sidewall) — exact in BSIM4 (`permod = 1`), and the
  PSP junction (IHP) has the same form — so one and three fingers in the
  characterization fix S for any count. The plan adds one warm-started solve
  per point (4.1 s against 3.9 s for 200 points of the 5T OTA).

- **The flicker exponent.** The tables hold flicker noise at 1 Hz only. sky130's
  `nfet_01v8` has `ef = 0.84`, not 1, so scaling it as 1/f puts the 1 kHz noise
  density 40 % low on the drawn 5T OTA. Read from the PDK, the model lands within
  0.02 % of SPICE.
- **Validity.** A point is kept only if the DC solve converges, every transistor
  has VDS ≥ 2/(gm/ID) (less `forward.saturation_margin`), every width is within
  `forward.width_limits` (0.42–500 µm by default) and every metric is defined.
  The others are reported with the reason and replaced by fresh draws. A DC
  failure names the equation left unmet (`no DC solution: pcasc gm/ID`), and a
  gm/ID above what the device reaches at that L is caught before the solve.
  "What the device reaches" is the gm/ID peak where the channel carries at
  least 0.1 nA/µm (`lut.J_FLOOR`): sky130's 5 V nfet climbs back from 17 to
  28 S/A below VGS ≈ 0.3 V, on 1e-14 A/µm of leakage, a branch no design uses.
- **Where Newton starts.** A point that does not converge is started again:
  first from the drawn circuit's own operating point (a regulator's pass device
  carries the load, not a bias current — the generic guess sizes it a thousand
  times too small and the loop runs away); then from shifted VGS (`RETRY_VGS`),
  as gm/ID is not monotonic in VGS everywhere — under body bias sky130's
  `pfet_01v8` at L = 0.3 µm flattens near 17 S/A for VSG 0.85–1.0 V, and Newton
  can stall on the wrong side of the plateau; last with damped
  (Levenberg–Marquardt) steps. Every other bench starts from the bias bench's
  solution, terminal by terminal — in each copy it holds — under its own
  supplies, then from its own DC walk.
- **The drawn circuit's own start.** That operating point is solved from the DC
  walk, then by gmin stepping; where both miss it — a reference with a startup
  circuit has a second DC state, and CS6's beta multiplier landed in it — the
  build's record of SPICE's operating point at the drawn sizes (`nodeset` in
  `model.json`, one ngspice `op` of the bias deck, SPICE's `.nodeset` in spirit)
  starts Newton. A model saved without one behaves as before.

## Calibration

The model plays the *coarse* model and SPICE the *fine* one, and the gap is
closed by **space mapping** [3, 4] — in two tiers, each where its error arises.

**Tier 1 — the device, measured** ([characterize.py](characterize.py)). sky130's
model cards are binned: six width bins (edges 0.42, 0.55, 1, 3, 5, 7 µm, read from
the PDK) by eight length bins, each with its own parameters, interpolated in 1/W
and 1/L inside the bin and discontinuous at its edges. A transistor of another
width is not the table's: on the 5T OTA, nfets lose up to 20 % of their current
below 1 µm, pfets gain up to 100 % (the reverse narrow-width effect), and the
output conductance moves by ±20 %. No smooth law in W follows the bin edges — a
fitted ΔVth(W, L) plateaued at ~3 mV rms, which is ~8 % of current at p90.

So the flow *measures* it, once per device type, when the model is built: one
ngspice operating-point run places a transistor at every width of a grid that
samples **each bin separately** (lower edge, interior, just below the upper
edge), at every length the design space uses, three inversion levels, three VDS
and two VSB (`forward.characterize_vds`, `characterize_vsb` and `characterize_gm_id`
widen them: CS6's triode resistor runs at ~2 S/A and 70 mV, where the default
levels and VDS points extrapolate the shift by 11 % of its current). Against the table at the same terminal voltages, each one gives

```
ΔVth      the VGS shift that makes the table carry SPICE's current      (bisection)
factor_q  SPICE's q over the table's, for q = gds, gm, gmb, Cgs, Cgd, Cgb, Cdd, Css
          (and Cdg, Csg, Cds, Csd for a table with the transcapacitances)
```

with the capacitances composed exactly as the tables compose them
(intrinsic + overlap, + junction for Cdd and Css — checked against the table at
5 µm). The model shifts every table lookup by ΔVth and scales gm, gmb, gds and
every capacitance by its factor, interpolating in 1/W **within** a bin — never across
an edge — linearly in VGS, VDS and VSB, and exactly in L. The capacitance factors
turn out to be ≈ 1 (the tables' capacitance per amp hardly depends on W); the
VGS shift and the gds factor are what matter, and at short L the gm factor: there
the bins differ in more than threshold, and a 21 µm × 0.5 µm 5 V PMOS at the
shifted VGS has 5 % less gm/ID than SPICE's — CS1's GBW error, one for one. (A
table with the drain-to-bulk current has its shift fitted to the channel's
current, `@m[id]`; the others to the drain terminal's.)

**Tier 2 — the metrics, fitted** ([calibrate.py](calibrate.py), *output space
mapping*). What remains is fitted per metric as a residual of the tier-1 model,
in the coordinates the physics is smooth in — each group's gm/ID, log L and log W,
and each current's log:

```
absolute metrics (dB, °, V):         y = y_model + r(x)
relative metrics (MHz, µA, nV/√Hz):  y = y_model · exp(r(x))
```

`r` is chosen by 5-fold cross-validation among *none*, *offset*, *linear* and
*quadratic* (ridge-regularised); a more complex form must beat a simpler one by
5 %, and never uses more terms than half the data, so a metric the model already
gets right is left alone. It is refitted on every SPICE point after every pass.

This is the same structure as the recent LLM-for-sizing work — a deterministic
calibration from operating-point simulations plus a prediction-error feedback
loop [5], equations repaired against SPICE until each metric is inside a
tolerance across the design range [6] — with the equations generated from the
netlist rather than by an LLM, and the device calibration measured rather than
inferred.

## The loop

```mermaid
%%{init: {"theme":"base","themeVariables":{"fontFamily":"Arial, Helvetica, sans-serif","fontSize":"14px","primaryColor":"#ffffff","primaryTextColor":"#000000","primaryBorderColor":"#000000","lineColor":"#000000","textColor":"#000000","clusterBkg":"#ffffff","clusterBorder":"#000000","edgeLabelBackground":"#ffffff"},"htmlLabels":false,"flowchart":{"htmlLabels":false,"curve":"stepAfter","nodeSpacing":20,"rankSpacing":30,"padding":12,"wrappingWidth":300}}}%%
flowchart TB
    subgraph PAGE[" "]
    direction TB
        B["`**build** — the decks; tier 1: characterize every device type`"]
        BL["`**baseline** — the drawn circuit: model vs SPICE`"]
        D["`**draw** fresh design points (Latin hypercube)
size them with the current surrogate`"]
        S["`**SPICE** — the same decks at those sizes`"]
        E["`**score** — p90 error on these unseen points`"]
        R["`**refit** tier 2 on every SPICE run so far`"]
        Q["`**inside every tolerance?**
or max_passes reached`"]
        O["`**save** surrogate.json · samples.csv · report.md`"]
        B --> BL --> D --> S --> E --> R --> Q
        Q -->|"no: next pass"| D
        Q -->|"yes"| O
    end
    style PAGE fill:#ffffff,stroke:#ffffff
    classDef work fill:#dbeafe,stroke:#1d4ed8,stroke-width:1.5px,color:#000000
    classDef cont fill:#fef3c7,stroke:#b45309,stroke-width:1.5px,color:#000000
    classDef out fill:#ede9fe,stroke:#6d28d9,stroke-width:1.5px,color:#000000
    class B,BL,D,E,R,Q work
    class S cont
    class O out
```

Each pass is scored **before** its points are used for fitting, so the reported
error is always on points the surrogate had never seen — the number the inverse
step can rely on. The tolerance is checked against the 90th percentile of |error|.

## What it produces, and how to use it

`asz forward <project>` runs it all; `--passes`, `--initial`, `--per-pass` override
`project.yaml` for one run, and `--report-only` rebuilds the report and its figures
from a finished run's saved results without touching SPICE.

`projects/<name>/results/forward/`:

| File | Holds |
| --- | --- |
| `report.md` | the workflow; the drawn circuit through every level against SPICE; what tier 1 measured; every pass — what was drawn and rejected, each model version's error, what tier 2 chose, the worst points; and where the error is left |
| `surrogate.json` | the calibration (both tiers), the design space, tolerances, every pass's statistics |
| `model/` | the testbench decks the model reads, `model.json`, and `devices.json` (tier 1) — so the surrogate loads without the container. The next build reuses a device's characterization from it when the sweep is the same and it was measured at the current `characterize.FORMAT` |
| `samples.csv` | every SPICE point: design variables, sizes, SPICE, surrogate and uncalibrated values |
| `plots/` | `anatomy.png`, `devices.png`, `coverage.png`, `pass-<k>.png`, `convergence.png`, `parity.png`, `residuals.png` |
| `baseline_curves.json` | the drawn circuit's AC and noise curves, model and SPICE |
| `spice/` | every SPICE deck and log (git-ignored, regenerated) |

```python
from analog_sizing.forward import load_surrogate

s = load_surrogate("5t-ota")
ev = s.predict({"pair.gm_id": [16], "load.gm_id": [9], "tail.gm_id": [14],
                "pair.L": [0.5], "load.L": [0.5], "tail.L": [0.5], "I_tail": [20e-6]})
ev.metrics      # {'gain_db': array([...]), 'gbw_mhz': ..., ...}  calibrated
ev.sizes        # {'M1': {'W': ..., 'L': ...}, ..., 'V1': {'value': ...}}
ev.valid        # realisable (DC solution, saturation, widths)
```

Thousands of points evaluate in seconds, vectorised — the inverse step can sweep
or optimise over it freely and check only its final answer in SPICE.

## Measured on the 5T OTA

`asz forward 5t-ota`: 7 design variables, 40 + 2 × 24 = 88 SPICE points × 3
testbenches, ~11 minutes with the width characterization. **Converged at pass 2**: every metric inside its
tolerance on points the surrogate had never seen. The full run, pass by pass,
with every figure:
[projects/5t-ota/results/forward/report.md](../../../projects/5t-ota/results/forward/report.md).

**The drawn circuit**, before any metric calibration (tables + width
characterization), against SPICE: gain −0.02 dB, GBW +0.24 %, PM +0.19°, supply
current −0.02 %, Vout −0.2 mV, noise +0.21 %.

**Across the design space**, the 90th percentile of |error| on fresh points in the
last pass — what each layer buys:

| metric | bare tables | + width characterization | + metric calibration | tolerance |
| --- | ---: | ---: | ---: | ---: |
| gain | 1.70 dB | 0.27 dB | **0.15 dB** | 0.5 dB |
| GBW | 20.7 % | 1.9 % | **0.8 %** | 3 % |
| phase margin | 1.86° | 2.02° | **0.90°** | 1° |
| supply current | 22.6 % | 0.85 % | **0.57 %** | 3 % |
| Vout | 57 mV | 1 mV | **1 mV** | 15 mV |
| noise at 1 kHz | 6.9 % | 3.0 % | **1.7 %** | 3 % |

The width characterization does the DC-driven metrics on its own — supply
current and Vout need no fitting at all; the metric calibration does the rest.
What it still has to correct says where the physics is incomplete: noise (3.0 %
before it — flicker noise is binned and not yet characterized) and phase margin
(2.0° — the transcapacitances the tables cannot hold). See *Limits* below.
Tier 2 absorbs that phase-margin error on random points, but not near the pair's
fT: the campaign's designs above 40 MHz GBW see it over-predicted by up to 4.8°.
Until 30 Nov 2026 this build reused a 5 Nov width characterization without the
GM and junction factors (`characterize.FORMAT` now refuses it) and needed 4 passes
and 136 points.

Three bugs the reports made visible on the way, all fixed: the characterization
once interpolated along a falling VGS axis (device currents 5 % off at SPICE's own
bias, 12 % for short tails), and the diode load's VDS sat above the top of the
VDS grid; and the tables interpolated C/ID straight between VSB points, where in
weak inversion the current falls by a decade per ~0.1 V — the 5 V nfet's Cgs came
out 2.2x at VSB = 0.2 V, and the LDO's phase margin 30° optimistic at its widest
loop bandwidths. The device-level check that found them — the characterized table's
current at SPICE's own terminal voltages, per transistor — now reads 2–3 % p90.

**The cs-amp** converged at pass 3 — gain 0.06 dB, GBW 0.66 %, PM 0.995° (p90 on
fresh points), from 1.0 dB, 4.7 % and 10.7° for the bare tables:
[projects/cs-amp/results/forward/report.md](../../../projects/cs-amp/results/forward/report.md).
On the way the flow found that **ngspice itself does not converge** at about half
its points: the testbench biases the stage with a high-gain servo loop, and from a
zero initial input the ideal current-source load drives the output to tens of
volts — after which ngspice runs AC on that operating point and prints numbers
anyway. The flow detects this (the log's convergence failure, or a probed
transistor whose SPICE current is far from the circuit's) and excludes those
points; the testbench needs a `.nodeset` on its input to fix it at source.

**The FDDA** (`fdda-ina`: 23 transistors, 20 design variables, a CMFB loop;
the model measures three of its five testbenches) **converged at pass 3** —
gain 0.31 dB, GBW 1.2 %, PM 0.58°, power 0.4 %, output common mode 3 mV,
noise 2.9 % (p90 on fresh points, 150 SPICE points):
[projects/fdda-ina/results/forward/report.md](../../../projects/fdda-ina/results/forward/report.md).
Drawn in fingers 1 to 20 µm wide (the `auto` finger plan), with an input pair
~300 µm wide in all and cascodes ~1 µm, every device sits away from the tables'
5 µm, and the bare tables miss the operating point of most unseen designs (p90
70 dB in gain, 0.35 V in output common mode); the width characterization alone
brings gain, GBW, PM and noise to 0.27 dB, 2.2 %, 3.2° and 3.3 %. At the study's
own sizes the model is within 0.06 dB, 0.07 %, 1.0°, 0.01 %, 2 mV and 1.6 % of
SPICE, every transistor's current
within 4.2 %. What it took to get there is in the solver: a design space where a
third of the points has no headroom for the tail, node-voltage design
variables, and a stamped Jacobian (~50 ms a point, from ~1 s).

**The LDO** (`ldo`: PMOS pass device carrying 10 mA, a 5T-OTA error amplifier,
nine design variables; benches with four and two copies of the circuit):
[projects/ldo/results/forward/report.md](../../../projects/ldo/results/forward/report.md).
At the drawn sizes the model is within 0.5 mV of SPICE on output, 0.65 % on
ground current, 0.006 dB on loop gain, 0.13° on phase margin and 0.002 dB on
PSRR. Its first build left three metrics outside an *absolute* tolerance —
dropout (1.3 against 1 mV), line regulation (4.3 against 1 mV/V), PSRR (1.25
against 1 dB) — and the diagnosis showed why: dropout and line regulation span
0.2–900 across the space (most of it drops out at 1.4 V), and their error is
*relative* (median 0.5 % and 1.8 %), which no absolute tolerance can capture.
The rebuild gives them **mixed tolerances** — `"5% + 1"`, the larger of 5 %
and 1 unit, calibrated in the matching soft-relative space — and samples the
width characterization at 15 VDS points instead of 7. Now ten of eleven
metrics are inside tolerance (last pass, p90: dropout 2.2 %, PSRR 0.87 %,
loop gain 0.20 dB, UGF 1.7 %, phase margin 0.25°, Iq 0.32 %, load regulation
0.04 mV/mA). **Line regulation is not**: 5.3–8.6 % against 5 %, with the denser
VDS grid making no difference — the error is elsewhere (the next suspects:
the tables' own VDS interpolation, and the VGS shift's three inversion
levels, for the error amplifier's mirror whose VDS the supply moves). What
made the LDO solvable at all: design mode restarts a failed point from the
drawn circuit's own operating point, and every multi-copy bench starts from
the bias bench's solution, copy by copy.

## Limits, and what comes next

What each one would buy is visible in the report's per-pass tables and its
*Where the error is left* section.

- **Transcapacitances, in the 1.8 V tables.** BSIM's intrinsic charge model is
  non-reciprocal (Cdg ≠ Cgd). Tables swept by `techsweep.py` (the 5 V ones) hold
  the rest of the matrix — CDG, CSG, CDS, CSD — and the model stamps it whole;
  the 1.8 V tables predate them and get the five reciprocal capacitances. There
  the drawn 5T OTA's phase leaves SPICE's above ~100 MHz, 6× its unity-gain
  frequency — a degree or two of phase margin. On CS2's LDO, a 1 mm input pair at
  a few µA (fT ≈ 2 MHz under an 8 MHz loop) had put SPICE's phase margin 30° below
  the reciprocal model's; with the matrix, p90 on fresh points fell from 11.5° to
  1.2° (1.9° at the load step's top, from 16.8°) — before any metric calibration.
  Re-sweeping the 1.8 V tables would bring them in line (and move the 5T OTA
  anchors).
- **Drain-to-bulk current** (impact ionization, GIDL) is in the tables swept with
  `ISUB`: a current of its own from drain to bulk, in DC and AC alike, since it
  rises steeply with VDS — for a 5 V device at 2.5 V its slope is twice gds.
  `@m[gds]` holds the channel only, so without it CS2's supply rejection came
  out up to 5 dB optimistic (p90 1.36 dB; with it 0.62 dB, and line regulation
  4.9 % from 6.1 %). The 1.8 V tables have none.
- **Temperature is DC only.** A `dc temp` sweep re-solves the network at each
  temperature — the PNP tables there, and every transistor's current from its
  table's currents over temperature (`<device>_temp.npz`, where swept), shifted
  by its finger width's own drift: sky130's bins each have their own kt1, ute and
  ua1, so the width characterization of a project that sweeps temperature
  measures the shift at every temperature of the tables too. The small-signal
  ratios stay at 27 °C, so an AC or noise bench run hot or cold is the
  27 °C transistor at the hot current. A bandgap's OTA offset reaches VREF
  times R_out/R_ptat (~10×) — CS4a's case for all of this.
- **The finger plan is a rule, not a layout.** It knows a finger's pitch (L +
  0.29 µm) and nothing of guard rings, dummies, well spacing or routing; it makes
  each transistor's block compact and matched devices alike, and leaves
  placement to the layout step. It does not search: a plan that served a metric
  better (fewer fingers for less drain capacitance) is not considered. Gate
  resistance, which grows with the finger width, is not modelled.
- **Flicker noise is not characterized per bin.** The flicker coefficient is
  binned like everything else; tier 2 absorbs it today. A noise sweep in the
  characterization (one `.noise` per bias point) would measure it.
- **The characterization grid.** VDS is sampled at 0.2, 0.5 and 1.0 V and VSB at
  0 and 0.3 V; a transistor far outside (VSB > 0.3 V, deep triode) extrapolates.
  Points the model rejects (VDS < 2/(gm/ID)) never reach SPICE.
- **Supported elements** are those the shipped testbenches use. A new element kind
  (E, G, F, H sources, other XSPICE blocks) needs a stamp in `dc.py` and
  `smallsignal.py`; a new analysis kind (`tran`, `dc` sweeps, `.temp` loops)
  needs a solver beside `op`/`ac`/`noise` — slew rate, settling and temperature
  coefficients are out of reach until then.
- **Process corners** (`corners: [tt, ss, ff]` in `project.yaml`,
  [docs/multicorner.md](../../../docs/multicorner.md)). Design mode solves at
  `conditions.corner`; every other corner evaluates the same sizes on its own
  tables (`lookup_tables/<pdk>/<corner>/`), width characterization
  (`devices_<corner>.json`) and tier 2, and every fresh point is simulated and
  scored at every corner. The model has converged only when every corner is
  inside tolerance. The cost is about × the corner count. Tables exist for
  sky130's `nfet_01v8`/`pfet_01v8` at ss and ff so far (`asz tables <device>
  --corner <c>`, no temperature tables), so `projects/5t-ota-corners` is the
  only project that uses it: drawn design within 0.5 % of SPICE at each corner;
  after four passes tt and ff inside every tolerance, ss at p90 3.8 % on GBW and
  4.6 % on supply current (3 % tolerance). Voltage and temperature corners are
  not in it.
- **Mismatch.** The model, like a nominal SPICE run, is symmetric: CMRR, PSRR of
  a fully differential output and offset come out unbounded (SPICE: its ~200 dB
  floor). They need a mismatch analysis (Pelgrom σ per device, propagated through
  the same small-signal network) before they can be modelled; until then the
  inverse flow checks such specs in SPICE only.
- **Design mode needs a well-posed bias.** Every solved current needs a source to
  solve, and every group's gm/ID needs a free width. A multi-stage amplifier whose
  output DC level the testbench leaves floating (open loop) has no unique
  solution — in SPICE either; its testbench should close a DC loop, as
  `siso_amp_AC` does.
- **Interpretable equations.** The model is exact for its network but not a set of
  closed-form expressions. Symbolic forms (dominant poles, A0 = gm/Σgds) can be
  derived from the same network for insight, or proposed by an LLM [5, 6] and
  checked against this model rather than against SPICE.
- **The inverse step** — specs in, sizes out — searches this surrogate and verifies
  only its answers in SPICE: [../inverse/README.md](../inverse/README.md).

## References

1. B. Murmann, "Practical Aspects of Script-Based Analog Design Using Precomputed
   Lookup Tables," *ISCAS*, 2024. doi:10.1109/ISCAS58744.2024.10558027
2. P. G. A. Jespers and B. Murmann, *Systematic Design of Analog CMOS Circuits
   Using Pre-Computed Lookup Tables*. Cambridge University Press, 2017.
3. J. W. Bandler et al., "Space mapping: the state of the art," *IEEE Trans.
   Microwave Theory Tech.*, 2004.
4. S. Koziel, J. W. Bandler, K. Madsen, "A space-mapping framework for engineering
   optimization: theory and implementation," *IEEE Trans. MTT*, 2006.
5. A. J. Bujana, A. I. Karsilayan, "A Self-Calibrating Framework for Analog Circuit
   Sizing Using LLM-Derived Analytical Equations," arXiv:2604.07387, 2026.
6. S. Ghosh, R. Harjani, S. S. Sapatnekar, "NEMESIS: NEtlist-Driven Modeling and
   Equation Synthesis with Inversion-Aware SPICE Anchoring," arXiv:2607.05657, 2026.
7. A. A. Youssef, B. Murmann, H. Omran, "Analog IC Design Using Precomputed Lookup
   Tables: Challenges and Solutions," *IEEE Access*, 2020.
