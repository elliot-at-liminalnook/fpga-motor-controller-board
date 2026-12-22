#!/usr/bin/env bash
# Recounts WATCHER.md's lost-message rows. Short single-thread jobs, AT at a time; a finished slice is not run again. SPDX-License-Identifier: MIT
cd "$(dirname "$0")/../../../.."; O=independent/commercial/build/falsestop/recount; mkdir -p $O
ARM="arm=1 track=.08,.10,.12 fast=1.2,2,2.5 over=9,11,11 cross=.017,.018,.021 amps=30"; HEAVY="arm=0 track=.10 fast=1.5 over=10 cross=.020 amps=22"; ALL="hours=1 silent_n=3 snap_ms=1.12 back_ms=1.54 hist=0"
row() { for i in $(seq "$2" 25 $(($2 + $3 - 1))); do f=$O/$1.$i.jsonl; [ -s "$f" ] || echo "$f $ALL unit0=$i units=25 ${*:4}"; done; }
{ case $1 in
sweep) for a in 0 1; do for l in .01 .0001; do row "arm_loss${l}_age$a" 3000 200 $ARM stream=14 loss=$l own_age=$a; row "heavy_loss${l}_age$a" 3000 100 $HEAVY stream=14 loss=$l own_age=$a; done
   row "arm_calmer_loss.01_age$a" 3000 200 $ARM stream=14 loss=.01 calm=.04 settle=.1 own_age=$a; done;;
esac; } | xargs -P "${AT:-3}" -L1 bash -c 'f=$1; shift; RTIMEOUT=300 independent/commercial/bin/light independent/commercial/build/falsestop/life "$@" > "$f.tmp" && mv "$f.tmp" "$f"' go
