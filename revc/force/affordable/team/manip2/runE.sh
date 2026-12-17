#!/usr/bin/env bash
cd "$(dirname "$0")/../../../../.."
R="env RTIMEOUT=240 revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.manip2.score2 --n 128"
for v in ref_pos ref_fixed_pos pp_gl_notilt_pos; do
  $R --seed 4 --variants $v --fams 7b --tag dev128_s4_f7b || echo "FAIL $v"
  $R --pop transfer --seed 160 --variants $v --fams 7b --tag transfer160 || echo "FAIL $v"; done
