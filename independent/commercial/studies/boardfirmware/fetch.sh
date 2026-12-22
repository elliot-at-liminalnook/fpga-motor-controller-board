#!/usr/bin/env bash
# The z3 solver (MIT) from the signed Arch archive, unpacked under data/raw (git-ignored). Nothing is installed. SPDX-License-Identifier: MIT
set -euo pipefail
D="$(cd "$(dirname "$0")/../.." && pwd)/data/raw/boardfirmware"; mkdir -p "$D/root"; cd "$D"
for f in z3-4.16.0-1-x86_64 python-z3-solver-4.16.0-1-x86_64; do
  f="$f.pkg.tar.zst"; n="${f%-4.16*}"; u="https://archive.archlinux.org/packages/${f:0:1}/$n/$f"
  [ -f "$f" ] || curl -sfL -A curl -o "$f" "$u"
  [ -f "$f.sig" ] || curl -sfL -A curl -o "$f.sig" "$u.sig"
  pacman-key --verify "$f.sig" "$f" 2>&1 | grep -q 'Good signature'; sha256sum "$f"; tar -C root --zstd -xf "$f"
done
