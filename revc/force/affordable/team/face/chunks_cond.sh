#!/usr/bin/env bash
# Light chunks with a plant condition. Usage: chunks_cond.sh POP START END STEP FACES TAG CONDITION
set -u
cd "$(dirname "$0")/../../../../.."
POP=$1; START=$2; END=$3; STEP=$4; FACES=$5; TAG=$6; CND=$7
for ((s=START; s<END; s+=STEP)); do
  revc/force/affordable/team/run python3 -B -m revc.force.affordable.team.face.run \
    --pop "$POP" --start "$s" --n "$STEP" --faces "$FACES" --tag "$TAG" --condition "$CND" \
    >> "revc/out/affordable/team/face/log_${TAG}.txt" 2>&1 || echo "chunk $s failed" >> "revc/out/affordable/team/face/log_${TAG}.txt"
done
