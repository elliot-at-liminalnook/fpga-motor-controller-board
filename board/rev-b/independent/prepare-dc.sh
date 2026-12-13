#!/usr/bin/env bash
# Only local, signed packages by default. No root, package scripts or downloads by the solver.
set -euo pipefail
cd "$(dirname "$0")"
out="$(pwd -P)/../out/independent"
mkdir -p "$out"/{packages,bin}
build="$(mktemp -d "$out/headers.XXXXXXXXXX")"
trap 'rm -rf -- "$build"' EXIT
while read -r package version sha url size; do
    case $package in
    boost) signer=9D74DF6F91B7BDABD5815CA84AC5588F941C2A25 ;;
    eigen) signer=B5971F2C5C10A9A08C60030F786C63F330D7CB92 ;;
    cgal) signer=109415E692007609CA7EBFE4001CF4810BE8D911 ;;
    *) exit 2 ;;
    esac
    path="$out/packages/$(basename "$url")"
    for ext in '' '.sig'; do
        if [[ ! -f "$path$ext" && ${1:-} == --fetch ]]; then
            curl --proto '=https' --fail --silent --show-error --connect-timeout 8 --max-time 90 --max-filesize 36000000 "$url$ext" -o "$path$ext.tmp"
            mv "$path$ext.tmp" "$path$ext"
        fi
    done
    test "$(stat -c %s "$path")" = "$size"
    printf "%s  %s\n" "$sha" "$path" | sha256sum -c -
    gpgv --keyring /etc/pacman.d/gnupg/pubring.gpg --status-fd 1 "$path.sig" "$path" >"$path.verify"
    grep -q "VALIDSIG .* $signer$" "$path.verify"
    bsdtar xf "$path" -C "$build" usr/include
done < headers.txt
inc="$build/usr/include"
g++ -O2 -DNDEBUG -std=c++20 -frounding-math -I"$inc" -I"$inc/eigen3" cdt.cpp -o "$out/bin/cdt.new" -lmpfr -lgmp
mv "$out/bin/cdt.new" "$out/bin/cdt"
sha256sum cdt.cpp headers.txt prepare-dc.sh "$out/bin/cdt" >"$out/bin/cdt.build"
g++ --version | sed -n 1p
