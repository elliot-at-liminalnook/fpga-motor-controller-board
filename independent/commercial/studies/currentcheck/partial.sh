#!/usr/bin/env bash
# partial.sh   the partial voltages of CURRENTCHECK.md in short slices, AT_ONCE at a time (default 3), from any folder
cd "$(dirname "$0")/../../../.." || exit 2; export RTIMEOUT=${RTIMEOUT:-600}; M=independent.commercial.studies.currentcheck.partial; n=18
seq 0 $((n-1)) | xargs -P "${AT_ONCE:-3}" -I{} independent/commercial/bin/light python3 -B -m $M {}/$n || exit 1
independent/commercial/bin/light python3 -B -m $M table $n
