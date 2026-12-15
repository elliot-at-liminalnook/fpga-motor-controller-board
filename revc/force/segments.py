"""Test pooled tactile channels on both Wang recordings.

This is a post-hoc exploration. The first, frozen cross-sensor results
are in transfer_slip. Nothing here controls the simulated robot.
"""
import argparse

import numpy as np

from . import EVIDENCE,OUT
from .gripping_data import check
from .pillars import read,markers,T,START
from .slip import persist
from .transfer_slip import grade,window,summarize
from ..held import need
from ..baseline import save,tab

# A frame summarizes five samples. The gate compares the change
# since arming with an RMS level across the eight outer sensors.
SCALES=((7,.56,4,.008),(15,.56,5,.011))
MODES=("single","both","pooled","adjacent","two","sparse","mixed","gated")


def channels(y,mode):
    need(y.ndim==3 and y.shape[0:2]==(8,2),"eight two-axis channels")
    if mode in ("pooled","adjacent","two"):
        n=2 if mode=="two" else 4
        # Normalize white input noise when summing independent readouts.
        # Pool indexed groups. The spatial hardware wiring is unverified.
        if mode=="adjacent":
            return y.reshape(n,8//n,2,-1).sum(1)/np.sqrt(8/n)
        return y.reshape(8//n,n,2,-1).sum(0)/np.sqrt(8/n)
    if mode=="sparse":
        return y[::2]
    return y


def activity(y,arm):
    need(y.shape[-1]>arm>=80,"tactile arm window")
    reference=y[...,arm-80:arm]
    zero=np.median(reference,axis=-1,keepdims=True)
    motion=np.sqrt(np.mean(np.sum((y-zero)**2,axis=1),axis=0))
    robust=1.4826*np.median(np.abs(reference-zero),axis=-1)
    return motion,np.linalg.norm(robust,axis=1)


def evidence(y,arm,scales=SCALES,required=.100):
    m,sigma=activity(y,arm)
    need(arm>=max(2*s[0]+s[2] for s in scales),"initial support")
    votes=[]
    for lag,level,duration,floor in scales:
        v=y[...,2*lag:]-y[...,lag:-lag]
        u=y[...,lag:-lag]-y[...,:-2*lag]
        norm=np.sum(u*u,axis=1)
        projection=np.sum(v*u,axis=1)/(norm+1.e-18)
        active=np.clip(np.sqrt(norm)/np.maximum(floor,2.7*sigma[:,None])-.65,0.,1.)
        residual=np.clip(projection,0.,1.)
        lost=np.max(active*(1.-residual),axis=0)
        loading=np.sort(active*residual,axis=0)[-2 if len(y)>=5 else -1]
        score=np.minimum(lost,loading)
        ok=(score>=level)&(m[2*lag:]>=required)
        # Start persistence at arming, including only past differences.
        ok[:arm-2*lag]=False
        hit=persist(ok[None],duration)[0]
        votes.append((np.pad(hit,(2*lag,0)),2*lag+duration))
    return votes


def alarm(t,x,arm,mode):
    need(mode in MODES and len(t)==len(x) and x.shape[1:]==(8,2),"sensor frame")
    block=len(t)//5
    last=np.arange(4,5*block,5)
    v=np.median(x[:5*block].reshape(block,5,8,2),axis=1).transpose(1,2,0)
    y=channels(v,mode)
    scales=SCALES if mode!="single" else ((12,.56,4,.008),)
    gaps=np.cumsum(np.diff(t,prepend=t[0])>.015)
    signal=[]
    for vote,width in evidence(y,arm,scales,.060 if mode=="mixed" else .100):
        if mode=="gated":
            vote[arm:]&=gaps[last[arm:]]==gaps[last[arm:]-width*5+1]
        signal.append(vote)
    idx=np.flatnonzero(np.logical_or.reduce(signal))
    return int(last[idx[0]]) if idx.size else len(t)


def replay(mode,x,y):
    from .slip import metrics
    _,start,end=markers(y)
    verdict=np.array([alarm(np.arange(T)*.001,trial[1:].transpose(2,0,1),START//5,mode)
                      for trial in x])
    return dict(method=mode,**metrics(verdict,start,end))


def robot():
    for row,t,z,r in check():
        b=window(t,r,row["direction"])
        for mode in MODES:
            idx=alarm(t,z,100,mode)
            yield dict(method=mode,**row,**grade(row,t,b,idx))


def main(record=False):
    x,y=read()
    lab=[replay(k,x,y) for k in MODES]
    data=list(robot())
    grip=[dict(method=k,**summarize([r for r in data if r["method"]==k])) for k in MODES]
    save(EVIDENCE/"segments.csv",tab(lab),record)
    save(EVIDENCE/"segments_grip.csv",tab(grip),record)
    (OUT/"segments-grip.csv").write_text(tab(data))
    print(tab(lab))
    print(tab(grip))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
