#!/usr/bin/env bash
# Run in board/rev-b after building the metal cache and sourcing geometry_env.sh.
# Never run two copies at once. Streams have substantial memory and CPU cost.
set -eu
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
nice -n 12 python3 -B -u fields/tests_magnetics.py
nice -n 12 python3 -B -u fields/tests_loops.py
nice -n 12 python3 -B -u fields/loops.py coarse --h .16 --pitch .25
nice -n 12 python3 -B -u fields/loops.py nominal
nice -n 12 python3 -B -u fields/loops.py fine --h .07 --pitch .10
nice -n 12 python3 -B -u fields/loops.py compact --h .10 --margin 5 --legs AU D1
nice -n 12 python3 -B -u fields/loops.py wide --h .10 --margin 18 --legs AU D1
nice -n 12 python3 -B -u fields/loops.py tight --legs AU D1 --height .48 --radius .82 --bulk-height 2.
nice -n 12 python3 -B -u fields/loops.py tall --legs AU D1 --height 1.65 --radius .34 --bulk-height 7.
nice -n 12 python3 -B -u fields/loops.py distant --h .10 --pitch .20 --margin 30 --legs AU D1
nice -n 12 python3 -B -u fields/loops.py finest --h .05 --pitch .0625 --legs AU D1
nice -n 12 python3 -B -u fields/loops.py g_trial --h .16 --pitch .25 --legs AU D1 --gates
nice -n 12 python3 -B -u fields/loops.py g_nominal --gates
nice -n 12 python3 -B -u fields/loops.py g_fine --legs AU D1 --gates --h .07 --pitch .1
nice -n 12 python3 -B -u fields/loops.py g_shift --legs AU D1 --gates --gate-position 1 --bypass CB
nice -n 12 python3 -B -u fields/loops.py g_tight --legs AU D1 --gates --height .48 --radius .82 --bulk-height 2.
nice -n 12 python3 -B -u fields/loops.py g_tall --legs AU D1 --gates --height 1.65 --radius .34 --bulk-height 7.
nice -n 12 python3 -B -u fields/link_caps.py
nice -n 12 python3 -B -u fields/loops.py border18 --h .10 --pitch .2 --margin 18 --legs AU D1
nice -n 12 python3 -B -u fields/loops.py border42 --h .10 --pitch .2 --margin 42 --legs AU D1
nice -n 12 python3 -B -u fields/loop_limits.py
nice -n 12 python3 -B -u fields/division.py
nice -n 12 python3 -B -u fields/loop_maps.py
nice -n 12 python3 -B -u fields/tests_shield.py -v
nice -n 12 python3 -B -u fields/induction.py eddy --legs AU D1
nice -n 12 python3 -B -u fields/induction.py eddy_medium --legs AU D1 --h .125 --pitch .2 --steps 12 24 40 56 68
nice -n 12 python3 -B -u fields/induction.py eddy_fine --legs AU D1 --h .10 --pitch .125 --steps 12 32 52 72 --images
nice -n 12 python3 -B -u fields/induction.py eddy_low --height .48 --radius .82 --bulk-height 2
nice -n 12 python3 -B -u fields/induction.py eddy_tall --height 1.65 --radius .34 --bulk-height 7.
nice -n 12 python3 -B -u fields/induction.py eddy_extra --legs D1 --h .08 --pitch .10 --steps 24 44 64 88
nice -n 12 python3 -B -u fields/eddy_review.py
nice -n 12 python3 -B -u fields/winding_spice.py --all-ports
nice -n 12 python3 -B -u fields/eddy_map.py
