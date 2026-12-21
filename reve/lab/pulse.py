"""Nonlinear pulse response and independent readback against earlier dynamics."""
from dataclasses import dataclass,replace
import subprocess as sp
import json
import ctypes as ct
import argparse

import numpy as np

from .compile import build
from .cohort import rng
from . import catalog
from .records import check,compare,receipt,csv_text,OUT,EVIDENCE

SOURCE='reve/lab/pulse_fixture.cpp'
BASE_SRC='reve/tests/decay_baseline.cpp'
UNIT_SRC='reve/tests/coil_unit.cpp'
INPUTS=[SOURCE,__file__,'reve/lab/coil.hpp',BASE_SRC,UNIT_SRC,'reve/lab/transducer.hpp',
        'reve/lab/switched.hpp','reve/lab/compile.py','revc/plant/motor.hpp','revc/plant/charge.hpp',
        *catalog.OWN,'reve/lab/cohort.py','reve/reference/contract.json',
        'docs/rev-e/PULSE-TEST.md',EVIDENCE/'identification-sources.json',
        'revc/reference/stage-switches.csv']
HZ=1500000.
OUTPUT='peak reaction heat magnetic shaft balance source travel last t0 t1 t2 vs0 vs1 vs2 dt0 dt1 dt2 active'.split()


@dataclass(frozen=True)
class Job:
    q_H:float=9.9e-6
    u_H:float=9.9e-6
    knee_A:float=12.
    remaining:float=1.
    pairs:int=20
    K:float=.083
    ohm:tuple=(.029,)*3
    phase:float=1.213
    speed:float=0.
    bus:float=37.8
    duration:float=2.e-6
    mask:int=1
    rise_delay:float=95.e-9
    rise:float=8.e-9
    fall_delay:float=30.e-9
    gap:float=60.e-9
    cap:float=3.6e-9
    curve:float=0.
    clamp:float=2.5
    lead:float=1.e-6
    lp:float=1.e-6
    amp:float=.15e-6
    limit:float=15.
    mesh:int=1
    on_delta:float=0.
    coarse:bool=False

    def spec(self):
        return (self.q_H,self.u_H,self.knee_A,self.remaining,self.pairs,self.K,*self.ohm,
                self.phase,self.speed,self.bus,self.duration,self.mask,self.rise_delay,self.rise,
                self.fall_delay,self.gap,self.cap,self.curve,self.clamp,self.lead,self.lp,self.amp,
                self.limit,self.mesh,self.on_delta,self.coarse)

    def expected(self):
        """Exact zero-current Jacobians in fixed orthogonal coordinates."""
        co,si=np.cos(self.phase),np.sin(self.phase)
        rotation=np.array([[co,-si],[si,co]])
        C=np.array([[1.,0.],[-.5,np.sqrt(.75)],[-.5,-np.sqrt(.75)]])
        return (C.T@np.diag(self.ohm)@C*(2/3),
                rotation@np.diag([self.q_H,self.u_H])@rotation.T)


def library():
    return build('excite',[SOURCE],shared=True)


def connect(path=None):
    lib=ct.CDLL(str(path or OUT/'bin/excite.so'))
    v=np.ctypeslib.ndpointer(dtype=np.float64,flags=('C_CONTIGUOUS','ALIGNED'))
    i=np.ctypeslib.ndpointer(dtype=np.int32,flags=('C_CONTIGUOUS','ALIGNED'))
    n=ct.c_int
    fn=lib.excite_many
    fn.argtypes=[v,n,n,v,n,v,v,v,n,i]
    fn.restype=n
    return fn


@dataclass(frozen=True)
class Run:
    measured:np.ndarray
    state:np.ndarray
    data:dict
    stopped:np.ndarray


def simulate(fn,jobs,times):
    x=np.ascontiguousarray([a.spec() for a in jobs],dtype=np.float64)
    t=np.ascontiguousarray(times,dtype=np.float64)
    n=len(x)
    check(x.ndim==2 and x.shape[1]==28 and t.ndim==1 and 0<n<=4096 and
          0<len(t)<=8192 and n*len(t)<=2000000,'electrical batch')
    raw=np.full((n,len(t),3),np.nan)
    state=np.full_like(raw,np.nan)
    y=np.zeros((n,len(OUTPUT)))
    stopped=np.zeros(n,dtype=np.int32)
    k=fn(x,x.shape[1],n,t,len(t),raw,state,y,len(OUTPUT),stopped)
    check(k==0 and min(stopped)>=0,'invalid pulse '+str((k,min(stopped))))
    check(np.isfinite(raw[stopped==0]).all() and np.isfinite(state[stopped==0]).all()
          and np.isfinite(y).all(),'missing observation')
    return Run(raw,state,dict(zip(OUTPUT,y.T,strict=True)),stopped)


