#!/usr/bin/env bash
# Re-run the paper's case studies from one commit, one job at a time: per project the
# forward model, then the inverse flow (and, for the two drawn circuits, the campaign).
# This is the run behind the paper's results and run times (29-30 Nov 2026; MacBook Air M2,
# 8 GB, Docker Desktop VM with 8 CPUs / 7.6 GB). It took 7.9 h (8.4 h with the 5T-OTA); each step is timed in $R/times.tsv.
#
#   reproduce/rerun_all.sh                    # every case but the 5T-OTA, in the paper's order
#   reproduce/rerun_all.sh fdda-ina bgr-ihp   # only these projects
#
# The 5T-OTA is left out: the paper reports its committed results, the regression anchor
# of CLAUDE.md, made by older commits (reproduce/README.md). Name it to re-run it anyway.
#
# Each step rewrites that project's results/ (committed), so `git diff --stat projects/`
# afterwards shows what moved. Logs go to $R (default scratch/rerun/, git-ignored).
# Run one at a time: the forward flow already runs one ngspice deck per core.
set -u
cd "$(dirname "$0")/.."
R=${RERUN_DIR:-scratch/rerun}
T=$R/times.tsv
mkdir -p "$R"
[ -f "$T" ] || printf "step\tstart\tend\tseconds\trc\n" > "$T"
stamp() { date '+%m-%d %H:%M'; }
echo "$(stamp) start at commit $(git rev-parse --short HEAD)" >> "$R/chain.log"

step() {   # step <name> <analog_sizing args...>
  local name=$1; shift
  local free_gb
  free_gb=$(df -Pk . | awk 'NR==2 {print int($4 / 1048576)}')
  if (( free_gb < 2 )); then
    echo "$(stamp) STOP: ${free_gb} GB free before $name" >> "$R/chain.log"; exit 3
  fi
  local t0 s0 rc
  t0=$(date +%s); s0=$(stamp)
  echo "$s0 start $name" >> "$R/chain.log"
  conda run -n gmid --no-capture-output python -u -m analog_sizing "$@" > "$R/$name.log" 2>&1
  rc=$?
  local t1; t1=$(date +%s)
  printf "%s\t%s\t%s\t%d\t%d\n" "$name" "$s0" "$(stamp)" $((t1 - t0)) $rc >> "$T"
  echo "$(stamp) done $name rc $rc ($(( (t1 - t0) / 60 )) min)" >> "$R/chain.log"
  return $rc
}

run_case() {   # forward, then inverse; the drawn circuits also run their campaign
  local p=$1
  step "${p}_forward" forward "$p" || return
  step "${p}_inverse" inverse "$p"
  case $p in 5t-ota|fdda-ina) step "${p}_campaign" campaign "$p" ;; esac   # the drawn circuits
}

# The paper's order: CS3 first (the longest inverse search), then the FDDA, the silicon
# cases, and the two corner projects.
CASES=(vthref-tt08 fdda-ina ota-tt08 ldo-tt08 bgr-tt08 bgr-ihp opamp3-ttsky25a
       fdota-mmwave 5t-ota-corners fdda-ina-corners)
(( $# )) && CASES=("$@")
for p in "${CASES[@]}"; do run_case "$p"; done
echo "$(stamp) end" >> "$R/chain.log"
