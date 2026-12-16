#!/usr/bin/env bash
# Sequential LIGHT jobs (one design x one family each, single thread). manip2.
cd "$(dirname "$0")/../../../../.."
R="env RTIMEOUT=240 revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.manip2.score2 --n 128"
stage=${1:-A}
if [ "$stage" = A ]; then
  for v in ref lead_tilt pp_tilt pp_spring pp_dither20k pp_nodither; do for k in 6 7 8 9; do
    $R --seed 2 --variants $v --fams $k --tag dev128_s2 || echo "FAIL $v $k"; done; done
  $R --seed 2 --tag dev128_s2 --merge
fi
if [ "$stage" = B ]; then
  for v in ref ref_fixed pp_tilt pp_tilt_det pp_tilt_pos lead_tilt_det; do
    $R --seed 4 --variants $v --fams 7b --tag dev128_s4_f7b || echo "FAIL $v 7b"; done
fi
if [ "$stage" = C ]; then
  for v in ref pp_tilt; do for k in 6 7 8 9; do
    $R --pop transfer --seed 160 --variants $v --fams $k --tag transfer160 || echo "FAIL $v $k"; done; done
  $R --pop transfer --seed 160 --tag transfer160 --merge
  for v in ref ref_fixed pp_tilt_pos; do
    $R --pop transfer --seed 160 --variants $v --fams 7b --tag transfer160 || echo "FAIL $v 7b"; done
fi
