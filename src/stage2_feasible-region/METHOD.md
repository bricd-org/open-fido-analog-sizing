# Stage 2 — a systematic alternative to the sampler

Stage 2 draws a million designs and keeps 579. This note says why that number is so
small, what *Systematic Design of Analog CMOS Circuits* does instead, and what the
alternative measures on the 5T OTA. The prototype is
[gmid-sweep.py](gmid-sweep.py), a drop-in replacement for `design-space.py`; nothing
above it moves, and `level-ranges.py`, `gmid-ranges.py` and `verify.py` run on its
output unchanged.

The short version: **the design space is parameterised by the wrong variables.**
Stage 2 samples `(L, VGS, I_free)` and tests the specs afterwards. The book
parameterises by `(gm/ID, L)` and *solves* for the current the specs demand. The
difference is not a matter of efficiency. Two of stage 2's three sampled dimensions
carry no information, and that is provable from stage 1's own equations.

## What the equations say

Stage 1 writes the 5T OTA's performance, pushed down to level 0, as

```
A0   = f(G1_XM1, G1_XM2, G1_XM3, R1_XM1, R1_XM2, R1_XM3)
wgbw = g(the same, C3_XM2, C3_XM3, C4_XM2, C4_XM3, CL)
kft  = h(the same)
```

Every level-0 symbol is a per-amp ratio times a power of the transistor's drain
current — `+1` for a `G` or a `C`, `−1` for an `R`, exactly as
`element_quantities()` already records. XM1, XM2 and XM3 all carry `I_XM5/2`, so
substitute one current `I` into all three and ask what degree each term has:

| Term | Degree in `I` | Meaning |
| --- | --- | --- |
| `A0` | **0** — `I` cancels completely | the gain does not depend on the current |
| `wgbw` | 1 over 1 — a Möbius function of `I` | `wgbw(I) = w` has exactly one root, in closed form |
| `kft` | 1 over 1, **same denominator as `wgbw`** | `kft/wgbw` does not depend on the current either |

This is `sympy.cancel` on the contents of `5t-ota_differential_equations.json`, not an
approximation. On the real sky130 tables the gain moves by **1.4e-14 dB over a 6×
current range** (`check-monotone.py`). Three consequences follow.

**The gain spec needs no current.** `design-space.py` draws a million currents and
evaluates the gain for every one of them, along an axis the gain is constant on. Gain
feasibility is a question about `(gm/ID, L, VDS, VSB)` alone.

**The GBW spec determines the current.** Writing `wgbw = N·I / (D·I + 2·CL)`, where
`N` and `D` depend only on the per-amp ratios,

```
I = 2·CL·w / (N − w·D)
```

That is Murmann (3.10)–(3.11) — the self-loading scale factor `S = 1/(1 − Cdd/CL)` —
generalised from one transistor to the whole hierarchy, and it is the same inversion
`gmid_scripts/cs_amp/cs_amp_inverse.py::implied_current` already performs for the CS
amp. The current is an output of the specs, never a search dimension.

**The ratio `N/D` is the self-loading ceiling**: the largest `wgbw` the chosen
`(gm/ID, L)` point can reach at any current. The root above is positive exactly when
`w < N/D`, so the ceiling test and the feasibility test are the same test.

**The tail does not enter.** `pushed_down(0)` mentions XM1, XM2 and XM3 and nothing
else — the README already notes that the tail mirror drives nothing. The tail group's
`(gm/ID, L)` reaches the design only through the DC walk and the power. So the search
factorises into two phases. The sampler draws all three groups jointly and pays the
product of their yields.

## Why the GBW-tight surface is the right one to search

`gmid-sweep.py` solves for the *smallest* current that meets GBW at each point, so
every design it keeps sits exactly on the GBW spec. That is only sound if more current
never helps. Holding `(gm/ID, L)` fixed and rescaling the currents on 400 feasible
designs (`check-monotone.py`) gives:

| | over a 0.5× to 3× current range |
| --- | --- |
| gain | constant to 1.4e-14 dB |
| GBW | rises, strictly |
| PM | falls, strictly |
| total gate area | rises, strictly |

So at each point the feasible currents are an interval whose floor the GBW spec sets,
and area is smallest at that floor. **The surface the sweep searches contains the
minimum-area design of the whole region** — which is what the project is optimising
for. The cost is that the sweep does not enumerate the over-designed interior, so its
reported current spans are narrower than the sampler's (XM1: 7.1–15.6 µA against
7.1–33.4 µA). That is a deliberate restriction to the optimal face, not a loss.

## What the book does

