#!/usr/bin/env bash
# cargo on build/fwemu, as ../emulator/cargo does for build/emu.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
python3 -B "$HERE/firmware/prepare.py"
export CARGO_HOME="$HERE/build/cargo-home" CARGO_TARGET_DIR="$HERE/build/fwemu-target"
export CARGO_BUILD_JOBS=1 MOTEUS_VENDOR="$HERE/vendor/moteus"
cd "$HERE/build/fwemu"
RTIMEOUT="${RTIMEOUT:-600}" exec "$HERE/bin/light" cargo "$@"
