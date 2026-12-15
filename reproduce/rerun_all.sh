#!/usr/bin/env bash
# Re-run the paper's circuits, one job at a time: per project the forward model, then the
# inverse flow (and, for B1 and B5, the campaign). Each step is timed in $R/times.tsv;
# reproduce/times.tsv holds the times behind the paper (MacBook Air M2, 8 GB, Docker Desktop
# VM with 8 CPUs / 7.6 GB), 50 h in all.
#
#   reproduce/rerun_all.sh                    # every case, in the paper's order
#   reproduce/rerun_all.sh 5t-ota-zoom ldo-tt08-zoom   # only these projects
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

run_case() {   # forward, then inverse; B1 and B5 also run their campaign
  local p=$1
  step "${p}_forward" forward "$p" || return
  step "${p}_inverse" inverse "$p"
  case $p in 5t-ota-zoom|fdda-ina-zoom) step "${p}_campaign" campaign "$p" ;; esac
}

# The paper's order: the benchmarks B1 to B5, B1 and B5 with their corner projects, then CS1 to
# CS6. B2, B3 and B4 are opamp2-zoom, ldo-zoom and foldcasc-zoom.
CASES=(5t-ota-zoom 5t-ota-corners-zoom opamp2-zoom ldo-zoom foldcasc-zoom
       fdda-ina-zoom fdda-ina-corners-zoom ota-tt08-zoom ldo-tt08-zoom vthref-tt08-zoom bgr-tt08-zoom
       fdota-mmwave-zoom opamp3-ttsky25a-zoom)
(( $# )) && CASES=("$@")
for p in "${CASES[@]}"; do run_case "$p"; done
echo "$(stamp) end" >> "$R/chain.log"
