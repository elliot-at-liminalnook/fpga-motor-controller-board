#!/usr/bin/env bash
# Everything again, in parts of about a minute, through the queues. From the repository root, after fetch.sh and `emulate prepare`. SPDX-License-Identifier: MIT
#   run_all.sh program      compile, emulator, one wrong bit, search, proof       run_all.sh joint      the virtual joint, both boards
set -euo pipefail
B=independent/commercial/bin; M=independent.commercial.studies.boardfirmware; R=$PWD/independent/commercial/data/raw/boardfirmware/root/usr/lib; PARTS=8
if [ "$1" = emulator ]; then
  for n in healthy 'planned stop' 'drive program stops' 'motor angle jumps' answers 'one register at a time' padding full 'half words' words orders anything 'random pieces' hang blank dirty; do python3 -B -m $M.emulate part "$n"; done; python3 -B -m $M.emulate
elif [ "$1" = program ]; then
  RTIMEOUT=300 $B/light "$0" emulator; RTIMEOUT=300 $B/light python3 -B -m $M.flips; RTIMEOUT=300 $B/light python3 -B -m $M.search
  export LD_LIBRARY_PATH=$R PYTHONPATH=$(ls -d "$R"/python3*/site-packages); $B/light python3 -B -m $M.prove
  for k in $(seq 0 $((PARTS - 1))); do RTIMEOUT=300 $B/light python3 -B -m $M.prove mutants $k $PARTS; done; $B/light python3 -B -m $M.prove gather; $B/light python3 -B -m $M.unnoticed
else
  for u in 0 1 2; do RTIMEOUT=300 $B/light python3 -B -m $M.injoint piece development $u; done; for t in .65 .75 .85; do RTIMEOUT=300 $B/light python3 -B -m $M.injoint leg $t; done
  for u in 0 1 2 3 4 5 6; do RTIMEOUT=300 $B/light python3 -B -m $M.injoint piece confirmation $u; done; $B/light python3 -B -m $M.injoint gather
fi
