"""Test tradeoffs between adhesion, local pressure and net force."""
import argparse
from pathlib import Path
import numpy as np
from . import EVIDENCE,OUT,sticky as s
from ..held import digest,canonical
from ..baseline import save,tab
from .reference import rounded
j=s.j

TIPS=((8.,200.),(2.,200.),(1.,200.),(.50,200.),(.25,700.))
LOADS=(0.,1.,5.,20.,40.,120.)


def cases(i):
    for radius,E in TIPS:
        for work in LOADS:
            if radius==2. or (radius==1. and work in (1.,120.)):continue
            yield "primary",radius,E,work,48,1024
        if i in (0,6,18,34,46):
            for work in (5.,20.):
                if radius in (8.,.25,.5):
                    yield "fine",radius,E,work,192,2048


def summarize(rows):
    keys=("radius_mm","E_kPa","w_mJ_m2")
    groups={}
    for row in rows:
        if row["group"]=="primary":
            groups.setdefault(tuple(row[x] for x in keys),[]).append(row)
    for key,items in groups.items():
        g=dict(zip(keys,key))|dict(total=len(items))
        for name in ("valid","hold","strict_hold","indication_ok","hit_ok","net",
                     "hold_plus","limited","free"):
            g[name]=sum(x[name] for x in items)
        for name in ("delivered_gf","mean_push_gf","tension_gf","open_pull_gf",
                     "peak_gf","peak_push_gf","adhesion_nJ","joins"):
            v=[x[name] for x in items]
            g[name+"_50"]=np.median(v)
            g[name+"_100"]=max(v)
        yield rounded(g)


def review():
    for mm,E in TIPS:
        for w in LOADS:
            yield j.Joint(mm*.001,.00020,E*1000.,w*.001).summary()


def main(record):
    directory=OUT/"tack"
    directory.mkdir(exist_ok=True,parents=True)
    rows=[]
    logs=[]
    for i in range(0,48,2):
        for name,mm,E,w,steps,nodes in cases(i):
            x,y,h=s.trial(i,mm,E,w,steps,nodes)
            case=len(rows)
            rows.append(dict(case=case,group=name,device=i,**x))
            logs.append(dict(case=case,**h))
            if i in (0,6,18) and name=="primary" and mm in (8.,.25):
                np.savez_compressed(directory/(str(case)+".npz"),**y)
        if i%6==0:print(i,len(rows),sum(x["limited"] for x in rows),flush=True)
    save(EVIDENCE/"tack.csv",tab(rows),record)
    save(EVIDENCE/"tack_summary.csv",tab(list(summarize(rows))),record)
    save(EVIDENCE/"tack_static.csv",tab(list(review())),record)
    save(EVIDENCE/"tack.json",canonical(dict(seed=s.f.b.SEED,cases=logs,inputs=s.sources(),
            source=digest(Path(__file__)))),record)


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--record",action="store_true")
    main(cmd.parse_args().record)
