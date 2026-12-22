#!/usr/bin/env bash
# cargo on build/image/emu, as ../watchdog/cargo.sh. SPDX: Apache-2.0
set -euo pipefail
HERE="$(cd "$(dirname "$0")/../.." && pwd)"
python3 -B "$HERE/studies/image/prepare.py"
export CARGO_HOME="$HERE/build/cargo-home" CARGO_TARGET_DIR="$HERE/build/image/emu-target"
export CARGO_BUILD_JOBS=1 MOTEUS_VENDOR="$HERE/vendor/moteus"
cd "$HERE/build/image/emu"
RTIMEOUT="${RTIMEOUT:-900}" exec "$HERE/bin/light" cargo "$@"
