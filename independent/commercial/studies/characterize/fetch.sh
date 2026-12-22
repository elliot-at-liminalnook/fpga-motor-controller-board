#!/usr/bin/env bash
# The one data set added by this study: ergoCub balancing on force plates
# (Hugging Face ami-iit/actuator_net, BSD-3-Clause), 7 files, 383 MB, pinned revision.
# Also unpacks an HDF5 reader from the signed Arch archive into build/ (nothing is installed).
# The servo and hip recordings come from ../../external/mechanics/fetch.sh.
set -uo pipefail
C="$(cd "$(dirname "$0")/../.." && pwd)"; D="$C/data/raw/characterize/actuator_net"; P="$C/build/characterize"
R=https://huggingface.co/datasets/ami-iit/actuator_net/resolve/5ab972276804c944dc9c3e977d0260117392c246
mkdir -p "$D" "$P/pkg" "$P/root"; cd "$D" || exit 2
while read -r sha path; do f=$(basename "$path")
  echo "$sha  $f" | sha256sum -c --status 2>/dev/null || curl -sfL -A "Mozilla/5.0 (generic research client)" -o "$f" "$R/$path"
  echo "$sha  $f" | sha256sum -c || exit 1
done < "$C/studies/characterize/sources.txt"
cd "$P/pkg" || exit 2
for p in hdf5 python-h5py liblzf libaec; do u=$(pacman -Sp --print-format '%l' $p | grep "/$p-[0-9]"); f=$(basename "$u")
  curl -sfLO "$u" && curl -sfLO "$u.sig" && pacman-key --verify "$f.sig" 2>&1 | grep -q "Good signature" && tar -C ../root --zstd -xf "$f" || { echo "bad package $p"; exit 1; }; done
