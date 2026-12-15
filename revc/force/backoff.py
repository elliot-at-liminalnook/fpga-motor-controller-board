"""Move a compliant finger to an unknown surface, then withdraw by position."""
import argparse

import numpy as np

from ..baseline import save,tab
from . import GF,EVIDENCE,OUT
from .encounter import END,EXIT,SEED,SKINS,specimen,seconds,scores,groups,approach
from .finger import run,INPUT
from .unseen import PADS,spectrum
from .hunt import FIRST

OPEN=FIRST|dict(retreat=.042,clearance=.00016)
REACH=OPEN|dict(seek=.006)
SECOND=5924786


def command(target=GF,end=END,exit=EXIT,gap=.001,**kw):
    u=approach(target,end,exit,gap,**kw)
    u[seconds(end):,list(INPUT).index("withdraw")]=1.
    return u


def attempt(i,skin,law=REACH,seed=SEED,goal=GF,end=END,exit=EXIT,
            style="mechanics",plant=None,**kw):
    gap,w=specimen(i,skin,seed,style)
    w.update(plant or {})
    r=run(command(goal,end,exit,gap,**kw),w,law,spectrum(i,True,seed))
    d=scores(r,goal,end,gap)
    k=seconds(end)
    separated=np.flatnonzero(r.peak[k:]==0.)
    d["rebound"]=int(bool(len(separated)) and np.any(r.peak[k+separated[0]:]>.2*GF))
    d["clear50"]=int(d["clear"] and d["separation_mm"]>.05)
    return r,d


def options():
    for v in (0.,.006,.012):
        for name in ("bare","firm","light"):
            yield name,"one",OPEN|dict(seek=v),GF,END
    for goal,end,name in ((.12,.45,"gentle"),(4.,.45,"pinch")):
        for cover in ("bare","firm","light"):
            yield cover,name,REACH,goal,end


def study(n=64):
    for i in range(n):
        for cover,name,law,goal,end in options():
            _,d=attempt(i,SKINS[cover],law,goal=goal,end=end)
            yield dict(i=i,material=PADS[i%8],skin=cover,load=name,
                       seek_mm_s=law["seek"]*1.e3,**d)
        if i%8==7: print("withdraw",i+1,flush=True)


def summarize(rows,keys):
    for d in groups(rows,keys):
        subset=[r for r in rows if all(r[k]==d[k] for k in keys)]
        yield dict(**d,rebound=sum(r["rebound"] for r in subset),
                   clearance=sum(r["clear50"] for r in subset))


def main(record=False):
    OUT.mkdir(exist_ok=True,parents=True)
    data=list(study())
    stat=list(summarize(data,("skin","load","seek_mm_s")))
    (OUT/"backoff.csv").write_text(tab(data))
    save(EVIDENCE/"backoff.csv",tab(stat),record)
    print(tab(stat))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
