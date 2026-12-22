#!/usr/bin/env bash
# joints.sh [heavy|arm ...]   the joint part of FAULTWIRE.md in short slices, AT_ONCE at a time (default 3), from any folder. A slice already done is kept.
cd "$(dirname "$0")/../../../.." || exit 2; export RTIMEOUT=${RTIMEOUT:-300}
for k in ${*:-heavy arm heavy-reset arm-reset}; do n=48; [[ $k = *-reset ]] && n=12; seq 0 $((n-1)) | xargs -P "${AT_ONCE:-3}" -I{} independent/commercial/bin/light python3 -B -m independent.commercial.studies.faultwire.joint "$k" {}/$n || exit 1; done
independent/commercial/bin/light python3 -B -m independent.commercial.studies.faultwire.joint table
