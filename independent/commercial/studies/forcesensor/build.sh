#!/usr/bin/env bash
# Copy our generated emulator library (see emulator/prepare.py), then build the probe.
# Nothing in vendor/, emulator/ or build/emu is changed.
set -euo pipefail
B="$(cd "$(dirname "$0")/../.." && pwd)"; O="$B/build/forcesensor"
mkdir -p "$O/emu"; cp -r "$B/build/emu/." "$O/emu/"; rm -f "$O/emu/src/bin/probe.rs"
mkdir -p "$O/probe/src"; cp "$B/studies/forcesensor/probe/src/main.rs" "$O/probe/src/"
sed "s#\.\./\.\./\.\./#$B/#" "$B/studies/forcesensor/probe/Cargo.toml" > "$O/probe/Cargo.toml"
export CARGO_HOME="$B/build/cargo-home" CARGO_TARGET_DIR="$O/target" CARGO_BUILD_JOBS=1 MOTEUS_VENDOR="$B/vendor/moteus"
cd "$O/probe"; RTIMEOUT=600 "$B/bin/light" cargo build --release --offline
cp "$O/target/release/fsprobe" "$O/fsprobe.new"; mv -f "$O/fsprobe.new" "$O/fsprobe"  # safe while an old copy is still running
