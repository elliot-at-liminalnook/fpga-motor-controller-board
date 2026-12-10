#!/bin/sh
# Run several cases of cases_stall.py at once, each through harness.py, one output file a case.
#   sweep.sh <output directory> <router directory (a COPY of tools/router)> <how many at once> "<settings>" case...
# The maps of fixed copper are made by numpy here (ROUTER_GPU=0): the boards are small, and many runs share one card.
here=$(dirname "$(readlink -f "$0")")
out=$1; dir=$2; jobs=$3; settings="$4"; shift 4
mkdir -p "$out"
export ROUTER_GPU=0
printf '%s\n' "$@" | xargs -P "$jobs" -I{} sh -c "timeout ${STALL_TIMEOUT:-2400} python3 $here/harness.py $dir {} $settings > $out/{}.txt 2>&1"
for f in "$out"/*.txt; do echo "$(basename "$f" .txt) $(tail -n 1 "$f" | cut -c1-200)"; done
