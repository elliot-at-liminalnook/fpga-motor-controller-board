#!/usr/bin/env bash
# Isolated, offline H study. The unmodified pair already has a study bias input.
set -eu
ulimit -c 0
here=$(cd "$(dirname "$0")" && pwd)
out="${OUT:-$here/../board/rev-b/out/projection}"
opt="$HOME/.local/opt"
export VERILATOR_ROOT="$opt/arch-verilator/usr/share/verilator"
export LD_LIBRARY_PATH="$opt/arch-abc/usr/lib:$opt/arch-build/usr/lib:${LD_LIBRARY_PATH:-}"
export PATH="$opt/arch-verilator/usr/bin:$PATH"
mkdir -p "$out"
cd "$out"
cp "$here/../fpga/trial/rtl/sin1024.hex" .
verilator --cc --exe --build -j 1 --top-module pair -Wno-WIDTH -DREVB_STUDY -GHEAVY=1 \
  -CFLAGS "-DREVB_STUDY -DINTERSAMPLE -DFIRST_CYCLES" --Mdir sweep \
  "$here/rtl/correction.sv" "$here/rtl/pair.sv" "$here/../fpga/dual/rtl/foc_core2.v" \
  "$here/../fpga/dual/rtl/mul_dsp.v" "$here/../fpga/trial/rtl/pwm3.v" "$here/rtl/plant.cpp"
python3 -B "$here/projection.py" --sweep ./sweep/Vpair projection.csv
python3 -B "$here/projection.py" projection.csv >projection-summary.csv
