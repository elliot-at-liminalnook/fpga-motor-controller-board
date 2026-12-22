#!/usr/bin/env python3
"""Check every cell against our stored copies, redo the sums, write robots.json.   usage: python3 -B check.py [--raw DIR]
Writes used.json (source ids that cells use). With --raw it only checks the snippets against another download.
Does not check that a snippet was read correctly, that a paper's own measurement is right, or that a page is current."""
import collections, hashlib, html, json, math, pathlib, re, sys
sys.dont_write_bytecode = True
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import rows as D
RAW = H.parents[1]/"data/raw/robots"
CLASSES = ("bought", "module", "custom", "maker", "unknown"); G = 9.81
def norm(s):   # join words split over lines or by hyphens, drop spaces, so column breaks matter less
    return re.sub(r"\s+", "", re.sub(r"-\s+", "", html.unescape(s))).replace("-", "").lower()
def receipts(): return {r["id"]: r for r in json.loads((H/"receipts.json").read_text())}
def have_raw(): return (RAW/"solo").is_dir()
_t = {}
def text(s):
    if s not in _t: _t[s] = norm(" ".join(p.read_text(errors="replace") for p in sorted((RAW/s).glob("*.txt"))) or " ".join(p.read_text(errors="replace") for p in (RAW/s).glob("source.*") if p.suffix != ".pdf"))
    return _t[s]
def cells():
    for r in D.ROWS:
        for c, x in r["cells"].items(): yield r["name"], c, [y.strip() for y in x.split(" | ")]
def problems(items, raw=True):
    R, out = receipts(), []
    for n, c, p in items:
        if len(p) != 4 or p[1] not in D.LABEL or p[2] not in R or R[p[2]]["status"] != 200: out.append((n, c, "malformed")); continue
        if raw and (len(norm(p[3])) < 6 or norm(p[3]) not in text(p[2])): out.append((n, c, "snippet not in "+p[2]))
    return out
def reasons(): return [(n, "reason", [w, "vendor", s, q]) for n, w, s, q in D.REASONS]
def hashes():
    out = []
    for i in {p[2] for _, _, p in [*cells(), *reasons()]}:
        r = receipts()[i]
        fs = [q for q in (RAW/i).glob("source.*") if q.suffix != ".txt"]
        if not any(hashlib.sha256(q.read_bytes()).hexdigest() == r["sha256"] for q in fs): out.append(i)
    return out
def sums():
    v = lambda h: math.sqrt(2*G*h)
    return {"tello_landing_m_s": v(.171), "solo_landing_m_s": v(.24), "solo_travel_in_28_ms_mm": v(.24)*28,
            "tello_landing_J": 6.9*G*.171, 
            # a free flight of 275 ms does not fit a 171 mm rise: give both
            "tello_rise_from_275_ms_mm": G*.275**2/8*1000, "tello_landing_from_275_ms_m_s": G*.275/2, "tello_landing_from_275_ms_J": 6.9*(G*.275/2)**2/2,
            "dexwrist_rise_ms": .35/10.15*1000, "free_fall_in_20_ms_mm": G*.02**2/2*1000, "free_fall_in_100_ms_mm": G*.1**2/2*1000}
def summary():
    n = collections.Counter(r["class"] for r in D.ROWS); k = len(D.ROWS)*len(D.COLS); f = sum(len(r["cells"]) for r in D.ROWS)
    lab = collections.Counter(p[1] for _, _, p in cells())
    return {"robots": len(D.ROWS), "by_class": {c: n[c] for c in CLASSES}, "by_kind": dict(collections.Counter(r["kind"] for r in D.ROWS)), "cells": k, "filled": f, "unknown": k-f, "labels": {D.LABEL[a]: b for a, b in lab.items()},
            "cutoff_known": sum("cutoff" in r["cells"] for r in D.ROWS), "sums": {a: round(b, 3) for a, b in sums().items()}}
KIND = {"bought": "bought", "module": "bare board", "custom": "own", "maker": "maker", "unknown": "unknown"}
def table():
    R, out = receipts(), []
    for r in D.ROWS:
        c = {k: [y.strip() for y in v.split(" | ")] for k, v in r["cells"].items()}
        u = list(dict.fromkeys(R[c[k][2]]["url"] for k in ("drive", "measured") if k in c)) or [R[next(iter(c.values()))[2]]["url"]]
        out.append(f"| {r['name']} | {KIND[r['class']]} | {c['drive'][0] if 'drive' in c else 'unknown'} | {c['measured'][0] if 'measured' in c else 'unknown'} | "+" ".join(f"[{i+1}]({x})" for i, x in enumerate(u))+" |")
    return out
def main():
    global RAW
    if sys.argv[1:2] == ["--raw"]:
        RAW = pathlib.Path(sys.argv[2]); have = [x for x in [*cells(), *reasons()] if (RAW/x[2][2]).is_dir()]; bad = problems(have); print(len(bad), "of", len(have), "snippets not found in", RAW)
        for b in bad: print("FAIL", b)
        return bool(bad)
    raw = have_raw(); bad = problems([*cells(), *reasons()], raw)+([("hash", i, "changed") for i in hashes()] if raw else [])
    R = receipts(); out = {"summary": summary(), "jobs": D.JOBS, "reasons": [dict(zip(("who", "reason", "url", "snippet"), (n, w, R[s]["url"], q))) for n, w, s, q in D.REASONS],
      "rows": [{"name": r["name"], "kind": r["kind"], "class": r["class"], **{c: (lambda p: {"value": p[0], "label": D.LABEL[p[1]], "url": R[p[2]]["url"], "accessed": R[p[2]]["accessed"], "snippet": p[3]})([y.strip() for y in r["cells"][c].split(" | ")]) if c in r["cells"] else {"value": "unknown"} for c in D.COLS}} for r in D.ROWS]}
    if not bad: (H/"used.json").write_text(json.dumps(sorted({p[2] for _, _, p in [*cells(), *reasons()]}))+"\n")
    if not bad: (H/"robots.json").write_text(json.dumps(out, indent=1, ensure_ascii=False)+"\n")
    print(json.dumps(out["summary"], indent=1)); print("raw copies checked" if raw else "raw copies missing: run fetch.py; snippets NOT checked")
    for b in bad: print("FAIL", b)
    return bool(bad)
if __name__ == "__main__": sys.exit(main())
