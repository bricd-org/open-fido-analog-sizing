# Process corners — design proposal

*Status: implemented as proposed (28 Nov 2026), on the user's choices — tt/ss/ff,
objective at tt, full calibration per corner, prototyped on the 5T OTA. The
proposal below is kept as written; what was built and measured is in §6.*

Today the forward model and the inverse flow work at one process corner, the
project's `conditions.corner` (typical in every project). This note proposes how
to size a circuit so that **every specification holds at every corner** of a
set, the way Mosplot (Watfa *et al.*, IEEE TCAS-I 2026) sizes its hand-derived
models — but keeping what is different here: a model derived from the netlist,
calibrated against SPICE, with margins from its measured error.

## 1 · What already exists

The corner is less hard-wired than it looks:

- `conditions.corner` reaches every deck the framework writes:
  `workflow._lib_line` turns it into the `.lib` section, and
  `connector.build_deck` drops it from the `.param` list.
- `pdk.Pdk.lib_lines(corner)` covers both PDKs (sky130's one combined line; IHP's
  `mos_<corner>`, with its resistors and capacitors at `res_typ`/`cap_typ`).
- Every sweep in `forward/techsweep.py` and `forward/bjtsweep.py` takes a
  `corner` argument.
- The width characterization runs its decks at the project's corner and records
  it in `devices.json`; `_same_sweep` already refuses to reuse a result from
  another corner.
- The xhigh\_po fix library (`src/analog_sizing/models/`) is a copy of the whole
  combined library, so it has every corner section. sky130's `ss`/`ff`/`sf`/`fs`
  keep the nominal resistor and capacitor parameters, so the model's passive
  constants stay valid at the five MOS corners.

What is fixed at one corner:

| piece | today | needed |
| --- | --- | --- |
| lookup tables | nominal only; `asz tables` has no `--corner` | one table (and `_temp.npz`) per device and corner |
| `lut.table` / `table_at` | cached by model name | the corner in the key |
| width characterization | one `devices.json`, shift measured against the tt table | one per corner, against that corner's table (its 3 mV self-check holds only then) |
| `ForwardModel` | one network per testbench | one set per corner |
| `SpiceBatch` | the `.lib` line baked into the saved decks | the section swapped per run |
| tier-2 calibration | one correction per metric | one per (corner, metric) |
| inverse search | `ev.metrics` at one corner | the worst corner per spec |
| SPICE check and confirmation | one corner | every corner; `TopologyConfig` is frozen, so a conditions override |

## 2 · Proposal

### Project file

```yaml
conditions: {VDD_V: 3.3, temp: 27, corner: tt}   # the reference corner, as today
corners: [tt, ss, ff, sf, fs]                     # new; absent = [conditions.corner]
```

The reference corner (`conditions.corner`) is where design mode runs. A design
point's gm/ID and L are defined there, and the widths and bias sources solved
there are what every other corner is evaluated at. That is what fabrication
does: the drawn sizes are fixed, and the corner moves the devices.

### Tables

`asz tables <device> --corner ss` sweeps the device at that corner into
`scratch/techsweep/`, and the table is copied in by hand, as today. The tables
go in a subfolder per corner: `lookup_tables/sky130_lookup/ss/<device>.mat`.
The nominal tables stay where they are, so nothing existing moves.
`lut.table(model, corner="tt")` and `table_at(model, temp, corner)` take the corner, and their
caches are keyed on it.

### Forward model

- **Characterization per corner.** `devices_<corner>.json`, each corner's shifts
  measured against its own table.
- **Networks per corner.** `ForwardModel` keeps `nets[corner][tb]`, built from the
  same decks with the corner's tables and characterization installed. This is the
  pattern of `Network.at_temperature()`, as an `at_corner()`.
- **Evaluation.** `evaluate(points)` solves at the reference corner (unchanged),
  then `evaluate_sizes` runs at every other corner on those sizes. It returns
  `metrics[corner][metric]`, plus the worst case per metric.
- **Calibration.** Every fresh point is simulated at every corner (`SpiceBatch`
  swaps the `.lib` section; run folders `pass-k/<corner>/p####`). Each pass is
  scored per corner before fitting, as now. Tier 2 fits one correction per
  (corner, metric). The model has converged when every corner's p90 is inside
  tolerance.

### Inverse

