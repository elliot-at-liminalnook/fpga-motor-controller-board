#!/usr/bin/env bash
# Error rates of the verdict. AT_ONCE workers side by side (default 3), each under a minute at a time.
cd "$(dirname "$0")/../.." || exit 2
one() { for _ in $(seq 60); do bin/light python3 -B -m studies.firstjoint.rates work; r=$?; [ $r = 3 ] || return $r; done; }
for _ in $(seq "${AT_ONCE:-3}"); do one & done; wait
bin/light python3 -B -m studies.firstjoint.rates
