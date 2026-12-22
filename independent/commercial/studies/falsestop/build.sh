#!/usr/bin/env bash
# Builds everything for FALSESTOP.md into build/falsestop. SPDX-License-Identifier: MIT
set -e; cd "$(dirname "$0")"; B=../../build/falsestop; mkdir -p $B; T=$(mktemp -d -p $B); trap 'rm -rf $T' EXIT
gcc -std=c99 -O2 -Wall -Wextra -Werror -c snap/watcher/watcher.c -o $T/w.o
g++ -std=c++17 -O3 -march=native -ffast-math -fno-finite-math-only -I. life.cpp $T/w.o -o $T/life; mv $T/life $B/life
g++ -std=c++17 -O3 -march=native -ffast-math -fno-finite-math-only snap/watcher/life.cpp $T/w.o -o $T/life0; mv $T/life0 $B/life_original
for f in snap/guard/guard snap/guard/drivecheck snap/guard/snap/watcher; do gcc -std=c99 -O3 -march=native -flto -c $f.c -o $T/$(basename $f).fast.o; done
for k in arm:3 heavy:1; do g++ -std=c++17 -DJOINTS=${k#*:} -O3 -march=native -flto=1 -ffast-math -fno-finite-math-only -I. duty.cpp $T/*.fast.o -lm -o $T/d; mv $T/d $B/duty_${k%:*}; done
gcc -std=c11 -O3 -march=native -Wall -Wextra -Werror -Wno-misleading-indentation -I. winding.c snap/guard/drivecheck.c -lm -o $T/w; mv $T/w $B/winding
gcc -std=gnu11 -O2 -Wall -Wextra -I. onebad.c snap/guard/drivecheck.c -lm -o $T/o; mv $T/o $B/onebad
