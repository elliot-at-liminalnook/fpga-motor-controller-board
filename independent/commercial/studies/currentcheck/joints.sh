#!/usr/bin/env bash
# joints.sh [heavy|arm ...]   the falling joints of CURRENTCHECK.md in short slices, AT_ONCE at a time (default 3), from any folder. A slice already done is kept.
cd "$(dirname "$0")/../../../.." || exit 2; export RTIMEOUT=${RTIMEOUT:-300}; M=independent.commercial.studies.currentcheck.joint
for k in ${*:-heavy arm}; do n=48; seq 0 $((n-1)) | xargs -P "${AT_ONCE:-3}" -I{} independent/commercial/bin/light python3 -B -m $M "$k" {}/$n || exit 1; done
independent/commercial/bin/light python3 -B -m $M table
