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
reproduce/rerun_all.sh                    # every case but the 5T-OTA: 7.9 h on the machine above
```
```bash
reproduce/rerun_all.sh fdda-ina bgr-ihp   # or only some
```

For each project, in the paper's order, it runs `asz forward`, then `asz inverse`, and the
FDDA's campaign. Each step rewrites that project's committed `results/`. Its logs and
`times.tsv`, the wall-clock time of every step, go to `scratch/rerun/` (git-ignored). The run behind the paper's run times is [`times.tsv`](times.tsv). Run one
job at a time: each flow already runs one ngspice deck per CPU.

Every case in the paper except the 5T-OTA is this script's run at the code of `tcas-i-v1`
(29–30 Nov 2026), and the paper's run times are that run's `times.tsv`. The search is seeded;
`scalability/` checks that one seed gives one design. Run times depend on the machine.

### The 5T-OTA

The 5T-OTA's committed results are older than the rest. They are the regression anchor of
[`CLAUDE.md`](../CLAUDE.md), and they are what the paper reports. Each came from a different
commit of 5 Nov 2026:

| result | made at |
| --- | --- |
| forward model, `projects/5t-ota/results/forward/` | `2c66e67` |
| inverse design, `projects/5t-ota/results/inverse/` | `9992bab` |
| campaign, `projects/5t-ota/results/campaign/` | `e9f6915` |

To regenerate one, check its commit out in a worktree inside the clone, so that the
container's mount covers it (`git worktree add scratch/5t-2c66e67 2c66e67`), and run that
step there. This has not been re-verified in the current environment.

Re-run at `tcas-i-v1` (`reproduce/rerun_all.sh 5t-ota`), the forward model misses one
tolerance after 5 passes: input-referred noise at 3.05 % p90 against 3 %. The committed run
converged at pass 4, at 2.42 %. The re-run's inverse design and campaign still met every
spec in SPICE: 4 of 4 candidates, and 30 of 30 achievable cases.

That re-run reused the committed width characterization: `asz forward` keeps the
`devices*.json` a previous build left in `results/forward/model/` and reuses each one whose
sweep (device, lengths, VDS, VSB, corner, temperatures, table) matches, whatever code made it.
The 5T-OTA's are from 5 Nov, before the characterization also corrected each bin's
transconductance and junction capacitances. A clone reuses the committed ones too, which is why
a re-run reproduces the committed results; delete them to characterize afresh with the current
code. A copy of the 5T-OTA without results, characterized afresh at `tcas-i-v1` with
`max_passes: 6`, converged at pass 2 on 88 points (noise 1.7 % p90; at pass 0 the
characterized model's noise error was 3.5 % instead of 6.6 %):
[`5t-ota/fresh_characterization.log`](5t-ota/fresh_characterization.log), beside the
re-run that reused the old one ([`5t-ota/rerun_reused_characterization.log`](5t-ota/rerun_reused_characterization.log)).
The paper keeps the committed run.

## The figures

Each generator reads the committed results and writes a standalone TikZ `.tex` beside it.
`docs/figures/build.sh <name>` then builds the `.pdf` and `.png` (needs pdflatex and
Ghostscript).

| figure | generator | reads |
| --- | --- | --- |
| Fig. 1, cost vs. accuracy | `docs/figures/fig1_cost_accuracy.py` | each converged project's `results/forward/surrogate.json`; prior work's numbers are cited in the script |
| Figs. 2–3, framework and flow | `docs/figures/fig1_framework.tex`, `fig2_sizing_flow.tex` | drawn by hand (TikZ) |
| Fig. 4, the drawn circuits | `docs/figures/fig_drawn_circuits.tex` | drawn by hand (circuitikz) |
| Fig. 5, the 5T-OTA's model | `docs/figures/ota_model_figure.py` | `projects/5t-ota/results/` |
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
Table IV and Fig. 6 re-score that run against the current model, which needs no Mosplot
install:

```bash
conda run -n gmid python reproduce/mosplot/score_tt.py                       # tt rows -> docs/figures/data/lut_errors_tt.csv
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
| `reproduce/mosplot/compare_corners.py sample ss ff` (and `optimize`) | `compare_corners_{ss,ff}.csv`, `_summary.json` |
| `reproduce/mosplot/score_tt.py` | `docs/figures/data/lut_errors_tt.csv` |

The host steps simulate in `projects/5t-ota` and `projects/5t-ota-corners`, so they leave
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

- CS5, Burt's op-amp: [`tables/burt/`](tables/burt/).
- CS6, Poole's folded-cascode OTA: [`tables/poole/`](tables/poole/), including the LVT
  devices at ss and ff.

The scripts there regenerate those tables with `analog_sizing.forward.techsweep`. They write
to `scratch/techsweep/<case>/`, and the tables are then copied into `lookup_tables/` by hand,
which is read-only to the framework. The committed logs are the runs that made the tables in
`lookup_tables/`.
