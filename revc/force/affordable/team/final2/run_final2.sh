#!/usr/bin/env bash
# Run the freeze-v2 FINAL evaluation ONCE, on the population whose seed derives
# from the v2 freeze commit as sha256('final2-'+commit) (differs from v1).
# Usage (from anywhere):
#   revc/force/affordable/team/final2/run_final2.sh <v2-freeze-commit>
# Refuses unless the evaluated code is exactly what that commit contains.
# Estimated wall time (pre-freeze checks, serial, no process pool): six parts of
# 256 device-runs at 0.47 s = ~2.0 min each (12 min), families 6-9 on 128
# objects ~2.2 min, tests + merge ~1 min: ~15 min. Every queued job < 5 min.
# test_final2 has 9 tests (T9 added by the auditor 2026-12-16 19:40).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/../../../../.." && pwd)"
cd "$ROOT"
COMMIT="$(git rev-parse "${1:?usage: run_final2.sh <v2-freeze-commit>}")"
# Everything the run imports must be committed and unchanged since COMMIT:
# v2 itself (incl. every vendored dependency, v_*.py + VENDOR.sha256), the v1
# freeze it imports read-only (team/final: candidates, bench, drives, evaluate,
# snapshots), team/manip (imported by the vendored manip2 files), the honesty
# audit the tests import, and the same frozen-bench closure as v1.
PATHS=(revc/force/affordable/team/final2 revc/force/affordable/team/final
       revc/force/affordable/team/common.py revc/force/affordable/team/__init__.py
       revc/force/affordable/team/manip revc/force/affordable/team/adversary/honesty.py
       revc/force/affordable/team/adversary/__init__.py
       revc/force/affordable/team/run revc/force/affordable/team/q
       revc/force/affordable/sim revc/force/logic
       ':(glob)revc/*.py' ':(glob)revc/force/*.py' ':(glob)revc/force/affordable/*.py'
       # Auditor addition 2026-12-16 19:45: data files the Python side reads at
       # run time (traced with an audit hook over a device run, manip and the
       # tests). The C++ sources (revc/force/bench, revc/plant, revc/m4,
       # carry.inc) are covered by the snapshot build-hash check in evaluate.py.
       revb/profiles.json revc/reference/pnr.json revc/reference/stage-prices.csv
       revc/reference/stage-switches.csv revc/force/evidence/grip_search.csv
       revc/force/evidence/harmonics.csv)
if ! git diff --quiet "$COMMIT" -- "${PATHS[@]}" || [ -n "$(git status --porcelain -- "${PATHS[@]}")" ]; then
  echo "working tree differs from $COMMIT in the frozen paths; refusing" >&2
  git status --short -- "${PATHS[@]}" >&2
  exit 2
fi
export PYTHONPATH="$ROOT"
mkdir -p revc/out/affordable/team/final2
revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.final2.test_final2
LOG="revc/out/affordable/team/final2/run_${COMMIT}.log"
for PART in reference V2_priced:bench V2_fit0483:bench V1_P_priced:bench V2_priced_refface:bench \
            V2_priced:wear135 manip; do
  QTIMEOUT=600 QTHREADS=1 revc/force/affordable/team/q \
    python3 -B -m revc.force.affordable.team.final2.evaluate --freeze "$COMMIT" --pairs 128 \
    --manip-n 128 --part "$PART" 2>&1 | tee -a "$LOG"
done
QTIMEOUT=600 QTHREADS=1 revc/force/affordable/team/q \
  python3 -B -m revc.force.affordable.team.final2.evaluate --freeze "$COMMIT" --pairs 128 --merge \
  2>&1 | tee -a "$LOG"
