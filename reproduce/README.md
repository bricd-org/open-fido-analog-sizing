# Reproducing the paper

Every number, figure and table of the Open-FIDO manuscript (IEEE TCAS-I submission) comes
from this repository: the projects' committed `results/`, and the scripts in this folder and
in [`docs/figures/`](../docs/figures/). This page says which command makes which result. The
manuscript's LaTeX source is kept on Overleaf, not here. The benchmarks B2, B3 and B4 are the
projects `opamp2-zoom`, `ldo-zoom` and `foldcasc-zoom`.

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

Check one circuit before anything else: `asz run 5t-ota-zoom` must give 38.35 dB, 17.66 MHz
and 87.87°.

## The circuits (the forward and inverse results, the campaigns, the run times)

```bash
reproduce/rerun_all.sh                        # every circuit: 50 h on the machine above
```
```bash
reproduce/rerun_all.sh 5t-ota-zoom            # or only some
```

For each project, in the paper's order, it runs `asz forward`, then `asz inverse`, and for B1
and B5 the campaign. Each step rewrites that project's committed `results/`. Its logs and
`times.tsv`, the wall-clock time of every step, go to `scratch/rerun/` (git-ignored). Run one
job at a time: each flow already runs one ngspice deck per CPU.

The paper's runs were made one by one between 7 and 15 December 2026, while the flow was
being finished. [`times.tsv`](times.tsv) lists when each step whose results are committed
here ended and how long it took. The search is seeded, and `scalability/` checks that one
seed gives one design. Run times depend on the machine.

## The figures

Each generator reads the committed results and writes a standalone TikZ `.tex` beside it.
`docs/figures/build.sh <name>` then builds the `.pdf` and `.png` (needs pdflatex and
Ghostscript).

| figure | generator | reads |
| --- | --- | --- |
| Fig. 1, cost vs. accuracy | `docs/figures/fig1_cost_accuracy.py` | each circuit's `results/forward/surrogate.json`; prior work's numbers are cited in the script |
| Figs. 2–3, framework and flow | `docs/figures/fig1_framework.tex`, `fig2_sizing_flow.tex` | drawn by hand (TikZ) |
| Fig. 4, the benchmark circuits | `docs/figures/fig_drawn_circuits.tex` | drawn by hand (circuitikz) |
| Fig. 5, the 5T-OTA's model | `docs/figures/ota_model_figure.py` | `projects/5t-ota-zoom/results/` |
| Fig. 6, p90 error per design | `docs/figures/lut_error_figure.py` | `docs/figures/data/lut_errors_tt.csv`, written by `reproduce/mosplot/score_tt.py` |
| Fig. 7, the silicon-proven designs | `docs/figures/si_case_studies.py` | CS1–CS6: `results/forward/` and `results/inverse/` |

