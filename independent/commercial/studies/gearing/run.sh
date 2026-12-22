#!/usr/bin/env bash
# Rebuild every number in GEARING.md: about 4 minutes, one thread, each step a short job.
set -e
cd "$(dirname "$0")/../.."
for s in capacity front "sensitivity reach" "sensitivity fronts" landing plot; do
  set -- $s; RTIMEOUT=300 bin/light python3 -B studies/gearing/$1.py $2
done
