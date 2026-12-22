#!/usr/bin/env bash
# All emulator measurements -> studies/telemetry/results/rates.jsonl (about 4 minutes, one thread each)
set -euo pipefail
B="$(cd "$(dirname "$0")/../../.." && pwd)"; P="$B/build/telemetry/target/release/telemetry_probe"; T="$B/build/telemetry/rates"; mkdir -p "$T"
if [ "${1:-}" = inner ]; then
  for b in c1 n1 x1; do for m in poll stream uart; do echo "$b $m"; done; done | xargs -P 4 -L1 bash -c '"'"$P"'" "'"$B"'/build/firmware/moteus.elf" $0 $1 > "'"$T"'/$0-$1.jsonl"'
  cat "$T"/*.jsonl > "$B/studies/telemetry/results/rates.jsonl"; exit 0
fi
exec "$B/bin/heavy" "$0" inner
