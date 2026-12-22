#!/usr/bin/env bash
# Bullet 3.25 for Python from the signed Arch archive, unpacked under data/raw (git-ignored). Nothing is installed.
set -euo pipefail
D="$(cd "$(dirname "$0")/../.." && pwd)/data/raw/openstack-robot"; mkdir -p "$D/root"; cd "$D"
while read -r sha f; do
  [ -f "$f" ] || curl -sfL -A curl -o "$f" "https://archive.archlinux.org/packages/${f:0:1}/${f%-3.25-9-*}/$f"
  [ -f "$f.sig" ] || curl -sfL -A curl -o "$f.sig" "https://archive.archlinux.org/packages/${f:0:1}/${f%-3.25-9-*}/$f.sig"
  echo "$sha  $f" | sha256sum -c; pacman-key --verify "$f.sig" "$f" 2>&1 | grep -q 'Good signature'; tar -C root --zstd -xf "$f"
done <<'L'
1f3956526b57ff8a61c39f8af51c61e08351e23d5b9726c7ec8980302718bba8 python-pybullet-3.25-9-x86_64.pkg.tar.zst
L
