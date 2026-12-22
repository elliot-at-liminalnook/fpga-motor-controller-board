#!/usr/bin/env bash
# One machine after the other, each cut into two short light jobs. SPDX-License-Identifier: MIT
# usage: lane.sh STREAM FIRST KIND [KIND ...]   from the repository root. At most two lanes at once.
set -u; S=$1; U=$2; shift 2; L="env RTIMEOUT=${RTIMEOUT:-300} independent/commercial/bin/light"; M=independent.commercial.studies.benchday.record
for k in "$@"; do $L python3 -B -m $M steps "$S" "$U" "$k" && $L python3 -B -m $M readings "$S" "$U"; U=$((U + 1)); done
