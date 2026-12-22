#!/usr/bin/env bash
# cargo on build/faultwire/emu, as ../../firmware/cargo.sh does for its own copy.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/../.." && pwd)"
python3 -B "$HERE/studies/faultwire/prepare.py"
export CARGO_HOME="$HERE/build/cargo-home" CARGO_TARGET_DIR="$HERE/build/faultwire/emu-target"
export CARGO_BUILD_JOBS=1 MOTEUS_VENDOR="$HERE/vendor/moteus"
cd "$HERE/build/faultwire/emu"
RTIMEOUT="${RTIMEOUT:-900}" exec "$HERE/bin/light" cargo "$@"
