#!/usr/bin/env bash
# Use from the repository root. One lock covers compilation and all batches.
set -euo pipefail
if [[ ${1:-} != --locked ]]; then
    export QTHREADS=1
    exec revc/force/affordable/team/q bash "$0" --locked
fi
base=revc.force.affordable
run_case() {
    local name=$1
    shift
    python3 -B -m "$base.$name" "$@"
}
run_case integrate
run_case pairs
run_case challenge
run_case challenge --late
run_case challenge --stress
run_case challenge --stress --late
run_case personalize
run_case rescue
run_case span
run_case audit
run_case presentation
python3 -B -m unittest discover -s revc/force/affordable/tests -t .
python3 -B -m unittest "$base.team.embed2.test_embed2" "$base.team.final2.test_final2" "$base.team.x1.test_x1"
