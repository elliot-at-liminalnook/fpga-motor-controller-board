#!/usr/bin/env bash
# Runs behind GUARD.md, as short single-thread jobs, four at a time (AT=2 for two). SPDX-License-Identifier: MIT
# usage: run.sh hours NAME STREAM KIND FIRST MACHINES HOURS_EACH FASTER PER_JOB [key=value ...] | faults NAME KIND MACHINES SLICES [STREAM] | all
set -e; cd "$(dirname "$0")/../../../.."; G=independent.commercial.studies.guard.study; L="independent/commercial/bin/light python3 -B -m $G"; AT=${AT:-4}; export RTIMEOUT=${RTIMEOUT:-300}
case $1 in
 hours) name=$2 stream=$3 kind=$4 first=$5 m=$6 each=$7 f=$8 per=$9; shift 9; seq "$first" "$per" $((first + m - 1)) | xargs -P "$AT" -I{} $L hours "$name" "$stream" "$kind" {} "$per" "$each" "$f" "$@"; $L join "$name";;
 faults) seq 0 $(($5 - 1)) | xargs -P "$AT" -I{} $L faults "$2" "$3" "$4" {} "$5" ${6:-confirmation}; $L joinfaults "$2";;
esac
