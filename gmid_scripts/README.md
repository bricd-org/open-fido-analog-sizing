# gm/ID screening

One script per topology. Each reads that circuit's `config.yaml`, reads the
pre-simulated lookup tables through [PyGMID][pygmid], and returns the part of
the search space its specs leave standing — for every channel length, the range
of gm/ID that could still meet them.

Nothing here simulates. No netlist, no ngspice, no container, no files written.
A screen is a few table lookups and runs on the host.

```bash
python gmid_scripts/cs_amp.py
```

```python
from cs_amp import main

for r in main():
    print(r.length_var, r.length_um, r.gmid)
```

## What a screen is, and what it is not

The specs in `config.yaml` belong to the **whole circuit**. This turns three of
them into constraints a single transistor has to satisfy on its own:

| spec | constraint | why |
| --- | --- | --- |
| `gain_db` | Av0 ≥ 10^(gain_db/20) | no stage beats the intrinsic gain of the device carrying it |
| `gbw_mhz` | fT ≥ `FT_OVER_GBW` × gbw_mhz | the device has to be a decade faster than the loop it carries |
| `power_uw` | fT ≤ (gm/ID) × slope | the current that buys the speed has to fit the budget |

A length that cannot reach the circuit's gain or speed on its own cannot be the
one that delivers it, so failing either floor rules it out. **The converse does
not hold.** In a multi-device circuit the real gain and bandwidth come from the
whole small-signal network — several gm and gds together — so surviving the
screen is necessary, not sufficient. The output is a reduced search space, not
a sized circuit.

## The window

Av0 climbs with gm/ID while fT falls, so the two floors close in from opposite
sides: the gain floor says how weakly the device may be inverted, the fT floor
how strongly. What survives is the gm/ID span where **every constraint holds at
the same bias** — a device sits at one operating point in the finished circuit,
so clearing them at different gm/ID is no use. That makes it a single test
rather than three independent ones, and it is why a length can clear each one
somewhere and still be rejected.

### The power budget is a slope, not a height

The other two constraints sit at a fixed height. This one does not: spending
`VDD × ID` has to stay inside `power_uw`, and two more relations tie that
current to the speed the stage delivers.

```
power_uw >= VDD * ID                          the budget
ID        = gm / (gm/ID)                      what gm/ID means
gm        = 2*pi * (fT / FT_OVER_GBW) * CL    GBW = fT/FT_OVER_GBW into CL
```

Eliminating ID and gm leaves one inequality in the two quantities already
screened on:

```
fT <= (gm/ID) * power_uw * FT_OVER_GBW / (2*pi * VDD * CL)
```

So the budget buys *more* fT at higher gm/ID — a weakly inverted device reaches
a given speed on less current. Because the gbw spec puts a floor under fT, the
two cross, and that crossing puts a **floor under gm/ID** as well: nothing more
strongly inverted than `fT_min / slope` can satisfy both. Raising the budget
tilts the line up and moves that corner left.

It needs `VDD_V` and `CL_F` from `conditions` to turn power into a current, so
a circuit that caps `power_uw` without them is an error rather than a circuit
screened on two constraints — a spec that is silently not enforced is worse
than one that fails.

Conditions are written the way a netlist writes them, so `CL_F: 1p` arrives as
the string `"1p"` and not as `1e-12`. `si_float` is what turns one into the
other; it reads SPICE suffixes, including the `m`/`meg` distinction, and
returns `None` for anything that is not a number so a caller can say what is
wrong rather than crashing on it.

## Reading the tables

Every value comes from PyGMID's own `Lookup`. Nothing re-implements an
interpolation:

| call | mode | for |
| --- | --- | --- |
| `lookup('GM_GDS', GM_ID=...)` | 3 | Av0 against gm/ID |
| `lookup('GM_CGG', GM_ID=...)` | 3 | ωT against gm/ID, divided by 2π for fT |
| `lookupVGS(GM_ID=...)` | — | the gate bias each point needs |

Both quantities are ratios of table columns and the sweep variable is a ratio
too, so mode 3 covers them — the same form the FDDA_CMFB scripts use. PyGMID
does the gm/ID inversion itself.

Two things this costs, both inherent to the library:

- **Speed.** Mode 3 rebuilds a `PchipInterpolator` for every requested point,
  inside a Python loop, so a 120-point sweep over 16 lengths takes about a
  second. Hoisting that out is worth ~75× and gives bit-identical numbers, but
  it means reimplementing the lookup, which is not what these scripts do.
