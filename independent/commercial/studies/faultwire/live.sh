#!/usr/bin/env bash
# live.sh [heavy|arm ...]   the runs of live.py in short slices, AT_ONCE at a time (default 3), from any folder. A slice already done is kept.
cd "$(dirname "$0")/../../../.." || exit 2; export RTIMEOUT=${RTIMEOUT:-300}; L=independent/commercial/bin/light; M=independent.commercial.studies.faultwire.live
$L python3 -B -m $M build || exit 1
for k in ${*:-heavy arm}; do seq 0 23 | xargs -P "${AT_ONCE:-3}" -I{} $L python3 -B -m $M "$k" {}/24 || exit 1; done
$L python3 -B -m $M table
