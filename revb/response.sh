#!/usr/bin/env bash
# H-only isolated simulation. No changes to the synthesis inputs.
set -eu
ulimit -c 0
here=$(cd "$(dirname "$0")" && pwd)
opt="$HOME/.local/opt"
export VERILATOR_ROOT="$opt/arch-verilator/usr/share/verilator"
export LD_LIBRARY_PATH="$opt/arch-abc/usr/lib:$opt/arch-build/usr/lib:${LD_LIBRARY_PATH:-}"
export PATH="$opt/arch-verilator/usr/bin:$PATH"
out="${OUT:-$here/../board/rev-b/out/response}"
mkdir -p "$out"
cd "$out"
cp "$here/../fpga/trial/rtl/sin1024.hex" .
python3 -B "$here/projected.py" --fixture 0 >table_pair.sv
python3 -B "$here/response.py" --pair table_pair.sv >gain_pair.sv
python3 -B "$here/response.py" --plant >plant.cpp
verilator --cc --exe --build -j 1 --top-module pair -Wno-WIDTH -GCOMPENSATE=1 -GHEAVY=1 \
  -CFLAGS "-DRTL_CHECK -DINTERSAMPLE -DFIRST_CYCLES -DGAIN_TEST" --Mdir trial \
  "$here/rtl/projected.sv" "$PWD/gain_pair.sv" "$here/../fpga/dual/rtl/foc_core2.v" \
  "$here/../fpga/dual/rtl/mul_dsp.v" "$here/../fpga/trial/rtl/pwm3.v" "$PWD/plant.cpp"
python3 -B "$here/response.py" --run ./trial/Vpair response.csv
