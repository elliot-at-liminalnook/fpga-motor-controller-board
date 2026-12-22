#!/usr/bin/env bash
# Development build: compile only the changed files and link them with the objects of the finished stock build.
# One thread, under a minute. `quick.sh stock` links the stock objects only, to check this recipe.
# `quick.sh fivems` builds our patch with its first limit for a silent main loop, 5 ms: listing all settings stops a healthy motor.
# `quick.sh first-layout` links the changed files with the vendor's linker script, as our first patch did: it loses settings.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/../.." && pwd)"; cd "$HERE"
O=$(for d in build/bazel/*/DO_NOT_BUILD_HERE; do if [ "$(cat "$d")" = "$HERE/vendor/moteus" ]; then dirname "$d"; fi; done)
X="$HERE/$O/external"; BIN="$HERE/$O/execroot/com_github_mjbots_moteus/bazel-out/stm32g4-opt-ST-fa0d6b09e77b/bin"
Q="$HERE/build/watchdog/quick"; mkdir -p "$Q"; GCC="$X/com_arm_developer_gcc/bin/arm-none-eabi-g++"
sed "s,@EXTERNAL@,$X," studies/watchdog/flags.in > build/watchdog/flags   # flags.in: the compiler flags of the vendor's BUILD files
cp "$BIN"/fw/_objs/moteus.elf/*.o "$Q"/; chmod u+w "$Q"/*.o
[ -e "$BIN/fw/_objs/moteus.elf/fw" ] && find "$BIN/fw/_objs/moteus.elf/fw" -name '*.o' -exec cp {} "$Q"/ \; ; chmod u+w "$Q"/*.o
if [ "${1:-}" != stock ]; then
  cd build/watchdog/moteus; H=fw/ext_watchdog.h
  if [ "${1:-}" = fivems ]; then cp $H ../ext_watchdog.keep; trap 'cp "$HERE/build/watchdog/ext_watchdog.keep" "$HERE/build/watchdog/moteus/fw/ext_watchdog.h"' EXIT
    [ "$(grep -c 'kMainFaultS = 0.030f' $H)" = 1 ]; sed -i 's/kMainFaultS = 0.030f/kMainFaultS = 0.005f/' $H; fi
  for f in moteus bldc_servo board_debug moteus_hw error; do "$HERE/bin/light" "$GCC" @../flags -Wno-error -w -DNDEBUG -gdwarf-4 -ffunction-sections -fdata-sections -frandom-seed=$f -c fw/$f.cc -o "$Q/$f.o"; done
  cd "$HERE"
fi
LD=build/watchdog/moteus/fw/stm32g474.ld; case "${1:-}" in ''|fivems) ;; *) LD=vendor/moteus/fw/stm32g474.ld;; esac
M="$BIN/external/com_github_ARMmbed_mbed-g4"
W=(); for s in main _malloc_r _free_r _realloc_r _memalign_r _calloc_r exit atexit; do W+=("-Wl,--wrap,$s"); done
"$HERE/bin/light" "$GCC" -mthumb -mfloat-abi=softfp -mcpu=cortex-m4 -mfpu=fpv4-sp-d16 -Wl,--gc-sections "-L$BIN" -T "$LD" \
  -Wl,--undefined=__wrap__free_r "${W[@]}" -o "$Q/${1:-watchdog}.elf" "$Q"/*.o -Wl,--start-group "$BIN"/fw/libgit_info.a "$BIN"/fw/libcommon.a "$M/libmbed.a" \
  $(find "$BIN/external/com_github_mjbots_mjlib" -name '*.a') -lstdc++ -lsupc++ -lm -lc -lgcc -lnosys -Wl,--end-group
"$X/com_arm_developer_gcc/bin/arm-none-eabi-size" "$Q/${1:-watchdog}.elf"
