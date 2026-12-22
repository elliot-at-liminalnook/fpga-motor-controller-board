#!/usr/bin/env bash
# What a working arm asks of its windings, minute by minute, and f's card rules on the same hours. SPDX-License-Identifier: MIT      usage: duty.sh STREAM FIRST MACHINES HOURS KIND
# KIND: arm (GUARD's arm, 8:1), pack (the package's motors, 14:1) or heavy. Streams: arm 31 development, 33 and 34 confirmation; pack 41 development, 43 confirmation. One file per 5 machines, a finished one is not run again.
cd "$(dirname "$0")/../../../.."; B=independent/commercial/build/falsestop; K=${5:-arm}; export ENVDIR=$B/env$1$K RTIMEOUT=300; mkdir -p $ENVDIR
seq "$2" 5 $(($2 + $3 - 1)) | while read -r i; do [ -s "$ENVDIR/card.$i.jsonl" ] || echo $i; done | xargs -P "${AT:-1}" -I{} bash -c "independent/commercial/bin/light $B/duty_${K/pack/arm} arm=$([ $K = heavy ] && echo 0 || echo 1) pack=$([ $K = pack ] && echo 1 || echo 0) stream=$1 unit0={} units=5 hours=$4 only=$([ $K = pack ] && echo 0 || echo 36) env=1 > $ENVDIR/card.{}.tmp && mv $ENVDIR/card.{}.tmp $ENVDIR/card.{}.jsonl"
