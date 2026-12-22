#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Patched moteus control code (oversampling), the sensor front end, and the task law around both, into build/quietfw/. About 40 s.
# Needs adapters/moteus/build.sh, adapters/reve/build.py and studies/tasks/build.sh to have run.
set -euo pipefail
C="$(cd "$(dirname "$0")/../.." && pwd)"; O="$C/build/quietfw"; V="$C/vendor/moteus"; M="$C/vendor/mjlib"; mkdir -p "$O"
BOOST="${BOOST_INCLUDE:-/home/elliot/.local/opt/arch-build/usr/include}"
"$C/bin/light" python3 -B "$C/studies/quietfw/patch_fw.py"
# same flags as adapters/moteus/build.sh; the patched copies come first in the search path
F=(-std=c++20 -O2 -fPIC -fvisibility=hidden -fpermissive -w -fno-access-control -ffp-contract=off -DTARGET_STM32G4 -DSTM32G474xx
   '-DADC_CR_ADSTP=(1u<<4)'   # missing from our PC stand-in for the chip header; bit 4, RM0440 ADC_CR
   -I "$O/src" -I "$C/adapters/moteus/shim" -I "$C/bench" -I "$V" -I "$V/fw" -I "$M" -isystem "$BOOST")
L=(); for f in "$C"/build/moteus/obj/*.o; do case "$(basename "$f")" in adapter*|moteus_adapter*) ;; *) L+=("$f");; esac; done
for v in c1:2 n1:1; do o="$O/adapter_${v%:*}.o"
  "$C/bin/light" g++ "${F[@]}" -DMOTEUS_FAMILY="${v#*:}" -c "$O/src/adapter.cc" -o "$o"
  g++ -shared -Wl,--no-undefined -Wl,--version-script="$C/build/moteus/export.map" -o "$O/moteus_${v%:*}.so" "$o" "${L[@]}" -lfmt; done
G="-std=c++17 -O2 -ffp-contract=off -Wall -Wextra -Wno-misleading-indentation -shared -fPIC"
for p in c1:"$O/moteus_c1.so" n1:"$O/moteus_n1.so" reve:"$C/build/reve/reve_small.so"; do n=${p%%:*}
  g++ $G -DINNER="\"${p#*:}\"" "$C/studies/quietfw/front.cpp" -o "$O/front_$n.so" -ldl
  g++ $G -DINNER="\"$O/front_$n.so\"" "$C/studies/tasks/wrap.cpp" -o "$O/task_$n.so" -ldl
  # the same with studies/quiethw's force law (direct force term) and resistor option, for equal.py; needs studies/quiethw/build.py
  if [ -f "$C/build/quiethw/wrap.cpp" ]; then g++ $G -I "$C/build/quiethw" -DINNER="\"$O/front_$n.so\"" "$C/build/quiethw/wrap.cpp" -o "$O/law_$n.so" -ldl; fi; done; ls "$O"
