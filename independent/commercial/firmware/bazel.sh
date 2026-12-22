#!/usr/bin/env bash
# The vendor's pinned bazel on OUR PATCHED COPY in build/fwext/moteus. Same flags and
# caches as emulator/vendor-bazel, which does the same for the untouched vendor tree.
#   firmware/bazel.sh build //fw/emulator:firmware
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
verb="$1"; shift
export QTIMEOUT="${QTIMEOUT:-1800}" PYTHONDONTWRITEBYTECODE=1 MALLOC_ARENA_MAX=2
cd "$HERE/build/fwext/moteus"
# Set INSIDE_HEAVY=1 when the caller already runs under bin/heavy.
[ "${INSIDE_HEAVY:-}" = 1 ] && heavy=() || heavy=("$HERE/bin/heavy")
exec "${heavy[@]}" systemd-run --user --scope --quiet \
  -p MemoryMax=6G -p MemorySwapMax=0 \
  bazel --batch --output_user_root="$HERE/build/bazel" \
  --host_jvm_args=-Xmx1500m --host_jvm_args=-XX:CompressedClassSpaceSize=256m \
  "$verb" --config=host \
  --symlink_prefix=/ --repository_cache="$HERE/build/bazel-repo" \
  --override_repository=llvm_toolchain="$HERE/emulator/llvm_stub" \
  --cxxopt=-std=c++20 --host_cxxopt=-std=c++20 \
  --jobs=6 --local_resources=cpu=6 --local_resources=memory=4000 \
  --curses=no --color=no --show_progress_rate_limit=30 "$@"
