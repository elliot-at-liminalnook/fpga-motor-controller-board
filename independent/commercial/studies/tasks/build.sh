#!/usr/bin/env bash
# Build the removal simulator and one wrapped adapter per drive into build/tasks.
set -euo pipefail
cd "$(dirname "$0")/../.."; O=build/tasks; mkdir -p $O
F="-std=c++17 -O2 -ffp-contract=off -Wall -Wextra -Wno-misleading-indentation -shared -fPIC"
g++ $F studies/tasks/sim.cpp -o $O/.sim.$$ && mv $O/.sim.$$ $O/sim.so
for p in reve_small:reve/reve_small reve_heavy:reve/reve_heavy moteus:moteus/libmoteus moteus_n1:moteus/libmoteus_n1 moteus_x1:moteus/libmoteus_x1 vesc:vesc/libvesc odrive:odrive/libodrive56 smoke:bench/smoke; do
  so="$PWD/build/${p#*:}.so"; [ -f "$so" ] || { echo "missing $so" >&2; continue; }
  g++ $F -DINNER="\"$so\"" studies/tasks/wrap.cpp -o $O/.w.$$ -ldl && mv $O/.w.$$ $O/task_${p%%:*}.so
done; ls $O
