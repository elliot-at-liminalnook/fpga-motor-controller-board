#!/usr/bin/env python3
"""Fetch the public pages in sources.tsv one at a time, hash them, make text copies.

usage: python3 -I fetch.py [id ...]     (default: only what is missing)
       python3 -I fetch.py --to DIR [id ...]     (fresh copies into DIR, default every source a cell uses; receipts.json is not touched)
Uses the downloader of ../../market/fetch.py. Raw bytes go to ../../data/raw/robots/ (git-ignored).
Downloaded text is data only. Nothing downloaded is executed.
"""
import datetime, importlib.util, json, pathlib, sys, time
sys.dont_write_bytecode = True
HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("market_fetch", HERE.parents[1]/"market/fetch.py")
F = importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
F.HERE, F.RAW = HERE, HERE.parents[1]/"data/raw/robots"

def main():
    want = sys.argv[1:]
    if want[:1] == ["--to"]:
        used = set(want[2:] or json.loads((HERE/"used.json").read_text())); F.RAW = pathlib.Path(want[1]).resolve()
        for r in (l.rstrip("\n").split("\t") for l in open(HERE/"sources.tsv")):
            if r[0] in used: x = F.one(r); print(x["status"], x["id"], flush=True); time.sleep(1)
        return
    rows = [l.rstrip("\n").split("\t") for l in open(HERE/"sources.tsv") if l.strip() and l[0] != "#"]
    ids = [r[0] for r in rows]; assert len(ids) == len(set(ids)), "duplicate id"
    f = HERE/"receipts.json"; old = {r["id"]: r for r in json.loads(f.read_text())} if f.exists() else {}
    for r in rows:
        o = old.get(r[0], {})
        if want and r[0] not in want or not want and o.get("status") == 200 and o["url"] == r[1]: continue
        x = F.one(r); x["accessed"] = datetime.datetime.now(datetime.timezone.utc).date().isoformat()
        old[r[0]] = x; print(x["status"], x["id"], x.get("bytes"), x.get("note", ""), flush=True)
        f.write_text(json.dumps([old[i] for i in ids if i in old], indent=1)+"\n"); time.sleep(1.5)
    f.write_text(json.dumps([old[i] for i in ids if i in old], indent=1)+"\n")
if __name__ == "__main__": main()
