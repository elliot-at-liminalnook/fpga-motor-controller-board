#!/usr/bin/env bash
# Offline only. Never emits a programming file.
ulimit -c 0
set -eu
here=$(cd "$(dirname "$0")" && pwd)
opt="$HOME/.local/opt"
export VERILATOR_ROOT="$opt/arch-verilator/usr/share/verilator"
export LD_LIBRARY_PATH="$opt/arch-abc/usr/lib:$opt/arch-build/usr/lib:${LD_LIBRARY_PATH:-}"
export PATH="$opt/arch-verilator/usr/bin:$opt/arch-yosys/usr/bin:$opt/arch-abc/usr/bin:$opt/fpga-tools/nextpnr-install/bin:$PATH"
out="${OUT:-$here/../board/rev-b/out/logic}"
mkdir -p "$out"
cd "$out"
cp "$here/../fpga/trial/rtl/sin1024.hex" .
files=("$here/rtl/correction.sv" "$here/rtl/pair.sv" "$here/../fpga/dual/rtl/foc_core2.v" "$here/../fpga/dual/rtl/mul_dsp.v" "$here/../fpga/trial/rtl/pwm3.v")
case "${1:-test}" in
wide-fit)
  python3 -B "$here/wide_fit.py" >"$PWD/fit.sv"
  verilator --cc --exe --build -j 1 --top-module fit -Wno-WIDTH -DREVB_SUPPORT -GHEAVY=1 --Mdir wide-fit "${files[@]}" "$here/rtl/support_guard.sv" "$here/rtl/loaded_pair.sv" "$here/rtl/range_h.sv" "$here/rtl/wide_loaded.sv" "$here/rtl/event.sv" "$PWD/fit.sv" "$here/rtl/wide_fit_test.cpp"
  ./wide-fit/Vfit ;;
wide-loaded)
  verilator --cc --exe --build -j 1 --top-module wide_loaded --prefix Vloaded_pair -Wno-WIDTH -DREVB_SUPPORT -CFLAGS -DWIDE_LOADED --Mdir wide-loaded "${files[@]}" "$here/rtl/support_guard.sv" "$here/rtl/loaded_pair.sv" "$here/rtl/range_h.sv" "$here/rtl/wide_loaded.sv" "$here/rtl/loaded_test.cpp"
  ./wide-loaded/Vloaded_pair ;;
loaded)
  verilator --cc --exe --build -j 1 --top-module loaded_pair -Wno-WIDTH -DREVB_SUPPORT --Mdir loaded "${files[@]}" "$here/rtl/support_guard.sv" "$here/rtl/loaded_pair.sv" "$here/rtl/loaded_test.cpp"
  ./loaded/Vloaded_pair ;;
support) verilator --cc --exe --build -j 1 --top-module support_guard --Mdir support "$here/rtl/support_guard.sv" "$here/rtl/support_test.cpp"
  ./support/Vsupport_guard ;;
range) verilator --cc --exe --build -j 1 --top-module range_h --Mdir range "$here/rtl/range_h.sv" "$here/rtl/range_test.cpp"
  ./range/Vrange_h ;;
event) verilator --cc --exe --build -j 1 --top-module event_store -Wno-WIDTH --Mdir event "$here/rtl/event.sv" "$here/rtl/event_test.cpp"
  ./event/Vevent_store ;;
lint) verilator --lint-only --top-module pair -Wno-WIDTH "${files[@]}" ;;
test)
  for h in 0 1;do
    verilator --cc --exe --build -j 1 --top-module pair -Wno-WIDTH -GHEAVY=$h --Mdir "obj$h" "${files[@]}" "$here/rtl/bench.cpp"
    "./obj$h/Vpair"
  done ;;
wide)
  files+=("$here/rtl/range_h.sv" "$here/rtl/wide_pair.sv")
  verilator --cc --exe --build -j 1 --top-module wide_pair --prefix Vpair -Wno-WIDTH -CFLAGS "-DWIDE_TEST" --Mdir widebench "${files[@]}" "$here/rtl/bench.cpp"
  ./widebench/Vpair
  echo 'L_ratio,ff,angle,profile,midrail,axis,command_A,mean_A,sd_A,peak_A,cycle_mean_A,cycle_rms_A,cycle_peak_A,phase_peak_A' >wide.csv
  verilator --cc --exe --build -j 1 --top-module wide_pair --prefix Vpair -Wno-WIDTH -GCOMPENSATE=1 -CFLAGS "-DRTL_CHECK -DINTERSAMPLE -DWIDE_TEST" --Mdir wide "${files[@]}" "$here/rtl/plant.cpp"
  for ratio in 1 .8 1.2;do
    for angle in $(seq 0 .25 11.75);do ./wide/Vpair 1 2 -2 "$angle" "$ratio" >>wide.csv;done
  done ;;
