#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Build build/moteus/libmoteus.so from the pinned vendor tree. Plain g++.
# usage: adapters/moteus/build.sh
set -euo pipefail
C="$(cd "$(dirname "$0")/../.." && pwd)"; A="$C/adapters/moteus"; V="$C/vendor/moteus"; M="$C/vendor/mjlib"; O="$C/build/moteus"; mkdir -p "$O/obj"
BOOST="${BOOST_INCLUDE:-/home/elliot/.local/opt/arch-build/usr/include}"
# TARGET_STM32G4 selects the on-target code paths. -fpermissive: the vendor stores
# pointers in 32-bit registers, which a 64-bit host only accepts as a warning.
# -ffp-contract=off keeps x86 results independent of FMA support.
F=(-std=c++20 -O2 -fPIC -fvisibility=hidden -fpermissive -w -fno-access-control -ffp-contract=off -DTARGET_STM32G4 -DSTM32G474xx
   -I "$A/shim" -I "$C/bench" -I "$V" -I "$V/fw" -I "$M" -isystem "$BOOST")
S=("$A/shim/enable_adc.cc" "$V/fw/drv8323.cc" "$V/fw/moteus_hw.cc" "$V/fw/foc.cc" "$V/fw/error.cc")
for f in base/{assert,fail,error,error_code,system_error} micro/{error,error_code,command_manager,persistent_config,pool_ptr,serializable_handler,stream_pipe,telemetry_manager}; do
  [ -f "$M/mjlib/$f.cc" ] && S+=("$M/mjlib/$f.cc"); done
new() { local d; [ -f "$1" ] || return 0; for d in "${@:2}"; do [ "$d" -nt "$1" ] && return 0; done; return 1; }
H=("$A/build.sh" "$A"/shim/*.h "$A/shim/fw/aux_port.h" "$C/bench/bm_api.h")
L=(); for f in "${S[@]}"; do o="$O/obj/$(basename "$(dirname "$f")")_$(basename "$f" .cc).o"; L+=("$o")
  if new "$o" "$f" "${H[@]}"; then "$C/bin/light" g++ "${F[@]}" -c "$f" -o "$o"; fi; done
echo '{ global: bm_get_api; local: *; };' > "$O/export.map"
# One library per board: libmoteus = c1, plus n1 and x1. Family numbers are the vendor's.
for v in :2 _n1:1 _x1:3; do o="$O/obj/adapter${v%:*}.o"; so="$O/libmoteus${v%:*}.so"
  if new "$so" "$A/adapter.cc" "${H[@]}" "${L[@]}"; then
    "$C/bin/light" g++ "${F[@]}" -DMOTEUS_FAMILY="${v#*:}" -c "$A/adapter.cc" -o "$o"
    g++ -shared -Wl,--no-undefined -Wl,--version-script="$O/export.map" -o "$so" "$o" "${L[@]}" -lfmt; fi
  echo "$so"; done