- **Margins** per (corner, metric), from that corner's p90.
- **Search.** A lower-bound spec takes the minimum over corners and an upper
  bound the maximum, so `Spec.violation` sees the worst corner. The objective is
  taken at the reference corner by default (`objective_corner: tt | worst`).
- **SPICE check.** Each candidate runs at every corner and passes only if every
  corner passes. Re-anchoring widens a margin by the worst corner's shortfall.
- **Confirmation** at every corner, with the report showing one column per corner.

## 3 · Cost

| step | today | with *k* corners |
| --- | --- | --- |
| tables | once per device (sky130 5 V: tens of minutes each; `nfet_01v8_temp.npz` took 48 min) | × *k*, once per PDK and machine |
| width characterization | ~20 min per project (CS3) | × *k*, cached across rebuilds as now |
| forward SPICE points | ~40–100 per project | × *k* (the same sizes at each corner; no extra model solves) |
| surrogate search | seconds to minutes | about × *k* (vectorised per corner) |
| SPICE check | 4 candidates | 4 × *k* |

The first-time cost is in the tables. After that, a forward run costs about *k*
times today's.

## 4 · Verification

1. **No regression.** The 5T OTA anchors at tt are unchanged, and a project
   without `corners:` behaves exactly as now.
2. **Drawn design at each corner.** `projects/5t-ota` (tt/ss/ff), model against
   SPICE at the drawn sizes: within tolerance on every metric.
3. **Inverse.** A spec set that passes at tt but fails at ss as sized today must
   now be met at every corner in SPICE. This is the test that shows the feature
   works.

## 5 · Out of scope, and open questions

- **Mismatch / Monte Carlo** is a different problem: offset and CMRR need a
  mismatch model in the network, not tables (see the forward README's limits).
- **Voltage and temperature corners.** `corners:` entries could become
  `{name, corner, temp, VDD_V}` later. Process only, first.
- **For the user to decide:**
  1. **Corner set:** the five MOS corners, or also sky130's `ll`/`hh` (which move
     the passives too)?
  2. **Objective corner:** typical (as above), or worst?
  3. **Starting project:** `projects/5t-ota` first (cheapest), then one silicon
     case (CS1's OTA)?
  4. **Cost:** acceptable that the forward run costs × *k*, or calibrate the
     non-reference corners with fewer points (tier-2 offsets only)?

## 6 · What was built, and what it measured

Merged from the `multicorner` branch. Code as in §2: `lut` tables per corner
(`lookup_tables/<pdk>/<corner>/`), `Network.at_corner()`,
`ForwardModel(corners=…)` with per-corner networks and `devices_<corner>.json`,
`CornerSurrogate` (`metric@corner` keys), `SpiceBatch` swapping the `.lib`
section, per-corner baseline, scoring, tier 2 and convergence in the forward
flow, worst-corner specs in the inverse search, SPICE check, re-anchoring and
report, and `asz tables <device> --corner <c>` (the reference table's grid).
Not done: `asz campaign` stays at the reference corner; tables exist only for
sky130's `nfet_01v8`/`pfet_01v8` at ss and ff (no temperature tables).

On `projects/5t-ota-corners` (the 5T OTA, `corners: [tt, ss, ff]`):

| check | result |
| --- | --- |
| tables | `asz tables nfet_01v8 --corner tt` reproduces the table: median 0.01 %, p99 < 0.07 % |
| no regression | the 5T OTA anchors (SPICE, model, bare tables) unchanged; `asz doctor` passes |
| drawn design per corner | model within 0.03 dB, 0.5 %, 0.2°, 0.06 % of SPICE at tt, ss and ff |
| forward, 4 passes (136 points per corner) | tt and ff inside every tolerance; ss p90 3.8 % on GBW and 4.6 % on supply current (tolerance 3 %) |
| single-corner design at ss/ff | the 5t-ota inverse design (21.3 µW, 20.34 MHz at tt) gives **15.8 MHz at ss — fails GBW ≥ 20** |
| multicorner inverse | all 4 candidates met every spec at every corner in SPICE, round 0; chosen: 26.9 µW, GBW **24.8 / 20.2 / 29.9 MHz** at tt / ss / ff, PM ≥ 86.9°, noise ≤ 379 nV/√Hz |

The price of holding GBW at ss is 26 % more power at tt (26.9 against 21.3 µW).
The forward run took 92 min and the inverse 5 min, against ~10 min and ~2 min
at one corner.
