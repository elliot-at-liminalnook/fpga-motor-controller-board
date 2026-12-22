#!/usr/bin/env python3
"""Fail if a table cell is not supported by our stored copy, a file changed, or a hand calculation is off.

usage: python3 check.py
Does not check: that a page is still current, that the value was read correctly from its quote,
anything seen only through the browsing tool or a search index (those are counted, not verified),
or that a board switches off when its reset line is held low (nobody has tested that).
"""
import hashlib, html, json, math, pathlib, re, sys
sys.dont_write_bytecode=True
import build
H=build.H; RAW=H.parent/"data/raw/market"
norm=lambda s: re.sub(r"\s+"," ",html.unescape(s))
def text(r):
    p=RAW/r["file"]; t=pathlib.Path(str(p)+".txt")
    return norm((t.read_text(errors="replace") if t.exists() else "")+" "+(p.read_text(errors="replace") if p.suffix!=".pdf" else ""))
def bad_cells(rows,R,cache={}):
    out=[]
    for i in rows:
        for c,x in i["cells"].items():
            if x["label"]=="unknown": continue
            if not x.get("url","").startswith("http"): out.append((i["name"],c,"no url"))
            if x["seen"]!="stored copy": continue
            s=x["source"]; cache.setdefault(s,text(R[s]))
            if x["quote"].startswith("ABSENT:"):   # an absence claim: the words must not occur in the page
                if len(cache[s])<2000 or re.search(x["quote"][7:],cache[s]): out.append((i["name"],c,"absence not supported by "+s))
                continue
            if not x["quote"] or norm(x["quote"]) not in cache[s]: out.append((i["name"],c,"quote not in "+s))
            if c=="current" and not re.search(r"rms|crest|convention|output|locked|N·m|Rms|DC|overcurrent|A \|\||100 A$|per phase",x["value"]+x.get("quote",""),re.I): out.append((i["name"],c,"no convention"))
    return out
def bad_certificates(rows,R):
    """The certificate must carry its number, date and product, and the revision list the exact version, marked valid."""
    out=[]
    for i in rows:
        c=i.get("certificate")
        if not c: continue
        a,b=text(R[c["source"]]),text(R[c["revision_source"]])
        for q,t in ((c["number"],a),("Valid until "+c["valid_until"],a),(c["quote"],a),(c["number"],b)):
            if q not in t: out.append((i["name"],"certificate",q))
        if not re.search(re.escape(c["revision_quote"])+r"\b.{0,120}?\bValid\b",b): out.append((i["name"],"revision list",c["revision_quote"]))
    return out
def bad_traces(rows,T):
    """A cell that names a connector pin must name the pin the schematic trace found."""
    out=[]
    for i in rows:
        for c,x in i["cells"].items():
            if x.get("seen")!="design file": continue
            t=T[x["source"][6:]]; pins=[p.split(".")[1].split(":")[0] for p in t["pins"]]
            if not (any(re.search(rf"\bpin {p}\b",x["value"]) for p in pins) if pins else t["change"]=="one wire to reset" and "one wire" in x["value"]): out.append((i["name"],c,"does not match trace",t["pins"],t["change"]))
    return out
LEG=(60*.08*8*.9+17.28)/.2; LEG0=(60*.08*8+17.28)/.2; ARM0=(30*.05*8+3.2)/.05   # rad/s^2
def sim(joint,key):
    """A deadline from the blind replication's simulation, full-torque fault, no gear loss."""
    d=json.loads((H.parent/"replication/cutoff/result.json").read_text())["deadlines"]
    return next(r[key] for r in d if (r["joint"],r["fault"],r["eta"])==(joint,"peak",1.0))