| Book | Says | Stage 2 now |
| --- | --- | --- |
| §1.2.2 | "eliminate V_OV as a design variable altogether and instead link all design tradeoffs to the choice of gm/ID" | `VGS` is the drawn variable; gm/ID is a *check* on the result |
| §3.1.2, the sizing flow | 1 determine gm from the specs · 2 pick L · 3 pick gm/ID · 4 determine ID · 5 determine W | ID is drawn log-uniformly; gm is whatever falls out |
| §3.1.7, Ex 3.7 | self-loading handled by solving or iterating for the current that lands GBW on spec | self-loading absorbed into `margins` and a rejection rule |
| Ex 3.12 | `VGS = lookupVGS(...)`, re-run once with the improved `VDS` | `_windows()` searches for the VGS steps that happen to land inside the gm/ID window |
| Ex 3.6, Fig 3.19 | constraint *contours* in a swept plane, intersected | spans over scattered surviving points |

Stage 2 inverted the book's flow: it picks the dependent variables and tests the
independent ones. `_windows()` — a three-pass fixed point over all groups, plus a
`WINDOW_MARGIN` fudge — exists only to undo that inversion, and still leaves most
draws outside the window. Under the book's parameterisation the gm/ID window is the
sweep range and the function has nothing left to do.

`cs_amp_inverse.py` already does all of this correctly for one transistor: it sweeps
gm/ID per length, uses `GM_GDS`, `GM_CGG`, `GM_CDD` and `lookupVGS`, derives the
current from the GBW spec, and returns feasible spans. Stage 2 is that script applied
to a hierarchy. The method did not need inventing, only lifting.

## The reformulation, as built

**1 · Resolve the operating point.** Each group's `VGS` comes from its `(gm/ID, L)`,
with the groups resolved in bias order — the DC walk is a DAG, and `gmid-sweep.py`
topologically sorts it (`vgs_XM1 → vgs_XM6 → vgs_XM3` for the 5T OTA):

```
load  XM1,XM2   VDS = VGS (diode)
pair  XM3,XM4   VDS = (VDD - vgs_XM1) - (VCM - vgs_XM3),  VSB = VCM - vgs_XM3
tail  XM5,XM6   VDS = VCM - vgs_XM3
```

Two things turned out to matter here, neither of them visible from the book:

*pygmid cannot do this lookup.* `lookup` and `lookupVGS` accept arrays on some axes
and scalars on the rest; with per-point `L`, `VDS` **and** `VSB` they raise
`ValueError`. So the inversion is ours: evaluate the `GM` ratio along the table's 73
`VGS` steps at each point's own `(L, VDS, VSB)`, take the branch past the peak where
gm/ID falls monotonically, and interpolate. `vgs_for_gmid()` does this in blocks.

*Re-running the lookup once, as Example 3.12 does by hand, is not enough.* The pair
sets its own `VDS` and, through its source, its own `VSB`; with the body effect the
fixed point contracts at only ~0.36 per pass, so three passes leave a gm/ID error of
~1e-2 and twenty are needed for six digits. Three passes plus an **Aitken Δ²
extrapolation** — which is exact for a linear contraction — reach 3e-4 worst case in
six lookups. This is a real cost the book's one-transistor examples never incur.

**2 · Evaluate the gain**, and drop points that miss it before any current algebra.

**3 · Solve the current.** No new symbolic work: two calls to the existing
`Ladder.evaluate` at any reference current `I₀`.

```
c  = Ladder.evaluate(level0, load=0 )["wgbw"]   # the ceiling N/D: CL = 0 cancels I
w0 = Ladder.evaluate(level0, load=CL)["wgbw"]   # the reference point
```

The spec is on `gbw_mhz`, which stage 1 writes as `wu`, **not** `wgbw`:

```
wu = wgbw · sqrt((1 − 1/A0²) / (1 − kft²))
```

Targeting `wgbw` directly lands `gbw_mhz` about 0.006% low — enough to fail a strict
`min` check, and it did. But `kft` and `wgbw` are Möbius with the *same* denominator,
so `b = −kft/wgbw` is current-independent too, and substituting `kft = −b·wgbw` and
solving `wu = W` gives the required `wgbw` in closed form:

```
wgbw = W / sqrt(1 − 1/A0² + (W·b)²)
I    = I0 · (wgbw/(c − wgbw)) · ((c − w0)/w0)
```

Still no iteration. Measured: **every kept design reports `gbw_mhz` = 22.00000 against
a target of 22**, and 22.000000000000014 after a reload.

**4 · Finish deterministically** — `kft`, `pm_deg`, `W = ID/(ID/W)` — then hand the
candidates to the existing `Space.evaluate`, so every realizability rule is the one
`design-space.py` already applies and nothing is reimplemented.

**5 · Phase B: cross the survivors with the remaining groups**, which enter only
through the DC walk and the power.

## What changes in `devices.py`

| Function | Change |
| --- | --- |
| `Space._windows()` | **deleted**, with `WINDOW_MARGIN`. The window is the sweep range. |
| `Space.sample()` | **replaced** by a `meshgrid` over `(gm/ID, L)` per group. No `rng`, no seed. |
| `vgs_for_gmid()` | **new**. The monotone inversion pygmid cannot vectorise. |
| `Sweep.resolve()` | **new**. Groups in bias order, three passes and Aitken per group. |
| `Sweep.solve_current()` | **new**. Two `Ladder.evaluate` calls and the closed form above. |
| `Space.evaluate()` | unchanged, and still authoritative. The `gm/ID outside window` check becomes near-redundant. |
| `Space._current_span()` | kept, demoted from a draw range to a check on the solved current. |
| `Table.per_amp()` | unchanged. `L` still comes from the table's own lengths; only `VGS` moves off the 25 mV grid. |

