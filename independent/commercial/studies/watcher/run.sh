#!/usr/bin/env bash
# Everything behind WATCHER.md. Pieces: limits, real, reve, long, repair, short, all. AT_ONCE sets how many slices run side by side. SPDX-License-Identifier: MIT
# The choice of limits waits for a bin/heavy slot; everything else is short bin/light slices. `hours ... first_count` repeats the first, wrong way of counting.
set -e; cd "$(dirname "$0")/../../../.."; W=independent/commercial/studies/watcher; s() { "$W"/slices.sh "${AT_ONCE:-3}" "$@"; }
go() { QTIMEOUT=${QTIMEOUT:-5400} RTIMEOUT=900 independent/commercial/bin/heavy bash -c 'set -e; W=$1; shift; for x in "$@"; do "$W"/slices.sh 4 $x; done' go $W "$@"; }        # each argument: slices, part, its arguments
case ${1:-all} in
  limits) go '1 dev' '10 hours selection arm 250 40 1 5' '4 hours selection heavy 250 40 1 5' ;;
  real) s 1 match; s 1 quiet moteus 8; s 18 faults moteus heavy 250 4; s 36 faults moteus arm 250 2; s 18 faults moteus heavy 500 3; s 18 ways heavy; s 24 brakes moteus ;;
  reve) s 24 faults reve heavy 250 2; s 24 brakes reve 1; s 40 faults reve arm 250 1 ;;
  long) for w in published fixed; do s 50 hours confirmation arm 250 1000 1 1 5000 $w; s 30 hours confirmation heavy 250 1000 1 1 5000 $w; done; s 25 hours confirmation arm 500 300 1 1 7000; s 40 pauses arm 200; s 6 pauses heavy 60 ;;
  repair) s 24 wire heavy 4; s 24 wire arm 1; s 24 dies 3; s 24 fixcheck heavy 3; s 24 fixcheck arm 1 ;;
  short) s 48 sweep arm 60; s 24 sweep heavy 40; MODULE=order $W/slices.sh 3 12 rail; MODULE=order $W/slices.sh 1 1 short neighbour timers ;;
  all) for p in limits real reve long repair short; do "$0" $p; done ;;
esac
[ "$1" ] || independent/commercial/bin/light python3 -B -m independent.commercial.studies.watcher.tables
