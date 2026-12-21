"""A different converter family for challenging current-sensor calibration.

This successive approximation model is generic. Neither its bit weights nor
their thermal drift were measured on an ST device. It contains a real decision
per bit, including ambiguous transitions that skip an output code.
"""
from dataclasses import dataclass
import ctypes as ct
import argparse

import numpy as np

from . import relative as rf
from . import meter as mt
from .cohort import rng
from .records import EVIDENCE,check,compare,csv_text,receipt

BITS=2.**np.arange(12)
STEPS=np.arange(1,4096)
PORTIONS=(STEPS[:,None] & BITS.astype(int))>0


def decisions(x,weights):
    """Literal successive approximation on input in signed raw LSBs."""
    v=np.asarray(x)+2048.5
    kept=np.zeros_like(v)
    word=np.zeros(v.shape,dtype=np.int16)
    for i in reversed(range(12)):
        trial=kept+weights[i]
        take=v>=trial
        word[take]+=1<<i
        kept=np.where(take,trial,kept)
    return word-2048


def ladder(weights):
    """Independent inverse using the thresholds on paths to set bits.

    At each bit, attaining n requires both a successful comparison and an
    adequate suffix when that bit is set. If it is clear, either a successful
    comparison or an adequate suffix works. Build those AND / OR conditions
    from the least significant bit up. An earlier carry can skip codes.
    """
    d=PORTIONS*weights
    test=np.cumsum(d[:,::-1],axis=1)[:,::-1]-d+weights
    bound=np.full(len(d),-np.inf)
    for i in range(12):
        edge=test[:,i]
        bound=np.where(PORTIONS[:,i],np.maximum(bound,edge),np.minimum(bound,edge))
    return bound-2048.5


def mismatch(g):
    # N identical independent unit capacitors give sqrt(N) scatter in the
    # sum. A dummy unit balances the 4095-unit binary array. Convert back
    # to nominal counts after the change in common total capacitance.
    w=BITS+np.sqrt(BITS)*.019*g.normal(size=(3,12))
    dummy=1.+.019*g.normal(size=(3,1))
    w*=4096/(w.sum(axis=1,keepdims=True)+dummy)
    carry=w-np.cumsum(w,axis=1)+w-1.
    # Constrain the largest raw deviation in step width to 1.7 counts.
    factor=np.minimum(1.,1.7/np.max(abs(carry),axis=1,keepdims=True))
    return BITS+factor*(w-BITS)


@dataclass(frozen=True)
class Digitizer(rf.Hardware):
    def analog(self,amp,T):
        raise ValueError('Discrete converter. Specify comparator noise and count.')

    def weights(self,T):
        return self.shape+(T-25)*self.thermal_curve

    def spec(self,T):
        g=1+self.gain+self.gain_temp*(T-25)
        b=self.offset+self.drift*(T-25)
        return g,b

    def layout(self,T):
        e=np.stack([ladder(w) for w in self.weights(T)])-STEPS+2048.5
        g,b=self.spec(T)
        # Store a binary grid fine enough to preserve equality of coincident
        # thresholds even when they differ by one count after normalization.
        return np.ascontiguousarray(np.c_[np.rint(e*2**19)/2**19,g,b],dtype=np.float32)

    def raw(self,amp,T,gen,n):
        x=np.asarray(amp)/self.code
        gain,bias=self.spec(T)
        result=np.empty((n,len(x),3),dtype=np.int16)
        for k,w in enumerate(self.weights(T)):
            # Setup uses comparator noise with Gaussian tails. In operation
            # the electronics model has bounded, correlated noise.
            u=x[:,k]*gain[k]+bias[k]+gen.normal(0,self.short,(n,len(x)))
            result[:,:,k]=np.searchsorted(ladder(w),u,side='right')-2048
        return result

    def grouped(self,amp,T,gen,groups=512):
        return self.raw(amp,T,gen,groups).mean(axis=0)

    def quiet(self,T,gen,lie=0.):
        return self.raw([[lie,-lie/2,-lie/2]],T,gen,4096)[:,0,:]


def draw(job,lot,index):
    base=rf.draw(job,'fast',lot,index)
    g=rng(lot,index,'electronics',12)
    drift=(mismatch(g)-BITS)*(.09/35.)
    return Digitizer(**{**vars(base),'shape':mismatch(g),'thermal_curve':drift})


@dataclass(frozen=True)
class Discrete(mt.Capture):
    def args(self,hardware,code):
        check(isinstance(hardware,Digitizer),'choose discrete instrument')
        return np.r_[super().args(hardware,code),1.]


def wavefront(hardware,temperature):
    if isinstance(hardware,Digitizer):
        return hardware.layout(temperature)
    return mt.front(hardware,temperature)


def capture(study,hardware):
    if isinstance(hardware,Digitizer):
        return Discrete(**vars(study))
    check(not isinstance(study,Discrete),'choose analog instrument')
    return study


def validate(program):
    lib=ct.CDLL(str(program))
    probe=lib.steps_probe
    vector=lambda kind: np.ctypeslib.ndpointer(dtype=kind,ndim=1,flags='C_CONTIGUOUS')
    probe.argtypes=[vector(np.float32),ct.c_int,vector(np.float64),ct.c_int,vector(np.int32)]
    probe.restype=ct.c_int
    stats=[]
    perturb=np.array([-.00001,.00001])
    for k in range(16):
        d=draw('H','development',1300+k)
        for temperature in (0,25,60):
            for i,(w,a) in enumerate(zip(d.weights(temperature),d.layout(temperature),strict=True)):
                x=ladder(w)
                delta=np.diff(x)
                check(delta.min()>=0,'nonmonotone transitions')
                # Check both sides of every code edge and an unrelated ramp.
                raw=np.r_[(x[:,None]+perturb).ravel(),np.linspace(-2050.,2050.,9119)]
                first=decisions(raw,w)
                second=np.searchsorted(x,raw,side='right')-2048
                third=np.zeros(len(raw),dtype=np.int32)
                check(probe(a,len(a),raw,len(raw),third)==0,'probe rejected')
                check(np.array_equal(first,second),'ladder differs from bit decisions')
                # Only the stored edges differ, by less than one micro-count.
                err=abs(first-third)
                digits=np.abs(x-(STEPS-2048.5+a[:4095]))
                check(digits.max()<1.e-6,'packing')
                near=err!=0
                edges=np.minimum(first[near],third[near])+2048
                check(not near.any() or (abs(raw[near]-x[edges])<1.e-6).all(),
                      'code error away from edge')
                stats.append(dict(device=k+1300,leg=i,temperature_C=temperature,points=len(raw),
                    missing=int((delta==0).sum()),widened=float(delta.max()-1.),
                    max_abs_shift=float(max(abs(x-STEPS+2048.5))),rounding=int(near.sum()),
                    max_packed_shift=float(digits.max())))
    return stats


def run(record=False):
    p,build_info=mt.compile_meter()
    stats=validate(p)
    path=EVIDENCE/'sar.csv'
    compare(path,csv_text(stats),record)
    summary=dict(build=build_info,lot='development',devices=16,points=sum(r['points'] for r in stats),
        missing=sum(r['missing'] for r in stats),rounding=sum(r['rounding'] for r in stats),
        peak_change=max(r['max_abs_shift'] for r in stats),wide=max(r['widened'] for r in stats))
    print({k:v for k,v in summary.items() if k!='build'})
    receipt('sar',[__file__,*mt.INPUTS,EVIDENCE/'conversion-sources.json'],summary,record,[path])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
