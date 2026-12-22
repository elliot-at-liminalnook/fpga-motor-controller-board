#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-3.0-or-later
# Build libvesc.so (VESC 6 MK6), libvesc_edu.so (VESC EDU) and librig.so from the
# UNMODIFIED vendor sources plus our shim. Outputs go to build/vesc (git-ignored).
#   independent/commercial/bin/light independent/commercial/adapters/vesc/build.sh
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; C="$(cd "$HERE/../.." && pwd)"
V="$C/vendor/bldc"; OUT="${VESC_OUT:-$C/build/vesc}"; P="$V/ChibiOS_3.0.5"
test "$(git -C "$V" rev-parse HEAD)" = 87253a999e5a1b48315ca1260bdeacd83d8dc847
test -z "$(git -C "$V" status --porcelain)" || { echo "vendor tree is modified"; exit 1; }
# Vendor flags (make/fw.mk:10,15): -O2 -fno-math-errno -std=gnu99 -D_GNU_SOURCE
# -fsingle-precision-constant. Added: -ffp-contract=off (x86-64 baseline has no FMA),
# -include stdbool.h, -fPIC, -fno-strict-aliasing, -w.
F=(-O2 -g -fPIC -fno-math-errno -ffp-contract=off -std=gnu99 -D_GNU_SOURCE
   -fsingle-precision-constant -DUSE_STDPERIPH_DRIVER
   -DSTM32F40_41xxx -include stdbool.h -w -fno-strict-aliasing)
build() { # name hw_dir hw_source hw_header
  local O="$OUT/$1" D="$V/$2"; rm -rf "$O"; mkdir -p "$O"
  local I=(-I"$HERE/shim" -I"$HERE" -I"$V" -I"$V/motor" -I"$V/util" -I"$V/comm" -I"$V/driver" -I"$V/encoder"
    -I"$V/applications" -I"$V/hwconf" -I"$D" -I"$V/imu" -I"$V/driver/nrf" -I"$V/driver/lora"
    -I"$V/blackmagic" -I"$V/lispBM" -I"$P/os/ext/CMSIS/ST" -I"$P/os/ext/CMSIS/include" -I"$P/ext/stdperiph_stm32f4/inc")
  local H=(-DHW_SOURCE="\"$3\"" -DHW_HEADER="\"$4\"")
  local s
  sed -n -e '/^inline static float hw_lim_upper/p' -e '/^void commands_apply_mcconf_hw_limits/,/^}/p' "$V/comm/commands.c" > "$O/hw_limits_extract.inc"
  for s in "${VENDOR[@]}"; do
    local X=(); [ "$s" = driver/timer.c ] && X=(-DSYSTEM_CORE_CLOCK=168000000)
    gcc "${F[@]}" "${H[@]}" "${X[@]}" "${I[@]}" -c "$V/$s" -o "$O/v_$(basename "$s" .c).o"
  done
  for s in port stubs adapter; do
    # our own files keep C double literals (no -fsingle-precision-constant)
    gcc "${F[@]}" -fno-single-precision-constant "${H[@]}" "${I[@]}" -I"$C/bench" -I"$O" -c "$HERE/$s.c" -o "$O/$s.o"
  done
  gcc -shared -Wl,-Bsymbolic -Wl,--no-undefined -o "$OUT/lib$1.so" "$O"/*.o -lm
}
VENDOR=(motor/mcpwm_foc.c motor/mcpwm.c motor/foc_math.c motor/mc_interface.c motor/virtual_motor.c
  util/utils_math.c util/utils_sys.c util/digital_filter.c util/mempools.c util/worker.c util/crc.c util/buffer.c
  timeout.c conf_general.c confgenerator.c driver/timer.c driver/spi_bb.c events.c hwconf/hw.c hwconf/drv8301.c hwconf/shutdown.c
  encoder/enc_abi.c encoder/enc_ad2s1205.c encoder/enc_amt22.c encoder/enc_as504x.c encoder/enc_as5x47u.c
  encoder/enc_bissc.c encoder/enc_ma782.c encoder/enc_mt6816.c encoder/enc_mt6835.c encoder/encoder.c
  encoder/encoder_cfg.c encoder/enc_pwm.c encoder/enc_sincos.c encoder/enc_tle5012.c encoder/enc_ts5700n8501.c
  ChibiOS_3.0.5/ext/stdperiph_stm32f4/src/stm32f4xx_{tim,adc,dma,rcc,iwdg,exti,syscfg,flash}.c)
if [ "${1:-all}" != rig ]; then
  build vesc hwconf/trampa/vesc6 hw_60_core.c hw_60_mk6.h
  build vesc_edu hwconf/trampa/vesc_edu hw_edu_core.c hw_edu.h
fi
[ -f "$HERE/rig.c" ] && gcc -O2 -g -fPIC -shared -I"$C/bench" -o "$OUT/librig.so" -I"$HERE" "$HERE/rig.c" -lm -ldl
ls -l "$OUT"/*.so
