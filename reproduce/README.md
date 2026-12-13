# Reproducing the paper

Every number, figure and table of the Open-FIDO manuscript (IEEE TCAS-I submission) comes
from this repository at the tag `tcas-i-v1`: the projects' committed `results/`, and the
scripts in this folder and in [`docs/figures/`](../docs/figures/). This page says which
command makes which result. The manuscript's LaTeX source is kept on Overleaf, not here.

## Environment

| | used for the paper | where it is set |
| --- | --- | --- |
| host | MacBook Air M2 (4P + 4E cores, 8 GB, macOS 14.6) | — |
| container | `hpretl/iic-osic-tools:2026.10` (arm64), Docker Desktop VM with 8 CPUs, 7.6 GB | `[docker] image` in `config.local.toml` |
| Python | 3.13.5, NumPy 2.5.4, SciPy 1.18.1, conda env `gmid` | [`gmid-pip-freeze.txt`](gmid-pip-freeze.txt) |

`config.toml` asks for `:latest`. To reproduce the numbers exactly, pin the image the paper
used (a newer ngspice or PDK can move them):

```toml
# config.local.toml (git-ignored)
[docker]
image = "hpretl/iic-osic-tools:2026.10"
```

Then, from a fresh clone:

```bash
./src/wrappers/setup_env.sh
```
```bash
conda run -n gmid --no-capture-output asz doctor
```

`asz` creates the container itself, mounting the clone at `/foss/designs`. If a container of
that name already exists from an earlier clone, it still mounts the old folder: remove it
(`docker rm -f iic-osic-tools_xserver`) and `asz` recreates it.

Check the regression anchors in [`CLAUDE.md`](../CLAUDE.md) (*Verifying a change*) before
anything else: `asz run 5t-ota` must give 38.35 dB, 17.66 MHz, 87.87°.

## The case studies (Tables II, III and V, Figs. 7–8, the run times)

```bash
reproduce/rerun_all.sh                    # every case: 9.1 h on the machine above
```
```bash
reproduce/rerun_all.sh fdda-ina bgr-ihp   # or only some
```

For each project, in the paper's order, it runs `asz forward`, then `asz inverse`, and the
drawn circuits' campaigns. Each step rewrites that project's committed `results/`. Its logs and
`times.tsv`, the wall-clock time of every step, go to `scratch/rerun/` (git-ignored). The run behind the paper's run times is [`times.tsv`](times.tsv). Run one
job at a time: each flow already runs one ngspice deck per CPU.

Every case in the paper is this script's run at the code of `tcas-i-v1` (29–30 Nov 2026,
with the re-runs below), and the paper's run times are its `times.tsv`. The search is seeded;
`scalability/` checks that one seed gives one design. Run times depend on the machine.

### Re-runs on 30 Nov 2026

The chain above ran first. Three steps were re-run afterwards, and `times.tsv` holds their times:

- **The 5T-OTA and the FDDA, freshly characterized.** `asz forward` reuses the width
  characterization a previous build left in `results/forward/model/devices*.json` when its
  sweep matches. It used to reuse it whatever code had made it, so the 5T-OTA and the FDDA's
  nfet ran on a 5 Nov characterization without the GM and junction factors. A saved
  characterization now carries a `format` (`characterize.FORMAT`), and only the current one is
  reused. Re-run (`reproduce/rerun_all.sh 5t-ota fdda-ina`), the 5T-OTA converged at pass 2 on
  88 points (it took 4 passes and 136 before), and its campaign met 27 of 30 achievable sets:
  the three misses are phase margin at 40 to 134 MHz GBW, where the surrogate over-predicts it
  (`projects/5t-ota/results/campaign/report.md`). The two forward logs of the 5T-OTA,
  [`5t-ota/rerun_reused_characterization.log`](5t-ota/rerun_reused_characterization.log) and
  [`5t-ota/fresh_characterization.log`](5t-ota/fresh_characterization.log), show the difference.
- **CS6's inverse, at the standard search budget** (3000 screened, 40 generations, as the other
  cases but CS4b). At half of it the search's end point moved with the length grid: 893 µW,
  then 953 µW once the tables gained 1.2 and 4.8 µm for CS5. At the full budget it reaches
  847 µW, with the forward model unchanged.
- **CS5 with a seventh calibration pass** was tried and not kept: phase margin at tt went from
  1.03 to 1.46° p90 (tolerance 1°). The paper reports the six-pass run.

