#!/usr/bin/env bash
# Build our probe against the emulator library in build/emu (run emulator/cargo first). Offline.
set -euo pipefail
B="$(cd "$(dirname "$0")/../../.." && pwd)"
export CARGO_HOME="$B/build/cargo-home" CARGO_TARGET_DIR="$B/build/fleet-target" CARGO_BUILD_JOBS=1 MOTEUS_VENDOR="$B/vendor/moteus"
mkdir -p "$B/build/fleet-probe/src"
sed 's#../../../build/emu#../emu#' "$B/studies/fleet/probe/Cargo.toml" >"$B/build/fleet-probe/Cargo.toml"
cp "$B/studies/fleet/probe/src/main.rs" "$B/build/fleet-probe/src/"
cd "$B/build/fleet-probe"; RTIMEOUT=600 exec "$B/bin/light" cargo build --release --offline
