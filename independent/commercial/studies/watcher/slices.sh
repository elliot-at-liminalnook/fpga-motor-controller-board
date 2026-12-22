#!/usr/bin/env bash
# slices.sh AT_ONCE N PART-WITH-ARGUMENTS   runs one study part as N single-thread slices, AT_ONCE at a time, from any folder. Give a part
# enough slices that each ends inside bin/light's 120 s; a slice that did not finish is run by calling this again. Counts of hours go through bin/heavy (run.sh)
cd "$(dirname "$0")/../../../.." || exit 2; k=$1; n=$2; shift 2; export RTIMEOUT=${RTIMEOUT:-120}
seq 0 $((n-1)) | xargs -P "$k" -I{} env PART={}/"$n" independent/commercial/bin/light python3 -B -m independent.commercial.studies.watcher."${MODULE:-study}" "$@"
