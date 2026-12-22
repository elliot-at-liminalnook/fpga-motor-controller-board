#!/usr/bin/env bash
# Fetch the public datasets used here (all CC-BY-4.0 or BSD; see library.json).
# Resumable; the pinned hashes are checked by library.py --verify.
# Usage: fetch.sh [set ...]    sets: dxl lowcost hd ergocub (default), hd_raw
set -uo pipefail
RAW="$(cd "$(dirname "$0")/../.." && pwd)/data/raw/mechanics"; UA="Mozilla/5.0 (generic research client)"
Z=https://zenodo.org/api/records
get(){ # url out bytes
  mkdir -p "$(dirname "$2")"
  for _ in $(seq 1 60); do
    [ "$(stat -c %s "$2" 2>/dev/null || echo 0)" = "$3" ] && { echo "ok $2"; return 0; }
    curl -sfL -A "$UA" --connect-timeout 20 --speed-limit 2000 --speed-time 40 -C - -o "$2" "$1" || sleep 4
  done; echo "INCOMPLETE $2"; return 1; }
HF=https://huggingface.co/datasets/ami-iit/sensorless-torque-control/resolve/main
for s in "${@:-dxl lowcost hd ergocub}"; do for t in $s; do case $t in
 dxl) get $Z/25367741/files/servo_bench_logs.zip/content "$RAW/dxl-bench/servo_bench_logs.zip" 68643587;;
 lowcost) get $Z/23872294/files/backward_inference_ilc_servo_joint.zip/content "$RAW/lowcost-servo/backward_inference_ilc_servo_joint.zip" 7679331;;
 hd) get $Z/23874408/files/05_derived_results.zip/content "$RAW/hd-ripple/05_derived_results.zip" 3311919
     get $Z/23874408/files/06_code_metadata_figures.zip/content "$RAW/hd-ripple/06_code_metadata_figures.zip" 6334532
;;
 hd_raw) # 152 MB, optional, never fetched by us: unloaded joint, no torque reference
     get $Z/23874408/files/02_R18_raw.zip/content "$RAW/hd-ripple/02_R18_raw.zip" 72801317
     get $Z/23874408/files/03_R19_raw.zip/content "$RAW/hd-ripple/03_R19_raw.zip" 79642497;;
 ergocub) while read -r p n; do get "$HF/$p" "$RAW/ergocub/$(echo "$p" | tr / _)" "$n"; done < "$(dirname "$0")/ergocub_files.txt";;
esac; done; done
