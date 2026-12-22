#!/usr/bin/env bash
# cargo on build/currentcheck-r2/emu, as ../faultwire/cargo.sh does for its own copy. SPDX: Apache-2.0
set -euo pipefail
HERE="$(cd "$(dirname "$0")/../.." && pwd)"
python3 -B "$HERE/studies/currentcheck/prepare.py"
export CARGO_HOME="$HERE/build/cargo-home" CARGO_TARGET_DIR="$HERE/build/currentcheck-r2/emu-target"
export CARGO_BUILD_JOBS=1 MOTEUS_VENDOR="$HERE/vendor/moteus"
cd "$HERE/build/currentcheck-r2/emu"
RTIMEOUT="${RTIMEOUT:-900}" exec "$HERE/bin/light" cargo "$@"
