"""A simulation-only population fit and a held-out comparison in the actual servo."""
from __future__ import annotations
import argparse
import numpy as np
from . import learn,integrate as I,station as S
from .integrate import B,J,check

TRAIN=69754218
TEST=815203904


def examples():
    # Synthetic precision fixture available only for population training.
    # Shape, force and labels are distinct from all evaluation surfaces.
    rng=np.random.default_rng(TRAIN)
    n=512
    gain=1.005*(1.+.1*rng.normal(size=n))
    bias=.30*rng.normal(size=n)
    bend=.020*rng.normal(size=n)
    hys=rng.uniform(.0005,.0039,n)
    m=S.WEIGHT*(1.+rng.normal(0,.0015,n))
    slope=S.WEIGHT/(m*gain+bend*(m/7.649)**2+hys)
    phase=rng.uniform(.6,1.,n)
    play=np.zeros(n)
    last=np.tile(bias[:,None],(1,3))
    lag=last.copy()
    x=[];y=[]
    for i in range(601):
        f=phase*np.interp(i,[0,110,130,190,270,330,370,470,490,600],
                             [0,.02,.01,.12,5.,4.49,4.5,6.4,.12,0.])
        play=np.clip(play,f-.10,f+.10)
        raw=bias+gain*f+bend*(f/7.649)**2+hys*(f-play)*10+rng.normal(0,.00062,n)
        last=np.clip(last,raw[:,None]-[.05,.10,.20],raw[:,None]+[.05,.10,.20])
        lag+=(raw[:,None]-lag)*(-np.expm1(-.002/np.array([.03,.30,1.])))
        approx=(raw-bias)*slope
        if i%5==0:
            x.append(np.column_stack((raw,raw**2,last-raw[:,None],lag-raw[:,None],approx)))
            y.append(f-approx)
    return np.vstack(x),np.hstack(y)


def train():
    x,y=examples()
    # For the linear comparison fit the same bank of raw and memory
    # features including each unit's two-point estimate.
    return dict(linear=learn.ridge(x,y),network=learn.train(x,y,(16,),seed=10021,cycles=24))


def controller(m,q,arm):
    c=q.law
    slope=c["load_scale"]
    if arm=="nominal": return q.modify(law=dict(load_scale=1.))
    if arm=="personal": return q
    keys=dict(bank=1.,bk0=slope,bk2=-slope*c["tare"])
    if arm=="play":
        keys.update(bk4=.0195*slope,bk0=slope*(1.+.00195/S.WEIGHT),
                    bk2=-slope*(1.+.00195/S.WEIGHT)*c["tare"])
    elif arm=="network":
        model=m[arm]
        (w,a),(v,b)=model.params
        params=np.r_[model.center,model.width,w.ravel(),a,v.ravel(),b,model.gain,model.base]
        check(len(params)==197,"weight layout")
        keys.update(nn=1.,nn_clamp=.012,**{"nnp%d"%i:z for i,z in enumerate(params)})
    elif arm=="linear":
        model=m[arm]
        w,b=model.params[0]
        coef=w.ravel()*model.gain/model.width
        offset=(model.base+b*model.gain)[0]-coef@model.center
        keys.update(bk0=coef[0]+(1.+coef[8])*slope,bk1=coef[1],
                    bk2=offset-(1.+coef[8])*slope*c["tare"],
                    **{"bk%d"%(i+3):v for i,v in enumerate(coef[2:8])})
    else: raise ValueError(arm)
    return q.modify(law=keys)


def evaluate(i):
    q,_=S.own(J.sample(TEST,i))
    q=q.modify(law=dict(hold_delay=.80))
    rows=[]
    for arm in ("personal","nominal","linear","network","play"):
        p=controller(MODELS,q,arm)
        for k in (3,5):
            d=I.one(p,k)
            rows.append(dict(device=i,arm=arm,job=k,success=d["success"],trip=d["trip"],
                    error=d.get("relative_gf",d.get("tail_worst_gf")),bias=d.get("absolute_N")))
    return rows


def run(record=False):
    global MODELS
    models=train()
    weights={k:v.pack() for k,v in models.items()}
    MODELS={k:learn.Head.load(h) for k,h in weights.items()}
    I.save(I.ROOT/"trained.json",[weights],record)
    I.build()
    I.save(I.ROOT/"learning.jsonl",I.batch(evaluate,0,96,5),record)


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--record",action="store_true")
    run(cmd.parse_args().record)
