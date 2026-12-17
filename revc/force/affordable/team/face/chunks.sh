#!/usr/bin/env bash
# Run face.run in LIGHT chunks (<60 s each, one at a time, single thread) because
# the heavy queue was saturated 19:00-19:15 EST. Usage: chunks.sh POP START END STEP FACES TAG
set -u
cd "$(dirname "$0")/../../../../.."
POP=$1; START=$2; END=$3; STEP=$4; FACES=$5; TAG=$6
for ((s=START; s<END; s+=STEP)); do
  revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.face.run \
    --pop "$POP" --start "$s" --n "$STEP" --faces "$FACES" --tag "$TAG" \
    >> "revc/out/affordable/team/face/log_${TAG}.txt" 2>&1 || echo "chunk $s failed" >> "revc/out/affordable/team/face/log_${TAG}.txt"
done
