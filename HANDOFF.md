# Handoff — the six case studies

*2026-11-30 ~17:15 (MST): **results final (user: "leave these final")** at tag tcas-i-v1 (299ee69). Not done, by choice: CS4b at the standard search budget (still 1500/20), an end-to-end clone rerun of one case, re-runs of ldo/cs-amp (still on the 5 Nov characterization; README status table only). Later (user): Fig. 5(c) labels moved clear of the lines (e91a645, tag moved); the three 'flagged before simulation' sentences reworded (flagged by the surrogate; the four closest designs simulated once to confirm). Paper back at **11 pages**, clean. Open: the FDDA's bare-tables noise 5e6 % in Table II.*
*2026-12-01 (reviewer-risk pass, user: points 1-5 + the FDDA footnote, <= 95 % weekly usage): in Overleaf -- p90 confidence sentence in the Protocol (30 points: 24th to largest at 90 %), Limits (v) selection bias (PM 0.9 deg random vs 3.7 deg campaign) and (vi) scope, Table II FDDA bare noise '--' with footnote, silicon comparison qualified as pre-layout without mismatch, intro positioning vs ASTRX/OBLX and MAELSTROM, WEIBO cited, contribution 2 'flags infeasible sets from the surrogate'; refs.bib + ochotta1996astrx, krasnicki1999maelstrom, lyu2018weibo, liu2014gaspad, gardner2014constrained (verified via Crossref/PMLR; first names of Ochotta and Gardner partly unverified). Compiles clean, 12 pages. Running (background agent): WEIBO-style constrained BO and DE directly on SPICE for the 5T-OTA (FDDA if time) -> reproduce/baselines/; PVT check of taped-out vs inverse designs (5T-OTA, CS1, CS2, CS5, CS6) -> reproduce/robustness/. Their results then go into the paper (baseline comparison, PVT paragraph). **Done 01 Dec ~04:30:** BO beats this work per single spec set (5T-OTA 20.84 vs 21.29 uW, reached ours after 37 SPICE designs; FDDA 32.00 vs 35.10, beaten after 47); DE 472 to reach ours. PVT: neither design meets every spec everywhere; inverse fails fewer points for CS1/CS5, more for CS2/CS6 (LDO load regulation at 125 C; op-amp closed-loop PM cold). Paper reframed: amortisation over spec sets, nominal-corner qualifier, PVT paragraph, Table VII baselines.*
*Updated 2026-11-30 ~17:00 (MST): **CS5 and CS6 swapped (user)** -- CS5 = Poole's folded-cascode OTA (fdota-mmwave, 37 MOS), CS6 = Burt's op-amp (opamp3-ttsky25a, 62 MOS): si_case_studies.py CASES, Figs. 7-8, case-studies.md tables, CLAUDE.md, project.yaml headers, src comments (the op-amp's beta multiplier, triode resistor, 1 Hz noise), reproduce/, paper. Dated history (CS5 was a PLL until 27 Nov; the op-amp became CS5 on 29 Nov) left as written; docs/report/ (old generator) untouched.*
*Updated 2026-11-30 ~15:30 (MST). The folder was restored from the Trash as `llm-analog-sizing-2026-11-30` (container and gmid env re-pointed at it). Since the 06:15 tag: (1) **characterization reuse fixed** -- `characterize.FORMAT` (2); a saved devices.json is reused only at the current format (pre-stamp files count as 2 if they hold GM/GMB/junction). The 5T-OTA and the FDDA's nfet had reused the 5 Nov one. (2) **Fresh 5T-OTA** (pass 2, 88 pts; inverse 21.29 uW, 20.35 MHz, 41.2 dB, 84.2 deg, 272 nV; campaign 27/30 + 3/3, 156 SPICE, 20 min -- the 3 misses are PM at 40-134 MHz GBW, surrogate over-predicts PM up to 4.8 deg; user chose to report it as is, option A) and **fresh FDDA** (pass 3, 150 pts; inverse 35.1 uW, 4/4; campaign 20/20 + 4/4, 47 min). (3) **CS5 inverse at the standard budget** (3000/40; project.yaml): 847.2 uW (-15 %), 78 min. (4) **CS6 7th pass tried, not kept** (PM tt 1.46 deg); project.yaml back to 6, results restored. (5) Paper: corner method paragraph (III-C) + sentence (IV-B), Fig. 3 'Simulate in ngspice ... at every corner' (both stages), Fig. 6 moved to p7, Fig. 7 under Table V on p8 (user). Fig. 1 now reads the paper's converged circuits only (cs-amp dropped). Model anchors in CLAUDE.md now 38.33 / 17.70 / 88.06 / 13.04 / 0.596 / 860.6 (bare unchanged). Scripts: scratch/doc_edits_2026-11-30.py; Overleaf edits by in-page JS through scratch/overleaf/bridge.py (.claude/launch.json `overleaf-bridge`); Overleaf compiles now time out at ~19 s on the first try after a figure change -- recompile. **Paper updated ~16:30** (51 replacements + 8 trims, all anchors unique; Figs. 1, 5, 8 uploaded): Overleaf main.tex sha 707190b2b47bb506 = scratch/overleaf/pull/main_2026-11-30b.tex. **12 pages**: one line of the last reference spills onto p12 (my trims of the added text did not recover it); the red note '(Remove LLM mention from repo name)' is still in Reproducibility. Floats: Fig. 6 p7, Table V + Fig. 7 p8, Fig. 8 p9, Table VI p10.*
*Before: 2026-11-30 06:15 (MST): re-run at tcas-i-v1 done, paper and docs updated, committed and tagged — see **CHAIN ENDED** under *WHEN THE CHAIN ENDS*.*
*Before: 2026-11-28 19:20 (MST). Paper cut to 10 pages (see *10-page cut*). 18:40: CS3 done (forward 6 passes, inverse 893 vs 1000 uW); paper 13 pages by one line. Since 14:45: CS3 is now Rod Burt's three-stage op-amp (FDDA -> CS6) — see *CS3 -> Rod Burt's three-stage op-amp* below. 14:45: Since 13:20: Mosplot at ss/ff, PEX loop in Fig. 2, Table VII full-width, Avishka at NYUAD — see *Mosplot at corners, PEX in Fig. 2, ...* below. Before that, 12:10: **Manuscript: forward/inverse only, 12 pages** (`backup.tex` = full draft). Since 11:05: title option 1, authors Kithmin/Avishka/Udara only, and a **comparison with Murmann 2024 and Mosplot** (new Sec. VI-E + Table VII) — see *Comparison with gm/ID lookup-table methods* below.*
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
References (user): biblatex `doi=false, isbn=false, eprint=false`, `\bibfont` footnotesize, `\bibitemsep` 0 (build_fi2.py); no DOIs left; still 10 pages, page 10 a quarter full (Overleaf `c6d3d187…`).
Abstract (user: significantly smaller): ~1900 -> 974 chars (`ten/abstract.tex`); the paper is now **9 pages** (Overleaf `717b068c…`).
References: papers lose their URL (`\AtEveryBibitem` clears url/urldate except for misc/online entries); no "[Online]. Available:" left; websites keep theirs (howpublished). Inserted into Overleaf directly because **the user is now editing main.tex in Overleaf** (it differed from build_fi2's output): Overleaf is the source of truth from here; do not push a full build_fi2 rebuild over it.

## Paper restructure (user, 28 Nov ~21:00) -- DONE (Overleaf main.tex `9362ade0…`, 9 pages, no `??`)
Then (user): framework figure (fig:flow) defined right after Fig. 1 so it sits at the top of p. 2; fig:si-forward restored after the silicon table and cited again -> Overleaf `68b4c9d6…`, 10 pages, no `??`; Figs. 1 cost (p1), 2 framework (p2), 3 flow (p4), 4 silicon forward (p7), 5 silicon inverse (p8).
Then (user): CS2 dropped from the lookup-table comparison (Murmann replication paragraph, CS2 rows of Table V, footnote a removed; 5T-OTA rows with Script/Mosplot/This work kept) and the section moved before Silicon-Proven Designs (now VI-C, silicon VI-D) -> Overleaf `d121090d…`, 9 pages, no `??`. Table V footnotes re-lettered a, b, c (user). Then: tab:si-summary and fig:si-forward defined right after \label{sec:cs-silicon} -> Table V and Fig. 4 on p. 7, Fig. 5 on p. 8; 9 pages, no `??`.
Mosplot paper (Watfa, Garcia-Ortiz, Sassatelli, TCAS-I, accepted; user's PDF) read and checked: it
states bias and small-signal quantities within 3.5 % of Spectre (typically < 2 %) on its 25 built-in
models (65 nm, 130 nm); widths W = ID/JD with capacitances per unit table width (no bin correction);
CMA-ES outer + least-squares inner; three-corner benchmark vs a commercial simulator-in-the-loop flow
(3900+ Spectre runs, 66x the time). Fixed in Overleaf: Sec. VI-C's "neither ... states the model's
error" now credits the 3.5 % and limits our claim to bins and per-metric error-as-margin; Table V's
Mosplot "Error vs. SPICE" = "<=3.5%, devices". The intro and Fig. 1 caption claims hold. 10 pages.
Then (user, "log the run time of the hand drawn cases in table 3"): tab:campaign got a `Run (min)`
column from projects/*/results/campaign/report.md -- 5T-OTA 24, FDDA INA 64, total 88 (whole
campaign: surrogate searches + SPICE checks). Fits the column; 9 pages (the user's own trims since:
37 references), no `??`.
Open: Sec. "Comparison With Other Methods" still quotes the **old** FDDA result (357 nV/rtHz at
39.9 uW, 2238 um^2) against the PSO study's 777 nV at 37.8 uW, 1311 um^2; the case study now gives
the rerun under the 400 nV spec (396 nV, 34.7 uW, 1462 um^2). -> Updated (user: yes) to the rerun's
396 nV at 34.7 uW and 1462 um^2 (the only stale occurrence); 9 pages, no `??`.
CS5 question (user: its optimisation "does not seem impressive"; other choices?). Drift (the objective)
is fixed by VGS(MVTH) vs RREF1's TC: best 0.197 vs drawn 0.194 uA. Over the 3688 spec-meeting designs
in results/inverse/search.csv: supply current 53.45..61.7 uA (drawn 53.1 -- every branch carries the
reference current: no headroom); line sensitivity best 0.98 %/V (drawn 1.29: -24 %); drawn transistor
gate area 3050 um^2 (+ RREF1 56, RSU 97), the drift-optimised design ~1354 (-56 %) without trying,
MVTH 850 of it. Proposed: rerun CS5 with `minimize: area_um2` under the taped-out design's own specs
(10 uA +-10 %, drift <= its 0.194 uA, line <= its 1.29 %/V, startup) -- awaiting the user.
-> User: yes. Drift <= 0.194 is out of reach (the drift run's best was 0.197 in SPICE), so
project.yaml now holds drift <= 0.21 uA (the designer's published value), line <= 1.3 %/V,
`minimize: area_um2`, margins = measured p90 (drift 4 %, line 0.05 %/V). Taped-out MOS gate area
(the model's area_um2: sum W*L*m over every MOS, MSUL included) = **3050 um^2**. First run: search
fine (best score 0.38 of the screen median), then Docker was down -> restarted Docker Desktop,
reran (log `scratch/vthref_area_inverse.log`). Round 0: all 4 candidates meet current, drift
(0.197-0.204 / 0.200-0.209) and line (1.14-1.24) in SPICE; startup transients running (they
stalled ~75 min last time). results/inverse/ was cleared by the run (old drift run is in git).
NEXT: areas from design.json -> Table V row (objective "gate area (um^2)", taped out 3050), its
footnote (run time) and the CS5 inverse paragraph.
CS6: a background search for a silicon-proven replacement for the FDDA (measured, citable, open
SKY130/SG13G2 netlist, <= 60 MOS, DC/AC/noise metrics, preferably fully differential + CMFB).
  Result: **none meets every requirement** -- measured open amplifiers beyond Burt's and devstdin's
  do not turn up (TT silicon-proven list: only a trivial inverter PGA, TTSKY25A #527; IHP OpenMPW
  amplifiers untested; Efabless Chipalooza EF_INSTRAMP/EF_LPOA targets only; OpenFASoC AFE is
  GF180). Best type fit: EpitaXC fully differential two-stage op-amp with two CMFBs + beta
  multiplier (TTSKY25A `tt_um_diff`, U. Moratuwa; github NethmalWDI/Fully_differential_opamp,
  Apache-2.0; paper accepted at IEEE ICM 2026) -- README (checked 29 Nov): chips received,
  testing in progress, **all figures post-layout** (A0 ~100 dB, UGB 2.3 MHz, PM >= 52 deg, CMRR
  ~91 dB at 1 kHz, ~500 uW); ~60-95 FETs (unverified). Others fail a hard requirement (Stanford
  iADC OTA: SC CMFB, ADC-level data; Hasler FPAA cells: floating gates). Asked the user.
  Then (user): github.com/iic-jku checked, all 94 repos (29 Nov) -- **nothing suitable**: SKY130
  SAR-ADC1 (Austrochip 2023 paper, characterised by post-layout simulation; an ADC), SG13G2
  ATBS-ADC (master's thesis, event-based ADC, not measured), TO_May2024 / TO_Nov2024 (IHP testfields,
  measurement folders are placeholders), mpw8-submission (SAR ADC, synthesizable temp sensor, digital
  audio DAC; no measurements), tt03/tt06 temp sensors and TDCs (digital), tt05-analog-test (ring
  oscillator, 3b DAC), SPARX and TinyWhisper (RF), wafer.space chip (GF180, "alive" only),
  jku-sfl-test-cells (device test cells), course and chip-template repos (no measured designs).
  Then (user): Harald Pretl's Google Scholar (user=yDlMlR0AAAAJ), 2021-2026 -- **nothing suitable**.
  Measured amplifiers there are in a commercial **180-nm 1P6M CMOS**, not an open PDK: P. Fath, H.
  Pretl, 370-nW bio-AFE (NorCAS 2023; TVLSI 32(1), 2024: CMRR 81.6 dB, 2.9-7.1 uVrms, 0.37-1 uW,
  19.9-53.1 dB gain) -- the right type, wrong PDK, no open files; same process for the DCXO (LASCAS
  2026) and the 90-nW POR (NorCAS 2025). The only measured open-PDK design is the SKY130 SAR-ADC
  (Olyanasab et al., Austrochip 2025: 8.1 uW, SNDR 71.1 dB, ENOB 11.5) -- an ADC. The SKY130 CT-DSM
  (Koefinger et al., NorCAS 2023) is design-level only. The rest is RF/THz (IHP BiCMOS), patents,
  EEG and community news (the SSC-M 2026 "From Repo to Silicon: The Chipathon" note has no details).
  Then (user): Stanford EE372 Spring 2022 (priyanka-raina.github.io/ee372-spring2022): analog = the
  iADC (D&T 2024; ADC-level, SC CMFB), aloe bandgap layouts (no measurements stated), OpenPUF. Its
  previous offering **EE272B Spring 2021** has the **best CS6 candidate so far**: N. Poole, A.
  Arbabian, "A 130-nm fusion-based deconvolution kernel generator IC for real-time mmWave radar
  motion compensation," IEEE Access 11, 132223-132238, 2023, doi 10.1109/ACCESS.2023.3336408 (open
  access, CC BY; SKY130 chip measured: 35 dB average spur suppression). Analog front end: a **fully
  differential folded-cascode OTA with CMFB** (the PGA core) + a Gm-C biquad of single-stage
  differential OTAs with CMFB. Taped-out LVS schematics: github nhpoole/
  mixed_signal_mmwave_accelerator_tapeout, xschem/diff_fold_casc_ota_lvs.sch (**Apache-2.0**; the
  design repo nhpoole/mixed_signal_mmwave_edge_accelerator has an empty LICENSE): 72 FETs (nfet/pfet
  01v8 + LVT, mostly W 3 / L 4.8 units with mult) + 6 MIM caps, its own bias (vbias1-4 from ibiasn)
  and CMFB. Caveats: no block-level measured OTA numbers (the paper: "the filter's measured
  second-order roll-off"), so specs = the taped-out design's SPICE (as Table V does anyway); 72 FETs
  > the 60 guideline (CS3: 62); the PLL failed on silicon (charge pump), the analog front end worked.
  Also EE272B 2021: J. Kustin's Banba bandgap (SKY130, "verified fully functional in silicon",
  silicon-results PDF, course report only -- a third bandgap); OpenPMIC buck (measured, switching).
  Asked the user whether to import the mmWave OTA as CS6.
  -> **User: import it as CS6 and cite its references.** Done so far (29 Nov ~00:30-00:45):
  - `projects/fdota-mmwave/` (cell `fdota_mmwave`): `source/poole/` = the tapeout repo's xschem
    files at commit a8d5cbf (Apache-2.0, LICENSE copied) + the OTA's Xschem netlist;
    `source/make_drawings.py` reads it, checks every device against the .sch, keeps 37 FETs + C1/C2,
    drops 36 layout dummies (off / shorted) + 3 MIM fill caps; IB (10 uA into IBIASN) and VOCM (1.0 V)
    inside the cell; testbenches dido_fdota_{OP, AC (differential injection in unity feedback),
    NOISE (1 kHz, unity feedback driven by one injection source)}; CL_F 0.25 pF per output.
  - Conditions = Poole's OTA testbench (simulations/diff_fold_casc_ota_lvs_commands.spice in the
    design repo): VDD 1.8, vincm 1.0, vcmdes 1.0, ibias 10 uA.
  - **SPICE baseline (drawn):** gain 62.50 dB, GBW 8.11 MHz, PM 80.2 deg, 116.6 uA / 209.9 uW,
    vocm 1.081 V (CMFB error 81 mV: its pairs split 7.9 / 2.0 uA), 127.2 nV/rtHz at 1 kHz.
    In triode as drawn: the PMOS LVT sources M1, M2, M6, M15, M18 (VDS 0.11-0.13 V vs vdsat 0.38),
    M3, and the Sooch device M42. (Taped out so; the chip worked.)
  - Tables lack its lengths: nfet_01v8 4.8; nfet_01v8_lvt 1.2, 4.8; pfet_01v8 4.8; pfet_01v8_lvt 4.8
    -> `scratch/techsweep/poole/extend_tables.py` (running), then `extend_temp_corners.py`
    (nfet_01v8_temp.npz + ss/ff of nfet/pfet_01v8 at 4.8; it asserts against the *installed*
    table, so copy the extended .mat files in first -- after the CS5 run ends).
  - Bib entries staged in `scratch/overleaf/refs_additions.bib`: poole2023access (IEEE Access 11,
    132223-132238, doi 10.1109/ACCESS.2023.3336408), poole2021tapeout (the tapeout repo).
  NEXT: install tables (check old lengths bit-identical, 5T-OTA anchors), design/forward keys
  (draft: I_B source [5u, 20u]; groups pair [M8, M9], ncasc [M11, M16], pcasc [M12, M17], sink [M44,
  M10, M14, M7] with M10 = M14 = K_s x M44; triode list above; fingers drawn), asz forward, specs at
  the drawn values, asz inverse (min power), paper (Table V row, text, figures, citations).
**CS3 (vthref) area run -- DONE** (log scratch/vthref_area_inverse.log; 9974 s = 166 min: search
19 min, then the four startup transients sat at ~3 us of 20 ms for 2 h 16 min -- killed by hand
(`pkill`), and a watcher would have killed the confirmation's after 10 min). Candidates 664, 701,
737, 744 um^2, every SPICE-measured spec met; chosen **664.3 um^2 vs the taped-out 3050 (-78 %)**,
9.31 / 9.30 uA, drift 0.202 / 0.203 uA (<= 0.21), line 1.14 %/V (<= 1.3), 54.1 uA; startup
unverified. Overleaf: Table V row (gate area, 664, 3050, 166), footnote (19 min + 2.3 h), inverse
sentence rewritten; figures regenerated (si_case_studies.py, new order) and pasted into
figures/fig_si_forward.tex and fig_si_inverse.tex; 9 pages, no `??`. (A compile run while a figure
file was open gave "No PDF" -- open main.tex, then recompile.)
**CS4a cause found:** its width characterisation used the default grid (|VDS| 0.1-1.7 V, VSB 0/0.3,
pfet gm/ID 5-13) while its PMOS sources and MAO run at |VDS| 1.55-2.51 V, the PMOS pair's body ~1 V
above its source, and src/bias down to gm/ID 3-4 -- all extrapolated. CS2 (the same OTA) and CS1 use
vds to 3.0, vsb to 1.6 and converged. Set in bgr-tt08/project.yaml (vds [0.1 .. 3.0], vsb [0 .. 1.6],
pfet gm/ID [3, 5, 9, 13]); `asz forward bgr-tt08` rerunning (log scratch/cs4a_forward_rerun.log; old
results copied to scratch/cs4a_forward_old/). If it converges: rerun its inverse, then fix the
paper's "systematic offset x10" sentence and its Table V / Fig. 4 entries.
**CS6 tables:** extended .mat files installed (backups in scratch/techsweep/poole/backup/);
extend_temp_corners.py running (nfet_01v8_temp.npz + ss/ff at 4.8) -- copy its outputs in after.
CS6 design/forward keys written (see project.yaml); next `asz forward fdota-mmwave`.
**Multi-corner (user asked "do we ensure multi corner for all the cases?"):** no -- only
5t-ota-corners; every silicon case is tt (references over temperature). Corner tables exist only for
nfet/pfet_01v8; all cases would need g5v0d10v5, 01v8_lvt, sg13_lv and PNP tables at ss/ff (~14),
corner temperature tables (code), and ~3x forward time. Recommended: say tt plainly, optionally add
corners to CS2 or CS6. -> **User: corners for CS6 and for the FDDA.**
  - CS6: `corners: [tt, ss, ff]` in fdota-mmwave/project.yaml itself (no tt-only run first).
    Needs nfet/pfet_01v8_lvt at ss/ff: `scratch/techsweep/poole/lvt_corners.py` (sweep_like on
    the extended tt grid) queued after extend_temp_corners.py; copy outputs into
    lookup_tables/sky130_lookup/{ss,ff}/. Then `asz forward fdota-mmwave` (~3x a tt run).
  - FDDA: new `projects/fdda-ina-corners/` = fdda-ina's topology/testbenches/project.yaml copied,
    `corners: [tt, ss, ff]`, campaign block dropped; fdda-ina stays the tt project (the paper's
    drawn-circuit results and campaign). Its tables (nfet/pfet_01v8 ss/ff) exist -- start its
    forward once extend_temp_corners.py's ss/ff outputs are installed.
  - ~02:30: nfet_01v8_temp.npz and ss/ff nfet/pfet_01v8 with 4.8 um installed (old lengths
    bit-identical; backups in scratch/techsweep/poole/backup/). 5T-OTA anchors unchanged (38.342,
    17.717, 88.078, 13.044, 0.596, 859.787; bare 37.957, 17.886, 88.111, 13.213, 0.590, 858.795);
    vthref, opamp3, fdda-ina, ldo-tt08, ota-tt08 models load and analyze at their baselines.
    Running: `asz forward fdda-ina-corners` (scratch/fdda_corners_forward.log), lvt_corners.py
    (scratch/techsweep/poole/lvt_corners.log), `asz forward bgr-tt08` (scratch/cs4a_forward_rerun.log).
  - **04:00-05:00: the three in parallel thrashed the host -- killed, Docker restarted, now one at a
    time.** This Mac (MacBook Air M2) has **8 GB**, and Docker's VM is allowed 8 GB. 24 ngspice processes
    (CS4a's 500-device decks are ~350 MB each) took ~5 GB in the guest. The host then held 10.8 GB of
    swap and 21 GB in the compressor, and the VM got 20-50 % of one core (kernel_task ~110 %) while the
    guest reported 8 x 88 %. Decks that took ~1 min in the first 25 min (CS4a pfet L00-L04) took
    >1 h after. The guest never returns freed memory, so killing the jobs alone did not help;
    restarting the VM did. **Use `docker desktop stop` then `docker desktop start`**: a plain quit
    left it half-stopped, and `docker desktop restart` brought up a VM whose VirtioFS never saw host
    deletions (a file the host unlinked stayed in the container; xschem then wrote its netlist into
    the orphan, nlink 0, and every flow failed "xschem produced no netlist"). Check after any
    restart: delete a file on the host, `ls` it in the container. Disk is 99 % full (3.1 GB free).
    **Rule: one characterization at a time on this machine** (each runs nproc = 8 decks), and if a
    long chain is planned, lower Docker's memory limit (~4-5 GB; the user's setting, not changed).
    `scratch/run_chain.sh` (log scratch/run_chain.log) runs CS4a forward -> lvt_corners.py (now skips
    ss/nfet_01v8_lvt, done in 5603 s) -> fdda-ina-corners forward; `scratch/memwatch.sh` logs swap,
    free memory and the VM's CPU every 10 min (scratch/memwatch.log). Then: install the LVT tables,
    `asz forward fdota-mmwave`, the inverses.
  - **07:00, chain 1 done** (one at a time it held: VM 450-580 % CPU, kernel_task < 40 %, swap
    3.2 -> 7.6 GB but host free 33-54 %; disk now 5.4 GB free, 98 %):
    - CS4a forward (04:53-05:51) on the wider grid: baseline now exact (VREF 0.000 V, isup -0.02 %,
      PSRR -0.06 dB, line -0.27 mV/V); last pass p90 **3 of 6 inside** (was 1): VREF 3 mV (was 6;
      tol 2), isup 0.17 %, PSRR 0.77 dB (was 1.25), curvature 14.6 % (was 21), line 3.3 mV/V (tol 0.5),
      tc20 120 uV/C (tol 20). Not converged after 4 passes; tier 2 still "none" for most metrics.
      Relative to the spec windows (VREF 1.0-1.4, tc20 +-1200, line +-20) the misses are small.
    - LVT ss/ff tables: ss/pfet 406 s, ff/nfet 576 s, ff/pfet 398 s. Checked
      (scratch/techsweep/poole/check_lvt.py): same axes as tt, ID ss < tt < ff at every L sampled,
      no transcaps (like every 1.8 V table), one NaN SFL at VGS = VDS = 0 (ID 6e-39; the loader
      zeroes it). **Installed** in lookup_tables/sky130_lookup/{ss,ff}/ (untracked so far).
    - FDDA corners forward (06:14-06:59): 5 passes, not converged -- tt all inside; ss gbw 4.2 %
      (tol 3) and vnoise 5.3 % (3), ff vnoise 3.5 % (3). Everything else inside at every corner.
    - Report fix: report.py's "Still outside:" line listed only the reference corner (printed an
      empty list for the FDDA); it now names the corner of each miss, and `--report-only` keeps
      the Process corners section (flow.py `report()` called write_report only). Re-rendered
      fdda-ina-corners (only line 5 changed) and bgr-tt08 (unchanged).
  - **Chain 2 running** (scratch/run_chain2.sh, same log): `asz inverse bgr-tt08`
    (scratch/cs4a_inverse_rerun.log) -> `asz inverse fdda-ina-corners`
    (scratch/fdda_corners_inverse.log) -> `asz forward fdota-mmwave` (scratch/cs6_forward.log).
    Then: CS6 specs + inverse block (draft: gain >= 62, GBW >= 8 MHz, PM >= 60, noise <= 130,
    vocm near 1.0 V, minimize power), `asz inverse fdota-mmwave`; paper rows.
  - Chain 2 results so far: CS4a inverse (07:01-07:36) **every spec met in SPICE, curvature
    1.553 mV** (surrogate 2.50; was 1.69 on the old surrogate; taped-out 7.41). FDDA corners inverse
    (07:36-07:58) **not every spec met: vnoise_nv_rthz** at some corner (report:
    projects/fdda-ina-corners/results/inverse/report.md -- not yet read in detail).
  - **09:00 PAUSED at the user's request**, CS6 forward in pass 3 (characterization done; pass 3
    drew only 36 of 360 candidates realisable; measure.py warns sqrt of a negative noise PSD --
    look at that). Frozen, not killed: host PIDs 58675 (chain), 60473 (conda), 60490 (python),
    62591 (docker exec) SIGSTOPped, container `docker pause`d. **Resume:**
    `docker unpause iic-osic-tools_xserver` first, then `kill -CONT 62591 60490 60473 58675`.
    (A new `docker exec` into a paused container fails, so never CONT the python before unpausing.)
    A reboot or Docker restart loses the frozen run: rerun `asz forward fdota-mmwave` from scratch.
    **10:28 resumed** (unpause, then CONT); ngspice running again in the container.
  - **10:48 chain 2 done.** CS6 forward (`projects/fdota-mmwave/results/forward/`, 6 passes, ~2 h
    of compute): drawn circuit at tt within 0.2 dB / 0.3 % / 0.4 % except **PM +6.6 deg (model
    86.8 vs SPICE 80.2; ss +8.2, ff +5.6)** -- the 1.8 V/LVT tables have no transcapacitances (CDG..),
    the likely cause (CLAUDE.md: a wide pair near fT); tier 2 takes it to ~1 deg. Last pass p90: tt
    all inside; ss gain 0.62 dB (tol 0.5), PM 1.22 (1), vocm 7 mV (5); ff vocm 9 mV (5). Not
    converged. Only ~8-10 % of drawn candidates realisable (no DC solution: KCL VDD / TAIL /
    CASCN, pair gm/ID unreachable) -- scratch/cs6_realisable.py looks at which variables decide it.
    Drawn circuit across corners (SPICE): gain 62.5/62.9/61.5 dB, GBW 8.11/9.99/6.79 MHz, PM
    80.2/76.7/83.2, noise 127/100/157 nV/rtHz, VOCM 1.081/1.134/1.044, 210/214/205 uW (tt/ss/ff).
  - measure.py's "invalid value in sqrt": negative sth/gm occur only on candidates already
    rejected (no DC solution); 0 of 126 accepted points of 900 (scratch/cs6_noise_neg.py). The
    sqrt is now inside np.errstate(invalid="ignore"); 5T-OTA anchors unchanged.
  - FDDA corners inverse: closest design meets everything but noise at the worst corner: tt / ss /
    ff 412.6 / **435.1** / 394.2 nV/rtHz (<= 400), with power 31.0 / 24.1 / **39.2** uW (<= 40).
    The surrogate found no design meeting every spec with margin ("out of this design space's
    reach"), so one round only. Cause: the bias is ideal voltage sources (V1-V4, the study's), so
    the current -- power and noise -- moves with the corner: ff draws +26 % (caps tt power ~31 uW)
    while ss is the noisiest. A corner-robust FDDA needs a current-referenced bias, or noise
    ~440 at the worst corner. **User's call** for the paper (report it as the corner result, or
    relax noise to ~450 for fdda-ina-corners and rerun).
  - CS6 specs + inverse block written into fdota-mmwave/project.yaml: the drawn design's worst
    corner, rounded past it (gain >= 61, GBW >= 6.5 MHz, PM >= 60, noise <= 160, VOCM 0.9-1.2),
    minimize power.
  - **CS6 inverse (11:05-11:38, 1961 s): 4/4 SPICE candidates met every spec at tt, ss and ff.**
    Chosen: **141.4 uW vs the drawn 209.9 (-33 %)**, gain 63.5/66.1/61.8 dB, GBW 7.41/8.46/6.77 MHz,
    PM 86.7/86.3/87.1, noise 127/109/141 nV/rtHz, VOCM 1.027/1.021/1.037 (tt/ss/ff); surrogate
    within 0.1 dB / 1.1 % / 0.2 deg / 1.3 % of SPICE. Gate area unchanged (5349 vs 5363 um^2).
    Design: pair gm/ID 25.2 at L 0.8 (drawn 21.8, 1.2; W 87 vs 54), ncasc 20.0 / 4.0, pcasc 9.8 /
    3.0, sink 19.1 / 4.8, K_s 1.18, **I_B 6.71 uA (drawn 10)**. Caveat for the paper: every
    current mirrors from IB through fixed ratios, so power ~ I_B (141.4/209.9 = 0.674, 6.71/10 =
    0.671) -- the saving is running the reference at 6.7 uA, with the signal path resized (higher
    pair gm/ID, shorter L) to hold every spec at every corner. Forward compute ~82 min
    (07:58-09:00 + 10:28-10:48, paused between) + characterization; inverse 33 min.
    Power at ss/ff is not recorded (the objective is evaluated at tt only); the drawn circuit's
    spread was 205-214 uW, the bias being current-referenced.
  - **User: FDDA corner miss -> "Report it as is".** Paper updated in Overleaf (29 Nov ~12:40 MST):
    pulled main.tex (`2f3d7d93…`, saved as scratch/overleaf/pull/main_2026-11-29.tex), 18
    exact-match edits by scratch/overleaf/edits_2026-11-29.py -> push/main_2026-11-29.tex, pushed
    with a guard (abort if the editor text changed since the pull); Overleaf main.tex = `21f3f594…`
    (CS6 circuit cell then shortened to "Folded-cascode OTA" in the editor: Table V was 6 pt
    overfull). Edits: abstract/contributions/setup/conclusion "six" -> "seven" taped-out designs
    (+ CS6's 33 % at every corner; CS4a 4.4 -> 4.8x); "CS3's 62" -> "CS5's 62" (missed in the
    swap); FDDA paragraph + the corner result as is (435 vs 400 at ss, ideal-voltage bias, CS6
    contrast); Table V CS4a (3 of 6, 1.55, run 34.7 min) and new CS6 row (37 MOS, 10 vars,
    3x210 pts, tt: 7 of 7 (--), power 141.4 vs 209.9, 32.7 min) + footnote; Fig. 4 caption (CS6
    at tt); silicon intro (seven designs, "schematics and sizes" public, Poole's OTA cited
    poole2023access, poole2021tapeout, 36 dummies left out); CS6 forward sentence (PM 6.6 deg,
    reciprocal caps); **CS4a cause corrected** (grid stopped short of its PMOS bias; offset x10
    removed) and **its ranking claim removed** (new candidates: predicted 2.42-2.50, SPICE
    1.55-5.18 mV); CS6 inverse sentences (specs past the drawn worst corner; I_B 6.7 vs 10 uA
    caveat); Limits (corners on 5T-OTA, FDDA, CS6). refs.bib: the two Poole entries appended
    (`72165ae1…`). figures/fig_si_forward.tex and fig_si_inverse.tex replaced (CS6 added, VOCM label;
    si_case_studies.py CASES + LABEL). Compiled 19:42 UTC: no undefined citations/references, no
    errors, but **10 pages** -- page 10 holds references [23]-end (~a column). The additions
    (~25 body lines, a taller Fig. 4: right panel 31 rows vs 26, a Table V row, 2 rows in Fig. 5)
    overflowed a full page 9. **User: keep 10 pages** (no trimming).
  - docs/case-studies.md: CS4a, CS6 and FDDA status rows updated with today's results.
**TCAS-I version (user, 29 Nov ~13:00): a) swap CS1/CS2, b) target TCAS-I Regular Papers (7-11
pages typical, 14 max incl. refs and bios, $125/page past 11; abstract 100-200 words, >= 5 index
terms -- the paper has 169 words, 7 terms), c) a Mosplot-Fig.-7-style schematic figure of the two
drawn circuits, d) Section VI -> "Case Studies and Experimental Validations" + Scalability and
Reproducibility subsections, e) a new figure of the 5T-OTA's model in VI-A, f) why CS3's inverse
took 166 min (background agent, rerunning its SPICE in scratch/cs3_startup/), g) Fig. 3: name and
highlight both tiers, h) Fig. 3: nicer arrowheads, gap under the stage headers, "Stage 3: Search
surrogate", move it to page 3. The user will say what else goes in the 2 extra pages.**
  - a) Repo: CS1 = two-stage OTA (ota-tt08), CS2 = LDO (ldo-tt08) in CLAUDE.md, projects/README.md,
    project.yaml headers, make_drawings.py comments, docs/multicorner.md, docs/case-studies.md (rows
    reordered, note added), src READMEs, si_case_studies.py CASES; docs/report/* left (old generator).
  - c) docs/figures/fig_drawn_circuits.tex (circuitikz; (a) 5T-OTA, (b) FDDA core, (c) CMFB; device
    names = the projects' instances; bias sources as net labels). e) docs/figures/ota_model_figure.py
    -> fig_ota_model.tex (pgfplots): (a-c) model vs SPICE at the drawn sizes (baseline_curves.json:
    re/im of H), (d-f) the calibrated surrogate over pair gm/ID x I_tail through the inverse design
    (81x81 grid; spec boundaries, excluded regions, no-valid-design edge from the saturation margin).
  - g/h) fig2_sizing_flow.tex: Level 0 "(tier 1)" and Level 4 "(tier 2)" boxes shaded blue (tierb
    2A78D6); Stealth 4.4 x 3.4 pt heads, flow 0.6 pt; \H 8.74 -> 9.02 (header clear of first box);
    Stage 3 renamed; Screen box no longer claims "thousands of designs a second" (measured: 5T-OTA
    4.7 ms/design on one core, ~210/s; FDDA 101 ms; bandgaps 0.34-1.0 s).
  - d) scratch/paper_tcas/scal_repro.py: scal.json (per project MOS, MNA unknowns, vars, eval
    ms/design single-thread batch 256, forward points, inverse run time) and seeds.json (5T-OTA
    search, seed 1 twice + seeds 2-10, each best design SPICE-checked once, timed). Versions:
    IIC-OSIC-TOOLS 2026.10 (ngspice-47, Xschem 3.4.8RC, open_pdks 1689ac3f), Python 3.13.5,
    NumPy 2.5.4, SciPy 1.18.1.
  - Paper edits: scratch/overleaf/edits_2026-11-29_tcas.py (pull -> push; numbers from the JSON).
    Overleaf "figures" folder id 6acdb30c4324ae7a94109b1c (new files via POST /project/<id>/upload).
    The user edited main.tex meanwhile (pull c = `79805870…`: groups parenthetical commented out,
    the FDDA paragraph's CS6 sentence removed) -- kept.
  - Seed study (seeds.json): seed 1 twice -> bit-identical design; seeds 1-10 best design 21.1-21.3 uW
    on the surrogate; one SPICE check each (k=1, no re-anchoring): 9/10 met every spec (21.2-21.6
    uW); seed 6 missed noise, 406 vs 400 nV/rtHz (surrogate 5 % low vs the 3 % margin). Search
    ~49 s per seed, one SPICE check ~9 s vs 4.7 ms per model evaluation.
  - User mid-way: (c) gets the FDDA's symbol on top (as their sketch), then "bold the inputs and
    outputs, make the symbol look better": io labels are \iov / \iovr (Times bold italic text --
    mathptmx has no bold math, \boldmath silently does nothing), +/- drawn as 1.2 pt strokes,
    symbol 2.45 x 2.85 cm, 1 pt outline. Fig. 3 first landed on p. 2 under Fig. 2; moved its
    definition to the end of the Introduction -> p. 3.
  - **Pushed (29 Nov ~13:50 MST):** main.tex (Overleaf = scratch/overleaf/pull/main_2026-11-29e.tex,
    58 045 chars), figures/fig_drawn_circuits.tex + fig_ota_model.tex (new, uploaded), fig2_sizing_flow,
    fig_si_forward, fig_si_inverse (overwritten by upload: same entity id, content replaced -- the
    way to replace a figure without switching the user's editor). **11 pages**, no errors, no
    undefined refs; floats: Fig. 1 p1, Fig. 2 p2, Fig. 3 p3, Tables I-II p5, Figs. 4-5 p6,
    Tables III-IV p7, Table V + Fig. 6 p8, Fig. 7 p9, Table VI (scaling) p10, refs to p11.
    Numbering: Fig. 4 = schematics (defined in V-C, where the circuits are introduced), Fig. 5 =
    the 5T-OTA model (VI-A) -- the user asked for the model as "Fig. 4"; told them.
  - User: "Move the Fig 5 to page 7" -> fig:ota-model's figure* moved from after the "What the
    model is" paragraph to the end of VI-A (just before \subsection{FDDA-Based ...}); now Fig. 4 +
    Table III p6, Fig. 5 + Table IV p7; still 11 pages, no errors or undefined refs (Overleaf =
    scratch/overleaf/pull/main_2026-11-29f.tex).
  - User: CS6 "3x210" -> "change it to only tt and update the text -- we don't need to show all the
    corners for the silicon proven designs" (scratch/overleaf/edits_2026-11-29_tt.py): Table V CS6
    210 / "all 7 (5)" (tt was all inside at pass 5), footnote "CS6 converged in its sixth (210)",
    Fig. 6 caption, forward sentence ("met every tolerance in its sixth pass"), inverse sentence now
    tt numbers (63.5 dB, 7.4 MHz, 87 deg, 127 nV vs taped-out 62.5, 8.1, 80, 127; GBW given up
    inside its bound) -- one clause kept: the bounds ARE the taped-out design's worst case over
    the process corners (else 6.5 MHz vs its 8.1 at tt would look arbitrary); Table VI 210, its
    footnote; Limits "corners are reported for the 5T-OTA and the FDDA only"; abstract and
    conclusion lose "at every process corner". Repo docs keep the corner results.
  - User: remove [TODO: repository URL], cite the GitHub repo in Reproducibility as Mosplot does
    ("available in the open-source repository [20]"): refs.bib + @misc{openfido2026repo} (url
    github.com/bricd-org/llm-analog-sizing; authors = the paper's), cited in the contributions and
    Reproducibility's first sentence; renders as [29]. refs.bib written by upload to the root folder
    (id 6a42203d0e035ab06a117a1c; refs.bib doc id 6acdb301386ee42381ab960b, downloadable at
    /project/<id>/doc/<docid>/download). Overleaf main.tex `a2ffae65…`, 11 pages, no undefined refs.
    Not checked: whether that repo is public (no gh CLI here) -- and its name says "llm" while the
    paper says the flow uses none.
  - User: drop A. Herath's PSO study [herath2026hmvpso] everywhere, cite the LASCAS paper
    (~/Downloads/A_CMOS_Instrumentation_Amplifier_Designed_with_Open-Source_Tools.pdf =
    adornes2025lascas: post-layout 72 dB, 47.8 MHz, PM 55.5, CMRR 119.9 dB, PSRR > 60 dB, 275 nV
    at 1 kHz, 219.6 uW, C_L 1 pF, HVT PMOS, W=L=1 um units). scratch/overleaf/edits_2026-11-29_lascas.py:
    intro's "particle swarm [herath]" example dropped (LASCAS is not a sizer); FDDA "drawn here
    with standard-threshold devices and re-sized for a 2 pF load (20 variables)"; "At its drawn
    sizes"; specs "take the published design's gain, CMRR, and PSRR [adornes] and add GBW, noise,
    power, and area bounds"; campaign "one asking 250 nV/rtHz, below this design space's floor";
    herath dropped from the SPICE-in-the-loop list; the "777 nV at 37.8 uW for the PSO study's
    design" comparison removed. NB: the FDDA project's drawn sizes and specs still come from the
    PSO study (projects/fdda-ina/source) -- the paper no longer says so. **User confirmed: keep
    the sizes and specs uncited.**
  - Table IV (tab:lut) redesigned (scratch/overleaf/table4_2026-11-29.tex; booktabs + pifont added
    to the preamble): features block; p90 error one row per metric x corner (tt/ss/ff), best in
    bold, "lower is better"; least-power design with check/cross against GBW >= 20 MHz; one
    footnote. Fits the column (tested in IEEEtran locally), p7.
  - Fig. 6 (fig_si_forward): bare tables = open square (tbare border); each row bare -> tier 1 ->
    tier 2 drawn as arrows (ink2 Stealth heads) where the markers leave >= 4.6 pt after shortening
    by their half-widths (EDGE in si_case_studies.py), plain line or nothing otherwise; caption
    gained "Arrows run from the bare tables (squares) through tier 1 to tier 2 ...". 11 pages,
    no errors or undefined refs (Overleaf = pull/main_2026-11-29k.tex).
  - The user added a red note in Reproducibility: "(Remove LLM mention from repo name)" -- theirs.
  - Asked: are Bujana & Karsilayan (arXiv 2604.07387) and Ghosh, Harjani & Sapatnekar NEMESIS
    (arXiv 2607.05657) published, and how does our method differ? (research agent, 29 Nov):
    - Bujana: no acceptance found (v3 5 Oct 2026; v1 "Submitted to IEEE TCASAI"; DBLP/S2 not
      reachable). LLM writes a Python sizing function from the netlist; square-law with per-device
      params from one DC OP per round; SPICE every round (1.0-2.4 sims per matched run; LLM ~27 min
      median per run); "add design margin proportional to the observed over-prediction" (Sec.
      III-C) -- overlaps our "error as margin" claim; 8 OTA families 6-30 T, PTM + TSMC 40/180;
      no corners/temp/bins/fingers found; no code found.
    - NEMESIS: **published, IEEE ICLAD 2026 (Stanford, 30-31 Jul), pp. 162-168, DOI
      10.1109/ICLAD71857.2026.00030**; code github.com/UMN-EDA/NEMESIS; follow-up arXiv 2611.18995
      (NEMESIS2.0, not read). GPT-5.2 derives closed-form equations per metric from netlist +
      schematic image, LLM repair loop to 15 %; device params from one SPICE .op per evaluation
      (1.3-1.6 ms + .op); gm/ID tables only for sizing to labelled inversion ranges; no
      spec-driven search, no margin, no noise, no corners; 5 OTAs, 65 nm, mean error 4.3-6.7 %.
    - **User: "update both" (done, scratch/overleaf/edits_2026-11-29_related.py + a tightening
      pass):** refs.bib ghosh2026nemesis -> @inproceedings ICLAD 2026, pp. 162-168, DOI above,
      first author Subhadip Ghosh (Crossref); intro now "LLM-derived equations keep SPICE inside
      the model, an operating point per evaluation [NEMESIS] or a simulation per round [Bujana],
      while LLMs still struggle to derive circuit equations [akbari]"; Sec. IV margins: "A margin
      proportional to each SPICE round's over-prediction is also used in [Bujana]; here it is
      measured on unseen designs before any search." poole2021tapeout's note trimmed to
      "Accessed: Nov. 2026". **Now 12 pages**: refs [38]-[39] (~5 lines) spill onto p. 12;
      no errors or undefined refs (Overleaf = pull/main_2026-11-29n.tex). The user had said 2 more
      pages are coming; TCAS-I charges past 11 pages. **User: keep 12 pages.**
  - **(f) CS3's 166 min -- found (agent, scratch/cs3_startup/, 168 MB; verified here):**
    OP/LINE/TEMP decks take 2.6-4.1 s for every design. The START transient stalls: the PDK's
    sky130_fd_pr__diode_pd2nw_11v0 (DSU, 1 um^2) carries rs = 600e-12 (models_diodes.spice
    l. 989) -> ~600 ohm and an internal node of ~1 fF (tau ~1 fs); while VDD ramps through
    0.8-1.1 V the diode conducts and ngspice's step collapses to ~4e-15 s (9372 steps in 10 ns;
    #0 crept 2.8087 -> 2.8110 us in 20 min). rs = 0 -> 4 s, no rejected steps; no option set
    (gear, reltol, itl4, tmax, KLU, cshunt, slower ramp) helps. The drawn design passes by luck.
    The flow had no per-deck timeout and ngspice's OpenMP took all 8 cores. With rs = 0 and
    careful options (reltol 1e-4, gear, tran 1n 100u 0 2n) every START takes 9-19 s; reference
    run: drawn 8.258 us, chosen #0 **8.230 us** (bench's loose settings were off by up to 6 %).
    **Real circuit finding:** candidates #1-#3 oscillate at constant 3.3 V (4-5 MHz, 28-31 uA
    pk-pk after a 20 fC kick; also in the START run, which still "passes" them at 5.5-6.1 us);
    #0 and the drawn design settle (pA). DC specs cannot see it. Recommended: flow -- per-deck
    timeout (600 s, killed = unverified) + OMP_NUM_THREADS=1 under xargs; model -- a pdk_fixes
    entry zeroing that diode's rs (<= 60 uV error); testbench (user's) -- careful options and a
    settling measurement (ik_pp over 80-100 us, a spec). Paper text on CS3 (Table V footnote,
    Fig. 7 caption, inverse paragraph, Scalability) still says "stalled ... unverified".
  - **User: "do both" (paper + flow fixes) -- done:**
    - ngspice.py: every run wrapped in GNU `timeout DECK_TIMEOUT_S` (600 s; exit 124 noted in
      stderr); forward/spice.py SpiceBatch: the same timeout per deck, and a local `.spiceinit`
      with `set num_threads=1` (the image's spinit sets num_threads=8, which OMP_NUM_THREADS does
      not override; the local file starts from the PDK's / the home .spiceinit). characterize.py
      and techsweep.py xargs left as they were (long legitimate decks).
    - pdk.py: FIXES += "pd2nw_rs0" (pd2nw_11v0's `.param rs_int = {600*1e-12}` -> 0, scoped to
      that subckt; the same line also occurs in another diode); fixed_library now takes several
      fixes -> one library (`sky130A_pd2nw_rs0_xhigh_po_tc.lib.spice`) and one copy per edited
      file (`sky130A_models_diodes_pd2nw_rs0.spice`, new; the resistors copy unchanged);
      workflow._lib_line passes all fixes, the xhigh_po flag only when that fix is on.
      vthref-tt08/project.yaml: pdk_fixes [xhigh_po_tc, pd2nw_rs0].
    - Verified (scratch/fixcheck/): 5T-OTA drawn 38.353 dB / 17.656 MHz / 87.868 / 0.596 V /
      858.8 nV (anchors); CS3 START drawn 7.75 us in 5.2 s, chosen 8.14 us in 5.1 s (bench's own
      loose options; careful reference 8.26 / 8.23); SpiceBatch seed-1 check identical to the
      earlier one (6.7 s), .spiceinit ends "set num_threads=1"; `asz doctor` all checks passed.
    - Paper (scratch/overleaf/edits_2026-11-29_cs3.py): Table V footnote (startup checked
      afterwards; 2.3 h "stalled by a PDK diode model"), Fig. 7 caption, CS3 inverse sentence
      (diode cause, 8.23 vs 8.26 us, three candidates oscillate at 4-5 MHz), Scalability (10 min
      per run, ~5 s startup now), Limits (iii) (a settling check belongs among the specs).
      12 pages, no errors or undefined refs (Overleaf = pull/main_2026-11-29p.tex).
    - Docs: projects/README.md pdk_fixes row (+ stale "(CS5)" -> CS3), CLAUDE.md (vthref note,
      verification item 6 on the timeout/threads).
    - Not done: CS3's inverse rerun with the fixes (Table V still shows the 166 min run); the
      testbench change (careful .tran options + a settling spec) is the user's.
    - **User: rerun with the fixes (started ~16:20 MST, log scratch/cs3_inverse_rerun.log).**
      The inverse SPICE check reads the forward model's saved decks, which still loaded the old
      library: their `.lib` line was repointed to sky130A_pd2nw_rs0_xhigh_po_tc.lib.spice (the
      line build_deck now writes; the model's calibration stays, fitted with rs = 600 -- <= 60 uV
      in DC). Originals and the previous (166 min) inverse results: scratch/cs3_rerun_backup/.
    - **Re-run done (16:03-16:22, 1134 s): every spec met in SPICE, 510.3 um^2 vs 3050 (-83 %)**,
      9.25 uA, drift 0.202/0.206 uA, 1.196 %/V, startup 7.96 us (bench options); 3 of 4 candidates
      passed (#1 source drift 0.2107 > 0.21). The design differs from the first run's (664) because
      nfet_01v8.mat gained L = 4.8 um at 01:53 (for CS6), five minutes after that run; the sink now
      takes L = 4.8 -- a length CS3's width characterisation never measured (its nfet_01v8 lengths:
      1, 2, 3, 4, 5, 10, 20), yet SPICE agrees (9.247 -> 9.252 uA, drift 0.192 -> 0.202).
      Stability/startup of the 4 new candidates (scratch/cs3_startup/rerun/, the agent's kick and
      careful-reference templates on the new decks): all settle (pA pk-pk after a 20 fC kick);
      careful startup 8.35 / 8.31 / 8.10 / 8.30 us (chosen #0: 8.35 vs taped-out 8.26).
    - Paper (scratch/overleaf/edits_2026-11-29_cs3rerun.py): Table V CS3 510 / 3050 / 18.9;
      footnote "first round." + "CS3's first run took 2.8 h, its startup transients stalled by a
      PDK diode model"; Fig. 7 caption (CS3's rejected candidate, drift +0.3 %) and fig_si_inverse
      regenerated (510 vs 3050); CS3 inverse text (new numbers; the first run's stall and its three
      oscillating candidates; this run's four settle); Scalability (first run 2.8 h); Table VI
      CS3 18.9; Limits wording. 12 pages, no errors/undefined (Overleaf = pull/main_2026-11-29r.tex).
      docs/case-studies.md CS3 row updated. **Committed: e7039be** (all work through the CS3 re-run).
    - **Fig. 5 one column wide** (user: "difficult to understand, takes a lot of space"):
      ota_model_figure.py now draws (a) gain and (b) noise, model vs SPICE, and (c) one design-space
      map over pair gm/ID x I_tail -- the GBW = 20 MHz (dashed) and v_n = 400 (dotted) boundaries,
      "fails a spec" / "no valid design" regions labelled in place, the inverse design as an orange
      star (#D4600A, user's choice). Phase and the gain map dropped (gain 35-39 dB and PM 71-91 deg
      never bind; the boundaries cross at gm/ID ~21.3, the design sits on the GBW one at 22).
      250 x 231 pt. Overleaf (edits_2026-11-29_fig5col.py; fig_ota_model.tex uploaded): figure, not
      figure*, `[!b]`, defined right after "What the model is" so it defers from p5 to the **bottom
      of p6's left column** (user's request); caption and that paragraph rewritten for (a)-(c).
      **11 pages** (was 12), no errors/undefined (Overleaf = push/main_2026-11-29t.tex, sha
      505d9a682b21882a). The log's 259 pt overfull is p1's IEEE logo footer (template), the 3.8 pt
      one Table I. Committed ddec4f5, pushed.
    - **Full re-run from ddec4f5 (user: "Re-run all cases", 29 Nov 20:08)** -- why: the flow fixes
      change no result but CS3's (done), yet today's code does not regenerate the published 5T-OTA
      design (5 Nov; seed study's seed 1: load L 0.6 / tail L 0.19 vs 0.5 / 0.8, same ~21.3 uW),
      CS5's ranges gained LVT 4.8 (+1.2?) after its run, and the paper says every result is
      regenerated by one command; run times also mixed (old runs: 8 OpenMP threads x 8 decks).
      `caffeinate -i zsh scratch/rerun/chain.sh` (log scratch/rerun/chain.log, per-step logs and
      times.tsv there): CS3 forward -> CS3 inverse on the **earlier objective** (minimize
      isink_pp_ua, user asked whether drift optimisation now beats the taped-out 0.194 uA; project
      .yaml sed-edited for that run, restored by git checkout + EXIT trap; results copied to
      scratch/rerun/vthref_drift_inverse) -> CS3 inverse (area) -> 5t-ota (fwd, inv, campaign) ->
      fdda-ina (fwd, inv, campaign) -> ota-tt08, ldo-tt08, bgr-tt08, bgr-ihp, opamp3-ttsky25a,
      fdota-mmwave, 5t-ota-corners, fdda-ina-corners (fwd, inv). ~12-16 h. Stops if < 2 GB free.
      THEN: compare every case with the paper; regenerate Fig. 5 (ota_model_figure.py), Figs. 6-7
      (si_case_studies.py), Table IV's Mosplot comparison (its scratch script), seeds/scal
      (scratch/paper_tcas/scal_repro.py); check the CLAUDE.md 5T-OTA anchors after its rebuild;
      update paper + docs; commit results; propose a tag for the paper to cite (ask before push).
    - Implementation's `\todo{Host CPU and RAM}` filled (edits_2026-11-29_host.py; Overleaf sha
      42e83763315582d6, 11 pages, clean): MacBook Air M2 (4P + 4E cores), 8 GB, macOS 14.6.1;
      Docker Desktop 27.5.1 VM 8 CPUs / 7.6 GB (no per-container limit); search on one core, SPICE
      up to eight decks at once. "Every run reported here" holds once the re-run's numbers are in.
      The user moved Table I (tab:specs, now `[!b]` p5 left); Table II now lands on p6 right.
    - Fig. 4 (fig:drawn) to p5 (user): its figure* now defined just before \section{Inverse
      Design...} (typeset on p4), no longer in V-B (edits_2026-11-29_fig4p5.py; Overleaf sha
      ae275f406e77c021, 11 pages, clean). Layout: p5 Fig. 4 top, Table I bottom-left; p6 5T-OTA
      section, Fig. 5 bottom-left, Table II top-right.
    - **New Fig. 6 (fig:lut-errors)** beside Table IV (user: show what p90 |error| is): per
      design |error| at tt for Script / Mosplot / This work (40 Mosplot designs), p90 bar,
      one column, 242 x 99 pt. Data: docs/figures/data/lut_errors_tt.csv from
      scratch/mosplot/score_tt.py (SPICE, Mosplot and script from compare_sample.csv; ours =
      5t-ota-corners' tt surrogate re-evaluated; reproduces Table IV tt: 2.7/23/4.7, 2.7/18/3.3,
      0.26/1.1/1.2). Script overestimates GBW on 40/40 designs, Mosplot 37/40, ours 21/40 (in
      the text). Overleaf (edits_2026-11-29_luterr.py; fig_lut_errors.tex uploaded): sha
      ad899574c21412f7; silicon figures are now Figs. 7-8. **12 pages again**: the last two
      references (~6 lines) spill to p12 -- **user: keep 12 pages**. The user had moved Table I again (top float after the
      Implementation paragraph) -- kept. **After the re-run** (5t-ota-corners rebuilt): rerun
      score_tt.py and lut_error_figure.py, and Table IV's ours rows (tt from score_tt, ss/ff from
      compare_corners.py's scoring with the new model).
    - **p90 bars over the dots** (user, Figs. 6 and 8(b)): bars are now `\addplot[..., on layer=axis
      foreground]` (lut_error_figure.py gained `set layers`; si_case_studies.py's inverse panel).
      fig_si_inverse.tex was patched by the same regex rather than regenerated (the re-run is
      rewriting CS3's results); regenerate it from the script after the re-run.
    - **Fig. 7 (fig:si-forward) compacted** (user: too much space, same information): three panels
      (CS1-2 | CS3-4b | CS5-6), power shares I_SUP's row where their p90/tol agree to 1 % (they do
      to 0.05 % in CS1, CS5, CS6), pitch 0.27 cm, labels 2.45 cm, axes 3.25 cm, one shared x label,
      headers on white. 506 x 208 pt (was 484 x 311). si_case_studies.py: `SI_PROJECTS` env var
      reads another projects/ tree, argv names the figures to write; this build read HEAD's
      surrogate.json files via `git archive` (CS3's forward results are already the re-run's).
      Caption: "power, being V_DD I_SUP, shares the supply current's row". Overleaf sha
      f0845e3b95273b55: **back to 11 pages**, clean. The user had moved the Mosplot paragraph
      above Fig. 6 and shortened Fig. 6's caption -- kept.
    - **Fig. 8 (fig:si-inverse) in one row** (user): (a) and (b) side by side sharing the case
      rows, only "(a)"/"(b)" in the image; the legend, the "104 vs. 197 uW" values (in Table V)
      and the per-case point counts (24-44) moved to the caption; axis labels shortened ("this
      work / taped out", "|error| / tolerance"). 245 x 106 pt (was 232 x 317). Built from HEAD's
      inverse results via SI_PROJECTS (git archive of results/inverse/{design.json,candidates.csv}
      + results/forward/model). Overleaf sha a6d80c0f94742a47, 11 pages, clean; Fig. 8 top-left p9.
    - **CS3 drift objective re-check (user)**: scratch/rerun/vthref_drift_inverse (new forward
      model, today's specs, `minimize: isink_pp_ua`): every spec met, but sink drift **0.198 uA**
      (source 0.205) in SPICE vs taped-out 0.194 / 0.189 -- no better than the old drift run's
      0.197. Surrogate predicted 0.187 (6 % low; p90 on unseen points 3.1 %). Design: vth.L 5
      (not a new length), sink.L 13.1 (new), mir.L 7, R_ref 58.9 k; 9.21 / 9.24 uA, 1.08 %/V.
      Conclusion: drift is set by VGS(MVTH) vs RREF1's TC; sizing cannot beat the drawn design
      by more than the model's error. **User: not for the paper -- CS3 stays gate area.**
    - Figure touch-ups (user, 29 Nov ~21:00): Fig. 1's "better" arrow halved (tail at 1120, 3.65),
      Fig. 5's "inverse design" label moved to (21.1, 8.2 uA), both arrows bolder (0.9 / 0.8 pt);
      Fig. 5(b) is the **phase** again (noise only in the text; reference and caption adjusted,
      edits_2026-11-29_fig5phase.py). **Colour convention** (user; in CLAUDE.md): forward results
      blue, design results orange #D4600A -- Fig. 8(a)'s dots orange (b stays blue: surrogate
      error), the `inv` colour in fig1_framework.tex / fig2_sizing_flow.tex D4600A (was teal
      2E7D6B; Figs. 2-3's inverse stage). Figs. 6-7 needed nothing (forward only). fig1_cost_
      accuracy.tex was patched like its generator (it reads the projects the re-run is rewriting).
      Overleaf sha 38bfea74d10cf2f1, 11 pages, clean. Then (user) Fig. 2's dashed feedback arrows
      and their labels (PEX back-annotation, re-anchor) black: `fb` 000000 in fig1_framework.tex.
    - **Re-run, CS3 done (21:03):** forward 11 min; drift side run 20 min; **gate-area inverse 22
      min: 760.7 um^2** (vs taped-out 3050, -75 %), every spec met in SPICE: 9.30 / 9.31 uA, drift
      0.194 / 0.201 uA, line 1.21 %/V, startup 8.08 us. The committed 510 came from the old model
      using L = 4.8 uncharacterized; the rebuilt model (characterized at every length) is more
      cautious on drift (surrogate 0.2005 vs the 0.2016 designed-to bound): vth.L 2 -> 3,
      sink.L 4.8 -> 5, fb.L 1.5 -> 2. The paper's CS3 rows/text (510, 18.9 min, startup 8.35)
      change to the re-run's at the end with every other case. Chain now on 5t-ota (forward).
    - Abstract lengthened 166 -> 197 words (TCAS-I <= 200): a motivating first sentence (hand-derived
      equations fast but error unknown; SPICE in the loop accurate but thousands of simulations)
      and "The framework and every result are open source." (edits_2026-11-29_abstract.py; Overleaf
      sha ed9756b6faffedd3, 11 pages, clean). Figures/docs committed and pushed: **abe0423**
      (projects/*/results left out while the re-run rewrites them).
    - More touch-ups (user): Fig. 5's top panels 2.75 cm wide, 1.5 cm apart (phase y label clear
      of (a); .tex patched like the generator, 5t-ota's results being rewritten); Fig. 4(a) gains
      the OTA's symbol above it, as (c) has the FDDA's (v_INP at +, v_INN at -, v_OUT);
      Table I: each spec symbol bold (A_0, P, v_n as bold-italic text -- mathptmx has no bold math;
      GBW, PM, area, CMRR, PSRR bold) and "min. power" bold, each spec an \mbox tied to its bound,
      the column ragged right (edits_2026-11-29_table1{bold,tie,wrap}.py). Overleaf sha
      02cdf02422c37a57, 11 pages, clean. The user added "%200 words limit" after \begin{abstract}.
    - **TCAS-I submission documents (user, before the backup):** the official guide
      (ieee-cas.org/publication/TCAS-I/tcas-i-manuscript-submission-guide) asks for one PDF via the
      IEEE Author Portal, ORCIDs for all authors, an author footnote with affiliations, e-mails and
      financial support, an Acknowledgments section disclosing funding / conflicts, disclosure of
      substantially related prior publications/submissions (section E), <= 14 pages incl. references
      and *biographies* ($125/page beyond 11); IEEE also requires AI-generated content to be
      disclosed in the acknowledgments. No cover letter is mandated -- one written anyway:
      `cover_letter.tex` uploaded to the Overleaf root (one page; local copy + PDF in
      scratch/overleaf/push/): four contributions, TCAS-I fit (Mosplot, TCAS-I 2026), open source,
      originality, and a disclosure of the authors' own preprint arXiv:2604.04213 (Herath, Luckshan,
      Katugaha, Mendis, Wickremasinghe: hybrid PSO sizing of the same FDDA INA; the FDDA project's
      drawn sizes and specs come from it, uncited in the paper by the user's choice). No re-run
      numbers in the letter. Open for the user: keep the disclosure?; AI-use acknowledgment (the
      Acknowledgment section is an empty placeholder); funding statement; ORCIDs; biographies;
      the title's "Netlist- Generated" (stray space). E-mail now kithminr@student.ubc.ca in the paper and the letter (user; Overleaf sha 9138aefac0cae410).
      -> AI-use statement drafted into \section*{Acknowledgment} (user: "Draft it";
      edits_2026-11-29_aiack.py; Overleaf sha 7ff9b6e4760409a6, 11 pages, clean): Claude (Opus 5 and
      Opus 5.5; Anthropic) through Claude Code for software, simulations, figures and text; the
      method uses no language model; authors take responsibility. (87 of 104 commits credit Claude.)
    - **WHEN THE CHAIN ENDS, FIRST (user):** save the current Overleaf main.tex as
      `backup_v2.tex` (upload to the root folder 6a42203d0e035ab06a117a1c) *before* any re-run
      numbers go into the paper; then review, regenerate figures, update the paper, commit
      results + tag, push.
    - **THEN (user, 29 Nov ~23:15): "After all the reruns are complete, push everything to github
      and merge and remove the local repo folder. Make sure everything can be cloned and
      reproduced later if required."** Plan, in order, after the paper update above:
      1. Package what reproduces the paper's numbers into a tracked `reproduce/` (scratch/ is
         git-ignored and goes with the folder): the chain (`scratch/rerun/chain.sh`, minus the
         CS3 drift side-run), the Mosplot comparison scripts + inputs + outputs of record
         (`scratch/mosplot/*.py, *.json, *.csv`; NOT venv/luts/cache/gmid-src -- Mosplot v0.7.0
         commit 6c4c5e1 is cloned by the README's steps), `scratch/paper_tcas/scal_repro.py` +
         scal/seeds json, the table-extension scripts (`scratch/techsweep/{burt,poole}/*.py`);
         a README mapping every figure/table/number to its command. Fix the tracked files that
         point into scratch/ (CLAUDE.md, lut_error_figure.py, case-studies.md).
         **DONE 29 Nov ~23:45 (uncommitted):** `reproduce/` = README.md, rerun_all.sh (bash,
         portable: df -Pk, no `date -r`, no drift side-run, args = projects), mosplot/ (scripts,
         json, csv, logs; paths were already HERE-relative), scalability/ (OUT = its folder),
         tables/{burt,poole}/ (OUT -> scratch/techsweep/<case>/), gmid-pip-freeze.txt (Python
         3.13.5, NumPy 2.5.4, SciPy 1.18.1). .gitignore: Mosplot venv/gmid-src/luts/cache/proj_*,
         scalability/seeds/. Pointers fixed in CLAUDE.md (+ Reference row), README.md (layout +
         doc index), lut_error_figure.py, case-studies.md. **Dropped PLL archived (user: "Yes,
         archive it"):** branch `archive/cs5-pll` (88ba450, off 746d6cb, pushed; 8 files under
         `archive/cs5_pll_dropped/`, hashes checked); CLAUDE.md points there. Still to do: re-run
         score_tt.py and compare_corners.py from reproduce/mosplot/ (not scratch/) for Table IV;
         scal_repro.py from reproduce/scalability/.
      2. Commit, annotated tag `tcas-i-v1`, push the branch; fast-forward `main` to it
         (origin/main is an ancestor: 4 commits behind at 746d6cb) and push main. No `gh` CLI here.
      3. Verify from GitHub: clone into `scratch/verify_clone/` (must be inside the container's
         bind mount, which is exactly this repo folder -> /foss/designs), copy
         config.local.toml (arm64 image `hpretl/iic-osic-tools:2026.10`), run setup_env.sh,
         `asz doctor`, `asz run 5t-ota` + ForwardModel anchors, regenerate a figure and diff it.
      4. Only if all of that passes: `mv` the repo folder to ~/.Trash (recoverable until the
         Trash is emptied; scratch/ holds 6 GB incl. the dropped PLL work, the Overleaf bridge and
         edit scripts, Mosplot venv). The `multicorner` worktree/branch is merged (in origin/main)
         and clean; nothing else is unpushed. Afterwards gmid's editable install and the
         container's mount point at a missing folder: re-clone + setup_env.sh; if the container
         then complains about its mount, `docker rm -f` it and asz recreates it.
    - **5T-OTA: keep the committed run (user, 30 Nov ~00:30: "stick to the committed run of the
      5T-OTA for the paper, and report new results for everything else. So make sure the
      repository reports the same as well").** Re-run's 5T-OTA forward was not converged
      (noise p90 3.05 % vs 3 %, 5 passes; committed: converged pass 4, 2.42 %); its inverse 4/4,
      campaign 30/30 + 3/3 in 16 min. Kept in scratch/rerun/5t-ota_rerun_results/ (goes with the
      folder). `git checkout HEAD -- projects/5t-ota/results` done; status clean; analyze() anchors
      38.342 / 17.717 / 88.078 / 13.044 / 0.596 / 859.787 (= CLAUDE.md). The committed results
      come from 5 Nov code: forward 2c66e67, inverse 9992bab, campaign e9f6915 (three commits; no
      single one reproduces all). reproduce/README.md says so (section "The 5T-OTA");
      rerun_all.sh's default list leaves 5t-ota out. Paper: keep every 5T-OTA number (Tables
      II-III, Fig. 5, Sec. VI-A, run times); the cover letter's "each result can be regenerated
      with one command per circuit" then holds only via those commits -- flag to the user.
      CLAUDE.md's anchor snippet now passes a Path (load() with a str raised TypeError).
      Also: README total run time in rerun_all.sh/README ("~10-14 h") -> fill from times.tsv.
      **6th-pass experiment (user, 30 Nov ~00:45: "Lets try a 6th pass on the 5T-OTA just to see
      what would happen. I agree seed shopping is not a good solution"):** copy of the project
      (no results) in scratch/5t-ota-pass6/ with max_passes 6, seed unchanged (1); queued by
      scratch/rerun/pass6.sh (background, caffeinate) to start when chain.log says "chain end"
      (not on STOP); log scratch/rerun/5t-ota_pass6.log. Passes 0-4 should repeat the re-run's
      (6.62 / 4.08 / 3.88 / 3.91 / 3.05 % noise p90) -- a determinism check too. Just to see: the
      paper keeps the committed run either way unless the user says otherwise.
    - **CHAIN ENDED 30 Nov 04:55, 25/25 steps rc 0** (times: scratch/rerun/times.tsv; 7.9 h for
      the default list, 8.4 h with the 5T-OTA). **backup_v2.tex DONE** (Overleaf root, entity
      6b0d6492ee58d8e859f1003b, byte-exact = main.tex sha 9138aefac0cae410; full project zip in
      scratch/overleaf/pull/project_2026-11-30.zip). What moved vs the committed results:
      FDDA forward now converges at pass 3 (150 pts) -- its committed run predates the finger
      plan (no `fingers` key = single); the re-run builds `auto` (fingers 1-20 um) and its bare
      tables lose the operating point at most unseen points (p90 70 dB gain, 0.35 V VOCM,
      5e6 % noise); T1 0.77 dB / 2.1 % / 3.8 deg / 3.2 %; T2 0.34 / 1.5 / 0.65 / 2.9. FDDA inverse
      36.3 uW (4/4; 73.0 dB, 2.64 MHz, 66.4 deg, 386 nV, 1679 um^2), campaign 20/20 + 4/4, 96
      SPICE, 48 min. CS3 761 um^2 (1 of 4 confirmed: three candidates' START decks hit ngspice
      "Timestep too small" -> spice_status 1 -> rejected unscored); drift side-run 0.198 uA.
      CS4b 129.3 uA (tc20 SPICE 23.0 vs surrogate -6.1). CS5 953.4 uW (-5 %, was 893; PM@50pF
      1.83 deg). CS6 139.7 uW, 5 % less gate area, I_B 6.6 uA; forward at tt now misses PM 1.03 vs
      1 deg (was 0.988) -> "6 of 7 (--)". 5t-ota-corners inverse 26.91 uW, worst GBW 20.77 (ss).
      fdda-ina-corners: closest 427 nV at ss (one of four also missed CMRR). CS1, CS2, CS4a
      identical to the committed results.
    - **Characterization reuse (found 30 Nov):** `asz forward` keeps results/forward/model/
      devices*.json and reuses each whose sweep matches, whatever code made it. The 5T-OTA re-run
      reused the 5 Nov characterization (before the gm / junction-cap corrections); the six-pass
      copy (no results) characterized afresh: pass 0 noise T1 3.45 % (vs 6.62 %), pass 1 T2 2.30 %
      ok. So the six-pass run is NOT "the same run plus a pass". reproduce/README.md says so.
    - Done 30 Nov ~05:10: figures regenerated + built (fig1: median 1.47 %, calibration up to 150;
      fig_lut_errors from score_tt.py: tt rows unchanged at print precision; fig_si_forward/
      inverse), case-studies.md updated, reproduce run times filled. Paper edit script:
      scratch/overleaf/edits_2026-11-30_rerun.py (+ a VALUES.json for Table IV ss/ff, CS3
      taped-out startup, Table VI eval ms). Queue scratch/rerun/after_pass6.sh (background):
      CS3 drawn START, compare_corners.py sample ss ff, scal_repro.py; restores results/sim.
    - **PAPER UPDATED (30 Nov ~06:10):** Overleaf main.tex = scratch/overleaf/push/main_2026-11-30.tex
      (sha 71d1eacee3fc5922, edits_2026-11-30_rerun.py + values_2026-11-30.json; guarded on the
      pulled sha 9138...), figures fig1_cost_accuracy / fig_lut_errors / fig_si_forward /
      fig_si_inverse uploaded (same entity ids, verified). Compiles: root main.tex, **11 pages**, no
      errors, no undefined refs. Values: CS3 taped-out startup on the bench 7.75 us (new design
      8.08); Table IV ss/ff unchanged at print precision (T2 ss 0.34/5.1/1.6, ff 0.24/5.3/1.5;
      T1 GBW 2.6/4.0); seeds reproduce exactly (identical True; 9/10; seed 6 406 nV) but
      timings ~30 % faster (search ~30 s, SPICE check 7 s, eval: 5T 3.3, FDDA 72, CS1 38, CS2 48,
      CS3 106, CS4a 170, CS4b 579, CS5 300, CS6 190 ms) -> paper updated to scal.json, incl. the
      5T-OTA's 4.7 -> 3.3 ms (a timing, not a result of its run; flagged to the user).
      **Six-pass 5T-OTA: converged at pass 2 (88 pts; noise 1.70 %, PM 0.90 deg)** with a fresh
      characterization -- logs in reproduce/5t-ota/. Paper keeps the committed run (user's call).
      Docs: forward README FDDA paragraph, projects/fdda-ina/README.md regenerated (asz readme),
      reproduce/README (reuse note, times.tsv committed as reproduce/times.tsv).
      (then Table V's footnote / Scalability's CS3 clause may
    change); the Implementation \todo{Host CPU and RAM} (Table VI's footnote now says Apple M2).
  - CS6 realisability (scratch/cs6_realisable.py, .log; cs6_pairL*.py): 12.8 % of 1200 random
    points valid. The "pair gm/ID" failures fall only at pair.L 1.0 and 2.0 (71 %, 0 % elsewhere),
    but the same points re-solved at L 0.9 / 1.2 still fail, as KCL VDD / TAIL: only the label of
    the worst residual changes. At a mid point every L and pair gm/ID 14-26 solves. Not a defect:
    the drawn bias network and CMFB are fixed, so most combinations of sink current (K_s, low on
    failures 0.94 vs 1.19) and cascode gm/ID have no DC solution; low ncasc gm/ID (10-13) is 1 %
    valid, I_B in its top quartile 5.7 %. The flows oversample, so it costs only draw time.
**CS4a outliers -- what they share** (analysis of results/forward/samples.csv + the saved SPICE OP
decks' per-device MEAS, 97 points; model re-evaluated at the SPICE sizes, `evaluate_sizes`):
- NOT marginal saturation: no OTA device near the edge at 27 C in either group (MSIT3 is in
  triode by design everywhere).
- NOT the amplifier offset: the model's OTA offset (VGS(MADL) - VGS(MADR)) matches SPICE to a median
  0.04 mV, p90 0.19 mV; removing the offset term leaves VREF's p90 unchanged (4.89 vs 4.83 mV). The
  paper's "systematic offset x10" explanation is therefore wrong as the cause.
- The VREF error follows the PMOS sources' current error (corr 0.85-0.88 for MSIT, MSIT1, MSIT2).
  The tail = the **8 points with src gm/ID < 5 S/A**, below the width characterisation's lowest
  pfet level (5): shift extrapolated (CS5's triode-resistor story). There p90 |eVREF| 25.9 mV (max
  57), line 37 mV/V, curvature 26 mV; elsewhere 2-6 mV.
- The rest is tight absolute tolerances over a wide space, not a broken model: on the 89 other
  points the model tracks SPICE with corr 1.000 (VREF), 0.982 (tc20), 0.953 (line), 0.993
  (curvature), 0.964 (PSRR); p90 errors are 0.9 % (VREF), 7.1 % (tc20), 17 % (line), 3.6 %
  (curvature), 13.5 % (PSRR) of each metric's p10-p90 spread -- against tolerances of 2 mV (0.4 %
  of a 480 mV spread) and 20 uV/C (1.3 % of 1600). Line and PSRR (output-resistance metrics, gds)
  are the weakest.
- Fixes to try: (1) `characterize_gm_id: {pfet: [3.5, 5, 9, 13]}` (src reaches 4); (2) denser
  `characterize_vds` for the PMOS mirrors' gds (line, PSRR); (3) a design space centred on the
  reference's spec (VREF 1.0-1.4 V spans most of it now) -- then rerun `asz forward bgr-tt08`.
**CS3 <-> CS5 swapped** (user, 29 Nov ~01:00: "so that we go from smaller to more complex projects"):
CS3 = Vth current reference (vthref-tt08), CS5 = Burt's op-amp (opamp3-ttsky25a). Overleaf main.tex
(`dfb00fab…`): Table V rows reordered and relabelled, footnote/captions/forward/bandgap/inverse
paragraphs swapped, inverse paragraph reordered CS1 -> CS5 (op-amp sentence last: "CS5 met its
specifications at 893 against 1000 uW ..."); 9 pages, no `??`. Repo: docs/case-studies.md
(tables reordered, CS6 = Poole's OTA, FDDA = drawn), CLAUDE.md conventions, project.yaml headers,
src comments (measure, characterize, model, circuit, control, dc, forward README),
docs/multicorner.md, docs/figures/si_case_studies.py CASES (order CS1, CS2, CS3 vthref, CS4a,
CS4b, CS5 op-amp). docs/report/* (an older generator, still CS3 = FDDA) left as it was.
**Figures fig_si_forward/fig_si_inverse in Overleaf still carry the old labels** -- regenerate
after the CS3 (vthref) area run, together with its Table V row and inverse sentences, and push both
figure files.
Bandgaps (user asked "good or bad", then "would more passes converge them?"): inverse results good
(CS4a 1.69 vs 7.41 mV; CS4b -30 % current, trading curvature 1.94 -> 3.29 mV and tc20 19 -> 34
uV/C); forward not converged and more passes would not help: fresh-point p90 flat over 4 passes,
tier 2 chose "none" for every CS4a metric, and on CS4a's 97 points a linear fit of the error on the
14 design variables explains 9-19 % in-sample, LOO R^2 < 0; no variable |corr| > 0.24; width bins
<= 10 %. Heavy tails: VREF error median 0.87 / p90 4.8 / max 57 mV; tc20 25 / 124 / 835 uV/C.
**User: after CS5 and CS6, dig into CS4a's outlier points** (what they share -- suspect marginal
operating points: saturation edge, low loop gain -- then fix the device error or exclude them,
rerun its forward).

Request: (1) case studies = **two drawn circuits only (5T-OTA, FDDA INA); drop the LDO** (it was
the initial testing phase) everywhere (abstract, intro contribution 3, setup, results, tables
specs/forward/campaign, discussion, conclusion -- the 80-set campaign numbers include the LDO:
recompute or restate for 5T-OTA + FDDA); (2) **FDDA INA specs made achievable** (the study's
noise <= 250 nV/rtHz is below the design space's ~320 floor; PM 60 narrowly missed) and its inverse
rerun; (3) cite the published INA paper the user gave
(`~/Downloads/A_CMOS_Instrumentation_Amplifier_Designed_with_Open-Source_Tools.pdf`); (4) rewrite
the silicon-proven section to say clearly: first tested on the drawn circuits, then on taped-out
designs, re-sized under the **same specs** to see how far the technique optimises them.
Overleaf main.tex is the source of truth now (the user edits it); apply targeted edits there,
not a build_fi2 rebuild. Bridge: `scratch/overleaf/bridge.py` (start, `/push/<file>`, `/pull/<file>`).
- INA paper: C. M. Adornes, G. Maranhao, D. G. Alves Neto, C. R. Rodrigues, M. C. Schneider, "A CMOS
  instrumentation amplifier designed with open-source tools," 2025 IEEE 16th Latin America Symp.
  Circuits and Systems (LASCAS), DOI 10.1109/LASCAS64004.2025.10966307 (UFSC; SKY130, taped out;
  post-layout 72 dB, 47.8 MHz, 0.275 uV/rtHz at 1 kHz, CMRR 119.9 dB, PSRR > 60 dB; 178 x 241 um).
  Bib key to add: adornes2025lascas.
- FDDA specs: noise 250 -> 400 nV/rtHz in `projects/fdda-ina/project.yaml` (the rest unchanged:
  gain >= 72, GBW >= 1, PM >= 60, CMRR >= 120 and PSRR >= 60 SPICE-only, power <= 40 uW, area <=
  5000 um^2); `asz inverse fdda-ina` rerun (log `scratch/fdda_inverse.log`).
  **Result:** round 0, 3 of 4 candidates met every spec in SPICE (one missed PM); chosen 34.74 uW:
  gain 72.6 dB, GBW 2.33 MHz, PM 60.8 deg, noise 396.3 nV/rtHz, area 1462 um^2, CMRR 210.9 / PSRR
  208.2 dB (nominal symmetric floor). Screen 3000 in 169 s (0 met with margin), DE 9840 in 478 s.
  NEXT: paper edits in Overleaf (pull main.tex first; the user has edited it): drop the LDO
  everywhere; FDDA = the LASCAS design [adornes2025lascas] (add bib entry), new specs and result;
  silicon section rewritten as "first the drawn circuits, then taped-out designs re-sized under
  the same specs"; campaign numbers (80 sets, 69/70, 317 sims) include the LDO -- restate for the
  5T-OTA and FDDA from projects/*/results/campaign if per-circuit numbers exist, else say so.
  Campaign without the LDO (projects/*/results/campaign/report.md): 5T-OTA 30/30 achievable met
  (first round), 3/3 impossible flagged, 132 sims; FDDA 20/20, 4/4, 96 sims -> **57 sets, all 50
  achievable met in the first round, all 7 infeasible flagged, 228 simulations (4.0 per set)**
  (was 80 sets, 69/70, 10 infeasible, 317 sims with the LDO's 20+3 and 92).
- Applied by `scratch/overleaf/restructure.py` to the pulled Overleaf text (exact-match edits, misses
  reported): drawn LDO removed (contribution, decks example, setup sentence and tolerances, specs-table
  row, results line, its subsection, campaign row; totals 57 / 50/50 / 7/7 / 32/32 / 228; SOTA and
  conclusion counts; its two section refs now point to sec:cs-silicon); FDDA cited as the LASCAS
  amplifier's core [adornes2025lascas, added to refs.bib], noise spec 400 in its table, new inverse
  paragraph (34.7 uW ...); silicon section opens "first validated on the drawn circuits, then applied
  unchanged to taped-out designs, re-sized for the specifications they were made to". CS1 (the
  taped-out LDO) is kept everywhere.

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
