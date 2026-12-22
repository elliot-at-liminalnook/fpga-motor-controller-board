#!/usr/bin/env bash
# Build and run both host tests. Call through ../../bin/light.
set -eu
D=$(cd "$(dirname "$0")" && pwd); V=$D/../../vendor; B=$D/build; mkdir -p "$B"
# Section 1: moteus (Apache-2.0)
if [ "${1:-all}" != vesc ]; then
  g++ -std=c++20 -O1 -w -I"$D/moteus/shim" -I"$V/moteus" -I"$V/mjlib" "$D/moteus/faults.cc" "$V/moteus/fw/foc.cc" "$V/mjlib/mjlib/base/assert.cc" -o "$B/moteus_faults"
  timeout 50 "$B/moteus_faults"
fi
# Section 2: VESC (GPL-3.0-or-later). Cut verbatim blocks; the SHA-256 pins the line numbers.
if [ "${1:-all}" != moteus ]; then
  (cd "$V/bldc" && sha256sum -c --quiet "$D/vesc/pins.sha256")
  cut_() { sed -n "$2p" "$V/bldc/$1" > "$B/x_$3.inc"; }
  cut_ encoder/encoder.c 817,841 slip
  cut_ encoder/encoder.c 697,712 as504x
  cut_ motor/mcpwm_foc.c 3825,3828 speed
  cut_ motor/mcpwm_foc.c 3284,3292 clarke
  cut_ motor/mc_interface.c 2754,2762 unbalance
  cut_ motor/mc_interface.c 1920,1945 voltage
  sed -n '/^bool spi_bb_check_parity/,/^}/p' "$V/bldc/driver/spi_bb.c" > "$B/x_parity.inc"
  F=$V/bldc
  gcc -std=gnu99 -O1 -w -fsingle-precision-constant -DNO_STM32 -I"$D/vesc/shim" -I"$B" -I"$F" -I"$F/motor" -I"$F/util" -I"$F/encoder" -I"$F/driver" \
    "$D/vesc/faults.c" "$F/motor/foc_math.c" "$F/encoder/enc_as504x.c" "$F/util/utils_math.c" -lm -o "$B/vesc_faults"
  timeout 50 "$B/vesc_faults"
fi
