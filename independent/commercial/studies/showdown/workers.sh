#!/usr/bin/env bash
# Run a work list with N short single-thread jobs until it is empty: workers.sh N module args...
cd "$(dirname "$0")/../../../.."; n=$1; shift
one() { while :; do r=$(PYTHONPATH=. independent/commercial/bin/light python3 -B -m "$@") || { echo "FAILED $r" >&2; return 1; }; case $r in *"nothing left"*) return 0;; esac; sleep 1; done; }
for _ in $(seq "$n"); do one "$@" & done; wait
