#!/usr/bin/env bash
# Many machines, four at a time, in parts of twelve; each part waits in the queue for big jobs. SPDX-License-Identifier: MIT
# usage: batch.sh STREAM LIST   from the repository root. LIST: one machine a line, "number kind". Machines that are finished are kept.
set -u; S=$1; M=independent.commercial.studies.benchday.record; export S M; T=$(mktemp -d); grep -v '^#' "$2" | split -l 12 - "$T/part"
for p in "$T"/part*; do QTHREADS=1 QTIMEOUT=900 independent/commercial/bin/heavy xargs -a "$p" -d '\n' -P 4 -I{} bash -c 'l="{}"; u=${l%% *}; python3 -B -m $M steps "$S" "$u" "${l#* }" && python3 -B -m $M readings "$S" "$u"'; done; rm -r "$T"
