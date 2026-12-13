#!/bin/bash
# Source in a subshell to use verified libraries without system installation.
# Existing signed Arch packages stay in the old tools cache, read only.
geometry_environment() {
    local here cache dest archf pack sha
    here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)" || return
    dest="$here/out/geometry"
    cache="${PACKAGE_CACHE:-$here/../dual/out/engineering/cam-tools}"
    mkdir -p "$dest" || return
    test "$(uname -m)" = x86_64 || return 1
    test "$(python3 -B -c 'import sys; print(sys.version_info[:2])')" = "(3, 14)" || return 1
    for pack in geos-3.15.1-1 python-shapely-2.2.0-1; do
        case "$pack" in
        geos-*) sha=a1a8294f10a1ad8fc2e219b89d3f3098e2abfddb3bffe14bf5565cde30e39eaa ;;
        python-shapely-*) sha=f53ca2423513f9aa696e84054b131edd4dfcfcc407447d67383b3f02365b31da ;;
        esac
        archf="$cache/$pack-x86_64.pkg.tar.zst"
        printf '%s  %s\n' "$sha" "$archf" | sha256sum --status -c - || return
        gpgv --keyring /etc/pacman.d/gnupg/pubring.gpg --status-fd 1 "$archf.sig" "$archf" >"$dest/$pack.verify" || return
        grep -q 'VALIDSIG 1519D5ABA65BF6FC2B73C7567A4E76095D8A52E4 .* 9D74DF6F91B7BDABD5815CA84AC5588F941C2A25$' "$dest/$pack.verify" || return 1
        case "$pack" in
        geos-*) bsdtar xf "$archf" -C "$dest" 'usr/lib/libgeos*.so*' || return ;;
        python-shapely-*) bsdtar xf "$archf" -C "$dest" 'usr/lib/python3.14/site-packages/shapely' || return ;;
        esac
    done
    export LD_LIBRARY_PATH="$dest/usr/lib"
    export PYTHONPATH="$dest/usr/lib/python3.14/site-packages"
    export PYTHONNOUSERSITE=1
    # The binding records the GEOS headers it was built against (3.15.0).
    # Test the runtime itself, including the C ABI, and actual clipping.
    python3 -B - <<'PY'
import shapely as s
import ctypes as c
lib=c.CDLL('libgeos_c.so.1')
lib.GEOSversion.restype=c.c_char_p
assert lib.GEOSversion()==b'3.15.1-CAPI-1.21.2'
assert (s.__version__, s.geos_version_string)==('2.2.0','3.15.0')
assert s.box(0,0,5,2).difference(s.box(0,0,1,1)).area==9
PY
}
geometry_environment
