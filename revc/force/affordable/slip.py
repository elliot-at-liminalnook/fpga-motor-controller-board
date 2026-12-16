"""How useful is cheap tactile telemetry for warning of a labeled slip?

All operations between the input and a warning are causal. A recording,
including all four trials on its object, is held out as a unit. The separate
no-slip recording is blind to training, feature scaling and threshold choice.
"""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import json
import numpy as np

from . import EVIDENCE
from . import public
from .learn import train, Head, check
from ..reference import rounded
from ...baseline import tab, save

# PCG64(12172026) permutation of sorted file stems, four by four.
FOLDS=(
    ("elastic","grappe","carambole","foam"),
    ("tissues","book","gluestick","ball"),
    ("cable","cork","cup","foam_filter"),
    ("socks","cream","bottle","apple"),
)
STATIC="no_slip"
# Always use the same sensor indices. Never choose a subset on a test object.
CONFIGS=("still","energy","one","pair","five","common","linear")


@dataclass(frozen=True)
class Capture:
    name: str
    time: np.ndarray
    signals: np.ndarray
    labels: np.ndarray


def read(record):
    record.acquire()
    with record.local.open(newline="") as f:
        rows=csv.reader(f)
        check(next(rows)==["log_time"]+[f"mag{i}_{c}" for i in range(1,6) for c in "xyz"]+["slip"], "schema")
        rows=list(rows)
    times=np.array([r[0] for r in rows],dtype="datetime64[ns]").astype(np.int64)
    times=(times-times[0])*1.e-9
    z=np.asarray([r[1:] for r in rows],dtype=float)
    check(np.all(np.diff(times)>0) and np.all(np.isfinite(z)) and
          np.all(np.isin(z[:,-1],[0.,1.])),"time or labels")
    return Capture(record.local.stem,times,z[:,:15].reshape(-1,5,3),z[:,-1].astype(bool))


def sets(fold):
    test=FOLDS[fold]
    valid=FOLDS[(fold+1)%4]
    fit=FOLDS[(fold+2)%4]+FOLDS[(fold+3)%4]
    check(len(set(fit+valid+test+(STATIC,)))==17,"leakage between folds")
    return fit,valid,test


def before(t,span):
    return np.maximum(0,np.searchsorted(t,t-span,side="right")-1)


def mean_past(t,z,span):
    # Window over previous samples, including this one.
    left=np.searchsorted(t,t-span,side="left")
    right=np.arange(len(t))+1
    sums=np.concatenate([np.zeros_like(z[:1]),np.cumsum(z,axis=0)])
    shape=(len(z),)+(1,)*(z.ndim-1)
    return (sums[right]-sums[left])/(right-left).reshape(shape)


def norm(x):
    return np.sqrt((x*x).mean(axis=(1,2)))


def inputs(t,b,variant):
    # Magnetic field units are as supplied. The collection was reset between
    # trials. No label, object ID, frame number, or time of day is used.
    if variant=="one":
        b=b[:,0:1,:]
    elif variant=="pair":
        b=b[:,(0,4),:]
    elif variant=="common":
        b=b-b.mean(axis=1,keepdims=True)
    short=mean_past(t,b,.018)
    prior=short[before(t,.045)]
    amp=norm(short)
    shift=norm(short-prior)
    if variant=="energy":
        return ((shift/(20.+amp))*(amp/(40.+amp)))[:,None]
    if variant=="still":
        return np.zeros((len(t),1))
    result=[amp,shift,norm(short-mean_past(t,b,.09)),norm(short-b)]
    for span in (.035,.095,.21,.39):
        x=short[before(t,span)]
        n=norm(x)
        change=norm(short-x)
        # A large change after a loaded period looks different from closure.
        result.extend([n,change,change/(10.+n),mean_past(t,shift,span),
            np.maximum(0.,change-np.abs(amp-n))])
    return np.log1p(np.column_stack(result))


def runs(y):
    return np.flatnonzero(np.diff(np.r_[False,y,False].astype(int))).reshape(-1,2)


def process(t,p):
    return mean_past(t,p,.025)


def event_times(t,alert,dead=.30):
    # A latched event is counted once. Re-arm only after the quiet period.
    edges=runs(alert)
    if not len(edges):
        return np.array([],int)
    return edges[np.r_[True,t[edges[1:,0]]-t[edges[:-1,1]-1]>=dead],0]


