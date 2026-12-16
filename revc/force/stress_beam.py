"""Challenge static correction with fast lateral changes, errors and ablations."""
import argparse
from dataclasses import replace
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import GF,EVIDENCE,OUT
from .delicate import compare as compare_step
from .finger import INPUT,FS,run
from .reference import rounded
from .traverse import Pull,compare,NEW


def erase(*families):
    def change(w,c,u):
        for key in w:
            if key.startswith(families):
                w[key]=0.
    return change


def cases():
    usual=Pull(linear=True)
    fast=replace(usual,rise=.002)
    yield "still",usual,{}
    yield "slow",replace(usual,rise=.1),{}
    yield "slope",replace(usual,tilt=.05),{}
    yield "slope01",replace(usual,tilt=.01),{}
    yield "offline",replace(usual,missing=True),{}
    yield "polarity",replace(usual,reversed=True),{}
    yield "drift",replace(usual,lag_ms=15.),{}
    yield "step",fast,{}
    yield "sooner",replace(fast,wait=0),{}
    yield "later",replace(fast,wait=7),{}
    yield "split",fast,dict(adjust=erase("compliance","stroke"))
    yield "bend",replace(fast,active=False),dict(adjust=erase("lateral"))
    yield "rigid",replace(fast,active=False),dict(adjust=erase("lateral","compliance","stroke"))
    yield "jump",replace(fast,migration=True),{}
    yield "jump_hold",replace(fast,migration=True,linear=False),{}
    yield "jump_fine",replace(fast,migration=True),dict(refine=3)


def event(i,load,p,seed=NEW,**kwargs):
    y,row,legs,model=compare(i,load,p,seed=seed,**kwargs)
    u,w,c,z=model
    m=legs[0][1]
    a,n=m["at"],m["count"]
    s=row["onset"]
    j=s+np.argmax(abs(y.actual[s:a]-y.request[s:a]))
    row.update(maximum_ms=(j-s)*1000./FS,true_gf=(y.actual[j]-y.request[j])/GF,
        at_peak_gf=(y.estimated[j]-y.request[j])/GF,
        worst_gf=max(abs(y.peak[s:a]-y.request[s:a]))/GF,
        lowest_gf=max(abs(y.least[s:a]-y.request[s:a]))/GF,
        transport_ms=p.wait,linear=int(p.linear),
        peak_beam=max(abs(y.beam_force)),not_clipped=int(not y.over[-1] and not y.digital[-1]))
    alt=u[:a+2*n].copy()
    alt[a:a+n,0]=u[a-1,0]
    # One independent repeat omits just the command added after the pull.
    check=compare_step(y,run(alt,w,c,z),**m)
    return rounded(row|check,9)


def summary(k,rows):
    def col(name):
        return np.array([r[name] for r in rows if r[name]!=None])
    def q(name,percentage=95.):
        a=abs(col(name))
        return np.percentile(a,percentage) if len(a) else None
    need(sum(col("not_clipped"))==sum(col("supported"))==len(rows),"outside calibrated cycle")
    hot=rows[int(np.argmax(col("rise_peak_gf")))]
    return rounded(dict(name=k,n=len(rows),load_N=hot["load_N"],seed=hot["seed"],
        step=sum(col("step")),hold=sum(col("hold")),both=sum(col("both")),
        stay=sum(col("settle_gf")),p95_tail_gf=q("final_error_gf"),
        p95_sensed_gf=q("final_indicated_gf"),p95_absolute_gf=q("absolute_gf"),
        p95_causal_gf=q("causal_error_gf"),p95_rise_gf=q("rise_peak_gf"),
        p95_shift_gf=q("worst_shift_gf"),most_gf=hot["rise_peak_gf"],which=hot["i"],
        sample_max_gf=max(q("worst_gf",100),q("lowest_gf",100)),
        median_ms=q("settle_ms",50),p95_ms=q("settle_ms"),
        beam_N=q("peak_beam",100),work_uJ=q("side_work_uJ",100),
        balance_nJ=q("max_balance_nJ",100)),8)


def main(record,n=24):
    data=[]
    totals=[]
    for k,p,options in cases():
        rows=[event(i,10.5,p,**options)|dict(name=k) for i in range(n)]
        data+=rows
        g=summary(k,rows)
        totals.append(g)
        print(k,g["step"],g["both"],g["stay"],
            *(round(g[key],3) for key in ("p95_tail_gf","p95_sensed_gf","p95_rise_gf","most_gf")),flush=True)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"ablate_all.csv").write_text(tab(data))
    save(EVIDENCE/"ablate.csv",tab(totals),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
