#!/usr/bin/env bash
# Repeat H fixture routing using the exact same synthesis and constraints.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
base="${OUT:-$here/../board/rev-b/out/logic}/wide-placement"
cd "$base"
for seed in 1 3 4 5; do
  dir="seed$seed"
  mkdir -p "$dir"
  if ! "$HOME/.local/opt/fpga-tools/nextpnr-install/bin/nextpnr-himbaechel" \
    --vopt cst=fixture.cst --json pair1.json --device GW5A-LV25MG121NC1/I0 \
    --vopt family=GW5A-25A --freq 43.2 --seed "$seed" \
    --report "$dir/timing1.json" --log "$dir/route1.log" --write "$dir/placed1.json" -q; then
    echo "seed $seed routing failed"
    continue
  fi
  if python3 -B "$here/timing.py" "$dir" --wide >"$dir/checked.json";then
    echo "seed $seed passed"
  else
    echo "seed $seed rejected"
  fi
done
