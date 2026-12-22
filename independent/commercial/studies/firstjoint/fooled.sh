#!/usr/bin/env bash
# Can the verdict be fooled? AT_ONCE workers side by side (default 3), each under a minute at a time. fooled.sh [STREAM]: another set of random boards, printed only
cd "$(dirname "$0")/../.." || exit 2; s=${1:-2027}
one() { for _ in $(seq 60); do bin/light python3 -B -m studies.firstjoint.fooled work "$s"; r=$?; [ $r = 3 ] || return $r; done; }
for _ in $(seq "${AT_ONCE:-3}"); do one & done; wait
bin/light python3 -B -m studies.firstjoint.fooled table "$s"
