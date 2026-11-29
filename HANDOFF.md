# Handoff — the six case studies

*Updated 2026-11-28 19:20 (MST). Paper cut to 10 pages (see *10-page cut*). 18:40: CS3 done (forward 6 passes, inverse 893 vs 1000 uW); paper 13 pages by one line. Since 14:45: CS3 is now Rod Burt's three-stage op-amp (FDDA -> CS6) — see *CS3 -> Rod Burt's three-stage op-amp* below. 14:45: Since 13:20: Mosplot at ss/ff, PEX loop in Fig. 2, Table VII full-width, Avishka at NYUAD — see *Mosplot at corners, PEX in Fig. 2, ...* below. Before that, 12:10: **Manuscript: forward/inverse only, 12 pages** (`backup.tex` = full draft). Since 11:05: title option 1, authors Kithmin/Avishka/Udara only, and a **comparison with Murmann 2024 and Mosplot** (new Sec. VI-E + Table VII) — see *Comparison with gm/ID lookup-table methods* below.*
*Earlier: 2026-11-27 21:50 (MST). CS5's drawn-design baseline was dead in the model; fixed (gmin stepping, below). The CS5 forward run is being redone on the fix — see the CS5 row and **Runs**.*

## The request

Finish the case studies of [`docs/case-studies.md`](docs/case-studies.md) and write a
PDF report of their results. "Finished" here means: forward model built and
scored on fresh SPICE points, inverse sizing against the gold-standard design's
specs, SPICE confirmation, comparison with the taped-out design. Layout is out of
scope (it belongs to `bricd-org/llm-automated-layout`).

Branch `forward-inverse-flow`, committed and pushed 27 Nov ~21:50 (four commits
after `a541794`, up to `61eec9e`); `main` fast-forwarded to it. 28 Nov ~03:45
(user's request: "push the updates and merge after everything here is done"):
CS5's forward and inverse results, the speed fix, the figures, the report and
this file committed, pushed, `main` fast-forwarded. The `multicorner` branch
followed 28 Nov ~05:10: committed (`02a50ef`), merged into
`forward-inverse-flow` (`6da06a3`), pushed, `main` fast-forwarded. The worktree
`scratch/worktrees/multicorner` can be removed (`git worktree remove`).

## Forward/inverse-only manuscript (28 Nov, ~09:55-11:05)

User: publish the current draft with the forward/inverse flow only, no layout; keep the full
draft as `backup.tex`; update Fig. 2 (say it is compatible with AICL Co-pilot etc.); final
draft 10-12 pages.

- **Backup in Overleaf (verified byte-exact):** `backup.tex` = the full `main.tex` as it was
  (SHA `33b35224…`) plus a 3-line header comment and its two framework figures pointed at
  copies: `figures/fig1_framework_layout.tex` (old Fig. 2, `6657b82c…`) and
  `figures/fig2_sizing_flow_layout.tex` (old Fig. 3, `4cdf485f…`). `silicon_case_studies.tex`
  and `fig3_layout_framework.tex` are untouched (only `backup.tex` uses them now).
- **New `main.tex` (12 pp., references pp. 10-12, 40 citations, compiles clean, root
  `main.tex`, no `??`):** built by `scratch/overleaf/build_fi2.py` from `pull/main.tex` (the
  original) and `silicon_case_studies.tex` -- equations, tables and figure environments copied
  verbatim, prose condensed. Title now "...for Automated Analog Circuit Sizing using OSIC
  Tools". Removed: Sec. VII (layout), III-E (layout-closed problem), II (background, folded into
  the intro), the empty Table I, the BGR TODO rows, the layout/runtime/manual-comparison tables
  and sections, the tolerance table (values into text and the merged forward table), the LDO
  inverse table, `fig_si_gmid`. Merged the 5T-OTA and FDDA forward tables (FDDA power/VOCM
  per-layer cells filled from `projects/fdda-ina/results/forward/report.md` pass 1: 12.0 /
  0.54 / 0.41 %, 110 / 2 / 2 mV). Contributions rewritten to the implemented flow (resolves the
  old "reconcile O1/O2" TODO); the SOTA TODO filled (PSO study design: 37.8 µW, 1311 µm² gate
  area, from the drawn fdda-ina). Silicon section inlined and condensed. Left TODOs: repository
  URL, host CPU/RAM, memberships (comment).
- **Figures:** Fig. 2 = `figures/fig1_framework.tex` redrawn (repo: `docs/figures/fig1_framework.tex`,
  new; one row: inputs, forward, inverse, SPICE sign-off, outputs, dashed "Layout (downstream)"
  box naming AICL Co-pilot, ALIGN, MAGICAL); Fig. 3 = `fig2_sizing_flow.tex`, output box now
  "-> layout generators" (repo updated and rebuilt). Overleaf files = repo (SHA `e3733e07…`,
  `fb3c0257…`).
