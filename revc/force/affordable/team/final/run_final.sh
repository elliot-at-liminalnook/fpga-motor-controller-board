#!/usr/bin/env bash
# Run the FINAL evaluation once, on the population whose seed derives from the
# freeze commit. Usage (from anywhere):
#   revc/force/affordable/team/final/run_final.sh <freeze-commit>
# Refuses unless the evaluated code is exactly what that commit contains.
# Estimated wall time ~17 min with 4 workers (pre-freeze checks: 0.106 s per
# device-run with 4 workers; 6656 device-runs + manip 6-9 on 128 objects ~4 min).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../../../.." && pwd)"
cd "$ROOT"
COMMIT="$(git rev-parse "${1:?usage: run_final.sh <freeze-commit>}")"
# Everything the final run imports must be committed and unchanged since COMMIT.
PATHS=(revc/force/affordable/team/final revc/force/affordable/team/common.py
       revc/force/affordable/team/manip revc/force/affordable/team/__init__.py
       revc/force/affordable/lab.py revc/force/affordable/jobs.py revc/force/affordable/prototype.py
       revc/force/affordable/approach.py revc/force/affordable/motors.py revc/force/affordable/spring.py
       revc/force/affordable/learn.py revc/force/affordable/sim revc/force/finger.py
       # Auditor addition 2026-12-16: the rest of the Python import closure of
       # evaluate.py/test_final.py (about 90 top-level modules in revc/ and
       # revc/force/, e.g. jobs.py -> encounter.py, unseen.py, grip_panel.py;
       # bench.py -> revc/held.py). ':(glob)' makes '*' stop at '/', so the
       # investigators' working files under team/<slug>/ are not included.
       ':(glob)revc/*.py' ':(glob)revc/force/*.py' ':(glob)revc/force/affordable/*.py'
       revc/force/logic)
if ! git diff --quiet "$COMMIT" -- "${PATHS[@]}" || [ -n "$(git status --porcelain -- "${PATHS[@]}")" ]; then
  echo "working tree differs from $COMMIT in the frozen paths; refusing" >&2
  git status --short -- "${PATHS[@]}" >&2
  exit 2
fi
revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.final.test_final
QTIMEOUT=2700 QTHREADS=4 revc/force/affordable/team/q \
  python3 -B -m revc.force.affordable.team.final.evaluate --freeze "$COMMIT" --pairs 128 \
  --plan full --workers 4 --manip-n 128 2>&1 | tee "revc/out/affordable/team/final/run_${COMMIT}.log"
