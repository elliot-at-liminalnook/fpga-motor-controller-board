"""A deliberately small challenger on recorded tangential forces.

No time-since-motion feature. Only the training-fold optimizer sees
any labels. An alarm ends the trial, so early mistakes stay mistakes.
"""
import argparse
import hashlib

import numpy as np

from ..held import need
from ..baseline import save,tab
from . import EVIDENCE
from .pillars import N,NS,START,T,markers,read
from .reference import rounded

PERIOD=5
TIMES=np.arange(START+PERIOD-1,T,PERIOD)
LEAD=20
K=5


def assignment():
    def order(x):
        return hashlib.sha256(f"papill-replay-20261215/{x}".encode()).digest()
    which=np.zeros(N,dtype=int)
    for a,b in ((0,NS),(NS,NS+15),(NS+15,N)):
        for j,i in enumerate(sorted(range(a,b),key=order)):
            which[i]=j%K
    return which


def block_median(x,end,n):
    need(x.ndim==4 and x.shape[2]==2 and 0<n<=1+end.min()
         and end.max()<x.shape[-1],"input support")
    # Five consecutive samples per block. Block median suppresses
    # isolated large excursions without looking ahead.
    return np.median(np.stack([x[:,:,:,end-j] for j in range(n)],axis=0),axis=0)


def rates(x,lag):
    return x[...,2*lag:]-x[...,lag:-lag],x[...,lag:-lag]-x[...,:-2*lag]


def indicators(v,u,minimum):
    a=np.sum(u*u,axis=2)
    b=np.sum(v*u,axis=2)
    c=np.sum(v*v,axis=2)
    # Is one shearing point relaxing while at least two others
    # continue to load? A sudden halt everywhere should score low.
    signal=np.clip((np.sqrt(a)-minimum*.65)/minimum,0.,1.)
    hold=np.clip(b/(a+1e-18),0.,1.)*signal
    decel=np.clip(1.-b/(a+1e-18),0.,1.)*signal
    together=np.sort(hold,axis=1)[:,-2]
    lost=np.max(decel,axis=1)
    # The same exercise on the total two shear channels.
    x=u.sum(1)
    y=v.sum(1)
    norm=(x*x).sum(1)
    common=np.clip((norm-(x*y).sum(1))/(norm+1e-18),0.,1.)
    common*=np.clip(np.sqrt(norm)/(3.*minimum)-.65,0.,1.)
    # Control for motion continuing past the short stop controls.
    motion=np.sqrt(c.mean(1))
    return {"aggregate":common,"any_point":lost,"mixed":np.minimum(lost,together),
            "motion":motion}


def scores(x,times=TIMES,lag=6,minimum=.012,period=PERIOD):
    need(x.shape[1:3] in ((9,2),(8,2)) and lag>=1 and minimum>0 and
         np.all(np.diff(times)==period),"time grid")
    end=np.arange(times[0]-2*lag*period,times[-1]+1,period)
    m=block_median(x,end,period)
    return indicators(*rates(m,lag),minimum)


def persist(s,n):
    need(0<n<=s.shape[1],"persistence")
    v=s.copy()
    for j in range(1,n):
        v[:,j:]=np.minimum(v[:,j:],s[:,:-j])
    v[:,:n-1]=0.
    return v


def first(s,threshold,times=TIMES):
    z=s>=threshold
    return np.where(z.any(1),times[z.argmax(1)],T)


def metrics(alarm,start,end):
    rows=start<T
    valid=alarm<T
    prior=(alarm<start)&rows
    before=alarm+LEAD<=end
    timely=(alarm>=start)&before
    plus=(alarm>=start-300)&before
    delay=alarm[timely]-start[timely]
    head=end[timely]-alarm[timely]
    return rounded(dict(n=int(rows.sum()),controls=int((~rows).sum()),
          premature=int(prior.sum()),in_window=int(timely.sum()),
          late=int((valid&~prior&rows&~before).sum()),miss=int((~valid&rows).sum()),
          stop_fp=int((valid&~rows).sum()),tolerant=int(plus.sum()),
          delay_ms=np.median(delay) if delay.size else None,
          lead_ms=np.median(head) if head.size else None,
          shortest_lead_ms=head.min() if head.size else None),7)


def select(s,start,end,levels,times=TIMES):
    # Maximize balanced recall in a strict onset/lead window.
    # A missed stop counts as much as a missed slip, per class.
    best=None
    for level in levels:
        t=first(s,level,times)
        tp=int(((t>=start)&(t+LEAD<=end)).sum())
        fp=int(((t<T)&(start==T)).sum())
        objective=tp*int((start==T).sum())-fp*int((start<T).sum())
        key=(objective,-fp,-int(((t<start)&(start<T)).sum()),level)
        if best is None or key>best:
            best=key
    return best[-1]


def cross(s,start,end,levels,fold):
    alarm=np.full(len(s),T)
    thresholds=[]
    for k in sorted(set(fold)):
        train=fold!=k
        threshold=select(s[train],start[train],end[train],levels)
        alarm[~train]=first(s[~train],threshold)
        thresholds.append(float(threshold))
    return alarm,thresholds


def detectors():
    # lag in blocks, statistic, persistence, first pillar. The last
    # two designs ignore the central pillar for transfer to the gripper.
    return {"sum":(10,"aggregate",4,0),"any":(10,"any_point",3,0),
            "motion":(6,"motion",24,0),"fast":(6,"mixed",3,0),
            "spatial":(10,"mixed",6,0),"outer":(10,"mixed",6,1),
            "rapid_outer":(6,"mixed",3,1)}


def levels(key):
    grid=np.arange(.1,1.02,.025)
    if key=="motion": grid=np.geomspace(.003,.19,40)
    return grid


def bank(x,times=TIMES):
    for lag,i in sorted(set((d[0],d[-1]) for d in detectors().values())):
        r=scores(x[:,i:],times,lag)
        for key,(n,field,d,p) in detectors().items():
            if n==lag and p==i:
                yield key,persist(r[field],d)


def batch(x):
    block=[dict(bank(x[k:k+12])) for k in range(0,len(x),12)]
    return {k:np.concatenate([d[k] for d in block]) for k in block[0]}


def summary(scores,y):
    _,start,end=markers(y)
    fold=assignment()
    stats=[]
    decisions=[]
    for key,s in scores.items():
        threshold=select(s,start,end,levels(key))
        alarm,lo=cross(s,start,end,levels(key),fold)
        full=y.any(2).all(1)
        row=dict(signal=key,level=float(threshold),**metrics(alarm,start,end),
                 n_all=int(full.sum()),
                 success_all=int((full&(alarm>=start)&(alarm+LEAD<=end)).sum()),
                 **{f"fold_{k}":x for k,x in enumerate(lo)})
        for j,t in enumerate(alarm):
            decisions.append(dict(signal=key,index=j,fold=fold[j],threshold=round(lo[fold[j]],8),
                 alarm_ms=None if t>=T else t,first_ms=None if start[j]>=T else start[j],
                 last_ms=None if end[j]<0 else end[j],complete=int(full[j]),
                 control=int(start[j]==T),premature=int(t<start[j] and start[j]<T),
                 in_window=int(start[j]<=t<=end[j]-LEAD)))
        stats.append(rounded(row,8))
    return stats,decisions


def main(record=False):
    x,y=read()
    a,b=summary(batch(x),y)
    save(EVIDENCE/"slip.csv",tab(a),record)
    save(EVIDENCE/"slip_alarms.csv",tab(b),record)
    print(tab(a))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
