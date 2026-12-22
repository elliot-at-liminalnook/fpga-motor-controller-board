#!/usr/bin/env bash
# check.sh   the runs of check.py, AT_ONCE slices at a time (default 3), from any folder
cd "$(dirname "$0")/../../../.." || exit 2; export RTIMEOUT=${RTIMEOUT:-300}; L=independent/commercial/bin/light; M=independent.commercial.studies.faultwire.check
for k in heavy arm; do seq 0 5 | xargs -P "${AT_ONCE:-3}" -I{} $L python3 -B -m $M "$k" {}/6 || exit 1; done
$L python3 -B -m $M table
