#!/usr/bin/env python3
"""Fetch the public pages in sources.tsv, hash them and make text copies.

usage: python3 -I fetch.py [--refresh] [id ...]
Raw bytes go to ../data/raw/supply/ (git-ignored). Receipts go to receipts.json.
Fetched text is data only. Nothing downloaded is executed.
"""
import re, concurrent.futures as cf, hashlib, html.parser, json, pathlib, subprocess, sys, datetime, urllib.parse
HERE = pathlib.Path(__file__).resolve().parent
RAW = HERE.parents[1] / "data/raw/supply"
UA = "Mozilla/5.0 (compatible; offline-literature-check/1.0)"

class Text(html.parser.HTMLParser):
    skip = {"script", "style", "svg", "noscript"}
    block = {"p","div","li","tr","h1","h2","h3","h4","h5","br","table","section","dt","dd","pre","option"}
    def __init__(s): super().__init__(convert_charrefs=True); s.o=[]; s.d=0
    def handle_starttag(s,t,a):
        if t in s.skip: s.d+=1
        elif t in s.block: s.o.append("\n")
        elif t in ("td","th"): s.o.append(" | ")
    def handle_endtag(s,t):
        if t in s.skip and s.d: s.d-=1
        elif t in s.block: s.o.append("\n")
    def handle_data(s,d):
        if not s.d: s.o.append(d)

def public(url):
    """Signed download links carry temporary keys. Keep the address, drop everything after the question mark."""
    return url.split("?")[0] if re.search(r"X-Amz-|[?&](Signature|sig|token)=", url, re.I) else url


def totext(p):
    b = p.read_bytes()
    if b[:5] == b"%PDF-":
        subprocess.run(["pdftotext","-layout",str(p),str(p)+".txt"],stderr=subprocess.DEVNULL,timeout=60); return
    s = b.decode("utf-8","replace")
    if s.lstrip()[:1] in "{[":
        (p.parent/(p.name+".txt")).write_text(s); return
    if b[:4]==b"PK\x03\x04" or b[:4]==b"\x89PNG": return
    t = Text()
    try: t.feed(s)
    except Exception: pass
    lines = [" ".join(x.split()) for x in "".join(t.o).splitlines()]
    (p.parent/(p.name+".txt")).write_text("\n".join(x for x in lines if x))

def one(row):
    i,u = row[0],row[1]
    ext = pathlib.PurePosixPath(urllib.parse.urlparse(u).path).suffix.lower()
    if ext not in (".pdf",".json",".js",".md",".h",".txt",".png",".csv",".yaml",".cc",".c"): ext=".html"
    d = RAW/i; d.mkdir(parents=True,exist_ok=True); p = d/("source"+ext)
    r = subprocess.run(["curl","-sSL","--compressed","--max-time","60","--max-filesize","200000000","-A",UA,
        "-o",str(p),"-w","%{http_code}\t%{url_effective}\t%{content_type}",u],capture_output=True,text=True)
    out = dict(id=i,url=u,accessed="2026-12-21",utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"))
    if r.returncode or not p.exists(): out.update(status="failed",note=r.stderr.strip()[:200]); return out
    c,e,t = r.stdout.split("\t")
    out.update(status=int(c),final_url=public(e),type=t,bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),file=f"{i}/{p.name}")
    totext(p); return out

def main():
    a = sys.argv[1:]; ref = "--refresh" in a; a=[x for x in a if x!="--refresh"]
    rows=[l.rstrip("\n").split("\t") for l in open(HERE/"sources.tsv") if l.strip() and l[0]!="#"]
    ids=[r[0] for r in rows]; assert len(ids)==len(set(ids)),"duplicate id"
    f=HERE/"receipts.json"; old={r["id"]:r for r in json.loads(f.read_text())} if f.exists() else {}
    todo=[r for r in rows if (r[0] in a) or (not a and (ref or old.get(r[0],{}).get("status")!=200 or old[r[0]]["url"]!=r[1]))]
    with cf.ThreadPoolExecutor(4) as ex:
        for x in ex.map(one,todo): old[x["id"]]=x; print(x["status"],x["id"],x.get("bytes"),x.get("note",""))
    f.write_text(json.dumps([old[i] for i in ids if i in old],indent=1)+"\n")
if __name__=="__main__": main()
