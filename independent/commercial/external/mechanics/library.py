#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""library.py --verify : check every downloaded file in library.json by size and SHA-256.
library.py --table  : one line per source."""
import hashlib, sys
from common import *


def verify(quiet=False):
    bad = []
    for s in json.loads((HERE / "library.json").read_text())["sources"]:
        for f in s.get("files", []):
            p = RAW / f["path"]
            if not p.exists(): bad.append(f"absent {f['path']}"); continue
            h = hashlib.sha256()
            with open(p, "rb") as g:
                for b in iter(lambda: g.read(1 << 20), b""): h.update(b)
            ok = h.hexdigest() == f["sha256"] and p.stat().st_size == f["bytes"]
            if not ok: bad.append(f"MISMATCH {f['path']}")
            if not quiet: print("ok " if ok else "BAD", f["path"])
    return bad


if __name__ == "__main__":
    if "--verify" in sys.argv:
        b = verify(); print("\n".join(b)); sys.exit(bool(b))
    for s in json.loads((HERE / "library.json").read_text())["sources"]:
        print(f"{s['id']:22s} {s['use']:26s} {s['license'][:28]:28s} {s['title'][:70]}")
