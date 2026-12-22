#!/usr/bin/env bash
# cargo on build/watchdog/emu, as ../../firmware/cargo.sh does for its own copy.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/../.." && pwd)"
python3 -B "$HERE/studies/watchdog/prepare.py"
export CARGO_HOME="$HERE/build/cargo-home" CARGO_TARGET_DIR="$HERE/build/watchdog/emu-target"
export CARGO_BUILD_JOBS=1 MOTEUS_VENDOR="$HERE/vendor/moteus"
cd "$HERE/build/watchdog/emu"
RTIMEOUT="${RTIMEOUT:-900}" exec "$HERE/bin/light" cargo "$@"
