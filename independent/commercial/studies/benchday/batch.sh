#!/usr/bin/env bash
# Many machines, four at a time, in parts of twelve; each part waits in the queue for big jobs. SPDX-License-Identifier: MIT
# usage, from the repository root: batch.sh STREAM LIST. LIST: "number kind" a line, already drawn by hidden.py. Only the number goes to the kit. Machines that are finished are kept.
set -u; S=$1; M=independent.commercial.studies.benchday.record; export S M; T=$(mktemp -d); grep -v '^#' "$2" | cut -d' ' -f1 | split -l 12 - "$T/part"
for p in "$T"/part*; do QTHREADS=1 QTIMEOUT=900 independent/commercial/bin/heavy xargs -a "$p" -P 4 -I{} bash -c 'python3 -B -m $M steps "$S" {} && python3 -B -m $M readings "$S" {}'; done; rm -r "$T"
