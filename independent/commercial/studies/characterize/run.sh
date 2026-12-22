#!/usr/bin/env bash
# Rebuild results.json. About 35 minutes on one core, so it takes the shared heavy lock.
# Needs ../../external/mechanics/fetch.sh and ./fetch.sh first.
cd "$(dirname "$0")/../.." || exit 2
export LD_LIBRARY_PATH="$PWD/build/characterize/root/usr/lib" QTHREADS=1
S=studies/characterize
for job in "ankle.py" "accuracy.py xm430 xm540 xh540 hip pitch roll" "floor.py xm430 xm540 xh540 hip_l hip_r pitch_l pitch_r roll_l roll_r" \
  "current.py xm430 xm540 xh540 pitch_l pitch_r roll_l roll_r hip_l" "drift.py" "detect.py"; do bin/heavy python3 -B $S/$job || echo "FAILED $job"; done
