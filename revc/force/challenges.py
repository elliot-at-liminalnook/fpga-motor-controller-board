"""Cases outside the original pickup comparison, including frozen valid data."""
import argparse

import numpy as np

from ..baseline import save,tab
from . import EVIDENCE,OUT
from .pickup import example,grade,tally,pickup
from .pickup_study import LIGHT
from .transfer import time

SEED=313034
COUNT=24
CONDITIONS=("matched","five","ten","twentyfive","fifty","offset","miss","heavy",
         "different","oily","stiff","sticky","blind","frozen","network","slow","slick","soft")


def changes(key,item,t,at=.8):
    p={}
    s={}
    v={}
    if key=="matched": pass
    elif key in ("five","ten","twentyfive","fifty"):
        sigma={"five":.005,"ten":.01,"twentyfive":.025,"fifty":.05}[key]
        s.update(zone_std=sigma,whole_std=np.sqrt(2.)*sigma)
    elif key=="offset":
        s.update(zero=.012,preload=-.01)
    elif key=="miss": p.update(share=0.)
    elif key=="heavy": p.update(share=.25)
    elif key=="different": p.update(mismatch=1.5)
    elif key=="oily": p.update(mismatch=.65)
    elif key=="stiff": p.update(stiffness=16500.)
    elif key=="sticky": p.update(kinetic=1.)
    elif key=="blind": s.update(blind=.17)
    elif key=="frozen": s.update(seized=.222)
    elif key=="network": s.update(cut=.222)
    elif key=="slow": s.update(wait=10.)
    elif key=="slick":
        # The main contact suddenly loses 45 percent of its grip after
        # departure. Both patches change with it. No advance warning.
        v.update(mu_a=item.mus[0]*np.where(t<at,1.,.55),mu_b=item.mus[1]*np.where(t<at,1.,.55))
    elif key=="soft": p.update(stiffness=450.)
    else: raise ValueError(key)
    return item.replace_pad(**p),s,v


def scenario(item,key,mode,preload=1.,duration=1.25,refine=1,extra=None,at=.8,**kwargs):
    item,s,v=changes(key,item,time(duration),at)
    g=pickup(item,mode,preload,duration,refine,tactile=s|(extra or {}),motion=v,**kwargs)
    return g,grade(item,g,mode)


def compare(mode,seed=SEED,size=COUNT,conditions=CONDITIONS,**kwargs):
    for key in conditions:
        rows=[]
        for j in range(size):
            e=example(j,seed)
            g,r=scenario(e,key,mode,**kwargs)
            q=g.block
            elevated=np.flatnonzero(q.height>.006)
            loss=(len(elevated)>0 and np.min(q.height[elevated[0]:])<.001)
            rows.append(dict(test=key,case=j,drop=int(loss),**r))
        yield key,rows


def results(label,mode,**options):
    for key,rows in compare(mode,**options):
        stats=tally(rows)
        out=dict(method=label,test=key,drop=sum(x["drop"] for x in rows),**stats)
        print(label,key,*(out[k] for k in ("carried","neat","thrifty","slide1","false_departure",
                                  "abort","drop","lost","median_ratio")),flush=True)
        yield out,rows


def main(record=False):
    OUT.mkdir(exist_ok=True,parents=True)
    totals=[]
    cases=[]
    for label,law in (("travel",LIGHT),("load",LIGHT|dict(arm=2.))):
        for row,traces in results(label,law):
            totals.append(row)
            cases.extend(dict(method=label,**x) for x in traces)
    (OUT/"pickup-stress.csv").write_text(tab(cases))
    save(EVIDENCE/"pickup_stress.csv",tab(totals),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(**vars(ap.parse_args()))
