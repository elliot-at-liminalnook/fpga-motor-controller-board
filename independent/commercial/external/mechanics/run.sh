#!/usr/bin/env bash
# Rebuild every number: fetch, analyse, compare, test. About 40 s after the download.
set -euo pipefail
cd "$(dirname "$0")"; L=../../bin/light
[ "${1:-}" = fetch ] && ./fetch.sh
for s in dxl ergocub bam_table compare; do $L python3 $s.py; done
$L python3 -m unittest test_mechanics
