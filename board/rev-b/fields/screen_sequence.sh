#!/usr/bin/env bash
# Historical comparison. Use the pre-change board with 15 Ω on each path
# and the matching implementation. First rebuild metal.zip and run
# loop_sequence.sh. Source geometry_env.sh before either sequence.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 12 python3 -B -u fields/loops.py gate_trial --legs AU --gates --gate-caps GS
nice -n 12 python3 -B -u fields/loops.py gate_height --legs AU --gates --gate-caps GS --height 1.65 --radius .34 --bulk-height 7.
nice -n 12 python3 -B -u fields/induction.py gate_eddy --legs AU --gate-caps GS --steps 16 36 56
nice -n 12 python3 -B -u fields/induction.py gate_tall --legs AU --gate-caps GS --steps 16 36 56 --height 1.65 --radius .34 --bulk-height 7.
nice -n 12 python3 -B -u fields/tests_device.py -v
nice -n 12 python3 -B -u fields/device_checks.py
nice -n 12 python3 -B -u fields/tests_edge.py -v
for study in pilot screening dampers shortlist capacitors resistors options
do
    nice -n 12 python3 -B -u fields/edge_sweep.py "$study"
done
nice -n 12 python3 -B -u fields/screen_results.py
