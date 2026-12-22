#!/usr/bin/env bash
# Repeats study.py in parts of about a minute through bin/light until nothing is left. Usage, from the repository root: parts_loop.sh PART/OF WHAT [options of study.py]
P=$1; shift
for k in $(seq 1 200); do
  o=$(RTIMEOUT=150 independent/commercial/bin/light python3 -u -B -m independent.commercial.studies.holdarm.study "$@" --jobs 1 --part "$P" 2>&1) || echo "again: $(echo "$o" | tail -1)"
  echo "$(date +%T) $(echo "$o" | tr '\n' ' ')"; case "$o" in *"left 0"*) exit 0;; esac
done
