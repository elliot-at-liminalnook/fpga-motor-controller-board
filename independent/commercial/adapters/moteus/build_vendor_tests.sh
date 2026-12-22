#!/usr/bin/env bash
# Build and run mjbots' OWN host tests with plain g++ (no bazel).
# SPDX-License-Identifier: MIT.  The code being compiled is Apache-2.0.
#
#   build_vendor_tests.sh unit   -> cc_test(name="test")       in vendor fw/BUILD
#   build_vendor_tests.sh slow   -> cc_test(name="slow_test")  the closed-loop simulations
#
# Each file is its own light job (<60 s, one thread).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; C="$(cd "$HERE/../.." && pwd)"
V="$C/vendor"; OUT="$C/build/moteus/vendor_tests"; mkdir -p "$OUT"
BOOST="${BOOST_INCLUDE:-/home/elliot/.local/opt/arch-build/usr/include}"
# -O2 instead of bazel's default; everything else as fw/BUILD, minus -Werror
# because the vendor builds with clang 20 and we have gcc.
FLAGS=(-std=c++20 -O2 -DBOOST_TEST_DYN_LINK -I"$V/moteus" -I"$V/mjlib" -isystem "$BOOST")
case "${1:-unit}" in
  unit) SRC=(bldc_servo_control_test bldc_servo_position_test fet_thermal_model_test foc_test
             math_test motor_position_test stm32_i2c_timing_test bissc_extract_test
             absolute_encoder_validator_test torque_model_test test_main);;
  slow) SRC=(simulation_dynamometer_test simulation_hall_misalign_test simulation_regen_test
             simulation_test test_main);;
  *) echo "unit|slow"; exit 2;;
esac
MJ=(base/assert base/fail base/error base/error_code base/system_error micro/error micro/error_code
    micro/command_manager micro/persistent_config micro/pool_ptr micro/serializable_handler
    micro/stream_pipe micro/telemetry_manager)
OBJ=()
cc() { # source object
  if [ ! "$2" -nt "$1" ]; then "$C/bin/light" g++ "${FLAGS[@]}" -c "$1" -o "$2"; fi; OBJ+=("$2"); }
for s in "${SRC[@]}"; do cc "$V/moteus/fw/test/$s.cc" "$OUT/$s.o"; done
cc "$V/moteus/fw/foc.cc" "$OUT/foc.o"; cc "$V/moteus/fw/error.cc" "$OUT/fw_error.o"
for s in "${MJ[@]}"; do
  [ -e "$V/mjlib/mjlib/$s.cc" ] && cc "$V/mjlib/mjlib/$s.cc" "$OUT/mj_${s//\//_}.o"; done
"$C/bin/light" g++ "${OBJ[@]}" -o "$OUT/$1" -lboost_unit_test_framework -lfmt
exec "$C/bin/light" "$OUT/$1" --report_level=short --log_level=error