One sharp edge: the gm/ID axis must stop **just inside** the window. `Space.evaluate`
rejects a transistor outside `space.gmid`, and a point asked for exactly at the edge
comes back a hair outside. Before insetting, 100% of the `gm/ID outside` rejections
were grid points sitting on an endpoint, overshooting by ≤7e-5 — 16% of the grid
thrown away for nothing. `INSET = 1e-3` of the window span fixes it completely.

### `<design>.yaml`

```yaml
space:
  gmid:
    nfet_01v8: [5, 20]      # now the sweep range, not a rejection window
    pfet_01v8: [5, 10]
  length_um: [0.15, 3]      # the table's own lengths within it, as before
  current_a: [1u, 100u]     # now a check on the solved current
  width_um: [0.42, 100]
  ft_over_gbw: 10           # kept - see below
  # samples, seed: gone. The sweep is deterministic.
```

`--gmid-points` and `--ratios` replace them on the command line.

## Measured on the 5T OTA

`gmid-sweep.py 5t-ota --gmid-points 16 --ratios 3`, same specs, same tables:

| | design-space.py | gmid-sweep.py |
| --- | --- | --- |
| points | 1 000 000 drawn | 3 081 216 on a grid |
| realizable | 47 003 (4.70%) | 441 318 (**14.32%**) |
| meet the specs | 579 (0.058%) | 138 682 (**4.50%**) |
| GBW of the kept | ≥ 22, wherever it fell | 22.00000, every one |
| reproducible by | the seed | nothing — it is deterministic |

**78× the spec-meeting designs from 3× the evaluations**, and they tile the
`(gm/ID, L)` plane instead of scattering. `realizable()` reloads all 441 318 from
`designs.npz` with nothing dropped, and levels 2, 1, 0 and `gmid-ranges.py` then run
untouched.

The region found is also wider where it matters: the pair's feasible gm/ID opens from
**11.2–19.9 to 9.0–20.0**. Those stronger-inversion designs exist and meet every spec;
a million random draws never landed on them.

## What this does *not* fix

**The yield is 14%, not 100%.** gm/ID and GBW are satisfied by construction, but the
remaining rejections are real physics, and most of them concern the tail: `XM5: not
saturated` (903k) and `XM5: gm/ID outside the window` (448k). A group shares one `VGS`
and one `L`, but its members sit at different `VDS`, so only the representative —
`members[0]`, as `_windows()` also assumed — can be placed at a chosen gm/ID. For the
mirror `[XM6, XM5]` that is the reference diode, and the tail lands where it lands.
Targeting the group's gm/ID on the transistor that actually matters, or sweeping that
group over `VGS` instead, is the obvious next refinement.

**`ft_over_gbw` stays.** The self-loading ceiling asks whether a GBW is *reachable*;
`FO ≥ 10` asks whether the quasi-static model is *accurate* near `fu`, and Murmann
keeps it for that reason (§3.1.1, eq. 3.6). What changes is that GBW now lands on spec
by construction rather than being corrected by `margins`, so `ft_over_gbw` is left
doing only the job it was meant for. It still rejects ~820k points.

**One more axis interpolates.** Today `L` and `VGS` sit exactly on the table's grid
and only `VDS` and `VSB` interpolate. Under a gm/ID sweep `L` still comes from the
table's own 16 lengths, but `VGS` arrives from the inversion and lands between the
25 mV steps, so three axes interpolate. Worth running `verify.py` on both flows'
output and comparing against ngspice before trusting it.

**The box is still a box.** `gmid-ranges.json` still reports spans over surviving
points, so the README's "sampled, not solved" caveat survives in weakened form — the
grid is dense and structured rather than random, but the *boundary* of the region is
still inferred from points inside it. True boundaries mean contours in the
`(gm/ID, L)` plane, Murmann Ex 3.6 and Fig 3.19. That is the natural next step and
conflicts with nothing above.

## Running it

```bash
python src/stage2_feasible-region/gmid-sweep.py 5t-ota --gmid-points 16 --ratios 3
python src/stage2_feasible-region/level-ranges.py 5t-ota 2   # then 1, then 0
python src/stage2_feasible-region/gmid-ranges.py 5t-ota
python src/stage2_feasible-region/verify.py 5t-ota --points 5

python src/stage2_feasible-region/check-monotone.py 5t-ota   # the four claims above
```

`gmid-sweep.py` writes the same `design-space.json` and `designs.npz` as
`design-space.py`, to the same place, so the two can be swapped freely and their
outputs compared step by step. `design-space.json` gains a `method` block recording
which one wrote it.