- **A few unanswerable slices.** To invert gm/ID PyGMID interpolates along the
  branch past the curve's peak, and at a few (L, VDS, VSB) combinations that
  branch is not strictly monotonic — sky130's L = 2 µm at VSB = 0.2 is one — so
  pchip raises. That length is dropped rather than taking the whole sweep down.
  PyGMID can also return `[]` instead of a curve, so the shape is checked.

### Why nothing needs `silence_stdout()`

PyGMID prints when it is asked for a gm/ID beyond what the table holds. Keeping
the sweep below that ceiling is enough to keep it quiet, so these scripts need
no stdout redirection — unlike a flow that looks up at computed operating
points, which cannot know in advance whether a request is in range.

The ceiling is a property of the PDK. Measured across every length, every VSB
and VDS ≥ 0.15 V in sky130A:

| table | lowest gm/ID reached | where |
| --- | --- | --- |
| `nfet_01v8` | 23.55 | L = 0.15 µm, VDS = 1.8 V |
| `nfet_01v8_lvt` | 25.65 | L = 0.15 µm, VDS = 1.8 V |
| `pfet_01v8_lvt` | 26.33 | L = 0.35 µm, VDS = 1.15 V |
| `pfet_01v8` | **21.14** | L = 0.15 µm, VDS = 1.8 V |

So a sweep stopping at gm/ID = 23 is safe for the nfets. **A pfet device needs a
lower top** — `pfet_01v8` runs out at 21.1. A script screening one should say so
in its `GMID_MAX`.

## The bias slice, and why L is not one

The tables are four-dimensional — L, VGS, VDS, VSB — so a screen is a slice
through them. VDS and VSB are continuous axes: a value between grid points is
interpolated, which is reasonable, and each script carries a default (mid-rail
VDS, zero VSB) that a caller can override.

Both are bounded by what the PDK was actually swept over, since asking outside
that extrapolates rather than interpolates:

| axis | accepted | default |
| --- | --- | --- |
| VDS | 0 to 1.8 V, **neither end included** | 0.9 V |
| VSB | 0 to 0.4 V inclusive | read from the schematic |

The VDS ends are excluded because neither is a usable operating point: at
VDS = 0 the device is not in saturation at all, and at the full rail the stage
has no headroom left. Anything outside either range is refused rather than
clamped — silently moving a requested bias hides the problem.

### VSB comes from the drawing

A transistor whose bulk is tied to its own source has no back bias, and no
amount of asking changes that. Rather than take VSB on trust, the scripts read
each device's source and bulk nets out of the `.sch` and pin VSB to 0 where
they match. Only devices whose bulk sits on a different net — a cascode, or the
input pair of a differential stage whose sources float on a tail node — take
the value the caller supplies.

For the shipped 5-transistor OTA that separates cleanly:

```
M3  S=VDD  B=VDD    tied    -> VSB = 0
M4  S=VDD  B=VDD    tied    -> VSB = 0
M1  S=net1 B=VSS    differ  -> VSB from the caller
M2  S=net1 B=VSS    differ  -> VSB from the caller
M5  S=VSS  B=VSS    tied    -> VSB = 0
```

Xschem connectivity is geometric, so this is three steps: read the placement
line for the instance origin, `flip` and `rot`; transform the symbol's pin
offsets by them; then find the wire whose *endpoint* coincides with each pin
and take its `lab=`. Wires are split at T-junctions, so a pin always meets an
endpoint rather than the middle of a segment, and no net extraction is needed.

Two details the format forces. Pin offsets are a property of the PDK symbol,
not of any design, so they live in a `PIN_OFFSETS` table — a new device type
needs a row, which comes from the symbol:

```bash
asz exec -- grep '^B 5' '$PDK_ROOT/sky130A/libs.tech/xschem/sky130_fd_pr/nfet_01v8.sym'
```

And xschem writes auto-named nets as `#net1` in a `.sch` but `net1` in a
netlist, so the prefix is stripped before the two are compared.

A pin that no wire endpoint meets is an error rather than a guess — the back
bias could not be read, and inventing one would put the whole screen at a bias
the circuit never has.

**L is different: it is a discrete variable.** A transistor is drawn at one of
the lengths the PDK characterised, and the gaps between them are wide — 0.01 µm
apart at the short end, a whole micron at the long end. Interpolating across
those gaps produces a number for a device that was never simulated, so a length
off the grid is refused rather than interpolated:

