#!/usr/bin/env bash
# One machine after the other, each cut into two short light jobs. SPDX-License-Identifier: MIT
# usage, from the repository root: lane.sh STREAM LIST. LIST: "number kind" a line, already drawn by hidden.py. Only the number goes to the kit. At most two lanes at once.
set -u; S=$1; L="env RTIMEOUT=${RTIMEOUT:-300} independent/commercial/bin/light"; M=independent.commercial.studies.benchday.record
grep -v '^#' "$2" | while read -r n _; do [ -e "independent/commercial/build/benchday/$S/$n/taken.steps" ] || { $L python3 -B -m $M steps "$S" "$n" && $L python3 -B -m $M readings "$S" "$n"; } < /dev/null; done
