#!/usr/bin/env bash
# Use the completed early and projected builds with their original sine files.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
out="$here/../board/rev-b/out"
for table in original projected;do
  if [[ "$table" == original ]];then
    cd "$out/sensor-replay"
    exe=./early1/Vpair
  else
    cd "$out/projection/projected-0"
    exe=./closed/Vpair
  fi
  cmp sin1024.hex "$here/../fpga/trial/rtl/sin1024.hex"
  file="$out/projection/mid-$table.csv"
  head -1 "$here/evidence/early.csv" >"$file"
  for ratio in 1 .8 1.2;do
    for angle in $(seq .125 .25 11.875);do
      "$exe" 1 2 -2 "$angle" "$ratio" >>"$file"
    done
  done
done
