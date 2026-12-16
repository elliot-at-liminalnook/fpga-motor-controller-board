"""Recheck the promising strategies on held-out motions with paired replays."""
import argparse
from dataclasses import replace

import numpy as np

from ..baseline import tab,save
from ..held import need
from . import OUT,EVIDENCE
from .delicate import compare,totals,complete
from .finger import run
from .guide import Leaf
from .motion import experiment
from .mirror import ADVANCE,PAIR,DRIVE
from .reference import rounded

HELD=2200951


def uncertainty(i,seed=HELD):
    rng=np.random.default_rng(seed+117*i)
    return dict(dx=rng.uniform(-.002,.002),dy=rng.uniform(-.0015,.0015),
                off=rng.uniform(0.,.46),amp=rng.choice([-1.,1.])*rng.uniform(.63,1.26),
                drag=rng.uniform(.0002,.002),k=Leaf().k*rng.uniform(.75,1.3),
                temp=rng.uniform(-5.,8.))


def config(i,seed,base):
    u=uncertainty(i,seed)
    law=replace(base,placement=.0003,delta_x=u["dx"],delta_y=u["dy"])
    return dict(task="quick",policy=law,seed=seed,
                offset=u["off"],factor=u["amp"],temperature=u["temp"],
                opts=ADVANCE,changes=dict(guide_k=u["k"],output_dry=u["drag"]))


def pairs(y,meta,legs,model):
    moves,plan=legs
    u,w,law,z=model
    stats=complete(y,plan,moves)
    valid=stats["cycle_ok"] and not meta.get("clipped",False)
    stats["cycle_ok"]=int(valid)
    for m in moves:
        j,n=m["at"],m["count"]
        s=u[:j+2*n].copy()
        s[j:j+n,0]=u[j-1,0]
        ref=run(s,w,law,z)
        r=compare(y,ref,**m)
        yield rounded(meta|stats|r,9)


def single(i,f,name,base,seed):
    opts=config(i,seed,base)
    y,row,legs,model=experiment(i,load=f,**opts)
    u=uncertainty(i,seed)
    meta=row|dict(name=name,**u)
    return list(pairs(y,meta,legs,model))


def candidates(n=32,seed=HELD):
    for f in (4.,10.5):
        for name,s in (("pair",PAIR),("return",DRIVE),("half",replace(DRIVE,balance=.55))):
            tag=name+str(int(f))
            rows=[x for i in range(n) for x in single(i,f,tag,s,seed)]
            summary=list(totals(rows))
            print(tag,*(x["both"] for x in summary),summary[0]["all_force"],summary[0]["complete"],
                  sum(r["clipped"] for r in rows)//3,flush=True)
            yield rows,summary


def report(name,groups,record):
    groups=list(groups)
    data=[r for rows,_ in groups for r in rows]
    summary=[r for _,rs in groups for r in rs]
    need(len(data)==sum(r["n"] for r in summary),"motion replay coverage")
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/(name+"_all.csv")).write_text(tab(data))
    save(EVIDENCE/(name+".csv"),tab(summary),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    report("trim_moving",candidates(),p.parse_args().record)
