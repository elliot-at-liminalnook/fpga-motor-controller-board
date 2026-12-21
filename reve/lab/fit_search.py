"""Optimize the identification experiment and interpolation jointly."""
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass,asdict
from itertools import product
import argparse

import numpy as np

from ..controller import shape
from . import relative as rf
from .cohort import PLAN,rng
from .records import EVIDENCE,compare,check,csv_text,receipt

CONTRACT='docs/rev-e/CURVE-TEST.md'
INPUTS=[CONTRACT,__file__,shape.__file__,*rf.INPUTS,EVIDENCE/'closed.json',
        EVIDENCE/'matched.json']
SHOTS=307200
UNITS=tuple(range(620,636))
TARGET=PLAN['signed_phase_peak_A']['H']
LEVELS=np.array([0.,.05,1.,3.,6.,10.,12.,15.])
ANGLES=rf.vectors(2*np.pi*np.arange(360)/360)


@dataclass(frozen=True)
class Policy:
    trials:int=600
    near:float=.0
    pitch:int=24
    smooth:float=.8
    original:bool=False

    def key(self):
        return f"{self.trials}/{self.near:.2f}/{self.pitch}/"+(
            "prior" if self.original else f"{self.smooth:.1f}")


CANDIDATES=[Policy(*x) for x in product([400,600,1200],[0.,.25,.5,.8],
                                         [8,12,16,24,32],[.1,.4,.8,1.6])]
CANDIDATES+=[Policy(near=n,original=True) for n in [0.,.25,.5,.8]]


def recording(d,lot,index,plan,*,temp=25.,run=0,scatter=4.,points=SHOTS):
    g=rng(lot,index,'calibration',1000+run)
    quiet,_,aux,ref=rf.setting(d,g,dark=temp,training=temp)
    # Different directions, common perturbations and amplitudes across the sweep.
    gen=rng(lot,index,'task',1000+run)
    n=plan.trials
    # Balanced assignment of which leg crosses zero, with both signs.
    random=gen.uniform(-np.pi,np.pi,n)
    near=gen.permutation(np.arange(n))
    center=np.pi/2+(near%6)*np.pi/3
    phi=np.where(near<round(n*plan.near),center,random)
    v=gen.uniform(.12,1.,n)*.2*2048*d.code
    target=rf.vectors(phi)*v[:,None]
    errors=gen.normal(0,scatter*d.code,(n,3))
    actual=target+errors-errors.mean(axis=1)[:,None]
    grouped=d.grouped(actual,temp,g,points//n)
    return quiet,grouped,aux,ref


def estimate(device,data,plan,anchor=True):
    off,trial,aux,ref=data
    base=rf.alg.zero(off,device.code,inhibited=True,still=True,supported=True,witness=True)
    if plan.original:
        p=rf.alg.relative(base,trial,curve=True)
    else:
        p=shape.inverse(base,trial,pitch=plan.pitch,smooth=plan.smooth)
    if anchor:p=p.anchored(aux,ref)
    return p


def table_prediction(device):
    trues=(LEVELS[:,None,None]*ANGLES[None,:,:]).reshape(-1,3)
    return device.analog(trues,25.)


def score(fit,obs):
    recovered=fit.convert(obs).reshape(len(LEVELS),-1,3)
    q=(2/3)*(recovered*ANGLES[None,:,:]).sum(axis=2)
    error=q-LEVELS[:,None]
    dist=np.fft.rfft(error,axis=1)/error.shape[1]
    low=np.sqrt(2)*np.linalg.norm(dist[:,1:6],axis=1)
    tol=TARGET['absolute_A']+PLAN['current']['relative_error']*LEVELS
    # Include the worst held angular position in addition to the low harmonics.
    high=np.max(abs(error),axis=1)/tol
    return np.maximum(high,low/TARGET['band_noise_A'])


def unit(index):
    d=rf.draw('H','fast','selection',index,index%2==0)
    sample=table_prediction(d)
    rows=[]
    data={}
    for p in CANDIDATES:
        k=(p.trials,p.near)
        if k not in data:data[k]=recording(d,'selection',index,p)
        try:
            fit=estimate(d,data[k],p)
        except rf.alg.Refusal:
            rows.append(None)
            continue
        rows.append(score(fit,sample))
    return rows


def search(workers=1):
    check(1<=workers<=4,'worker cap')
    with ThreadPoolExecutor(max_workers=workers) as pool:
        results=list(pool.map(unit,UNITS))
    ranked=[]
    for p,batch in zip(CANDIDATES,zip(*results),strict=True):
        valid=[x for x in batch if x is not None]
        loss=(len(batch)-len(valid))*len(LEVELS)
        vec=np.concatenate(valid) if valid else np.array([])
        ranked.append(dict(**asdict(p),name=p.key(),refused=len(batch)-len(valid),
            attempts=len(UNITS)*len(LEVELS),missed=int((vec>1).sum())+loss,
            largest_ratio=round(float(vec.max()),8) if valid else 999.,
            median_ratio=round(float(np.median(vec)),8) if valid else 999.))
    return sorted(ranked,key=lambda r:(r['missed'],r['largest_ratio'],r['median_ratio'],r['trials']))


def run(record=False,workers=1):
    rows=search(workers)
    check(len(rows)==244 and len(set(r['name'] for r in rows))==244,'coverage')
    path=EVIDENCE/'fit-search.csv'
    compare(path,csv_text(rows),record)
    receipt('fit-search',INPUTS,dict(algorithm='joint calibration design',numpy=np.__version__,
        lot='selection',devices=UNITS,levels=LEVELS.tolist(),chosen=rows[0]),record,[path])
    for i,r in enumerate(rows):
        if i<4 or r['original'] or (r['near']==0 and r['trials']==600 and
                                    r['pitch']==24 and r['smooth']==.8):
            print(i+1,r['name'],r['missed'],r['largest_ratio'],r['median_ratio'])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
