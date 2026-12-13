#!/usr/bin/env bash
# Repeat fixture routing using the exact same synthesis and constraints.
set -eu
here=$(cd "$(dirname "$0")" && pwd)
base="${OUT:-$here/../board/rev-b/out/logic}/wide-placement"
axis=1
variant=--wide
if [[ "${1:-}" == --precision ]];then
  base="${OUT:?point OUT at the paired placement}"
  axis=0
  variant=--precision
fi
cd "$base"
python3 -B "$here/fit.py" "pair$axis.json" >"seed$axis.cst"
for seed in 1 3 4 5; do
  dir="seed$seed"
  mkdir -p "$dir"
  if ! "$HOME/.local/opt/fpga-tools/nextpnr-install/bin/nextpnr-himbaechel" \
    --vopt cst="seed$axis.cst" --json "pair$axis.json" --device GW5A-LV25MG121NC1/I0 \
    --vopt family=GW5A-25A --freq 43.2 --seed "$seed" \
    --report "$dir/timing$axis.json" --log "$dir/route$axis.log" --write "$dir/placed$axis.json" -q; then
    echo "seed $seed routing failed"
    continue
  fi
  if python3 -B "$here/timing.py" "$dir" "$variant" >"$dir/checked.json";then
    echo "seed $seed passed"
  else
    echo "seed $seed rejected"
  fi
done
