#!/usr/bin/env bash
# Whole study from raw files to report tables; each step was run on its own, the whole file not yet. SPDX-License-Identifier: MIT
# The stored hashes in frozen/ stay: a re-run must give the same predictions or it stops.
set -eu; cd "$(dirname "$0")/../../../.."; export RTIMEOUT=600; L="independent/commercial/bin/light python3 -B -m independent.commercial.studies.reality"; W="2024-10-01-11-29-55 2024-11-03-08-17-23 2024-11-14-11-17-02 2024-11-18-13-48-19 2024-12-09-11-53-11"
independent/commercial/studies/reality/fetch.sh; $L.raw ur5; for m in $W; do $L.raw anymal $m; done
$L.study freeze arm; $L.study freeze heat; for m in $W; do $L.study freeze walk $m; done; for m in ${W#* * }; do $L.study freeze moved $m; done
$L.study score; $L.jumps > /dev/null; $L.report | tee independent/commercial/studies/reality/report.txt
# Added after an outside review: rivals, drive law, heat gaps. About 6 minutes. Not blind.
for k in 0 1 2 3 4; do $L.rivals walk $k; done; $L.rivals heat; $L.rivals arm; $L.rivals save
