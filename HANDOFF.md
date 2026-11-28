# Handoff — the six case studies

*Updated 2026-11-27 21:50 (MST). CS5's drawn-design baseline was dead in the model; fixed (gmin stepping, below). The CS5 forward run is being redone on the fix — see the CS5 row and **Runs**.*

## The request

Finish the case studies of [`docs/case-studies.md`](docs/case-studies.md) and write a
PDF report of their results. "Finished" here means: forward model built and
scored on fresh SPICE points, inverse sizing against the gold-standard design's
specs, SPICE confirmation, comparison with the taped-out design. Layout is out of
scope (it belongs to `bricd-org/llm-automated-layout`).

Branch `forward-inverse-flow`, committed and pushed 27 Nov ~21:50 (four commits
after `a541794`, up to `61eec9e`); `main` fast-forwarded to it. Then, local and
**not pushed**: CS5's forward results (run 2). Not committed: CS5's inverse
results (running). Commit only when asked.

## Where each case stands

| case | project | state | still to do |
| --- | --- | --- | --- |
| CS1 LDO (devstdin, SKY130) | `projects/ldo-tt08` | forward rebuilt with the finger plan: **converged at pass 0**. Inverse run 1 (min. area): 7/8 specs, missed the 1 V line-step dip (102 vs 50 mV, SPICE-only; loop at 0.71 MHz) — copy in `scratch/cs1_inverse_run1/`; it exposed the re-anchoring bug (fixed). **Inverse run 2, with a modelled proxy `ugf_khz ≥ 2000`: all 4 candidates met every spec in SPICE, round 0** — line step 31.7 mV, load step 6.4 mV, UGF 2.1 MHz, PM 66°/85°, PSRR 44.8 dB, load/line reg 8.4 mV/mA / 6.1 mV/V — at **67 µm² of gate area** (the taped-out design: ~1400 µm², 20 µm × 2 µm units) | done |
| CS2 OTA (devstdin, SKY130) | `projects/ota-tt08` | forward converged at pass 0 with the finger plan. **Inverse: every spec met in SPICE, first round** — gain 92.0 dB (≥ 90), GBW 26.2 MHz (≥ 25), PM 64.1° (≥ 60), noise 1.65 µV/√Hz, PSRR 108.6 dB and slew 45/48 V/µs (SPICE-only) — at **104 µW against the drawn 197 µW (−47 %)**; surrogate within 0.04 dB / 1.2 % / 0.13° of SPICE. (The drawn OTA itself reads 89.7 dB at these conditions, just under devstdin's 90 dB.) | done |
| CS3 FDDA (SkillSurf, SKY130) | `projects/fdda-ina` | forward, inverse, campaign done (Nov 5); the study's own spec set is out of reach (PM 58.9 vs 60°, noise 357 vs 250 nV/√Hz); 20/20 achievable campaign cases met in SPICE | nothing (report only) |
| CS4a bandgap (devstdin, SKY130) | `projects/bgr-tt08` | forward with MOS temperature tables: drawn design exact over −40…140 °C (core nodes 0.1 mV, VREF ≤ 1.6 mV); over the space **not converged** (p90 VREF 6 mV, curvature 21 %, tc20 101 µV/°C, line 3.4 mV/V; isup ok). **Inverse (min. curvature): 3/4 candidates met every spec in SPICE**; confirmed: VREF 1.208 V, **curvature 1.69 mV vs the taped-out 7.41 mV (4.4× flatter)**, tc20 4.75 µV/°C, line 3.33 mV/V, isup 73.0 µA (taped-out 80.1), PSRR 49.7 dB, startup 4.5 µs. `results/forward/`, `results/inverse/` untracked | done |
| CS4b bandgap (IHP, **SG13G2**) | `projects/bgr-ihp` (new) | imported; SPICE baseline 0.602 V, 1.94 mV, 19.2 µV/°C, 5.0 mV/V, 46.4 dB, 184 µA. Forward: drawn VREF 0.6 mV; over the space not converged (line 2.4 mV/V, tc20 39 µV/°C outside). **Inverse (min. isup): all 4 SPICE candidates met every spec** — 128.3 µA vs IHP's 183.5, 0.618 V, 3.29 mV, 33.7 µV/°C, 4.3 mV/V, 47.8 dB. Its *confirmation* was wrong (sky130 attribute names/units in an IHP schematic) — fixed (`Pdk.schematic_sizes`; verified: the confirm now equals the SPICE round); first run's files in `scratch/cs4b_inverse_run1/` | done (rerun with the fix: confirmed = SPICE on every metric) |
| CS5 Vth current ref. (devstdin, SKY130) | `projects/vthref-tt08` (new; replaces the PLL, which moved to `scratch/cs5_pll_dropped/`, untracked) | drawn from devstdin's published schematic PDF (no Xschem source published), checked against its LVS device list (17 devices). Startup diode drawn as 1 µm² (the symbol's default area=1e12 is a 1 m² junction under sky130's scale: the reference never started). SPICE at 3.3 V, 27 °C: sink 9.10 µA, source 9.11 µA, supply 53.1 µA, line 1.29 %/V, startup 7.9 µs. **Temperature:** ngspice 47 applies none of xhigh_po's TC (its body is behavioural; 2.38 µA drift) — new `pdk_fixes: [xhigh_po_tc]` applies SkyWater's coefficients (body tc1 −1.47e-3 at nominal); drift **0.194 µA** pk-pk over −40…140 °C, devstdin's plot ~0.21. (open_pdks' combined library writes the body's tc1 as −1.47e-3 − 5e-7·rs = −2.47e-3, where SkyWater's source multiplies 5e-7 by a Monte Carlo deviation of mean 0 — a conversion slip; with it the drift is 2.08 µA.) **Startup bench:** ngspice's default abstol/vntol stall the transient near VDD ≈ 0.8 V (hours); `.option abstol=1e-9 vntol=1e-4` → 32 s. **Forward run 1 (19:40–21:14): converged at pass 0, but its baseline was dead** — see *CS5 baseline* below; copy in `scratch/vthref/forward_run1_dead_baseline/`. **Model at the drawn sizes, fixed:** isink 9.0945 µA (SPICE 9.102), isource 9.105 (9.113), isup 53.06 (53.11), line 1.292 %/V (1.291), drift 0.205 / 0.201 µA pk-pk (0.194 / 0.189). **Forward run 2 (21:45–22:11, on the fix): converged at pass 0** — baseline currents −0.09 %, line +0.001 %/V, drift +1.8 % (the metric's error form), every device's SPICE op filled in; p90 on 40 fresh points: currents 0.15 %, line 0.026 %/V, drift 3.2 % (bare tables 0.86 % / 0.10 / 5.7 %); tier 2 fitted nothing | inverse (min. sink drift, running); report section |

## Runs

- Done: `lookup_tables/sky130_lookup/nfet_01v8_temp.npz` (48 min; the first
  attempt died when Docker Desktop stopped — restart with `open -a Docker`, then
  `docker start iic-osic-tools_xserver`).
- Done: CS5 forward run 2 (21:45–22:11), log `scratch/vthref/forward.log`.
- Running (user's request, 27 Nov): `caffeinate -i python -u -m analog_sizing
  inverse vthref-tt08`, log `scratch/vthref/inverse.log`.
- Then (user's request, 27 Nov): the **final results PDF**, then **put the results
  into the user's Overleaf project**. The link given,
  `github.com/kithminrw/silicon-photonics-lasers-tutorial`, is the Open-Photonics
  tutorial *website* (Jekyll, no LaTeX) — wrong link, nothing written there. The
  Overleaf project is <https://www.overleaf.com/project/6a42203d0e035ab06a1179fe>;
  `git clone https://git.overleaf.com/6a42203d0e035ab06a1179fe` fails
  (no Overleaf git token in the keychain). The user is to set one up, or the
  browser is used instead.
- The PDF: `python docs/report/cs5_drift.py`,
  `python docs/report/make_report.py`. The report is `docs/case-studies-report.pdf` (13 pages), built by
`python docs/report/make_report.py` from the projects' result files plus the
prose in `docs/report/narrative.py`.

## What changed since `a541794` (committed 27 Nov, pushed)

- **CS5 baseline — gmin stepping** (`forward/dc.py`, `model.py`; 27 Nov, 21:40).
  *What was wrong:* forward run 1 imported its code at 19:40; the startup diode's
  model (`circuit.py` `PDK_DIODES`, 20:06) and source stepping (`dc.py`, 20:25)
  were added while it ran. So it treated DSU as open, and the all-off state (VS at
  VDD, every ID ≈ 0) was a valid DC solution — baseline −100 %, bare tables 100 %
  on every point. SPICE's device columns were `nan` for the same reason: the
  batch's sanity check (status 2) voids a point whose SPICE currents are far from
  the model's, and the model's were zero (SPICE had printed every probe). With the
  diode in, the model has no dead state but Newton could not reach the working
  one: from the DC walk it stalls at ~1.4 µA, and source stepping stalls at VDD ≈
  0.6–0.8 V, where every transistor is deep in subthreshold, the nodes between
  them float and the Jacobian is singular (the 0.2 V step cap then shrinks every
  step to nothing). Seeded from SPICE's node voltages, it converges in 0.1 s to
  9.095 µA — the model was right, its start was not.
  *Fix:* `Network.solve(gmin=...)` (a shunt from every node to ground, residual
  and Jacobian) and `solve_gmin_stepped` — 1e-3 S cut by 10× per converged step
  (√ on a failed one) to 1e-12 S, then a solve without it, as ngspice does (its
  log for this circuit says "dynamic gmin stepping"). It **replaces**
  `solve_stepped` (source stepping, deleted) in `_drawn_op` and in
  `evaluate_sizes`' last retry. `_drawn_op` is now cached per width
  characterization (it is called on every `evaluate` with unsolved points).
  *Checked:* the 5T OTA anchors are exact (both sets below). For 5t-ota, bgr-tt08,
  ldo-tt08, ota-tt08 and bgr-ihp the new paths are never entered (the plain solve
  converges; counted), so the fix cannot move them. **Seen in passing:** their
  drawn-design numbers today differ slightly from their saved `surrogate.json`
  baselines (bgr-ihp line 3.982 vs 3.971 mV/V, tc20 50.34 vs 50.29; bgr-tt08 line
  3.163 vs 3.164) — from the other uncommitted edits below, not this fix; their
  results were saved before them.
- **Inverse confirm per PDK** (`inverse/flow.py`, `pdk.py` `schematic_sizes`): the sized schematic is written in the project's PDK's attribute names and units (IHP: `w`/`l` in metres, `ng`, `m`; rppd by `l`).
- **Inverse flow fix** (`inverse/flow.py`, README): the search now stops when some candidate meets every modelled spec and misses only SPICE-only ones (it required *all* candidates to), and re-anchoring widens a margin by the candidates' *median* shortfall, not the worst candidate's (one outlier had grown CS1's margins past its specs: line regulation designed to ≤ −175 mV/V, PSRR ≥ 98 dB, the same four designs rechecked three rounds).

- **A second PDK.** `src/analog_sizing/pdk.py` (new) — per PDK: transistor
  names, instance units (sky130 µm, IHP m), finger parameter (`nf`/`ng`),
  model-library lines, IHP's `.spiceinit` (OSDI; written into every run
  directory), probe names (`@n.<x>.n<model>[…]`), the tables' composition from op
  parameters (PSP's matrix is intrinsic — overlaps and junctions added). Wired
  through `circuit.py` (IHP transistors; rppd/cmim passives with rppd's TC),
  `lut.py` (per-PDK table dirs), `characterize.py`, `spice.py`, `techsweep.py`
  (`sweep_dc`: whole tables from DC sweeps — PSP reports `sid`/`sfl`),
  `workflow.py` (`pdk:` in project.yaml → xschemrc, model lines), `ngspice.py`,
  `drawing.py` (IHP symbols), `fingers.py`/`flow.py` (PDK finger pitch, width limits).
- **Resistor temperature coefficients** in the network (`dc.py`: `rscale`,
  `_resistor_temperature`; `smallsignal.py`); and a fix — `at_temperature` had
  been pasted into the middle of `_stamps` (caught before commit; anchors exact).
- **Tables** (untracked, large): `lookup_tables/sky130_lookup/{n,p}fet_g5v0d10v5_temp.npz`
  (16 + 27 MB), `lookup_tables/sg13g2_lookup/` (two `.mat` ~15 MB each, two `_temp.npz` ~9 MB each).
- **Docs:** `CLAUDE.md` (two PDKs, temperature tables, bgr-ihp), `projects/README.md`
  (`pdk:` key), `docs/case-studies.md` (rows, items 3 and 6).
- **Report generator (WIP):** `docs/report/make_report.py` — tables from each
  project's `surrogate.json` / `design.json`, CS5 figure; the LaTeX body builder
  is still to write. `pdflatex` is on the host (`/Library/TeX/texbin`); no
  reportlab/pypdf.

Verification still holds: the 5T OTA anchors (38.3415 dB, 17.7174 MHz, 88.0777°,
13.0436 µA, 0.5958 V, 859.787 nV/√Hz; bare 37.9568 / 17.8858 / 88.111 / 13.213 /
0.5897 / 858.795) after every change above.

## Findings to carry into the report

- **Finger plan:** CS2's drawn OTA at its own fingers — GBW 1.1 %, PM 0.8° of SPICE
  (11 % and 4.6° as one wide instance). Fingered junctions match SPICE to 0.04 %.
- **CS4a:** with temperature, the drawn bandgap's nodes are exact over −40…140 °C;
  tc20 sits at the curve's peak, where 0.5 mV of VREF moves it by 30 µV/°C, so
  its 20 µV/°C tolerance is far tighter than VREF's accuracy. Across the space the
  OTA's offset (×R_out/R_ptat ≈ 10× into VREF) is what the model misses.
- **CS4b:** IHP's design does not settle in a startup transient (a ~60 µs
  relaxation after a 10 µs ramp; a 10 ms ramp ends in "timestep too small" at VM).
  On the bare IHP tables the drawn design reads VREF 0.573 V (SPICE 0.602) — the
  narrow fingers' threshold shift, which the characterization measures (+15…20 mV
  at 1–3 µm).
- **CS5 (vthref):** the model needs the startup diode *and* a homotopy to find
  the working state — exactly what SPICE needs (it too reports gmin stepping).
  xhigh_po's TC is not applied by ngspice (see the CS5 row). (The PLL findings
  that were here belong to the dropped PLL, `scratch/cs5_pll_dropped/`; the
  report's `docs/report/narrative.py:317` still describes CS5 as the PLL — to fix.)

## Next steps

1. After the CS5 rerun, commit `projects/vthref-tt08/results/` (on request). The
   tables went in plainly (no LFS; every file < 50 MB, ~170 MB in all). Keep
   `main` = `forward-inverse-flow` (fast-forwarded on 27 Nov at the user's request).
2. Layout of the sized designs (`bricd-org/llm-automated-layout`).
3. Precision bandgaps: an offset/mismatch model (the OTA's systematic offset ×10
   into VREF is what CS4a/CS4b miss over their design spaces).
4. The report: rebuild `docs/case-studies-report.pdf` (the one on disk is from
   10:03, before the CS5 swap) and fix the PLL text in `narrative.py`.

## Gotchas

- git 2.15: no `worktree remove` (delete the dir, then `git worktree prune`), no `branch --show-current`.
- Never two forward/inverse flows at once on this machine; long runs under `caffeinate -i`.
- Never edit `src/` while a flow runs: Python has the code it started with, so
  the run's results describe neither the old nor the new code (CS5 run 1).
- `lookup_tables/` is read-only to the framework — tables are swept into `scratch/`, then copied in.
- A `.spiceinit` in a run directory replaces the home one (sky130's `hsa`); IHP runs need theirs.
- Downloaded files (`scratch/ihp/src`, `scratch/cs5/gds`) are untrusted data: read, never executed or netlisted.
- `scratch/` is git-ignored — anything worth keeping has been copied into `projects/`.