```
$ python gmid_scripts/cs_amp.py -L 0.47
error: L = 0.47 um is not a swept length; sky130A holds 0.15, 0.16, 0.17, ...
```

The default length list is that grid. If the PDK's tables are regenerated with
a different sweep, the list has to change with them.

## Which transistors get screened

Nothing is hardcoded. A variable in `config.yaml`'s `vars` whose target
parameter is `gmid` marks that instance as one the gm/ID flow sizes, and one
targeting `L` names its length knob:

```yaml
vars:
  l1:    [M1.L]
  gmid1: [M1.gmid]
```

`TopologyConfig.vars_driving("gmid")` returns `{M1: gmid1}`, so the scripts know
both which device to look up and what the caller will want its range called. A
circuit that declares no gm/ID var falls back to every sizable device in the
drawing. The model on that instance picks the `.mat` file — `nfet_01v8` →
`nfet_01v8.mat` — so a device with no table is an error rather than a guess.

## The output

`main()` returns a list of `VarRange`, one per feasible length. Each row is
labelled with the circuit's **own variable names** — the ones `config.yaml`'s
`vars` gave the knobs — so a caller can act on a result without reading the
config itself:

```python
for r in main():
    search(**{r.length_var: r.length_um, r.gmid_var: r.gmid,
              r.current_var: r.current})
```

Alongside the gm/ID span each row carries what the device delivers inside it —
`av0_lo/hi`, `ft_lo_ghz/hi_ghz` — so points can be ranked without recomputing,
and `vgs_lo/hi`, what it costs to bias. Those are reported, not screened on.

### The current span

`current_lo_a` / `current_hi_a` are in **amps**, ready for `I0.value`. Every
point in a window fixes a current, since running the stage at the GBW its own
fT allows takes `gm = 2*pi*GBW*CL`, and `ID = gm / (gm/ID)`:

- **The ceiling is the same at every length**, `power_uw / VDD`. Substituting
  the budget line `fT = slope × (gm/ID)` into that expression cancels both
  `gm/ID` and `CL`, leaving the budget current itself. It is the exact cap
  rather than the largest sampled point, and it falls at each window's *lower*
  gm/ID edge — where the budget is what cut the window.
- **The floor is one real bias**, at the window's *upper* edge. ID falls as
  gm/ID rises and as fT falls, and since fT drops monotonically with gm/ID both
  happen at the same end, so the smallest current is an operating point and not
  a corner of two independent ranges. Which spec sets that edge varies: for
  most lengths it is the fT floor, so the minimum current is the one that just
  meets the gbw spec; at short L the gain floor binds first, and the minimum
  current is higher than speed alone would ask.

`current_range` takes that floor point by point rather than from the two ends.
It agrees to within rounding while the curve is monotonic, and stays right if
one ever turns — at which point the corner would be a bias the device cannot
actually reach.

Values are rounded on the way out: a grid length read off a `.mat` comes back as
`0.16999999999999998`, and a caller setting `M1.L` wants `0.17`. The rounding is
far finer than the sweep step, so no bound moves anywhere it matters — currents
get far more places than the rest, since 100 µA is `1e-4` and four decimals
would erase it.

An empty list means nothing survives — an answer about the circuit, not a
failure. Only things that make the screen impossible at all, such as a missing
topology or a model with no lookup table, raise `SizingError`.

## The forward direction

`<topology>_forward.py` runs the other way: give it a gm/ID, a length and a
drain current and it returns what they buy. No search, one lookup per quantity
and some arithmetic.

```python
from cs_amp_forward import main
r = main(gmid=10.0, length=0.5, current=100e-6)
print(r.gain_db, r.gbw_mhz, r.power_uw)
```

On the command line the three inputs are named after the circuit's own `vars`,
so it asks for the same things the inverse script hands back:

```bash
python cs_amp_forward.py --gmid1 9.0504 --l1 0.17 --ib1 100u
```

The flags are derived from `config.yaml` at startup, so a topology whose
variables are called something else gets those names instead; one that declares
no `vars` falls back to `--gmid`, `--length` and `--id`. The Python signature
keeps the generic `gmid=` / `length=` / `current=` either way, since a library
API should not change shape with the circuit it is pointed at. The names it was
given come back on the result as `gmid_var` / `length_var` / `current_var`, so
a caller can map the answer onto the same variables it set.

