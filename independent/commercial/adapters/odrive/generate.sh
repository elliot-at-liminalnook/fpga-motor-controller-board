#!/bin/sh
# Generate the vendor's own interface headers with the vendor's own generator.
# Needs jinja2, taken from the Arch package and unpacked locally (never installed).
set -eu
here=$(cd "$(dirname "$0")" && pwd); fw=$(cd "$here/../../vendor/ODrive/Firmware" && pwd); b=$(cd "$here/../.." && pwd)/build/odrive; mkdir -p "$b"
d=$b/dl/jinja; mkdir -p "$d" "$b/py" "$b/gen/autogen"; pkg="python-jinja-1:3.1.6-3-any.pkg.tar.zst"
sum=a09284358e1273d08b02b8743296c4830b77c66a67b80b6a0b9fe9b837c10a70
if [ ! -s "$d/$pkg" ]; then
  # the archive keeps old versions; the mirror only the newest
  u=https://archive.archlinux.org/packages/p/python-jinja/python-jinja-1%3A3.1.6-3-any.pkg.tar.zst
  curl -fsS -A curl -o "$d/$pkg" "$u"; curl -fsS -A curl -o "$d/$pkg.sig" "$u.sig"
fi
echo "$sum  $d/$pkg" | sha256sum -c - >/dev/null
pacman-key --verify "$d/$pkg.sig" "$d/$pkg" >/dev/null 2>&1 || { echo "signature check failed" >&2; exit 1; }
bsdtar -xf "$d/$pkg" -C "$b/py"
site=$(dirname "$(find "$b/py" -type d -name jinja2 | head -1)")
for t in interfaces; do
  PYTHONDONTWRITEBYTECODE=1 PYTHONWARNINGS=ignore PYTHONPATH="$site:$here/shim/py" python3 "$fw/interface_generator_stub.py" \
    --definitions "$fw/odrive-interface.yaml" --template "$fw/fibre-cpp/${t}_template.j2" --output "$b/gen/autogen/$t.hpp"
done
# The vendor links ARM's prebuilt CMSIS library for one thing the FOC code needs: the
# 513-entry sine table. Copy its bytes out of the pinned library file.
python3 -I "$here/sintable.py" "$fw/ThirdParty/CMSIS/Lib/GCC/libarm_cortexM4lf_math.a" "$b/gen/sintable.c"
