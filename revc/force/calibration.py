"""Blind load histories on the simulated weighing fixture.

Every estimator sees the same readings. Unknown material parameters,
internal strain history and true temperatures stay on the plant side.
These are sensitivity cases, never a distribution of purchased devices.
"""
import argparse
from functools import lru_cache
import numpy as np

from ..baseline import tab,save
from ..held import need
from . import OUT,EVIDENCE,GF
from .stand import measure,features,Spec,BUDGET,FIT,FS,check_range
from .weights import SEED,fits,installed,exposure,tare,ramp,STABLE,WARM,GRADIENT
from .reference import rounded


@lru_cache(maxsize=4)
def trajectory(load):
    """Approach, reverse a quarter gram, increase, dwell, unload and repeat."""
    values=(0.,GF,1.25*GF,GF,.05,load,load+GF,load,.12,GF,1.25*GF,GF,0.)
    profile=[(f,.50 if j==5 else .20) for j,f in enumerate(values)]
    f,stable=ramp(profile)
    end=np.array([s.stop for s in stable])
    windows=end[:,None]+np.arange(-round(.045*FS),0)
    return f,windows,np.array(values)


def assess(estimate,actual):
    """Mean error and both directions of all three adjustments."""
    error=(estimate-actual)/GF
    correction=error[[2,6,10],None]-error[[[1,3],[5,7],[9,11]]]
    scale=np.array([.25,1.,.25])[:,None]
    worst=max(abs(error))
    fraction=np.max(abs(correction/scale))
    return dict(zero=error[0],start=error[1],high=error[5],back=error[9],off=error[-1],
        hysteretic=error[9]-error[1],peak=worst,rms=np.sqrt(np.mean(error**2)),
        adjust=np.max(abs(correction)),relative=fraction,
        light=max(abs(error[1:4])),heavy=max(abs(error[5:8])),late=max(abs(error[9:12])),
        sign=int(np.min(correction+scale)>0.),step=int(fraction<=.25),
        within=int(worst<=.25),both=int(worst<=.25 and fraction<=.25),one=int(worst<=1.))


def trials(name,seed,ambient,ext,load=4.,compare=False):
    spec=name if isinstance(name,Spec) else BUDGET[name]
    f,windows,actual=trajectory(load)
    check_range(spec,f)
    w=installed(spec,seed,ext)
    true,probe=exposure(len(f),seed,ext)
    laws=fits(spec,seed)
    y=measure(w,laws["span"],f,true,thermometer=probe)
    need(not y.overload[-1],"disconnected stand outside range")
    m=features(y)[windows].mean(axis=1)
    span=y.calibrated[windows].mean(1)
    common=dict(cell=spec.name if isinstance(name,Spec) else name,seed=seed,ambient=ambient,load_N=load,
        initial_K=true[0],gradient_K=probe[0]-true[0],rise_K=true[-1]-true[0])
    for key,c in laws.items():
        prediction=span+m@np.array([c.get(k,0.) for k in FIT])
        if compare:
            test=measure(w,c,f,true,thermometer=probe)
            need(np.max(abs(prediction-test.calibrated[windows].mean(1)))<1.e-12,"fit replay")
        yield rounded(common|dict(fit=key)|assess(prediction,actual),9)
        if key in ("span","thermal","history"):
            zero=tare(w,c,true[0],probe[0])["cal_tare"]
            yield rounded(common|dict(fit=key+"_zero")|assess(prediction-zero,actual),9)


def aggregate(rows):
    n=len(rows)
    def v(k): return np.array([r[k] for r in rows])
    def q(k,p=95): return np.percentile(abs(v(k)),p)
    def count(k): return int(sum(v(k)))
    def worst(k): return rows[np.argmax(abs(v(k)))]["seed"]
    meta={k:rows[0][k] for k in ("cell","ambient","load_N","fit")}
    need(len({r["seed"] for r in rows})==n and
         all(all(r[k]==a for k,a in meta.items()) for r in rows),"pooled cases")
    return rounded(meta|dict(n=n,**{k:count(k) for k in ("sign","step","within","both","one")},
        peak50_gf=q("peak",50),peak95_gf=q("peak"),rms95_gf=q("rms"),max_gf=q("peak",100),
        start95_gf=q("start"),high95_gf=q("high"),back95_gf=q("back"),
        off95_gf=q("off"),memory95_gf=q("hysteretic"),adjust95_gf=q("adjust"),
        step95_fraction=q("relative"),worst_seed=worst("peak"),worst_step_seed=worst("relative")),7)


def scenarios(name,seed,i):
    for ambient,ext in (("stable",STABLE),("warm",WARM),("gradient",GRADIENT)):
        yield from trials(name,seed,ambient,ext,compare=i==0 and ambient=="warm")
        if ambient=="warm" and name!="small":
            yield from trials(name,seed,ambient,ext,10.5)


def evaluate(record,n=64,first=SEED):
    data=[]
    totals=[]
    for name in BUDGET:
        groups={}
        for i in range(n):
            for row in scenarios(name,first+17*i,i):
                key=(row["ambient"],row["load_N"],row["fit"])
                groups.setdefault(key,[]).append(row)
                data.append(row)
        for group in groups.values():
            result=aggregate(group)
            totals.append(result)
            if result["ambient"]=="warm" and result["fit"]=="history_zero":
                print(name,result["load_N"],result["both"],result["peak95_gf"],
                      result["memory95_gf"],result["adjust95_gf"],flush=True)
    need(sum(r["n"] for r in totals)==len(data)==(4*len(BUDGET)-1)*8*n,"calibration coverage")
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"calibration_all.csv").write_text(tab(data))
    save(EVIDENCE/"calibration.csv",tab(totals),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    evaluate(p.parse_args().record)