tuning)
  python3 -B "$here/tuning.py" --fixture "$here/rtl/pair.sv" >trial_pair.sv
  files[1]="$PWD/trial_pair.sv"
  echo 'bus_V,L_ratio,ff,angle,profile,midrail,axis,command_A,mean_A,sd_A,peak_A,cycle_mean_A,cycle_rms_A,cycle_peak_A,phase_peak_A' >tuning.csv
  verilator --cc --exe --build -j 1 --top-module pair -Wno-WIDTH -GCOMPENSATE=1 -CFLAGS "-DRTL_CHECK -DINTERSAMPLE -DMOTOR_SENSITIVITY -DGAIN_TEST" -GHEAVY=1 --Mdir tuning "${files[@]}" "$here/rtl/plant.cpp"
  for volts in 48 50.4 36 24;do
    for ratio in .8 1 1.2 1.5 2 3 4;do
      for angle in $(seq 0 .25 11.75);do REVB_TEST_BUS=$volts ./tuning/Vpair 1 2 -2 "$angle" "$ratio" >>tuning.csv;done
    done
  done ;;
motor)
  echo 'bus_V,L_ratio,ff,angle,profile,midrail,axis,command_A,mean_A,sd_A,peak_A,cycle_mean_A,cycle_rms_A,cycle_peak_A,phase_peak_A' >motor.csv
  verilator --cc --exe --build -j 1 --top-module pair -Wno-WIDTH -GCOMPENSATE=1 -CFLAGS "-DRTL_CHECK -DINTERSAMPLE -DMOTOR_SENSITIVITY" -GHEAVY=1 --Mdir motor "${files[@]}" "$here/rtl/plant.cpp"
  for volts in 48 50.4 36 24;do
    for ratio in .8 1 1.2 1.5 2 3 4;do
      for angle in $(seq 0 .25 11.75);do REVB_TEST_BUS=$volts ./motor/Vpair 1 2 -2 "$angle" "$ratio" >>motor.csv;done
    done
  done ;;
early)
  echo 'L_ratio,ff,angle,profile,midrail,axis,command_A,mean_A,sd_A,peak_A,cycle_mean_A,cycle_rms_A,cycle_peak_A,phase_peak_A,early_peak_A,peak_cycle,largest_mean_A,first_ms_A,second_ms_A' >early.csv
  for h in 0 1;do
    verilator --cc --exe --build -j 1 --top-module pair -Wno-WIDTH -GCOMPENSATE=1 -CFLAGS "-DRTL_CHECK -DINTERSAMPLE -DFIRST_CYCLES" -GHEAVY=$h --Mdir "early$h" "${files[@]}" "$here/rtl/plant.cpp"
    for ratio in 1 .8 1.2;do
      for angle in $(seq 0 .25 11.75);do "./early$h/Vpair" "$h" 2 -2 "$angle" "$ratio" >>early.csv;done
    done
  done ;;
intersample)
  echo 'L_ratio,ff,angle,profile,midrail,axis,command_A,mean_A,sd_A,peak_A,cycle_mean_A,cycle_rms_A,cycle_peak_A,phase_peak_A' >intersample.csv
  for h in 0 1;do
    verilator --cc --exe --build -j 1 --top-module pair -Wno-WIDTH -GCOMPENSATE=1 -CFLAGS "-DRTL_CHECK -DINTERSAMPLE" -GHEAVY=$h --Mdir "cycle$h" "${files[@]}" "$here/rtl/plant.cpp"
    for ratio in 1 .8 1.2;do
      for angle in $(seq 0 .25 11.75);do "./cycle$h/Vpair" "$h" 2 -2 "$angle" "$ratio" >>intersample.csv;done
    done
  done ;;
compensate)
  echo 'L_ratio,ff,angle,profile,midrail,axis,command_A,mean_A,sd_A,peak_A' >compensate.csv
  for h in 0 1;do
    verilator --cc --exe --build -j 1 --top-module pair -Wno-WIDTH -GCOMPENSATE=1 -CFLAGS -DRTL_CHECK -GHEAVY=$h --Mdir "comp$h" "${files[@]}" "$here/rtl/plant.cpp"
    for ratio in 1 .8 1.2;do
      for angle in $(seq 0 .25 11.75);do "./comp$h/Vpair" "$h" 2 -2 "$angle" "$ratio" >>compensate.csv;done
    done
  done ;;
