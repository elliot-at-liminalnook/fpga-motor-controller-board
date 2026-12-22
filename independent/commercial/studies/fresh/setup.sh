#!/usr/bin/env bash
# Fresh copy -> everything the benchmark needs. SPDX-License-Identifier: MIT
# From independent/commercial:  studies/fresh/setup.sh          (1 to 3 minutes; needs a network once)
# Nothing is installed on the system. Everything goes into vendor/ and build/, which git ignores.
set -euo pipefail
cd "$(dirname "$0")/../.."
miss=()
need() { command -v "$1" >/dev/null || miss+=("$2"); }
need g++ gcc; need make make; need git git; need curl curl; need bsdtar libarchive; need pacman-key pacman
python3 -c 'import numpy, scipy, yaml' 2>/dev/null || miss+=(python-numpy python-scipy python-yaml)
[ -e /usr/include/fmt/format.h ] || miss+=(fmt)
B="${BOOST_INCLUDE:-/usr/include}"; [ -e "$B/boost/version.hpp" ] || miss+=(boost)
if [ ${#miss[@]} -gt 0 ]; then echo "missing Arch Linux packages: ${miss[*]}" >&2; exit 1; fi
git -C ../.. cat-file -e b4a964611aa18faf94900b588df1fafdd03a2535 2>/dev/null &&
git -C ../.. cat-file -e e77d0b55911ec8ecc0bdb2764d9eac2b570b7374 2>/dev/null || {
  echo "the two pinned Revision E commits are not in this clone. Clone with full history: no --depth, no zip file." >&2; exit 1; }
bin/fetch-vendor
# g++ breaks if /usr/include itself is given as an extra system folder, so point at Boost alone.
mkdir -p build/inc; ln -sfn "$(cd "$B" && pwd)/boost" build/inc/boost; export BOOST_INCLUDE="$PWD/build/inc"
L=bin/light
$L make -s -C bench
$L python3 -B adapters/reve/build.py >/dev/null
adapters/moteus/build.sh >/dev/null
$L adapters/vesc/build.sh >/dev/null
$L adapters/odrive/build.sh >/dev/null
$L adapters/simplefoc/build.sh >/dev/null
$L studies/tasks/build.sh >/dev/null
echo "ready. Next: python3 -B -m independent.commercial.studies.fresh.compare   (from the repository root)"