- **How the files moved:** a localhost bridge (`scratch/overleaf/bridge.py`, POST `/pull/<name>`,
  GET `/push/<name>`, 127.0.0.1:8765) registered as a preview (`overleaf-bridge` in the session
  workspace's `.claude/launch.json`) so the Overleaf page can `fetch` it; editor contents
  replaced through CodeMirror with a minimal-diff dispatch and checked by SHA-256. Compiling
  with a standalone figure open roots the compile at that figure: open `main.tex` first.
- **For the authors:** title and authors are now set (Open-FIDO; Wickremasinghe, Herath,
  Mendis), whether "LLM" belongs in the framing at all (the flow uses none; Discussion says
  so), the dropped Table I. `docs/figures/fig1_framework.tex` (new) and `fig2_sizing_flow.tex`
  with their PDFs/PNGs are committed (28 Nov); README and CLAUDE.md now call them Figs. 2 and 3.

## Comparison with gm/ID lookup-table methods (28 Nov, 11:10-12:10)

User: compare with Mosplot (github.com/medwatt/gmid) and Murmann 2024 (ISCAS, "Practical
Aspects of Script-Based Analog Design Using Precomputed Lookup Tables"); chose "Run Mosplot".
Also: title = option 1 ("Open-FIDO: Forward and Inverse Design Optimization of Analog Circuits
With Netlist-Generated, SPICE-Calibrated gm/ID Models"), running head "Forward and Inverse
Analog Design Optimization"; authors Kithmin Wickremasinghe (1, UBC), Avishka Herath (2,
Moratuwa), Udara Mendis (3, Hamburg), others removed, affiliations renumbered.

- **Murmann 2024** (text: `scratch/murmann2024/paper.txt`, from the user's IEEE copy and the NSF
  PAR copy): designer derives each topology's equations, checks them against SPICE using a SPICE
  OP's device parameters, refines, then sizes by knob sweeps or forward evaluation; two-stage
  Miller example in 180 nm: eq. (1) UGF 99.72 / PM 83.6, eq. (2) 93.98 / 77.0, SPICE 94.05 /
  76.4. No width bins, no corners. **Replicated on CS2** (`scratch/murmann2024/cs2_equations.py`
  -> `.json`): gm/gds from SPICE OP (the points' `diso_ota_OP.spice.out`), capacitances from our
  characterized tables (SPICE did not record them). Taped-out CS2: eq. (1) 33.3 MHz / 84.1 deg,
  eq. (2) 32.9 / 73.9 vs SPICE 78.0 / 78.5 — Rz = 10.4 kOhm > 1/gm2 = 4.4 kOhm puts an LHP zero
  at ~27 MHz below gm1/Cc; our model 77.2 / 79.3. 60 unseen designs: eq. (2) p90 78.5 % /
  109.8 deg (12 designs with SPICE PM 45-90 deg: 45 % / 14 deg); model T1 2.2 % / 0.93 deg
  (subset 1.4 % / 0.75). Adding the nulling-resistor zero and pole to (2) does not fix it.
- **Mosplot** (`scratch/mosplot/`, git-ignored): v0.7.0 at commit 6c4c5e1 in a container venv
  (`venv/`), repo clone `gmid-src/` for its example designs. SKY130 tt tables built by its own
  generator (`gen_tables.py`: W 5 um, 25 mV, VBS 0.2 V steps, our 14 lengths 0.15-1.0; ~20 min;
  ss/ff not built). `mos5t.py`: its 5T NMOS design.py unchanged, 5t-ota conditions and design
  space (L discrete); `sample 40 1` -> `sample.json` (+ textbook first-order eqs on the same table
  parameters); `optimize` (GBW>=20 MHz, gain>=30 dB, PM>=60 deg weight 10, Itotal min target
  10 uA weight 1) -> `optimize.json`. `compare_5t.py` simulates each in the 5t-ota testbenches,
  V1 Newton-tuned so the SPICE tail current = Mosplot's (its mirror enforces it), and scores
  every predictor (`compare_*.csv`, `_summary.json`). **40 designs, p90 gain/GBW/PM:** Mosplot
  2.69 dB / 17.6 % / 3.30 deg; first-order 2.73 / 22.7 / 4.69; our bare 2.58 / 23.0 / 1.70; T1
  1.19 / 16.9 / 1.76; T2 0.79 / 8.0 / 1.46. Mosplot's sampler favours short, narrow pairs (median
  W 4 um vs 8.2 um in our calibration, 6 of 40 below 1 um); our T2 there exceeds its calibrated
  tolerance (stated: holds over the distribution it was scored on). **Optimizer:** Mosplot 20.7 uW,
  predicted 19.9 MHz, SPICE 19.6 MHz (misses 20), noise 332; ours 21.3 uW, 20.34 MHz, all met
  (our surrogate predicts 19.4 MHz for Mosplot's design). Not done: Mosplot multicorner.
- **Paper:** new subsection "Comparison With gm/ID Lookup-Table Methods" (`sec:lut`, Table VII
  `tab:lut`) + "Comparison With Other Methods"; removed the 5T-OTA inverse table (numbers in
  text), condensed LDO/protocol/outlook, dropped two single-use citations; 12 pages, no `??`.
  Build: `scratch/overleaf/build_fi2.py` -> `push/main.tex` (Overleaf = SHA `d1ecf4a0…`).

## Mosplot at corners, PEX in Fig. 2, Table VII, affiliation (28 Nov, 13:20-)

User: run Mosplot at ss and ff; keep the PEX back-annotation idea of the old Fig. 2 (backup.tex)
in the new one; Avishka's affiliation -> NYU Abu Dhabi ("check LinkedIn"); Table VII untidy ->
full column width.

- **Fig. 2** (`docs/figures/fig1_framework.tex`, rebuilt): dashed orange arrow from the
  downstream layout box back to the forward model, "PEX back-annotation: extracted parasitics
  stamped into the forward model, re-sized by the inverse step"; layout box now says "GDSII and
  its extracted (PEX) netlist out". Text (`build_fi2.py`): Sec. II gains the backup.tex idea
  (stamp R/C into eq:mna, refit tier 2 on post-layout points, inverse searches the
  parasitic-aware surrogate; "not evaluated here"); caption names the dashed loop; Outlook and
  conclusion point to it.
- **Affiliation:** `$^2$Integrated BioElectronics Lab, New York University Abu Dhabi, Abu Dhabi,
  United Arab Emirates.` From LinkedIn (user signed in in the browser pane, 28 Nov): Junior
  Research Scientist, NYUAD, since Sep 2026, Integrated BioElectronics Lab; no division named,
  so none given. Email still avishka@uom.lk with a `% \todo` to confirm.
- **Table VII** rebuilt as `tabularx` at `\columnwidth` (package added in the build), one
  quantity per row, group headings in italics, footnotes in a full-width row.
- **Model versions (found while scoring):** `projects/5t-ota`'s model is from 5 Nov; its
  `devices.json` predates `50e086a` (27 Nov), which added per-width GM/GMB factors and junction
  capacitances (JD/JS) to the width characterization. On Mosplot's 40 tt designs, bare tables
  are identical (2.58 dB / 23.0 % / 1.70), but T1 is 1.19 / 16.9 % / 1.76 with the old
  characterization and **0.34 / 3.1 % / 1.51 with the current one** (`5t-ota-corners`'s tt);
  T2 0.79 / 8.0 % / 1.46 old vs **0.26 / 1.1 % / 1.16** current
  (`scratch/mosplot/compare_sample_cornermodel_tt.json`). The paper's Sec. VI-A 5T-OTA numbers
  are the old model's; 5t-ota is the regression anchor, so it was not rebuilt.
- **Mosplot corners** (scripts in `scratch/mosplot/`, git-ignored): `gen_tables.py ss ff`
  (container, ~70 min) -> `luts/sky130_{ss,ff}.npz`; `mos5t.py recorner ss|ff` (its frozen-geometry
  re-solve, the tail mirror's reference current held) -> `sample_{ss,ff}.json`, 40 of 40 solved at
  each; `compare_corners.py sample ss|ff` (host; `SIM_PROJECT=scratch/mosplot/proj_ff` runs a copy
  of the project's drawings so two corners simulate side by side) simulates each at its corner in
  `5t-ota-corners`' testbenches with V1 tuned to Mosplot's tail current there, and scores
  Mosplot and our corner model. **p90 gain / GBW / PM:** ss: Mosplot 1.85 dB / 19.7 % / 3.3,
  first-order 2.0 / 24.5 % / 4.0, our T1 0.34 / 2.6 % / 1.5, T2 0.34 / 5.1 % / 1.6; ff: Mosplot
  4.18 / 16.0 % / 4.4, first-order 4.4 / 22.6 % / 5.7, T1 0.36 / 4.0 % / 1.5, T2 0.24 / 5.3 % / 1.5.
  T2 is worse than T1 on GBW at ss/ff here: the per-corner residual, fitted on the calibration
  designs, does not transfer to Mosplot's short, narrow pairs (stated in the paper).
  **Multicorner optimizer** (`mos5t.py optimize_corners`, workers=1: /dev/shm too small for 4;
  binding GBW at ss): 11.6 uA, predicted GBW 20.05 / 19.85 / 20.10 MHz; in SPICE (tail current held
  per corner, as its mirror does) 20.9 uW, GBW 19.75 / 19.53 / 19.83 MHz at tt/ss/ff -> misses 20
  at every corner (`compare_optimize_corners.csv`). Ours (docs/multicorner.md): 26.9 uW, 24.8 /
  20.2 / 29.9 MHz, all met — but our tail is biased by V1, so its current falls at ss; not a
  like-for-like power comparison (footnote d of Table VII).
- **Paper (Overleaf `main.tex` = SHA `9012975d…`, 12 pages, no `??`):** Table VII gains "The same
  designs at ss / ff" (gain, GBW, PM) and "At tt, ss, ff" (power / worst GBW); This work's 5T-OTA
  rows are now the current model (5t-ota-corners); the Mosplot paragraph reports both corners and
  the optimizer; Discussion limit (i) points to Sec. VI-E. To get back to 12 pages: Murmann
  paragraph shortened (its numbers are in the table), PEX sentence, Outlook, conclusion, limits
  (ii)-(iv) condensed, and the single Pelgrom citation dropped. **The user edited the title in
  Overleaf** to "...Analog Circuits Using Netlist- Generated, SPICE-Calibrated gm/ID Models" (space
  after the hyphen: likely a typo, asked); `build_fi2.py` mirrors it. Pushes leave the title line
  as Overleaf has it (the replace keeps Overleaf's `\title` line).

## CS3 -> Rod Burt's three-stage op-amp; FDDA -> CS6 (28 Nov, 14:45-)

User asked for a citable silicon-proven replacement for CS3 (the FDDA is a published SMACD 2026
design, not silicon). Survey of Tiny Tapeout's silicon-proven list: the best fit is Rod Burt's
**OpAmp 3stage** (TTSKY25A, `tt_um_rburt16_opamp_3stage`, github.com/rburt16/tt09-analog-opamp-3stage,
commit f28ddbe, Apache-2.0): Xschem schematic + testbench, design reviews (Sept 2024 goals: 1.8 V,
GBW 10 MHz, PM 60 deg into 10k, 10 nV/rtHz at 1 MHz, 2 uV/rtHz at 1 Hz, slew > 5 V/us; Monte Carlo
Jan 2025), silicon note (GBW, slew, input range, offset "as expected"; Vos 0.95 / 1.15 mV; low buffer
PM blamed on pads). No peer-reviewed open+measured amplifier/reference found. User chose it for
CS3 and moved the FDDA to CS6 ("CA6" read as CS6). `docs/case-studies.md` renumbered (seven cases).

- **Project `projects/opamp3-ttsky25a`** (cell `opamp3_ttsky25a`): `source/make_drawings.py` reads
  Burt's netlist (`source/burt/tb_op_amp_3stage.spice`), checks all 66 devices (62 transistors, 4
  MIM caps) against both schematics, flattens the bias generator (MB1..MB18), renames nets (I2,
  I3, I4, INP2/INN2, CM, CMFB, PDRIVE/NDRIVE, IBIAS, BG_*). Testbenches `diso_opamp_{OP,AC,NOISE,TRAN}`:
  1.8 V, inputs at 0.9 V, 10 kOhm to mid supply; AC copy a (gain, GBW, PM) and copy b with 50 pF
  (`pm_cl_deg`); NOISE in a follower (the open-loop 4 GH/4 GF deck made ngspice's noise gain
  scatter by decades) at 1 MHz and 1 Hz; TRAN slew into 10k || 50 pF.
- **SPICE baseline (drawn):** gain 87.4 dB, GBW 8.83 MHz, PM 63.8 deg, PM(50 pF) 49.6 deg, 556 uA
  (1.00 mW), 11.8 nV/rtHz at 1 MHz, 1.47 uV/rtHz at 1 Hz, slew 6.5 / 12.1 V/us — matches Burt's
  review (86 dB, 10 MHz, 60 deg / 50 deg).
- **Tables extended** (`scratch/techsweep/burt/`, `techsweep.extend`, old lengths bit-identical):
  nfet_01v8_lvt + 0.35, 4, 8; pfet_01v8 + 0.35, 8; nfet_01v8 + 8, 13.1. Then nfet_01v8_temp.npz
  (its L grid must equal the table's, else every nfet_01v8 project fails to load) and the ss/ff
  tables of nfet_01v8 and pfet_01v8 got the same lengths (merged, old bit-identical). 5T-OTA
  anchors unchanged (38.34 dB, 17.72 MHz, 88.08 deg, 13.04 uA, 0.596 V, 859.8; bare 37.96 ...).
- **Code:** `forward/measure.py` — a noise testbench may report several spot densities
  (`noise_spots`: each `let <key> = inoise_spectrum[$&<idx>] * <scale>` with its own fspot);
  `model.require` uses `noise_keys(deck)`. Anchors unchanged.
- **Model at the drawn design** (after three framework fixes below): gain -0.008 dB, GBW +0.47 %,
  PM +0.5 deg, PM(50 pF) +1.25 deg, isup +0.57 %, noise -1.1 % / +0.47 % (1 MHz / 1 Hz); every
  device current within ~1 % (reference 1.011 vs 1.002 uA).
- **Framework fixes (all general; 5T-OTA anchors unchanged; no other project affected):**
  (1) `model.spice_nodeset` — a build records SPICE's op of the bias deck at the drawn sizes
  (`nodeset` in model.json); `_drawn_op` starts from it when the walk and gmin stepping miss the
  drawn state (the beta multiplier landed in its other state: "no DC solution: KCL VDD").
  (2) `forward.characterize_gm_id` (per type levels; `characterize(levels=)`) — the width
  characterization's shift was extrapolated for the triode resistor MB5/MB8 at ~2 S/A (reference
  11 % high); CS3 uses nfet [2.5, 6, 12, 20] and VDS down to 0.03 V. (3) **bug**: design mode's
  drawn width ratio of a group member ignored `mult` (W, not W x m; `_base` uses W x m) — psrc's
  M36/M38 (mult 2) got half their current, NDRIVE/PDRIVE unbalanced, M11/M10 collapsed, 0/20
  points realisable; scanned every project: only CS3 has a group with mixed mult and no ratio.
- **Design variables** (project.yaml): groups pair [M16, M15], load1 [M13, M14, M19], pair2
  [M12, M11], load2 [M10, M9] (the diode first: M9's current is NDRIVE's leftover), outp [M6, M7,
  M8, M2] with M2 = K_q x M6, outn [M4, M3, M5, M1] with M1 = K_q 34/22 x M4 (one quiescent scale:
  independent K_p/K_n unbalanced the class-AB loop), psrc [M26, ... M40, M42] with M40 = M42 =
  K_tail x M26 (the CMFB source must scale with the tail). gm/ID ranges around drawn; 38
  ungrouped transistors pinned to their drawn nf/m (`fingers.fixed`; the auto plan folded the
  startup's 0.42/8 um devices to 0.08 um rows), the rest auto. `triode`: MB5, MB8, MB17, the
  self-cascode LVT tops M27..M43, M44, M30. Design mode: 20/20 random points realisable.
- **IOUT testbench** (SPICE only): followers sourcing / sinking 1 mA into 500 Ohm at mid supply;
  `verr_src_mv`, `verr_snk_mv` <= 5 (drawn 0.075 / 0.095 mV) — Burt's Iout > 1 mA, so a design
  cannot buy power with drive. Specs: Burt's goals + gain >= 85, PM(50 pF) >= 45; objective power.

- **AC testbench** (after two failures): open-loop gain by injection in a follower, A =
  -v(OUT)/v(INN) (Burt's own method); 4 GH/4 GF and then 100 kH/100 F loop-breakers left ngspice's
  AC solution noisy at some sizes without a load cap. PM folded into (-180, 180] with `floor`
  (added to `control.py`'s functions). 50 points/decade.
- **Forward** (`results/forward/`): 6 passes, 210 points; p90 on unseen points: gain 0.15 dB, GBW
  0.53 %, PM 0.27 deg, PM(50 pF) 2.0 deg (tolerance 1: not converged), isup 0.22 %, noise 0.44 % /
  0.51 %.
- **Inverse** (`results/inverse/`): Burt's goals GBW >= 10 MHz and 10 nV/rtHz at 1 MHz are
  infeasible in this space (noise floor 9.3; with GBW and either PM, nothing) -- held at the
  taped-out values (>= 8.8 MHz, <= 12 nV/rtHz); margins = measured p90 errors (`inverse.margin`).
  Round 0: 4/4 met every spec in SPICE; chosen **892.8 uW vs taped-out 1000.5 uW** (gain 85.9,
  GBW 8.85, PM 67.1, PM(50 pF) 48.6, noise 11.88 / 1484, slew 6.5/8.1, Iout errors 0.09/0.15 mV);
  run 2047 s. The inverse report's AC plot fails (looks for v(out)) -- cosmetic, not fixed.
- **Figures/paper:** `docs/figures/si_case_studies.py` has CS3 (forward panels 3+3); figures
  rebuilt and pushed to Overleaf; refs.bib + `burt2025opamp3` (note shortened to the access
  date); main.tex (Overleaf SHA `2251d16d…`): six taped-out designs (abstract, intro, setup,
  silicon intro, table row CS3, forward/inverse sentences, conclusion). To fit: trimmed CS3
  sentences, Mosplot corner sentence, PEX sentence, outlook, limit (i); dropped citations
  wang2020gcnrl, koziel2006spacemapping, yin2024adollm (each in a list). **Still 13 pages by one
  line** (the end of the IHP AnalogAcademy reference): one more short cut needed.
- Regression: 5T-OTA anchors unchanged after every code change (model and SPICE).
- Not committed: everything since 19e6237 (new project, tables, code, docs, figures, HANDOFF).

## 10-page cut (user, 28 Nov ~18:45: "Trim to fit 10 pages")

Done in `scratch/overleaf/build_fi2.py` (post-substitution block "10 pages"): removed floats
fig:cost-accuracy, fig:si-forward, tab:fdda-inverse, tab:summary (citing sentences reworded with
the numbers) -> 12 pages + 1 line (Overleaf `5050cff6…`). Plan for the rest (~240 column lines):
remove fig:si-inverse (~40); condense prose ~200 lines: Introduction 107 -> ~55, Framework 80 ->
~45, Forward (III) 204 -> ~130, Inverse (IV) 49 -> ~35, Setup 47 -> ~30, Discussion 28 -> ~15,
Silicon 58 -> ~45. Keep every result, both comparisons (Murmann/Mosplot, Table VII), Figs. 2/3.
Measure per stage: compile, count pages (pdf.js `.page` count) and last-page text length.
**Done: 10 pages, no `??`** (Overleaf main.tex `d062fffa…`). Floats removed as above; sections
condensed via `ten/*.tex` (intro, framework, forward intro + decks, levels, calibration/validity/
scaling, inverse + setup), swapped in by `_swap*` helpers in build_fi2.py that carry equations and
floats over verbatim (`%EQ:label%`, `%FLOAT:label%`, `%FIGFLOW%`, `%REST:...%`). eq:score dropped (the
score described in words). Not needed: fig:si-inverse, Discussion, silicon text. Numbering now:
Fig. 1 framework (fig1_framework), Fig. 2 sizing flow, Fig. 3 silicon inverse; Tables I specs, II
forward, III campaign, IV silicon, V lut comparison. References start on p. 8.
**Then (user): fig:cost-accuracy restored at `width=\columnwidth`** (`ten/fig_cost.tex`, placed after
the intro's first paragraph, cited there; its caption brings back yin2024adollm and wang2020gcnrl).
Still 10 pages, no `??` (Overleaf `c50de914…`); page 10 nearly full. Numbering: Fig. 1 cost-accuracy,
Fig. 2 framework, Fig. 3 sizing flow, Fig. 4 silicon inverse. The user will handle further page work.

## Where each case stands

| case | project | state | still to do |
| --- | --- | --- | --- |
| CS1 LDO (devstdin, SKY130) | `projects/ldo-tt08` | forward rebuilt with the finger plan: **converged at pass 0**. Inverse run 1 (min. area): 7/8 specs, missed the 1 V line-step dip (102 vs 50 mV, SPICE-only; loop at 0.71 MHz) — copy in `scratch/cs1_inverse_run1/`; it exposed the re-anchoring bug (fixed). **Inverse run 2, with a modelled proxy `ugf_khz ≥ 2000`: all 4 candidates met every spec in SPICE, round 0** — line step 31.7 mV, load step 6.4 mV, UGF 2.1 MHz, PM 66°/85°, PSRR 44.8 dB, load/line reg 8.4 mV/mA / 6.1 mV/V — at **67 µm² of gate area** (the taped-out design: ~1400 µm², 20 µm × 2 µm units) | done |
| CS2 OTA (devstdin, SKY130) | `projects/ota-tt08` | forward converged at pass 0 with the finger plan. **Inverse: every spec met in SPICE, first round** — gain 92.0 dB (≥ 90), GBW 26.2 MHz (≥ 25), PM 64.1° (≥ 60), noise 1.65 µV/√Hz, PSRR 108.6 dB and slew 45/48 V/µs (SPICE-only) — at **104 µW against the drawn 197 µW (−47 %)**; surrogate within 0.04 dB / 1.2 % / 0.13° of SPICE. (The drawn OTA itself reads 89.7 dB at these conditions, just under devstdin's 90 dB.) | done |
| CS3 FDDA (SkillSurf, SKY130) | `projects/fdda-ina` | forward, inverse, campaign done (Nov 5); the study's own spec set is out of reach (PM 58.9 vs 60°, noise 357 vs 250 nV/√Hz); 20/20 achievable campaign cases met in SPICE | nothing (report only) |
| CS4a bandgap (devstdin, SKY130) | `projects/bgr-tt08` | forward with MOS temperature tables: drawn design exact over −40…140 °C (core nodes 0.1 mV, VREF ≤ 1.6 mV); over the space **not converged** (p90 VREF 6 mV, curvature 21 %, tc20 101 µV/°C, line 3.4 mV/V; isup ok). **Inverse (min. curvature): 3/4 candidates met every spec in SPICE**; confirmed: VREF 1.208 V, **curvature 1.69 mV vs the taped-out 7.41 mV (4.4× flatter)**, tc20 4.75 µV/°C, line 3.33 mV/V, isup 73.0 µA (taped-out 80.1), PSRR 49.7 dB, startup 4.5 µs. `results/forward/`, `results/inverse/` untracked | done |
| CS4b bandgap (IHP, **SG13G2**) | `projects/bgr-ihp` (new) | imported; SPICE baseline 0.602 V, 1.94 mV, 19.2 µV/°C, 5.0 mV/V, 46.4 dB, 184 µA. Forward: drawn VREF 0.6 mV; over the space not converged (line 2.4 mV/V, tc20 39 µV/°C outside). **Inverse (min. isup): all 4 SPICE candidates met every spec** — 128.3 µA vs IHP's 183.5, 0.618 V, 3.29 mV, 33.7 µV/°C, 4.3 mV/V, 47.8 dB. Its *confirmation* was wrong (sky130 attribute names/units in an IHP schematic) — fixed (`Pdk.schematic_sizes`; verified: the confirm now equals the SPICE round); first run's files in `scratch/cs4b_inverse_run1/` | done (rerun with the fix: confirmed = SPICE on every metric) |
| CS5 Vth current ref. (devstdin, SKY130) | `projects/vthref-tt08` (new; replaces the PLL, which moved to `scratch/cs5_pll_dropped/`, untracked) | drawn from devstdin's published schematic PDF (no Xschem source published), checked against its LVS device list (17 devices). Startup diode drawn as 1 µm² (the symbol's default area=1e12 is a 1 m² junction under sky130's scale: the reference never started). SPICE at 3.3 V, 27 °C: sink 9.10 µA, source 9.11 µA, supply 53.1 µA, line 1.29 %/V, startup 7.9 µs. **Temperature:** ngspice 47 applies none of xhigh_po's TC (its body is behavioural; 2.38 µA drift) — new `pdk_fixes: [xhigh_po_tc]` applies SkyWater's coefficients (body tc1 −1.47e-3 at nominal); drift **0.194 µA** pk-pk over −40…140 °C, devstdin's plot ~0.21. (open_pdks' combined library writes the body's tc1 as −1.47e-3 − 5e-7·rs = −2.47e-3, where SkyWater's source multiplies 5e-7 by a Monte Carlo deviation of mean 0 — a conversion slip; with it the drift is 2.08 µA.) **Startup bench:** ngspice's default abstol/vntol stall the transient near VDD ≈ 0.8 V (hours); `.option abstol=1e-9 vntol=1e-4` → 32 s. **Forward run 1 (19:40–21:14): converged at pass 0, but its baseline was dead** — see *CS5 baseline* below; copy in `scratch/vthref/forward_run1_dead_baseline/`. **Model at the drawn sizes, fixed:** isink 9.0945 µA (SPICE 9.102), isource 9.105 (9.113), isup 53.06 (53.11), line 1.292 %/V (1.291), drift 0.205 / 0.201 µA pk-pk (0.194 / 0.189). **Forward run 2 (21:45–22:11, on the fix): converged at pass 0** — baseline currents −0.09 %, line +0.001 %/V, drift +1.8 % (the metric's error form), every device's SPICE op filled in; p90 on 40 fresh points: currents 0.15 %, line 0.026 %/V, drift 3.2 % (bare tables 0.86 % / 0.10 / 5.7 %); tier 2 fitted nothing **Inverse (min. sink drift, 28 Nov 01:10–03:06, after the speed fix): all 4 candidates met every spec SPICE measured; none drifts less than the taped-out design** — confirmed 0.197 µA vs 0.194 (surrogate 0.185; candidates 0.195–0.199 in SPICE across 2× gate area: the drift is the VGS(MVTH)/RREF1 cancellation, below the surrogate's resolution of 15 % + 0.1 µA); 9.23/9.29 µA, isup 53.8 µA, line 2.03 %/V (taped-out 1.29, not a spec); surrogate within 0.1 % on currents, 0.03 %/V on line, −6.5 % on drift. **Startup unverified:** every candidate's START transient stalls while VDD ramps through ~1–1.5 V (2.9–4.7 µs of 100 after 75 min); gear, reltol/chgtol, itl4=100, 20 ns max step, rshunt, gmin=1e-10 and the stock PDK library all stall at the same place (`scratch/vthref/start2/`); the drawn design passes in 136 s. The four runs and the confirm's were killed, so the flow records startup as missed ("only SPICE-only specs missed"); the figures and report call it *unverified*. | done (startup unverified) |

## Runs

- Done: `lookup_tables/sky130_lookup/nfet_01v8_temp.npz` (48 min; the first
  attempt died when Docker Desktop stopped — restart with `open -a Docker`, then
  `docker start iic-osic-tools_xserver`).
- Done: CS5 forward run 2 (21:45–22:11), log `scratch/vthref/forward.log`.
- Done (user's request, 27 Nov): `caffeinate -i python -u -m analog_sizing
  inverse vthref-tt08`, log `scratch/vthref/inverse.log`. **Restarted 28 Nov
  ~01:10 on the speed fix below** (the first run, 22:11–01:05, was still in its
  3000-design screen: ~15 s per design); screen 10 min, DE 26 min, then the SPICE
  check hung on the startup transients (see the CS5 row) until killed at 02:57.
  **Open:** `SpiceBatch` has no per-deck time limit, so one stalled transient
  hangs a whole inverse run; a `timeout` around each ngspice (a missing
  measurement then reads as unverified) would be the fix.
- Done: ss/ff tables for nfet/pfet_01v8 (00:07–02:41) in the worktree's
  `scratch/techsweep/{ss,ff}/`; not yet copied into its `lookup_tables/`.
- Done: final PDF `docs/case-studies-report.pdf` (`make_report.py`; CS5's text in
  `narrative.py`, the PLL text gone; an unmeasured SPICE-only spec now reads
  "unverified"). `si_case_studies.py`: a candidate passes if it meets every spec
  SPICE measured (a SPICE-only spec with neither a model nor a SPICE value is
  unverified) — changes only CS5's markers. Stray: an ngspice from the 27 Nov
  startup-bench experiments (`scratch/vthref/start`) had run 7 h 50 min at 290 %
  CPU; killed.
- **CS5 inverse speed fix** (28 Nov, `forward/control.py`, `forward/model.py`;
  uncommitted, also copied into the multicorner worktree). Profile: 85 % of an
  evaluation was the dc-temp sweep, and nearly all of it the points whose
  operating point did **not** converge — swept from a non-solution, Newton ran
  to its 100-iteration limit at every one of 19 temperatures; the other two
  benches did the same (plus two retries each). Those points are invalid
  whatever the rest says (`valid` needs the bias op converged). Now:
  `dc_temperature` sweeps converged rows only (NaN for the rest); `_complete`
  solves the other benches only for rows whose bias converged (the rest keep
  their seed, `maxit=0`); `_Context.eval` runs under `np.errstate(all="ignore")`
  (a numpy warning inside the no-builtins `eval` died with
  `KeyError: '__import__'`). **Verified:** 20 random CS5 designs 285 s → 24 s
  (12×); validity, reasons and every valid design's metrics identical (≤ 6e-14);
  5t-ota analyze() anchors unchanged (38.34 dB, 17.72 MHz, 88.08°, 13.04 µA,
  0.596 V, 859.8 nV/√Hz). Only invalid points' metrics change (NaN, not junk).
- Then (user's request, 27 Nov): the **final results PDF**, then **put the results
  into the user's Overleaf project**. The link given,
  `github.com/kithminrw/silicon-photonics-lasers-tutorial`, is the Open-Photonics
  tutorial *website* (Jekyll, no LaTeX) — wrong link, nothing written there. The
  Overleaf project is <https://www.overleaf.com/project/6a42203d0e035ab06a1179fe>;
  git access failed (Overleaf wants username `git` + a token; never in chat), so
  it is edited **in the browser pane** (user signed in). It is the IEEE TCAD
  manuscript *Open-FIDO* (`main.tex`, 1255 lines; `refs.bib`, `figures/`).
  Its Sec. VII (setup) and VIII (results) report the *earlier* projects (5t-ota,
  ldo, fdda-ina + 80-set campaigns); the BGR, layout and abstract's last sentence
  are TODOs; Discussion limit (i) still says "tables hold one temperature".
  None of the silicon-proven case studies is in it. **User chose: add them beside
  the existing results** (keep everything already there; the paper's planned
  "low-noise low-voltage BGR" TODOs stay — the authors decide whether the two
  silicon bandgaps replace it). **Done in Overleaf (28 Nov ~03:35):** new
  `silicon_case_studies.tex` (SHA `e343f530…` = `scratch/overleaf/`), new
  `figures/fig_si_forward.tex` (`b81da60f…`), `fig_si_inverse.tex` (`f8c825d6…`),
  `fig_si_gmid.tex` (`e466d74c…`) — all byte-identical to the repo — and
  `\input{silicon_case_studies}` before "Layout Density…" in `main.tex`;
  compiles (25 pp.; figures on pp. 16–18, no `??`; log 101 messages, was 93).
  **Text edits done in Overleaf (28 Nov ~05:45, user: "Yes, edit them"):** the
  abstract's TODO → a results sentence on the five taped-out designs (the
  layout/BGR TODO kept, reworded); Watfa *et al.* in Sec. II-B, Table I (an empty
  row like the others) and the SOTA paragraph; Sec. IV: Level 0 read at the
  finger width + a finger-plan paragraph; Fig. 2's caption names the plan and
  (W, L, nf, m); Implementation: SG13G2 PDK, 5 V / PSP-OSDI / temperature / PNP /
  ss-ff tables; one pointer sentence each in Sec. VII-B and VIII's intro;
  Discussion limits (i) (temperature DC-only; corners per corner, the 5t-ota-corners
  result), (iii) (+ DC temperature; startup), (iv) (5 V tables hold the
  transcapacitances). The two `\todo{cite}`s → `devstdin2024tt08` + `venn2024tt`,
  `ihp_analogacademy` + `ihp_pdk` (two entries appended to `refs.bib`).
  Every edit verified by exact text; record in `scratch/overleaf/main_edits_2026-11-28.md`
  (git-ignored) with `refs_additions.bib`; `silicon_case_studies.tex` there =
  Overleaf (`191bd7cc…`). Recompiled: 25 pp., root `main.tex`, no `??`, citations
  [120]/[121] resolve. **Left for the authors:** the paper's own TODOs (Table I
  cells, the planned BGR, layout, contributions O1/O2 wording, host CPU/RAM and
  repo URL), and Watfa *et al.*'s full text (the claims used are its title and
  abstract).
  - **Figures (user's request):** `docs/figures/si_case_studies.py` (gmid env)
    writes `fig_si_forward.tex` (figure*, p90/tolerance per metric × 3 model
    versions, grouped by case) and `fig_si_inverse.tex` (column: (a) objective vs
    taped-out, (b) surrogate |error|/tol at every SPICE-checked candidate,
    rejected candidates as ×); `build.sh fig_si_forward fig_si_inverse` → PDF/PNG.
    pgfplots, the paper's fonts; palette checked with the data-viz validator.
    pgfplots note: `xmode=log` must be an axis option, not inside a custom style.
  - **Text draft:** `scratch/overleaf/silicon_case_studies.tex` — new subsection
    `sec:cs-silicon` (summary table*, both figures, per-case paragraphs; every
    number checked against the result files; source citations left as \todo).
    Compiles in an IEEEtran harness. CS5's inverse numbers are \todo until its
    run ends. Planned `main.tex` edits: `\input{silicon_case_studies}` before
    "Layout Density…"; abstract's TODO sentence → results sentence (+ keep the
    layout TODO); one pointer sentence each in Sec. VII-B and VIII's intro;
    Implementation paragraph (5 V / SG13G2 / temperature tables); Discussion
    limit (i) (temperature now covered; small-signal at 27 °C; corners not).
  - **Fig. 2 updated (user's request, 27 Nov):** `docs/figures/fig2_sizing_flow.tex`
    now has the **Finger plan** in Stage 1 (after Level 1; loop back to Level 0,
    "re-solve until the plan holds"), Level 0 at the finger width W/nf, the
    output "Sized netlist (W, L, nf, m) → layout", and PDK inputs naming SG13G2.
    One row taller (H 7.6 → 8.74); stages 2–4 spread to the same rows. Rebuilt
    (`build.sh fig2_sizing_flow`; README picks up the PNG). **In Overleaf
    (27 Nov, user's request): `figures/fig2_sizing_flow.tex` replaced**, verified
    byte-identical to the repo (SHA-256 `4cdf485f…`). Its compile then failed:
    the project's *Main document* setting was **None**, so Overleaf picked the
    figure (it has its own `\documentclass`) as root. **Fixed with the user's OK:
    Settings → Compiler → Main document = `main.tex`**; the paper compiles and
    shows the new Fig. 2 (93 log messages, apparently warnings, not triaged). Also to update: Sec. IV's level
    list (Level 0 "shifted to each transistor's own width") and Fig. 2's caption
    should mention the finger plan.
    - Overleaf editing that works: open the file, click in the editor, Cmd+A,
      then the browser's `type` action with the whole text (inserted verbatim —
      no bracket auto-close or auto-indent); verify with a SHA-256 of
      `document.querySelector('.cm-content').cmView.view.state.doc`. Synthetic
      Cmd+V does not reach the clipboard.
  - **New Fig. 1 (user's request; concept A "cost vs accuracy" chosen, 28 Nov):**
    `docs/figures/fig1_cost_accuracy.py` → `fig1_cost_accuracy.tex` (single
    column, 2.9×2.6 in). x: SPICE simulations per sizing task; y: error of the
    model the search trusts vs SPICE; open = hand-derived model, filled =
    generated; strip below = SPICE-in-the-loop (exact). Prior-work numbers only
    as the papers report them (research agent read 10 of 13 in full; quotes in
    the generator's source block); NEMESIS/White-Op left off (no per-task cost).
    **Caveats:** Mosplot's point is from its *abstract only* (1 sign-off sim,
    "within 3.5 %, typically under 2 %") — check the full text before
    submission; Daems'03 and Lyu TCAS-I'18 could not be accessed; Bujana's sims
    use the paper's N+1 rule (Table IV "Sims" may be rounds). This work: p90
    0.11–4.6 % (median 1.2 %) over relative metrics of 6 converged models, ~4
    sims/spec set, calibration 40–136. **In Overleaf (done, compiles):** new
    `figures/fig1_cost_accuracy.tex` (byte-identical, SHA `71f6ead3…`), the figure
    environment + caption after the intro paragraph ending "have proven
    effective.", a reference sentence after "…when the specifications change.",
    and `watfa2026residual` appended to `refs.bib`. Fig. 1 lands top of p. 2;
    every caption citation resolves. **Simplified on the user's request (28 Nov):**
    one labelled point per kind of method (no range bars, whiskers, dashed
    calibration line or legend), one grey "SPICE in the loop: exact" bar, a
    "better" arrow; the ranges and the one-time calibration moved into the
    caption. Overleaf file replaced and caption rewritten. Then a key for the
    shaded corner ("fast and accurate: < 10 runs, < 5 % error"); Overleaf file
    SHA `9d34147a…` = repo. LLM-derived models: only Bujana et al. is placed
    (the one LLM-equation paper reporting both a per-design SPICE count and an
    error vs SPICE); NEMESIS (4.3–6.7 % avg error, SPICE count not reported) and
    White-Op (error vs behavioural sim) cannot be placed without guessing.
  - **Overleaf Main document:** setting it by script did not persist (compiles
    kept picking the open standalone figure as root). Fixed by a real keyboard
    change in Settings → Compiler (to another file and back to `main.tex`);
    the raw log started `**main.tex` once — but the next compile (after editing
    the figure file) was rooted at `fig1_cost_accuracy.tex` again, so the
    setting is not persisting from the browser automation. **Asked the user to
    set Main document = main.tex themselves.** If a compile fails with
    `\abx@aux@refcontext` undefined in `output.aux`, check the root first.
  - Fig. 1 final (28 Nov, user's choice): "(Mosplot)" removed from the label
    ("hand-derived g_m/I_D eqs."; the caption still cites it); "this work
    (generated from the netlist)" on one line; plot 5.6 cm wide; the arrow aimed
    at the bottom-left corner, (5000,6)→(250,2.2), "better" at its start (the
    user's preferred version). Overleaf file = repo (SHA `e335dd29…`).
    **The user set Main document = `main.tex` (28 Nov, ~00:35); recompiled:
    root `**main.tex`, no failure, Fig. 1 (label, key, caption) on p. 2.**
  - **Related work to cite (user pointed to it, 27 Nov):** Mosplot,
    github.com/medwatt/gmid (Apache-2.0) — Watfa, Garcia-Ortiz, Sassatelli,
    "A Residual-Equation Framework for gm/ID Analog Circuit Design with Automated
    Multicorner Sizing", IEEE TCAS-I 2026, doi 10.1109/TCSI.2026.3736902.
    Hand-derived equations per topology (library: 5T, telescopic, folded cascode,
    two-stage Miller, mirrors, constant-gm bias), no SPICE calibration, but **all
    corners at once**. Ideas offered: cite + position in Sec. II/VIII-SOTA; a gm/ID
    design-chart figure of the inverse designs vs taped-out; multicorner support;
    optional Mosplot baseline. **User chose: cite + design-chart figure** —
    `fig_si_gmid.tex` (ID/W vs gm/ID per case, taped-out → inverse arrows; built,
    CS5 panel pending its inverse).
  - **Multicorner** (user asked to run it here after its own session failed to
    start): step 1 done — **`docs/multicorner.md`, a design proposal for the
    user's review** (what exists, per-corner tables/characterization/networks,
    worst-corner specs, cost × k, verification, 4 open questions). **User
    approved as proposed (27 Nov ~23:20)**: tt/ss/ff, objective at tt, full
    calibration per corner.
  - **Prototype code: git worktree `scratch/worktrees/multicorner`, branch
    `multicorner`** (from `65de4b8`; isolated so the running CS5 inverse's code
    is untouched). Staged, **not committed**. Run its code with
    `PYTHONPATH=<worktree>/src` (the gmid env's editable install points at the
    main checkout). What it adds:
    `lut` tables per corner (`lookup_tables/<pdk>/<corner>/<device>.mat`,
    `REFERENCE_CORNER="tt"` stays top-level); `Network(corner)` + `at_corner()`;
    `ForwardModel(corners=…)` with `at_corner()` context (per-corner networks and
    `devices_<corner>.json`), `corners` in model.json; `Surrogate(corner=)` +
    `CornerSurrogate` (design at the reference, the same sizes at each corner →
    `metric@corner` keys; valid only if valid everywhere); `SpiceBatch(corner=)`,
    `run(..., corner=)` via `swap_corner` (`.lib … tt|mos_tt`); forward flow
    `corners:` key, per-corner baseline/scoring/tier 2/convergence, report
    section; inverse `worst_violation`/`worst_met` (max over corners) in search,
    screen cache, SPICE check, re-anchor, records; inverse report section;
    `techsweep.sweep_like` + `asz tables <dev> --corner <c> [--lengths …]`
    (reference grid and quantities only). Not done: `asz campaign` is still
    reference-corner only. Checked so far (host only): 5T OTA anchors exact;
    a single-corner inverse search on 5t-ota runs. Test project:
    `projects/5t-ota-corners/` (copy of 5t-ota + `corners: [tt, ss, ff]`).
  - **Done:** the like-for-like test — `asz tables nfet_01v8 --corner tt
    --lengths 0.15 1` reproduces the table: median 0.01 %, p99 < 0.07 % on every
    quantity where it is not ~0 (`techsweep.check` itself shows NaN there: 0/0).
  - **Done:** ss/ff tables for nfet_01v8 and pfet_01v8 swept and checked, copied
    into the worktree's `lookup_tables/sky130_lookup/{ss,ff}/` (committed with the
    branch like the tt tables, ~58 MB; `asz tables <dev> --corner <c>` re-sweeps
    them).
  - **Forward `5t-ota-corners` (28 Nov 03:23–04:55, log
    `scratch/mc/forward.log` in the worktree):** drawn design per corner within
    0.03 dB / 0.5 % / 0.2° / 0.06 % of SPICE at tt, ss and ff (tt = the 5T OTA
    anchors: SPICE 38.35 dB, 17.66 MHz, 87.87°, 0.596 V, 858.8 nV/√Hz). After
    pass 4 (136 points): tt and ff inside every tolerance; ss outside on GBW
    (p90 3.8 % vs 3 %) and isup (4.6 %).
  - **Evidence, single-corner design at ss/ff** (`scratch/mc/old_design_corners.py`):
    the 5t-ota inverse design (tt: 20.34 MHz, 21.3 µW — reproduces its confirm
    exactly) gives **15.77 MHz at ss: fails GBW ≥ 20**; ff 25.7 MHz, 27.5 µW. Gain,
    PM, noise met at every corner. (V1 is a fixed voltage: ss's current drops 24 %.)
  - **Inverse `5t-ota-corners` (04:58–05:03, log `scratch/mc/inverse.log` in the
    worktree): all 4 candidates met every spec at every corner, round 0.**
    Chosen: 26.9 µW (vs 21.3 single-corner), GBW 24.8 / 20.2 / 29.9 MHz at
    tt / ss / ff, gain ≥ 38.8 dB, PM ≥ 86.9°, noise ≤ 379 nV/√Hz. Rerun through
    `Design.measure` at each corner (`scratch/mc/new_design_corners.py`):
    identical. After the merge: `asz doctor` passes, the 5T OTA anchors (SPICE,
    model, bare) exact, cs-amp at its committed sizes identical.
  - **CS2 at ss/ff (28 Nov ~06:00, user: "Run CS2 at the ss and ff corners"),
    SPICE only, `scratch/cs2_corners/designs_at_corners.py` (→ `.json`; sizes via
    `inverse.flow.drawing_sizes` — setting `m` instead of the schematic's `mult`
    left the drawn multipliers on and gave nonsense):** the CS2 inverse design
    (104 µW) **meets every spec at tt, ss and ff** — gain 92.0 / 92.4 / 91.6 dB,
    GBW 26.2 / 25.9 / 26.5 MHz (≥ 25), PM 64.2 / 64.1 / 64.2°, PSRR 109 / 103 /
    127 dB, slew ≥ 44 V/µs, power 104.1 / 103.9 / 104.3 µW. The taped-out design
    misses gain ≥ 90 at all three (89.7 / 87.2 / 89.4 dB; 197 µW). The bias comes
    from the testbench's 10 µA IB, so the currents do not move with the corner
    (unlike the 5T OTA's fixed V1). A multicorner *sizing* of CS2 needs ss/ff
    tables for nfet/pfet_g5v0d10v5 first (not swept) — **the user declined it
    ("No, this is enough")**.
  - **Not done:** `asz campaign` at the reference corner only; ss/ff tables for
    the 1.8 V nfet/pfet only (no 5 V, LVT, IHP or temperature tables), so no
    silicon case study runs at corners yet (CS2's OTA would be next).
  - **Open question found on the way:** CS2's inverse candidate 1 came back from
    SPICE with GBW 0.4 kHz, PM 0.13° (surrogate: 26.3 MHz, 61.6°); rejected by the
    flow, cause not investigated (the inverse batch has no "bias far from the
    model's" check like the forward's status 2?). CS4a's candidate 0 gave no
    SPICE result at all.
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
