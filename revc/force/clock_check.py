"""Recreate the old arithmetic only on the 106 completed coarse-grid trials.

This comparison never disables the existing timing check. The original
implementation's next (finer grid) trial failed it and is not a reference.
"""
import argparse
from itertools import islice
import json
import numpy as np

from . import mounted_count as m,residual as r,OUT,EVIDENCE
from ..held import need,data_hash,canonical,digest
from ..baseline import tab,save

N=106
SAMPLE=(1,5,36,89)
FIXED=("target","trip","reason","decision","voltage","force","light","peak","touch","arrived")
TABLE=EVIDENCE/"clock_check.csv"


def compare(run,old,new):
    need(len(new)==85 and old.keys()==new.keys(),"channel list")
    need(all(np.isfinite(old[k]).all() and old[k].shape==new[k].shape for k in old),"signal grid")
    fingerprints={k:data_hash(u.tobytes()) for k,u in old.items()}
    drift={k:np.nonzero(old[k]!=new[k])[0] for k in old}
    changed=[k for k in old if len(drift[k])]
    need(not set(changed).intersection(FIXED),"a force, voltage or veto changed")
    trip=int(new["trip"][-1])
    first=min((int(drift[k][0]) for k in changed),default=-1)
    need(first==-1 or 0<=trip<first,"clock changed the live trial")
    def error(k):
        return f"{max(abs(new[k]-old[k])):.10g}"
    return dict(case=run["case"],group=run["group"],device=run["device"],
          before=data_hash(canonical(fingerprints).encode()),
          after=data_hash(canonical(run["signals"]).encode()),trip=trip,first=first,
          n=len(changed),base_m=error("base"),nose_m=error("nose"),
          reading_m=error("position"),drive_A=error("current"),request_A=error("request"))


def earlier(runs,selected):
    with m.q.p.fixture(m.x.install) as (wd,tool,info):
        prior=json.loads((EVIDENCE/"quieten.json").read_text())["fixture"]
        need(digest(wd/"plant/flex_arm.hpp")==prior["plant/flex_arm.hpp"],"different original clock")
        for run,(label,i,(t,model,panel,_)) in zip(runs,islice(m.cases(),N),strict=True):
            if run["case"] not in selected:continue
            need(label==run["group"] and i==run["device"] and
                 data_hash(t.line().encode())==run["stimulus"],"different test")
            d,z,_=m.q.packet(wd,tool,t)
            m.q.score(t,model,d,z)
            yield run,m.q.m.capture(d,z)


def saved(runs):
    # Only the original first-run archives (used for the initial receipt).
    for run in runs:
        with np.load(OUT/"mounted_prior"/(str(run["case"])+".npz"),allow_pickle=False) as archive:
            yield run,{k:archive[k] for k in archive.files}


def main(prior=False,record=False,sample=False):
    need(not (sample and (record or prior)),"sample is a fresh verification only")
    receipts=json.loads((EVIDENCE/"mounted_count.json").read_text())["cases"][:N]
    need(len(receipts)==N and receipts[-1]["case"]==105,"trial range")
    keys=SAMPLE if sample else range(N)
    pairs=saved(receipts) if prior else earlier(receipts,keys)
    rows=[]
    for run,old in pairs:
        row=compare(run,old,r.evidence("mounted_count",run))
        print(row["case"],row["n"],row["trip"],row["first"],flush=True)
        rows.append(row)
    need([a["case"] for a in rows]==list(keys),"partial receipt")
    if sample:
        table=r.read("clock_check")
        need(all({k:str(v) for k,v in q.items()}==table[q["case"]] for q in rows),"changed clock sample")
    else:save(TABLE,tab(rows),record)
    print(len(rows),"clock cases compared",sum(a["n"]==0 for a in rows),"fully identical")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--saved",action="store_true",help="inspect archived pre-correction traces")
    cli.add_argument("--sample",action="store_true",help="only rebuild the four named cases")
    cli.add_argument("--record",action="store_true")
    args=cli.parse_args()
    main(args.saved,args.record,args.sample)
