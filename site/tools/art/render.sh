#!/usr/bin/env bash
# Render every picture into an empty folder, then pack them for the site. Needs Blender 4.5 LTS. About 20 minutes on 10 threads.
# Usage: BLENDER=/path/to/blender tools/art/render.sh OUTDIR
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"; mkdir -p "$1/arm"; cd "$1"; export WORKERS="${WORKERS:-10}" SAMPLES="${SAMPLES:-32}"
b() { s=$1; shift; "${BLENDER:-blender}" -b -noaudio --factory-startup --python-exit-code 1 -P "$here/$s" -- "$@"; }
b arm.py arm 1440 layers; b arm.py arm 1200 hero; python3 "$here/pack.py" . screen
EXPOSURE=1.25 b extras.py bubble bubble 760; b extras.py circuit circuit 760; b extras.py screen screen 760 screen-in.png
EXPOSURE=1.0 SIZE=900 PASSES=base,left,right,load,bar b hand.py
for k in large medium hub flat servo; do b motor.py "$k" "f-$k" 16 720; done
python3 "$here/pack.py" .
