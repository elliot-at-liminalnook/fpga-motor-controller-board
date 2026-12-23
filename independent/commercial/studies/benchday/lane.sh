#!/usr/bin/env bash
# One machine after the other, each cut into two short light jobs. SPDX-License-Identifier: MIT
# usage: lane.sh STREAM FIRST KIND [KIND ...]     or     lane.sh STREAM LIST     from the repository root. LIST: "number kind" a line. At most two lanes at once.
set -u; S=$1; U=$2; shift 2; L="env RTIMEOUT=${RTIMEOUT:-300} independent/commercial/bin/light"; M=independent.commercial.studies.benchday.record
one() { $L python3 -B -m $M steps "$S" "$1" "$2" && $L python3 -B -m $M readings "$S" "$1"; }
if [ -f "$U" ]; then grep -v '^#' "$U" | while read -r n k; do [ -e "independent/commercial/build/benchday/$S/$n/taken.steps" ] || one "$n" "$k" < /dev/null; done; else for k in "$@"; do one "$U" "$k"; U=$((U + 1)); done; fi