The regression anchors of [`CLAUDE.md`](../CLAUDE.md) are this re-run's: `asz run 5t-ota` is
unchanged (38.35 dB, 17.66 MHz, 87.87°); the model, characterized afresh, gives 38.33 dB,
17.70 MHz, 88.06°.

## The figures

Each generator reads the committed results and writes a standalone TikZ `.tex` beside it.
`docs/figures/build.sh <name>` then builds the `.pdf` and `.png` (needs pdflatex and
Ghostscript).

| figure | generator | reads |
| --- | --- | --- |
| Fig. 1, cost vs. accuracy | `docs/figures/fig1_cost_accuracy.py` | each converged project's `results/forward/surrogate.json`; prior work's numbers are cited in the script |
| Figs. 2–3, framework and flow | `docs/figures/fig1_framework.tex`, `fig2_sizing_flow.tex` | drawn by hand (TikZ) |
| Fig. 4, the drawn circuits | `docs/figures/fig_drawn_circuits.tex` | drawn by hand (circuitikz) |
| Fig. 5, the 5T-OTA's model | `docs/figures/ota_model_figure.py` | `projects/5t-ota-zoom/results/` |
| Fig. 6, p90 error per design | `docs/figures/lut_error_figure.py` | `docs/figures/data/lut_errors_tt.csv`, written by `reproduce/mosplot/score_tt.py` |
| Figs. 7–8, the case studies | `docs/figures/si_case_studies.py` | every case study's `results/forward/` and `results/inverse/` |

```bash
conda run -n gmid python docs/figures/si_case_studies.py && docs/figures/build.sh fig_si_forward fig_si_inverse
```

## Comparison with gm/ID lookup-table methods (Table IV, Fig. 6): `mosplot/`

Mosplot v0.7.0 (github.com/medwatt/gmid, commit `6c4c5e1`) sizes the 5T-OTA on its own
SKY130 tables. Each of its designs is simulated in this repository's testbenches, and
Mosplot, textbook first-order equations, and this work's model are scored on the same SPICE
results. The committed `*.json`, `*.csv` and `*.log` files are the run behind the paper.
Table IV and Fig. 6 re-score that run against the current model,
`projects/5t-ota-corners-zoom` at tier 1 and tier 2, which needs no Mosplot install and no
SPICE (its testbenches are those the run simulated):

```bash
conda run -n gmid python reproduce/mosplot/score_tt.py                       # tt rows -> docs/figures/data/lut_errors_tt.csv
```
```bash
conda run -n gmid python reproduce/mosplot/compare_corners.py rescore        # ss/ff rows -> compare_corners_*.csv, _summary.json
```
```bash
conda run -n gmid python reproduce/mosplot/compare_corners.py sample ss ff   # ss/ff rows (re-simulates in SPICE)
```

To regenerate Mosplot's side from scratch, run this inside the container. `/foss/designs`
is the repository there.

```bash
asz exec -- bash -c 'cd /foss/designs/reproduce/mosplot && python3 -m venv --system-site-packages venv && venv/bin/pip install "git+https://github.com/medwatt/gmid.git@6c4c5e1" && git clone -q https://github.com/medwatt/gmid.git gmid-src && git -C gmid-src checkout -q 6c4c5e1'
```

| step (container, `venv/bin/python`) | output |
| --- | --- |
| `gen_tables.py tt`, then `gen_tables.py ss ff` (~20 and ~70 min) | `luts/sky130_{tt,ss,ff}.npz` |
| `mos5t.py sample 40 1` | `sample.json`: 40 Latin-hypercube designs, Mosplot's predictions |
| `mos5t.py optimize`, `mos5t.py optimize_corners` | `optimize.json`, `optimize_corners.json` |
| `mos5t.py recorner ss ff` | `sample_{ss,ff}.json` |

| step (host, `conda run -n gmid python`) | output |
| --- | --- |
| `reproduce/mosplot/compare_5t.py sample` (and `optimize`) | `compare_sample.csv`, `_summary.json`: SPICE and every predictor at tt |
| `reproduce/mosplot/compare_corners.py sample ss ff` (and `optimize`; `rescore` re-predicts without SPICE) | `compare_corners_{ss,ff}.csv`, `_summary.json` |
| `reproduce/mosplot/score_tt.py` | `docs/figures/data/lut_errors_tt.csv` |

The host steps simulate in `projects/5t-ota` and `projects/5t-ota-corners-zoom`, so they leave
those projects' `results/sim/` rewritten. Restore them with
`git checkout -- projects/5t-ota*/results/sim`. `SIM_PROJECT=<copy of the project>` runs
`compare_corners.py` on a copy, so two corners can run side by side.

