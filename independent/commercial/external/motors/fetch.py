"""Download (--fetch) or check the raw public files listed in sources.tsv.
About 1.1 GB. Files land in the git-ignored data/raw/motors. SPDX-License-Identifier: MIT"""
import csv
import hashlib
import sys
import urllib.request
import zipfile
from paths import HERE, RAW


def digest(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def unpack():
    """Extract only the two archives the analysis reads, refusing paths that leave the folder."""
    for name, to in (("go2-thermal/unitree_go2_motor_thermal_dataset.zip", "go2-thermal/x"),
                     ("paderborn-temperature/archive.zip", "paderborn-temperature")):
        with zipfile.ZipFile(RAW / name) as z:
            root = (RAW / to).resolve()
            for m in z.namelist():
                if not (root / m).resolve().is_relative_to(root):
                    raise SystemExit(f"unsafe path in {name}: {m}")
                if not (root / m).exists():
                    z.extract(m, root)


def main(fetch):
    bad = 0
    for r in csv.DictReader(open(HERE / "sources.tsv"), delimiter="\t"):
        p = RAW / r["path"]
        if fetch and not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            q = urllib.request.Request(r["url"], headers={"User-Agent": "curl/8"})
            part = p.with_name(p.name + ".part")
            with urllib.request.urlopen(q, timeout=60) as s, open(part, "wb") as f:
                while b := s.read(1 << 20):
                    f.write(b)
            part.rename(p)
        if not p.exists() or p.stat().st_size != int(r["bytes"]) or digest(p) != r["sha256"]:
            bad += 1
            print("MISSING OR CHANGED", r["path"])
    if fetch and not bad:
        unpack()
    print("bad files:", bad)
    return bad


if __name__ == "__main__":
    sys.exit(bool(main("--fetch" in sys.argv)))
