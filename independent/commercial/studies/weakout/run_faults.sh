#!/bin/sh
# Every fault run, AT_ONCE machines at a time (default 4), each about a minute on one thread. Finished machines are kept. SPDX-License-Identifier: MIT
cd "$(dirname "$0")/../../../.." || exit 1; B=independent/commercial/bin/light; M=independent.commercial.studies.weakout.joint; export RTIMEOUT=${RTIMEOUT:-300}
{ for k in $(seq 0 29); do echo 8:1 $((31000 + k)); echo 15:1 $((32000 + k)); done; for k in $(seq 0 17); do echo arm $((33000 + k)); done; for k in $(seq 0 11); do echo 8:1 $((31000 + k)) .024; done; } |
  xargs -P "${AT_ONCE:-4}" -L 1 $B python3 -B -m $M machine