def main():
    R=build.receipts(); rows=build.rows(); fail=[]
    for r in R.values():
        if r["status"]!=200: continue
        p=RAW/r["file"]
        if not p.exists(): fail.append((r["id"],"missing raw file, run fetch.py")); continue
        if hashlib.sha256(p.read_bytes()).hexdigest()!=r["sha256"]: fail.append((r["id"],"hash"))
    T=build.traced(); fail+=bad_cells(rows,R)+bad_certificates(rows,R)+bad_traces(rows,T)
    if re.search(r"(?i)safe torque|\bSTO\b|\benable\b|\bdisable\b",text(R["mj-pin"])): fail.append(("moteus","the published pinouts now mention an enable or STO pin"))
    # planted faults: a wrong certificate date, a wrong hardware version and a wrong reset pin must be caught
    den=next(i for i in rows if "Denali NET" in i["name"]); mot=next(i for i in rows if "moteus-r4.11" in i["name"]); copy=lambda i: json.loads(json.dumps(i))
    x=copy(den); x["certificate"]["valid_until"]="2031-01-01"; assert bad_certificates([x],R),"planted certificate date missed"
    x=copy(den); x["certificate"]["revision_quote"]=x["certificate"]["revision_quote"][:-1]+"G"; assert bad_certificates([x],R),"planted hardware version missed"
    x=copy(mot); x["cells"]["hw_disable"]["value"]=x["cells"]["hw_disable"]["value"].replace("pin 2","pin 3"); assert bad_traces([x],T),"planted reset pin missed"
    # planted faults: a false quote and a missing quote must both be caught
    x=json.loads(json.dumps(rows[0])); x["cells"]["price1"]["quote"]="$1.23 not on the page"; assert bad_cells([x],R),"planted false quote missed"
    x["cells"]["price1"]["quote"]=""; assert bad_cells([x],R),"planted empty quote missed"
    x["cells"]["price1"]["quote"]="ABSENT:Everest"; assert bad_cells([x],R),"planted false absence missed"
    # hand calculations used in MARKET.md: (name, computed, written by hand, relative tolerance)
    for n,a,b,tol in (("45 A crest in rms",45/math.sqrt(2),31.8,.005),("60 A crest in rms",60/math.sqrt(2),42.4,.005),("18 A rms in crest",18*math.sqrt(2),25.5,.005),
        ("60 A rms in crest",60*math.sqrt(2),84.9,.005),
        ("rail 50.4 to 54 V, 470 uF, 250.2 W, us",.5*470e-6*(54**2-50.4**2)/250.2*1e6,353,.005),
        ("rail reached in 4.8 ms, V",math.sqrt(50.4**2+2*250.2*4.8e-3/470e-6),87.4,.005),
        ("energy in 4.8 ms, J",250.2*4.8e-3,1.20,.005),("stored at 42 V, J",.5*470e-6*42**2,.415,.005),
        ("tip travel at steady 4 rad/s in 4.8 ms, mm",4*.4*4.8,7.68,.005),("same in 50 ms, mm",4*.4*50,80,.005),
        # stuck full-torque fault, a = (torque + load) / inertia, from revb/profiles.json at e77d0b55
        ("leg fault adds in 4.8 ms, mm at 0.4 m",.4*.5*LEG*4.8e-3**2*1e3,1.19,.01),("in 50 ms, with gear loss",.4*.5*LEG*.05**2*1e3,130,.01),("in 50 ms, no gear loss",.4*.5*LEG0*.05**2*1e3,139,.01),
        ("leg, ms to 1 degree: hand against simulation",math.sqrt(2*math.radians(1)/LEG0)*1e3,sim("leg","x1"),.03),("arm, ms to doubled energy: hand against simulation",(2**.5-1)*5/ARM0*1e3,sim("arm","ke2"),.03),
        ("leg limit as printed, ms",sim("leg","x1"),11.2,.01),("arm limit as printed, ms",sim("arm","ke2"),6.9,.01),("Everest NET price against moteus-r5",645.22/89,7.2,.01),
        ("2 % of 18.7 A, mA",.02*18.7e3,374,.005),("374 mA at the H joint, N m",.374*.08*8,.239,.005),
        ("48 axes of 96 bytes at 100 Mbit/s, us",48*96*8/100,368.6,.005)):
        if abs(a/b-1)>tol: fail.append((n,a,b))
    n=[c for i in rows for c in i["cells"].values()]
    print(len(R),"receipts,",len(rows),"items,",sum(c.get("seen")=="stored copy" for c in n),"cells matched to stored text,",sum(c.get("seen")=="design file" for c in n),"matched to a schematic trace,",sum(c.get("seen") in("page","index") for c in n),"cells not independently checkable,",sum(c["label"]=="unknown" for c in n),"unknown")
    for f in fail: print("FAIL",f)
    return bool(fail)
if __name__=="__main__": sys.exit(main())
