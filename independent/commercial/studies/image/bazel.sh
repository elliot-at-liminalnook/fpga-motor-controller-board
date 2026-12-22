#!/usr/bin/env bash
# The maker's pinned bazel on our patched copy in build/image/moteus, as ../watchdog/bazel.sh. SPDX: Apache-2.0
set -euo pipefail
HERE="$(cd "$(dirname "$0")/../.." && pwd)"
verb="$1"; shift
export QTIMEOUT="${QTIMEOUT:-1800}" PYTHONDONTWRITEBYTECODE=1 MALLOC_ARENA_MAX=2
cd "$HERE/build/image/moteus"
[ "${INSIDE_HEAVY:-}" = 1 ] && heavy=() || heavy=("$HERE/bin/heavy")
exec "${heavy[@]}" systemd-run --user --scope --quiet \
  -p MemoryMax=6G -p MemorySwapMax=0 \
  bazel --batch --output_user_root="$HERE/build/bazel" \
  --host_jvm_args=-Xmx1500m --host_jvm_args=-XX:CompressedClassSpaceSize=256m \
  "$verb" --config=host \
  --symlink_prefix=/ --repository_cache="$HERE/build/bazel-repo" \
  --override_repository=llvm_toolchain="$HERE/emulator/llvm_stub" \
  --cxxopt=-std=c++20 --host_cxxopt=-std=c++20 \
  --jobs=4 --local_resources=cpu=4 --local_resources=memory=4000 \
  --curses=no --color=no --show_progress_rate_limit=30 "$@"
