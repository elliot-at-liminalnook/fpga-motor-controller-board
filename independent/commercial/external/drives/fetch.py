"""Fetch public pages named in sources.tsv (columns: file, url), one at a time, into data/raw/drives.
Records sha256, bytes and UTC time in receipts.json. A refused page is recorded and never retried
another way. SPDX-License-Identifier: MIT
Run from independent/commercial:  bin/light python3 -I external/drives/fetch.py [--check] [substring]"""
import csv, datetime, hashlib, json, pathlib, sys, time, urllib.error, urllib.request

HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE.parents[1] / "data/raw/drives"
LIMIT = 60 << 20


def main(argv):
    check = "--check" in argv
    want = [a for a in argv if not a.startswith("--")]
    rp = HERE / "receipts.json"
    rec = json.loads(rp.read_text()) if rp.exists() else {}
    bad = 0
    for r in csv.DictReader(open(HERE / "sources.tsv"), delimiter="\t"):
        name, url = r["file"], r["url"]
        p = RAW / name
        if want and not any(w in name for w in want):
            continue
        if check:
            ok = name in rec and (rec[name].get("error") or p.exists()
                 and hashlib.sha256(p.read_bytes()).hexdigest() == rec[name]["sha256"])
            if not ok:
                bad += 1
                print("MISSING OR CHANGED", name)
            continue
        if p.exists() or name in rec and rec[name].get("error"):
            continue
        p.parent.mkdir(parents=True, exist_ok=True)
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        try:
            q = urllib.request.Request(url, headers={"User-Agent": "curl/8"})
            with urllib.request.urlopen(q, timeout=20) as s:
                b = s.read(LIMIT + 1)
            if len(b) > LIMIT:
                raise ValueError("over size limit")
            p.write_bytes(b)
            rec[name] = dict(url=url, utc=now, bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
            print("ok", len(b), name)
        except Exception as e:                       # recorded, not retried
            rec[name] = dict(url=url, utc=now, error=f"{type(e).__name__}: {e}"[:200])
            print("FAIL", name, e)
        rp.write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
        time.sleep(.4)
    return bad


if __name__ == "__main__":
    sys.exit(bool(main(sys.argv[1:])))
