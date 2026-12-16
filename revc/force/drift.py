"""Challenge optical cancellation without narrowing either drift distribution."""
from dataclasses import replace
import argparse
from pathlib import Path
import numpy as np
from scipy.special import ndtr,ndtri
from ..baseline import save,tab
from ..held import canonical,digest,need
from . import EVIDENCE,OUT,feather_study as s
from .reference import rounded
a=s.a
SEED=3376585
SPREAD=5.e-6
CORR=(0.,.5,.85,.95,.98,1.)
LEVELS=(.025,.05)


def mirror(x,y,opposite):
    # A Gaussian copula keeps each uniform marginal on the full interval.
    # Correlation of its normal inputs differs from the desired uniform one.
    need(-1.<=opposite<=1. and max(abs(x),abs(y))<SPREAD,"drift limits")
    if opposite==0.:return y
    if abs(opposite)==1.:return -opposite*x
    alpha=2.*np.sin(-opposite*np.pi/6.)
    X,Y=ndtri(.5+.5*np.array([x,y])/SPREAD)
    z=alpha*X+np.sqrt(1.-alpha**2)*Y
    return SPREAD*(2.*ndtr(z)-1.)


def change(m,i,strength,asymmetric=False):
    near=m.t.model
    back=m.other.actual
    opposite=mirror(near.slide,back.slide,strength)
    other=replace(back,slide=opposite)
    if asymmetric:
        u=np.random.default_rng([SEED,i,587]).uniform
        span=u(.40,1.50)
        near=replace(near,end=span)
        other=replace(other,end=span*u(.65,1.35))
    return replace(m,t=replace(m.t,model=near),other=replace(m.other,actual=other))


def trials(i,m):
    for v in LEVELS:
        opts=dict(target=v,wait=1.32 if v==.025 else .75)
        base=s.strategy(m,i,"native",v,SEED)
        for rho in CORR:
            yield "mirrored",rho,change(base,i,rho),opts
        for rho in (0.,.85,1.):
            yield "uneven",rho,change(base,i,rho,True),opts
        yield "reverse",-1.,change(base,i,-1.),opts
        yield "earlier",.85,a.reference_pair(base,-1,.85),opts
        yield "faster",.95,a.plan(change(base,i,.95),push=.0007,
               arrival=.3*v,control=a.Law(70.)),opts


def physical(m,y,row):
    # Residual in displacement units. The estimator sees no drift values.
    n=int(np.argmax(y["target"]<0.))
    t=np.arange(n)*a.s.FRAME
    q,g=m.t.model,m.other.actual
    bias=.5*(q.slide*np.minimum(1.,t/q.end)+g.slide*np.minimum(1.,t/g.end))
    return rounded(dict(near_end=q.end,far_end=g.end,near_um=1.e6*q.slide,
        far_um=1.e6*g.slide,residual_um=1.e6*np.mean(bias[-1600:]),
        worst_um=1.e6*max(abs(bias)),drift_gf=m.t.head.skin*np.mean(bias[-1600:])/s.GF,
        actual_bias_gf=row["seen_gf"]-row["delivered_gf"]))


def main(record):
    rows=[]
    logs=[]
    cache=OUT/"drift"
    cache.mkdir(exist_ok=True,parents=True)
    for i in range(48):
        m,history=a.upright(i,SEED)
        signals=[]
        for name,rho,model,p in trials(i,m):
            j=len(rows)
            x,y,h=a.absolute(model,**p)
            q=physical(model,y,x)
            rows.append(dict(case=j,device=i,group=name,rho=rho,**q,**s.fields(x,y,model),**x))
            signals.append(dict(case=j,**h))
            if i in (0,1,2,3,7,11) and name in ("mirrored","uneven") and rho in (0.,.85,1.):
                np.savez_compressed(cache/(str(j)+".npz"),**y)
        logs.append(dict(device=i,assembly=history,signals=signals))
        if i%3==0:print(i,len(rows),sum(x["strict"] for x in rows),flush=True)
    outputs=list(s.summarize(rows,("group","rho","target_gf","surface")))
    save(EVIDENCE/"drift.csv",tab(rows),record)
    save(EVIDENCE/"drift_summary.csv",tab(outputs),record)
    save(EVIDENCE/"drift.json",canonical(dict(study=digest(Path(__file__)),
          cases=logs,inputs=a.sources(),scenarios=digest(Path(s.__file__)),seed=SEED)),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    main(cli.parse_args().record)
