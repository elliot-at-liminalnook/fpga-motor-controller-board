#!/usr/bin/env bash
# Simulation only. Run after projection.sh with the same OUT.
set -eu
ulimit -c 0
here=$(cd "$(dirname "$0")" && pwd)
base="${OUT:-$here/../board/rev-b/out/projection}"
base=$(cd "$base" && pwd)
opt="$HOME/.local/opt"
export VERILATOR_ROOT="$opt/arch-verilator/usr/share/verilator"
export LD_LIBRARY_PATH="$opt/arch-abc/usr/lib:$opt/arch-build/usr/lib:${LD_LIBRARY_PATH:-}"
export PATH="$opt/arch-verilator/usr/bin:$PATH"
offset="${1:-0}"
python3 -B "$here/projected.py" --render | cmp - "$here/rtl/projected.sv"
case "$offset" in 0|8|-8|16|-16) ;; *) exit 2 ;; esac
folder="$base/projected-$offset"
mkdir -p "$folder"
cd "$folder"
cp "$here/../fpga/trial/rtl/sin1024.hex" .
python3 -B "$here/projected.py" --fixture "$offset" >trial_pair.sv
verilator --cc --exe --build -j 1 --top-module projected -GOFFSET="$offset" \
  -CFLAGS "-DOFFSET_TEST=$offset" --Mdir component "$here/rtl/projected.sv" "$here/rtl/projected_test.cpp"
./component/Vprojected
verilator --cc --exe --build -j 1 --top-module pair -Wno-WIDTH -GCOMPENSATE=1 -GHEAVY=1 \
  -CFLAGS "-DRTL_CHECK -DINTERSAMPLE -DFIRST_CYCLES" --Mdir closed \
  "$here/rtl/projected.sv" "$PWD/trial_pair.sv" "$here/../fpga/dual/rtl/foc_core2.v" \
  "$here/../fpga/dual/rtl/mul_dsp.v" "$here/../fpga/trial/rtl/pwm3.v" "$here/rtl/plant.cpp"
head -1 "$here/evidence/early.csv" >projected.csv
for ratio in 1 .8 1.2;do
  for angle in $(seq 0 .25 11.75);do
    ./closed/Vpair 1 2 -2 "$angle" "$ratio" >>projected.csv
  done
done
python3 -B "$here/projected.py" "$base/projection.csv" projected.csv "$offset"
