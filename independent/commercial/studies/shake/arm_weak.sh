#!/usr/bin/env bash
# arm_weak.sh   weak wrong output on the arm, in short slices, AT_ONCE at a time (default 3), from any folder. A slice already done is kept
cd "$(dirname "$0")/../../../.." || exit 2; export RTIMEOUT=${RTIMEOUT:-600}; M=independent.commercial.studies.shake.arm_weak; n=30
independent/commercial/bin/light python3 -B -m $M build || exit 1
seq 0 $((n-1)) | xargs -P "${AT_ONCE:-3}" -I{} independent/commercial/bin/light python3 -B -m $M {}/$n || exit 1
independent/commercial/bin/light python3 -B -m $M table $n
