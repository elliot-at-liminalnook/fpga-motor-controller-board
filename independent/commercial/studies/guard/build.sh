#!/usr/bin/env bash
# Builds count_arm, count_heavy, arm and libguard.so into build/guard. SPDX-License-Identifier: MIT
set -e; cd "$(dirname "$0")"; B=../../build/guard; mkdir -p $B; T=$(mktemp -d -p $B)
for f in guard drivecheck snap/watcher; do gcc -std=c99 -O2 -Wall -Wextra -Werror -fPIC -c $f.c -o $T/$(basename $f).o; gcc -std=c99 -O3 -march=native -flto -c $f.c -o $T/$(basename $f).fast.o; done
for k in arm:3 heavy:1; do C="g++ -std=c++17 -DJOINTS=${k#*:} -O3 -march=native -flto=1 -ffast-math -fno-finite-math-only -Wno-coverage-mismatch -Wno-missing-profile count.cpp $T/*.fast.o -lm -o $T/c${k#*:}"
  $C -fprofile-generate -fprofile-dir=$T; $T/c${k#*:} hours=.05 faster=20 arm=$((${k#*:} == 3)) >/dev/null; $C -fprofile-use -fprofile-dir=$T; mv $T/c${k#*:} $B/count_${k%:*}; done
g++ -std=c++17 -O2 -ffp-contract=off -Wno-stringop-overflow arm.cpp $T/{guard,drivecheck,watcher}.o -o $T/arm -ldl; mv $T/arm $B/arm
gcc -shared $T/{guard,drivecheck,watcher}.o -o $T/lib.so -lm; mv $T/lib.so $B/libguard.so; rm -rf $T
