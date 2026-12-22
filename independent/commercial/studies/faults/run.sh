#!/usr/bin/env bash
# Every result file of this study, in pieces of one to three minutes on one thread. SPDX-License-Identifier: MIT
#   studies/faults/run.sh [PIECES AT ONCE, default 3]      from independent/commercial
# host.json is separate: bin/light python3 -B -m studies.faults.host JOINT
set -u; cd "$(dirname "$0")/../.." || exit 2; export RTIMEOUT=900
bin/light python3 -B -m studies.faults.limits >/dev/null || exit 1
{ for j in heavy arm finger; do
    for p in stack units quiet order alone react steer sink ones cut bus; do echo "defend $p $j"; done
    for s in development selection confirmation heavier harder replies; do echo "nuisance $s $j"; done
    for c in 'moteus stock' 'moteus set up' 'VESC set up' 'ODrive 0.5.6 set up' 'Revision E loop'; do echo "matrix $j '$c'"; done
  done; } | xargs -d '\n' -P "${1:-3}" -I{} bash -c 'bin/light python3 -B -m studies.faults.{} >build/faults/last.$$ 2>&1 && echo "ok   {} ${SECONDS}s" || { echo "FAIL {}"; tail -3 build/faults/last.$$; }; rm -f build/faults/last.$$'
bin/light python3 -B -m studies.faults.defend needed
