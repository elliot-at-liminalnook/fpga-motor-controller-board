#!/usr/bin/env bash
# Stage D (after runall.sh): gear-law variants. Sequential LIGHT jobs.
cd "$(dirname "$0")/../../../../.."
R="env RTIMEOUT=240 revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.manip2.score2 --n 128"
for v in pp_tilt_gl lead_tilt_gl; do for k in 6 7 8 9; do
  $R --seed 2 --variants $v --fams $k --tag dev128_s2 || echo "FAIL $v $k"; done; done
$R --seed 2 --tag dev128_s2 --merge
for v in pp_tilt_gl_det pp_tilt_gl_pos; do
  $R --seed 4 --variants $v --fams 7b --tag dev128_s4_f7b || echo "FAIL $v 7b"; done
for k in 6 7 8 9; do
  $R --pop transfer --seed 160 --variants pp_tilt_gl --fams $k --tag transfer160 || echo "FAIL pp_tilt_gl $k"; done
$R --pop transfer --seed 160 --tag transfer160 --merge
$R --pop transfer --seed 160 --variants pp_tilt_gl_pos --fams 7b --tag transfer160 || echo "FAIL 7b"