def old(program,jobs,times):
    lines=[]
    for a in jobs:
        check(a.rise==a.curve==a.speed==a.on_delta==0. and len(set(a.ohm))==1 and
              a.q_H==a.u_H and a.remaining==1.,'old assumptions')
        line=(a.ohm[0],a.q_H,a.bus,a.rise_delay,a.duration+a.fall_delay,a.gap,a.cap,
              a.clamp,a.mask,len(times),*times)
        lines.append(' '.join(map(str,line)))
    text=sp.check_output([program],input='\n'.join(lines)+'\n',text=True)
    x=np.fromstring(text,sep=' ').reshape(len(jobs),-1)
    return x[:,:-2].reshape(len(jobs),len(times),3),np.max(abs(x[:,-2:]),axis=0)


def comparison(fn,base):
    results=[]
    gen=rng('development',1780,'motor')
    # Restrict C comparison to common assumptions. Use a distinct run to
    # stress unequal inductances, nonlinear charge and sensor dynamics.
    for key in ['M83','D50','N34','BW','MJ','MAD','GBM']:
        m=catalog.winding(key,'MPAT' if key in catalog.MPAT else 'published')
        r=m.R+.005
        t=m.Ld/r
        bus=24. if key in ('GBM','BW','MAD') else 42.
        d=min(8.*m.Ld/bus,.15*t)
        j=Job(m.Ld,m.Ld,pairs=m.pairs,K=m.K,ohm=(r,)*3,rise=0.,bus=bus,limit=30.)
        jobs=[]
        for mask in range(1,7):
            for part in (.28,1.):
                jobs.append(replace(j,duration=d*part,mask=mask,cap=gen.uniform(1.,6.)*1.e-9,
                                    gap=gen.uniform(40.,200.)*1.e-9,clamp=gen.uniform(.8,2.5)))
        times=d+2.e-6+np.arange(64)*t/32.
        first=simulate(fn,jobs,times)
        baseline,prior=old(base,jobs,times)
        fine=simulate(fn,[replace(a,mesh=4) for a in jobs],times)
        check(not first.stopped.any() and not fine.stopped.any(),'early stop')
        perturb=[replace(a,q_H=m.Lq,u_H=m.Ld,knee_A=3.,remaining=.55,
                    rise=15.e-9,speed=.15,curve=.75,lead=1.51e-6,
                    on_delta=.0003,ohm=tuple(np.array([1.,1.03,.99])*r)) for a in jobs]
        observed=[simulate(fn,[replace(a,mesh=l) for a in perturb],times) for l in (1,2,8)]
        coarse=simulate(fn,[replace(a,coarse=True) for a in perturb],times)
        check(not any(x.stopped.any() for x in observed),'nonlinear test')
        def peak(x):return float(np.max(np.abs(x)))
        results.append(dict(key=key,jobs=len(jobs),samples=len(times),
                C_kcl_A=prior[0],C_balance_J=prior[1],C_vs_E_A=peak(baseline-first.state),
                C_vs_refined_A=peak(baseline-fine.state),E_balance_J=peak(first.data['balance']),
                nonlinear_current_A=peak(observed[0].state-observed[-1].state),
                coarse_A=peak(coarse.measured-observed[-1].measured),
                coarse_J=peak(coarse.data['balance']),
                nonlinear_reading_A=peak(observed[0].measured-observed[-1].measured),
                refined_reading_A=peak(observed[1].measured-observed[-1].measured),
                nonlinear_residual_J=peak(observed[0].data['balance'])))
    return results


def run(record=False):
    prog,meta=library()
    base,flags=build('decay_baseline',[BASE_SRC])
    test,host=build('coil_unit',[UNIT_SRC])
    check(meta['binary_sha256']==flags['binary_sha256']==host['binary_sha256'],'compiler')
    report=json.loads(sp.check_output([test],text=True))
    rows=comparison(connect(prog),base)
    path=EVIDENCE/'pulse-model.csv'
    print(report)
    for r in rows:print(r)
    check(max(r['C_vs_refined_A'] for r in rows)<.0005 and
          max(r['C_vs_E_A'] for r in rows)<.002,'phase mismatch')
    check(max(r['refined_reading_A'] for r in rows)<.001 and
          max(r['nonlinear_residual_J'] for r in rows)<1.e-7,'refine integration')
    compare(path,csv_text(rows),record)
    receipt('pulse-model',INPUTS,dict(build=meta,reference=flags,unit=report),
            record,[path])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    run(p.parse_args().record)