```bash
conda run -n gmid python docs/figures/si_case_studies.py && docs/figures/build.sh fig_si_inverse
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

The host steps simulate in `projects/5t-ota-zoom` and `projects/5t-ota-corners-zoom`, so they
leave those projects' `results/sim/` rewritten. Restore them with
`git checkout -- projects/5t-ota*/results/sim`. `SIM_PROJECT=<copy of the project>` runs
`compare_corners.py` on a copy, so two corners can run side by side.

## Model speed and the seeds check: `scalability/`

```bash
conda run -n gmid --no-capture-output python reproduce/scalability/scal_repro.py
```

It runs in two parts (`scal` or `seeds` runs only one):

- **Scalability.** For every circuit it records the netlist size (MOS, MNA unknowns,
  variables) and the forward model's evaluation time per design on one core. Writes
  `scal.json`.
- **Seeds.** It runs the 5T-OTA's inverse search (`5t-ota-zoom`) twice with the same seed, then with seeds
  1–10, and checks each seed's best design once in SPICE. Writes `seeds.json`.

The committed `seeds.json` and `seeds.log` are the paper's ten-seed check.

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
python -u reproduce/baselines/spice_bo.py --project 5t-ota-zoom --seed 1 --budget 300
python -u reproduce/baselines/spice_bo.py --project fdda-ina-zoom --seed 1 --budget 300 --pool 2000 --local 40
python -u reproduce/baselines/spice_bo.py --project 5t-ota-zoom --seed 1 --budget 300 --space raw
python -u reproduce/baselines/spice_de.py --project 5t-ota-zoom --seed 1 --budget 3000 --space raw
python -u reproduce/baselines/spice_bo.py --project fdda-ina-zoom --seed 1 --budget 300 --space raw
python -u reproduce/baselines/spice_de.py --project fdda-ina-zoom --seed 1 --budget 3000 --space raw
python -u reproduce/baselines/spice_bo.py --project ldo-zoom --seed 1 --budget 300 --space raw
python -u reproduce/baselines/spice_de.py --project ldo-zoom --seed 1 --budget 3000 --space raw
python -u reproduce/baselines/spice_scbo.py --project 5t-ota-zoom --seed 1 --budget 300 --space raw
python -u reproduce/baselines/spice_scbo.py --project ldo-zoom --seed 1 --budget 300 --space raw
python -u reproduce/baselines/spice_scbo.py --project fdda-ina-zoom --seed 1 --budget 300 --space raw
python reproduce/baselines/summarize.py
python -u reproduce/robustness/pvt_check.py run ota-tt08-zoom ldo-tt08-zoom fdota-mmwave-zoom opamp3-ttsky25a-zoom
python reproduce/robustness/pvt_check.py summary
```

- **`baselines/`: SPICE-in-the-loop optimisers.** They search the same design vector and sizing step as `asz inverse`, but every metric comes from SPICE.
  - The constrained Bayesian optimisation is in the manner of WEIBO (Lyu et al., IEEE TCAS-I 2018): one Gaussian process per metric (numpy, Matérn 5/2 with ARD), expected improvement weighted by the probability of feasibility, batches of 8 by kriging believer.
  - SCBO (`spice_scbo.py`; Eriksson and Poloczek, AISTATS 2021) is the constrained form of TuRBO: the same Gaussian processes, Thompson sampling inside a trust region that grows after improvements and shrinks after failures, batches of 8 after the same 20 initial designs. Raw parameters only.
  - The third baseline is differential evolution directly on SPICE.
  - One seed each.
  - Results of BO in this work's design space: 5T-OTA (this work 20.08 µW), BO 20.14 µW, within 1 % after 63 SPICE designs. FDDA (this work 14.42 µW), BO 14.21 µW, at or below this work's power after 222.
  - With `--space raw` they search widths, lengths and bias voltages directly, with nothing from this work (the paper's Table VI). 5T-OTA: BO 19.16 µW (first feasible after 10), SCBO 18.65 µW (first feasible after 10, within 1 % after 118), DE 20.63 µW after 1848 SPICE designs. FDDA: BO and SCBO no feasible design in 300, DE 15.85 µW (first feasible after 383). LDO (this work 22.75 µA): no feasible design from BO or SCBO in 300, or from DE in 3000.
  - The optimisers end at the specification bounds, while this work designs inside them by its margins.
  - The baselines run their decks in a container-local copy, so compare SPICE counts, not wall times. See `baselines/summary.md`.
- **`robustness/`: drawn vs inverse designs over PVT.**
  - The grid is 5 corners × −40/27/125 °C × VDD 0.9/1.0/1.1 (45 points); the LDO runs at nominal supply only (15 points). Specs as in each project, no margin.
  - Neither design meets every spec everywhere.
  - Points failed, drawn against inverse: CS1 40 / 31, CS2 1 / 6, CS5 29 / 24, CS6 29 / 28.
  - Mismatch Monte Carlo was not run (testbenches holding several copies of a circuit would need deck changes).
  - See `robustness/summary.md`.
