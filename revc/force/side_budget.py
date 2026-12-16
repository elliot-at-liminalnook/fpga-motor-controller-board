"""Derive a one-axis sensor challenge for lifting from the seven voltages."""
import argparse
from dataclasses import replace
from functools import lru_cache

import numpy as np
from ..held import need
from ..baseline import tab,save
from . import GF,EVIDENCE
from .ladder import MIX,SIGMA,correlation
from .fingertip import evaluate,challenge,FRESH
from .reference import rounded,rms

TAPS=replace(MIX,name="taps",overlap=True)
PRECISE=replace(TAPS,name="seven",aux=SIGMA)
STATES=("stable","matched","matched_tare","combined","ratio")


def slope(x,f,h=1.e-8):
    return np.stack([(f(x+q)-f(x-q))/(2.*h) for q in h*np.eye(x.shape[1])],axis=-1)


@lru_cache(maxsize=20)
def sigma(mode,n):
    counts=np.array(n)
    need(mode.overlap and not mode.no_precision and min(n)>=1.,"ADC stream")
    if mode==TAPS:factor=correlation(counts)
    else:
        need(mode==PRECISE,"seven matching converters")
        factor=correlation(counts)[-1]
    return np.r_[np.full(6,mode.aux),mode.primary]*factor/np.sqrt(counts)


def component(grad,mode=TAPS,ms=1.):
    # Two adjacent blocks of n conversions form one block of 2*n.
    # For equal variance v, var((A+B)/2)=v*(1+corr)/2.
    n=np.floor(mode.sr*ms*.001)
    q=sigma(mode,tuple(n))
    both=sigma(mode,tuple(2*n))
    s=np.sum((grad*q)**2,axis=-1)
    a=np.sum((grad*both)**2,axis=-1)
    return np.sqrt(s),2.*a/s-1.


def study(field,i,mode=TAPS,fault="stable"):
    x,g,t=evaluate(field,i,mode,fault,local=True)
    J=slope(x,g)[:,1:]
    s,r=component(J,mode)
    long,_=component(J,mode,10.)
    offset=(g(x)-t)[:,1:]
    s2,_=component(J,mode,40.)
    # Reuse the actual nonlinear decoder and the independent random
    # voltage samples for the same forty-eight simulated units.
    verify=evaluate(field,i,mode,fault)[:,2]
    return np.column_stack([v.ravel() for v in (s,r,long,s2,offset)]),verify


def summary(field,mode,fault):
    d=[study(field,i,mode,fault) for i in range(48)]
    raw=np.vstack([r for r,_ in d])
    v=np.hstack([r for _,r in d])
    s,rho,q,w,b=raw.T
    def p(a,t=95):return np.percentile(a,t)
    # In two dimensions equal, independent Gaussian components give a
    # Rayleigh radial error. The nonlinear, biased test need not agree.
    return rounded(dict(name=mode.name,state=fault,seed=FRESH,units=48,components=len(s),
        std_mN=p(s,50)*1.e3,lower_mN=p(s,5)*1.e3,upper_mN=p(s)*1.e3,max_mN=max(s)*1.e3,
        lag_one=p(rho,50),ten_mN=p(q,50)*1.e3,forty_mN=p(w,50)*1.e3,
        bias_rms_mN=rms(b)*1.e3,bias95_mN=p(abs(b))*1.e3,maximum_mN=max(abs(b))*1.e3,
        radial_noise95_gf=np.sqrt(-2.*np.log(.05))*p(q,50)/GF,
        observed95_gf=p(v),weight95_gf=1.96*np.sqrt(2.)*p(w,50)/GF),8)


def main(record):
    field=challenge()
    rows=[]
    for mode in (TAPS,PRECISE):
        for f in STATES:
            s=summary(field,mode,f)
            print(mode.name,f,*(s[k] for k in ("std_mN","lag_one","bias95_mN","radial_noise95_gf","observed95_gf")),flush=True)
            rows.append(s)
    save(EVIDENCE/"side_budget.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