| output | from |
| --- | --- |
| `gain_db` | `20*log10(Av0)`, `Av0 = lookup('GM_GDS', GM_ID=..., L=...)` |
| `gbw_mhz` | `gm / (2*pi*(CL + Cdd))`, with `gm = (gm/ID) * ID`, `CL` from `conditions` and `Cdd = gm / lookup('GM_CDD', ...)` |
| `power_uw` | `VDD * ID`, `VDD` from `conditions` |
| `w_um` | `ID / lookup('ID_W', ...)` — the width to draw |
| `vgs_v` | `lookupVGS(GM_ID=...)` — the gate bias it needs |

`gm/ID` is in S/A, so `gm = (gm/ID) * ID` comes out in siemens with no scaling.

The load's own drain capacitance is in the GBW because it is not small: at
1 mA a 0.5 µm device carries a few hundred fF against a 1 pF load, and leaving
it out overstates GBW by that ratio.

### The drain current is a variable too

A current-source load sets the drain current directly, so ID is a knob of the
circuit exactly as L and gm/ID are — and `config.yaml` names it the same way:

```yaml
vars:
  ib1: [I0.value]
```

That var is what the `--ib1` flag is called after, and the flag is **required**,
like `--gmid1` and `--l1`: all three variables are stated, none inferred. The
`value` drawn on `I0` is a starting point for a search, not something the
command line quietly falls back on — omitting it would hand you the drawn 1 mA,
five times over the 360 µW budget, without saying so. The Python API still
takes the drawn value when `current=None`, which is where a default belongs.

If the var names a source the drawing does not have, the script says so rather
than falling back — a variable that reaches nothing is a config error, not a
default. With no var naming one, an unambiguous single source in the drawing is
still taken, and the flag keeps its generic name `--id`.

Currents are accepted in SPICE notation, so `--ib1 100u` and `--ib1 100e-6`
both work and the flag reads the way the schematic writes it.

It shares `check_lengths` and the bias handling with the inverse script, so L
is still discrete and VSB still comes from the drawing. It does **not** read
the circuit's specs: it reports what the choice gives and stops there. Whether
that is good enough is the caller's question, and `config.yaml` already holds
the answer.

The two directions do agree on gain, as they must — the inverse keeps points
where `Av0 >= 10^(gain_db/20)` and the forward reports `20*log10(Av0)`, so a
gm/ID inside an inverse window always comes back above the gain spec. Neither
script has to compare them for that to hold.

Stepping *outside* a window says less than it used to, though, now that the
budget bounds it too: a point below the window's lower edge is usually outside
on power, with a perfectly good gain. The power figures are not the same
either. The forward pass multiplies `VDD` by the current **you gave it**,
while the screen asks what current the device *would* draw to run at the GBW
its own fT allows. Ask the forward pass for a small enough `ib1` and it will
report a power the screen ruled out — at a GBW well under what the fT floor
was protecting.

### Accuracy is dominated by the VDS you pick

Both directions cut the tables at one VDS, and the finished circuit settles
wherever its bias puts it — which need not be the slice you asked for. For the
shipped `cs_amp`, sized at gm/ID 6.75, L = 0.5 µm and ID = 1 mA:

| | gain_db | gbw_mhz |
| --- | --- | --- |
| forward at VDS = 0.9 V (mid-rail default) | 38.25 | 1036 |
| forward at VDS = 0.367 V (where it actually sits) | 27.18 | 1024 |
| ngspice | **25.53** | **961** |

GBW is within ~8% either way, because it depends on gm, which the current
source fixes. Gain is off by 12.7 dB at the default slice and 1.6 dB at the
true one, because it depends on gds, which collapses as the device approaches
triode. `asz run <design> -t <si|di>so_amp_OP` reports `vout_v`; for a
single-stage amp that *is* the device's VDS, so feeding it back with `--vds`
turns an estimate into a good one.

The corollary for the inverse screen: its feasible ranges are computed at the
same assumed slice, so treat them as a shortlist to simulate, not as a verdict.

## Adding a script for another topology

Copy the existing one and change `DESIGN`. The flow reads whatever that
topology's `config.yaml` declares, so it needs no other edits — but check
`GMID_MAX` against the device type, as above.

[pygmid]: https://github.com/dreoilin/pygmid
