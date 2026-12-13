#!/usr/bin/env bash
# Rebuild the fixtures after the sensor interlock change. Keep failed checks.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
base=${OUT:-"$here/../board/rev-b/out/sensor-routes"}
mkdir -p "$base"
base=$(cd "$base" && pwd)
export SEED=2
: >"$base/status"
for variant in default loaded wide combined correction; do
  export OUT="$base/$variant" COMPENSATE=0
  mkdir -p "$OUT"
  folder="$OUT"
  case "$variant" in
    combined|correction) COMPENSATE=1 ;;
  esac
  case "$variant" in
    default|correction) target=route; axes="0 1" ;;
    loaded) target=loaded-route; axes=1 ;;
    wide|combined) target=wide-route; axes=1; folder="$OUT/wide-placement" ;;
  esac
  bash "$here/hardware.sh" "$target" >"$OUT/build.log" 2>&1
  for axis in $axes;do
    flag=--wide
    if [[ $axis == 0 ]];then flag=--precision;fi
    result=pass
    python3 -B "$here/timing.py" "$folder" "$flag" >"$OUT/result$axis.json" 2>"$OUT/check$axis.log" || result=fail
    echo "$variant $axis $result" | tee -a "$base/status"
  done
done
! grep -q fail "$base/status"
