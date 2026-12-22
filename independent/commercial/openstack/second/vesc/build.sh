#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Builds build/openstack_second/vescjoint: unmodified VESC firmware (through adapters/vesc) with one simulated joint. About 10 s after adapters/vesc/build.sh.
#   independent/commercial/bin/light independent/commercial/openstack/second/vesc/build.sh
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; C="$(cd "$HERE/../../.." && pwd)"; V="$C/vendor/bldc"; P="$V/ChibiOS_3.0.5"; A="$C/adapters/vesc"; OUT="$C/build/openstack_second"
[ -f "$C/build/vesc/libvesc.so" ] || { echo "first: independent/commercial/bin/light independent/commercial/adapters/vesc/build.sh"; exit 1; }
test "$(git -C "$V" rev-parse HEAD)" = 87253a999e5a1b48315ca1260bdeacd83d8dc847
mkdir -p "$OUT"
# the same flags and include paths as adapters/vesc/build.sh
gcc -O2 -fno-math-errno -ffp-contract=off -std=gnu99 -D_GNU_SOURCE -DUSE_STDPERIPH_DRIVER -DSTM32F40_41xxx -include stdbool.h -w -fno-strict-aliasing \
  '-DHW_SOURCE="hw_60_core.c"' '-DHW_HEADER="hw_60_mk6.h"' -I"$A/shim" -I"$A" -I"$V" -I"$V/motor" -I"$V/util" -I"$V/comm" -I"$V/driver" -I"$V/encoder" \
  -I"$V/applications" -I"$V/hwconf" -I"$V/hwconf/trampa/vesc6" -I"$V/imu" -I"$V/driver/nrf" -I"$V/driver/lora" -I"$V/blackmagic" -I"$V/lispBM" \
  -I"$P/os/ext/CMSIS/ST" -I"$P/os/ext/CMSIS/include" -I"$P/ext/stdperiph_stm32f4/inc" -c "$HERE/side.c" -o "$OUT/side.o"
g++ -std=c++17 -O2 -ffp-contract=off -Wall -Wextra -Wno-misleading-indentation -Wno-address-of-packed-member "$HERE/vescjoint.cpp" "$OUT/side.o" \
  -L"$C/build/vesc" -l:libvesc.so -Wl,-rpath,"$C/build/vesc" -ldl -o "$OUT/vescjoint.tmp"
mv "$OUT/vescjoint.tmp" "$OUT/vescjoint"; echo "built $OUT/vescjoint"
