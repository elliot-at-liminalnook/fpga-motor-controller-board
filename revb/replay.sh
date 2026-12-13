#!/usr/bin/env bash
# Sequential B-only check. Does not touch the reference build or any A outputs.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
export OUT="${OUT:-$here/../board/rev-b/out/replay}"
mkdir -p "$OUT"
OUT=$(cd "$OUT" && pwd)
export OUT
: >"$OUT/steps.log"
for target in lint test support loaded event range wide plant study validate compensate intersample motor tuning;do
  echo "begin $target" >>"$OUT/steps.log"
  bash "$here/hardware.sh" "$target" >"$OUT/$target.log" 2>&1
  case "$target" in
    lint|test|support|loaded|event|range) ;;
    *) cmp "$OUT/$target.csv" "$here/evidence/$target.csv" ;;
  esac
  echo "pass $target" >>"$OUT/steps.log"
done
