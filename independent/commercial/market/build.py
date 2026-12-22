#!/usr/bin/env python3
"""Build market.json and market.csv from items.py. usage: python3 build.py"""
import csv, json, pathlib, sys
H=pathlib.Path(__file__).resolve().parent; sys.path.insert(0,str(H)); sys.dont_write_bytecode=True
import items
def receipts(): return {r["id"]:r for f in ("receipts.json","receipts-manual.json") for r in json.loads((H/f).read_text())}
def web(): return {k:(how,u) for k,how,u in (l.rstrip("\n").split("\t")[:3] for l in open(H/"web_sources.tsv") if l.strip() and l[0]!="#")}
def traced():
    """Boards followed in ../studies/schematics: the design file read, and what an outside wire can reach."""
    S=H.parent/"studies/schematics"; u={r["file"]:r["url"] for r in json.loads((S/"receipts.json").read_text())}; pin="https://github.com/mjbots/moteus/blob/dfd74db65ce33b8e8a7bd9c37afc32e2ed7a1fe5/"; o={}
    for k,b in json.loads((S/"boards.json").read_text()).items():
        f=b["file"]; o[k]=dict(url=pin+f[len("vendor/moteus/"):] if f.startswith("vendor/moteus/") else u[f.split("/")[-1]],pins=b["reset"]["connector_pins"],change=b["least_change"])
    for b in json.loads((S/"by_eye.json").read_text()): o.setdefault(b["board"],dict(url=u[b["file"]],pins=[],change=b["least_change"]))
    return o
def rows():
    R,W,T=receipts(),web(),traced(); out=[]
    for i in items.I:
        assert set(i["cells"])<=set(items.C),i["name"]; cells={}
        for c in items.C:
            if c not in i["cells"]: cells[c]=dict(value="unknown",label="unknown"); continue
            p=[x.strip() for x in i["cells"][c].split("||")]; v,s=p[:2]
            if s.startswith("trace:"): cells[c]=dict(value=v,label="read from the maker's design file, times are our estimate",source=s,url=T[s[6:]]["url"],seen="design file",accessed="2026-12-21")
            elif s in R: cells[c]=dict(value=v,label="not found in source" if p[2].startswith("ABSENT:") else "documented by vendor",source=s,url=R[s]["url"],seen="stored copy",quote=p[2],accessed="2026-12-21")
            else: h,u=W[s]; cells[c]=dict(value=v,label="documented by vendor" if h=="page" else "documented, search index only",source=s,url=u,seen=h,accessed="2026-12-21")
        out.append(dict(group=i["group"],name=i["name"],note=i["note"],cells=cells))
        if i["cert"]: n,until,a,qa,b,qb=i["cert"]; out[-1]["certificate"]=dict(number=n,valid_until=until,url=R[a]["url"],source=a,quote=qa,revision_list=R[b]["url"],revision_source=b,revision_quote=qb)
    return out
if __name__=="__main__":
    r=rows(); (H/"market.json").write_text(json.dumps(r,indent=1,ensure_ascii=False)+"\n")
    with open(H/"market.csv","w",newline="") as f:
        w=csv.writer(f); w.writerow(["group","item","field","value","label","seen","url","quote","note"])
        for i in r:
            for c,x in i["cells"].items(): w.writerow([i["group"],i["name"],c,x["value"],x["label"],x.get("seen",""),x.get("url",""),x.get("quote",""),i["note"]])
    n=[x for i in r for x in i["cells"].values()]
    print(len(r),"items",len(n),"cells",{k:sum(x.get("seen","unknown")==k for x in n) for k in ("stored copy","page","index","design file","unknown")})