validate)
  echo 'L_ratio,ff,angle,profile,midrail,axis,command_A,mean_A,sd_A,peak_A' >validate.csv
  for h in 0 1;do
    verilator --cc --exe --build -j 1 --top-module pair -Wno-WIDTH -DREVB_STUDY -CFLAGS -DREVB_STUDY -GHEAVY=$h --Mdir "study$h" "${files[@]}" "$here/rtl/plant.cpp"
    for ratio in 1 .8 1.2;do
      for angle in $(seq 0 .25 11.75);do "./study$h/Vpair" "$h" 2 -1 "$angle" "$ratio" >>validate.csv;done
    done
  done ;;
study)
  echo 'ff,angle,profile,midrail,axis,command_A,mean_A,sd_A,peak_A' >study.csv
  for h in 0 1;do
    verilator --cc --exe --build -j 1 --top-module pair -Wno-WIDTH -DREVB_STUDY -CFLAGS -DREVB_STUDY -GHEAVY=$h --Mdir "study$h" "${files[@]}" "$here/rtl/plant.cpp"
    for ff in 0 600 800 900 1000 1051;do
      for angle in {0..11};do "./study$h/Vpair" "$h" 2 "$ff" "$angle" >>study.csv;done
    done
  done ;;
plant)
  echo 'profile,midrail,axis,command_A,mean_A,sd_A,peak_A' >plant.csv
  for h in 0 1;do
    verilator --cc --exe --build -j 1 --top-module pair -Wno-WIDTH -GHEAVY=$h --Mdir "plant$h" "${files[@]}" "$here/rtl/plant.cpp"
    for blank in 1 2;do "./plant$h/Vpair" "$h" "$blank" >>plant.csv;done
  done ;;
route|wide-route|loaded-route|projected-route|wide-loaded-route)
  targets=(0 1)
  defines=""
  fixture="$here/rtl/fit.sv"
  if [[ "$1" == wide-loaded-route ]];then
    targets=(1)
    defines="-DREVB_SUPPORT"
    COMPENSATE=0
    files+=("$here/rtl/support_guard.sv" "$here/rtl/loaded_pair.sv" "$here/rtl/range_h.sv" "$here/rtl/wide_loaded.sv")
    mkdir -p wide-placement
    cd wide-placement
    cp "$here/../fpga/trial/rtl/sin1024.hex" .
    fixture="$PWD/fit.sv"
    python3 -B "$here/wide_fit.py" >"$fixture"
  elif [[ "$1" == projected-route ]];then
    # Isolate the nominal-range H trial and keep the reference sources intact.
    targets=(1)
    COMPENSATE=1
    mkdir -p projected-placement
    cd projected-placement
    cp "$here/../fpga/trial/rtl/sin1024.hex" .
    python3 -B "$here/projected.py" --render | cmp - "$here/rtl/projected.sv"
    python3 -B "$here/projected.py" --fixture 0 >trial_pair.sv
    files[0]="$here/rtl/projected.sv"
    files[1]="$PWD/trial_pair.sv"
  elif [[ "$1" == loaded-route ]];then
    targets=(1)
    defines="-DREVB_SUPPORT"
    files+=("$here/rtl/support_guard.sv" "$here/rtl/loaded_pair.sv")
  elif [[ "$1" == wide-route ]];then
    targets=(1)
    defines="-DH_RANGE_STUDY"
    files+=("$here/rtl/range_h.sv" "$here/rtl/wide_pair.sv")
    mkdir -p wide-placement
    cd wide-placement
    cp "$here/../fpga/trial/rtl/sin1024.hex" .
  fi
  for h in "${targets[@]}";do
    yosys -ql "synth$h.log" -p "read_verilog -sv $defines -DMUL_DSP_GOWIN ${files[*]} $here/rtl/event.sv $fixture; chparam -set HEAVY $h -set COMPENSATE ${COMPENSATE:-0} fit; synth_gowin -family gw5a -top fit -nolutram -run begin:map_luts; abc -exe $opt/arch-abc/usr/bin/abc -lut 4; synth_gowin -family gw5a -top fit -nolutram -run map_cells:vout; clean -purge; write_json pair$h.json"
    python3 -B "$here/fit.py" "pair$h.json" > fixture.cst
    nextpnr-himbaechel --vopt cst=fixture.cst --json "pair$h.json" --device GW5A-LV25MG121NC1/I0 --vopt family=GW5A-25A --freq 43.2 --seed "${SEED:-2}" --report "timing$h.json" --log "route$h.log" --write "placed$h.json" -q
  done ;;
*) exit 2 ;;
esac