def measure(capture,p,threshold):
    t,y=capture.time,capture.labels
    active=p>=threshold
    alarms=event_times(t,active)
    boundaries=runs(y)
    spans=[]
    for i,(a,b) in enumerate(boundaries):
        if a==0:
            # No previous observation. Keep the interval in frame scores.
            continue
        hits=alarms[(alarms>=a)&(alarms<b)]
        delay=round(1000.*(t[hits[0]]-t[a]),6) if hits.size else None
        spans.append(dict(event=i,manual_s=t[a],delay_ms=delay if delay is not None else "",
            already_active=int(active[a-1]),duration_ms=1000*(t[b-1]-t[a])))
    return dict(samples=len(y),positives=int(y.sum()),tp=int(np.count_nonzero(active&y)),
        fp=int(np.count_nonzero(active&~y)),seconds=t[-1],
        false_starts=int(np.sum(~y[alarms])),events=len(spans),
        unobserved=len(boundaries)-len(spans),hits=sum(s["delay_ms"]!="" for s in spans),
        **{f"by_{ms}":sum(s["delay_ms"]!="" and s["delay_ms"]<=ms for s in spans)
            for ms in (50,100,250)}),spans


def totals(rows):
    keys=("samples","positives","tp","fp","seconds","false_starts","events","unobserved","hits","by_50","by_100","by_250")
    v={key:sum(row[key] for row in rows) for key in keys}
    y,n,tp,fp=v["positives"],v["samples"],v["tp"],v["fp"]
    return dict(**v,accuracy=1.-(y-tp+fp)/n,precision=tp/max(1,tp+fp),
        recall=tp/max(1,y),f1=2*tp/max(1,y+tp+fp),
        false_per_minute=v["false_starts"]*60/v["seconds"])


def choose(captures,scores,valid,mode):
    # Fixed development rule. One operating point maximizes frame F1. The
    # other prefers new alarms within 250 ms at <=2 false starts per minute.
    pool=np.concatenate([scores[name] for name in valid])
    candidates=np.unique(np.r_[np.quantile(pool,np.linspace(.45,.9995,56)),np.inf])
    selected=None
    for value in candidates:
        v=totals([measure(captures[k],scores[k],value)[0] for k in valid])
        if mode=="guarded" and v["false_per_minute"]>2.:
            continue
        rank=(v["by_250"] if mode=="guarded" else 0, v["f1"],-v["false_starts"],value)
        if selected is None or rank>selected[0]:
            selected=rank, value
    return float(selected[1]) if np.isfinite(selected[1]) else 1.e6


def fit_one(captures,features,fold,variant):
    fit,valid,test=sets(fold)
    model=None
    if variant not in ("energy","still"):
        x=np.vstack([features[k][::3] for k in fit])
        y=np.concatenate([captures[k].labels[::3] for k in fit])
        model=train(x,y,hidden=() if variant=="linear" else (16,),
                    binary=True,cycles=22,batch=256,seed=1641+fold,step=.009)
    scores={}
    for k in (*valid,*test,STATIC):
        z=features[k]
        p=z if model is None else model(z)
        scores[k]=process(captures[k].time,p[:,0])
    return model,scores


def estimate(captures,variants=CONFIGS):
    details,events,params=[],[],{}
    for variant in variants:
        features={name:inputs(c.time,c.signals,variant) for name,c in captures.items()}
        for fold in range(4):
            fit,valid,test=sets(fold)
            model,scores=fit_one(captures,features,fold,variant)
            spec=dict(train=fit,valid=valid,test=test,weights=model.pack() if model else None)
            for mode in ("balanced","guarded"):
                cutoff=1. if variant=="still" else choose(captures,scores,valid,mode)
                spec[mode]=cutoff
                for obj in (*test,STATIC):
                    result,delays=measure(captures[obj],scores[obj],cutoff)
                    row=dict(variant=variant,operating=mode,fold=fold,object=obj)
                    details.append(rounded(dict(**row,threshold=cutoff,**result)))
                    for timing in delays:
                        events.append(rounded(dict(**row,**timing)))
            params[variant+str(fold)]=spec
            if model:
                for k in test:
                    check(np.array_equal(Head.load(spec["weights"])(features[k]),model(features[k])),
                          "reload drift")
        print("fit",variant,flush=True)
    result=[]
    for variant in variants:
        for mode in ("balanced","guarded"):
            group=[r for r in details if r["variant"]==variant and r["operating"]==mode]
            held=totals([r for r in group if r["object"]!=STATIC])
            quiet=[r["false_starts"] for r in group if r["object"]==STATIC]
            row=rounded(dict(variant=variant,operating=mode,**held,quiet_min=min(quiet),quiet_max=max(quiet)))
            check(row["events"]==63 and row["unobserved"]==1,"manual interval count")
            result.append(row)
    return result,details,events,params


def load():
    files=[r for r in public.records() if r.source=="pollen"]
    captures={r.local.stem:read(r) for r in files}
    check(set(captures)=={k for group in FOLDS for k in group}|{STATIC},"missing object")
    return captures


def run(record=False):
    summary,details,spans,stored=estimate(load())
    print(tab(summary))
    for name,rows in (("slip_summary",summary),("slip_trials",details),("slip_events",spans)):
        save(EVIDENCE/(name+".csv"),tab(rows),record)
    save(EVIDENCE/"slip_models.json",json.dumps(stored,separators=(",",":"),sort_keys=True,allow_nan=False)+"\n",record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    run(p.parse_args().record)
