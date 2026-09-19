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

The specs in `config.yaml` belong to the **whole circuit**. This turns two of
them into floors that a single transistor has to clear on its own:

| spec | floor | why |
| --- | --- | --- |
| `gain_db` | Av0 ≥ 10^(gain_db/20) | no stage beats the intrinsic gain of the device carrying it |
| `gbw_mhz` | fT ≥ `FT_OVER_GBW` × gbw_mhz | the device has to be a decade faster than the loop it carries |

A length that cannot reach the circuit's gain or speed on its own cannot be the
one that delivers it, so failing either floor rules it out. **The converse does
not hold.** In a multi-device circuit the real gain and bandwidth come from the
whole small-signal network — several gm and gds together — so surviving the
screen is necessary, not sufficient. The output is a reduced search space, not
a sized circuit.

## The window

Av0 climbs with gm/ID while fT falls, so the two floors close in from opposite
sides: the gain floor says how weakly the device may be inverted, the fT floor
how strongly. What survives is the gm/ID span where **both hold at the same
bias** — a device sits at one operating point in the finished circuit, so
clearing the two at different gm/ID is no use. That makes it a single test
rather than two independent ones, and it is why a length can clear each floor
somewhere and still be rejected.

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

## The output

`main()` returns a list of `VarRange`, one per feasible length. Each row is
labelled with the circuit's **own variable names** — the ones `config.yaml`'s
`vars` gave the knobs — so a caller can act on a result without reading the
config itself:

```python
for r in main():
    search(**{r.length_var: r.length_um, r.gmid_var: r.gmid})
```

Alongside the gm/ID span each row carries what the device delivers inside it —
`av0_lo/hi`, `ft_lo_ghz/hi_ghz` — so points can be ranked without recomputing,
and `vgs_lo/hi`, what it costs to bias. Those are reported, not screened on.

Values are rounded on the way out: a grid length read off a `.mat` comes back as
`0.16999999999999998`, and a caller setting `M1.L` wants `0.17`. The rounding is
far finer than the sweep step, so no bound moves anywhere it matters.

An empty list means nothing survives — an answer about the circuit, not a
failure. Only things that make the screen impossible at all, such as a missing
topology or a model with no lookup table, raise `SizingError`.

## Adding a script for another topology

Copy the existing one and change `DESIGN`. The flow reads whatever that
topology's `config.yaml` declares, so it needs no other edits — but check
`GMID_MAX` against the device type, as above.

[pygmid]: https://github.com/dreoilin/pygmid