## Scalability and reproducibility (Table VI and the seeds): `scalability/`

```bash
conda run -n gmid --no-capture-output python reproduce/scalability/scal_repro.py
```

It runs in two parts (`scal` or `seeds` runs only one):

- **Scalability.** For every case study it records the netlist size (MOS, MNA unknowns,
  variables) and the forward model's evaluation time per design on one core. Writes
  `scal.json`.
- **Seeds.** It runs the 5T-OTA's inverse search twice with the same seed, then with seeds
  1–10, and checks each seed's best design once in SPICE. Writes `seeds.json`.

The committed files are the paper's.

## Lookup-table extensions: `tables/`

Every table the paper uses is committed in [`lookup_tables/`](../lookup_tables/). Two case
studies needed lengths or corners the original sweep lacked:

- CS5, Poole's folded-cascode OTA: [`tables/poole/`](tables/poole/), including the LVT
  devices at ss and ff.
- CS6, Burt's op-amp: [`tables/burt/`](tables/burt/).

The scripts there regenerate those tables with `analog_sizing.forward.techsweep`. They write
to `scratch/techsweep/<case>/`, and the tables are then copied into `lookup_tables/` by hand,
which is read-only to the framework. The committed logs are the runs that made the tables in
`lookup_tables/`.

## SPICE in the loop, head to head, and PVT: `baselines/`, `robustness/`

Run from the repository root, each prefixed `conda run -n gmid --no-capture-output`:

```bash
python -u reproduce/baselines/spice_bo.py --project 5t-ota --seed 1 --budget 300
python -u reproduce/baselines/spice_de.py --project 5t-ota --seed 1 --budget 3000
python -u reproduce/baselines/spice_bo.py --project fdda-ina --seed 1 --budget 300 --pool 2000 --local 40
python -u reproduce/baselines/spice_bo.py --project 5t-ota-zoom --seed 1 --budget 300 --space raw
python -u reproduce/baselines/spice_de.py --project 5t-ota-zoom --seed 1 --budget 3000 --space raw
python -u reproduce/baselines/spice_bo.py --project fdda-ina-zoom --seed 1 --budget 300 --space raw
python -u reproduce/baselines/spice_de.py --project fdda-ina-zoom --seed 1 --budget 3000 --space raw
python reproduce/baselines/summarize.py
python -u reproduce/robustness/pvt_check.py run ota-tt08-zoom ldo-tt08-zoom fdota-mmwave-zoom opamp3-ttsky25a-zoom
python reproduce/robustness/pvt_check.py summary
```

- **`baselines/`: SPICE-in-the-loop optimisers.** They search the same design vector and sizing step as `asz inverse`, but every metric comes from SPICE.
  - The constrained Bayesian optimisation is in the manner of WEIBO (Lyu et al., IEEE TCAS-I 2018): one Gaussian process per metric (numpy, Matérn 5/2 with ARD), expected improvement weighted by the probability of feasibility, batches of 8 by kriging believer.
  - The other baseline is differential evolution directly on SPICE.
  - One seed each.
  - Results: 5T-OTA, BO 20.84 µW (first feasible design after 10 SPICE designs, this work's 21.29 µW reached after 37); DE 21.20 µW after 1217 (this work's reached after 472). FDDA, BO 32.00 µW (first feasible after 29, this work's 35.10 µW beaten after 47).
  - With `--space raw` they search widths, lengths and bias voltages directly, with nothing from this work (the paper's table). 5T-OTA: BO 19.16 µW (first feasible after 10), DE 20.63 µW after 1848 SPICE designs. FDDA: BO no feasible design in 300, DE 15.85 µW (first feasible after 383).
  - The optimisers end at the specification bounds, while this work designs inside them by its margins.
  - The baselines run their decks in a container-local copy, so compare SPICE counts, not wall times. See `baselines/summary.md`.
- **`robustness/`: drawn vs inverse designs over PVT.**
  - The grid is 5 corners × −40/27/125 °C × VDD 0.9/1.0/1.1 (45 points); the LDO runs at nominal supply only (15 points). Specs as in each project, no margin.
  - Neither design meets every spec everywhere.
  - Points failed, drawn against inverse: CS1 40 / 31, CS2 1 / 6, CS5 29 / 24, CS6 29 / 28.
  - Mismatch Monte Carlo was not run (testbenches holding several copies of a circuit would need deck changes).
  - See `robustness/summary.md`.
