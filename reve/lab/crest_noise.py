"""Conditional comparator noise from the published typical sensor spectrum."""
from functools import lru_cache
import argparse
import math
import numpy as np
from . import coast_compare as cc,cohort as c
from .records import check,receipt,EVIDENCE

INPUTS=[__file__,cc.__file__,c.__file__,c.PATH,'docs/rev-e/CREST-TEST.md',
        'reve/reference/crest.tsv',EVIDENCE/'crest-sources.json',
        EVIDENCE/'branch-sources.json',EVIDENCE/'identification-sources.json']
# Approximate read-off of TMCS1133 Fig 6-17 on log-log axes. One-sided µA/√Hz.
TRACE=((10,880),(100,740),(500,640),(1000,600),(2000,500),(5000,400),
       (10000,320),(15000,255),(20000,200),(25000,150),(32000,135),
       (100000,145),(200000,150),(500000,143),(1.e6,125),(1.5e6,107),
       (2.e6,90),(3.e6,62),(4.e6,36),(5.e6,23),(7.e6,10),(10.e6,3.))
FILTERS=(0,22,47,68,100,150,220,330,470,680,1000)


def density(Hz,ns):
    check(np.min(Hz)>=0 and ns>=0,'frequency')
    fx,noise=np.array(TRACE).T
    log=np.interp(np.log(np.maximum(1.,Hz)),np.log(fx),np.log(noise))
    return np.where((Hz>=fx[0])&(Hz<=fx[-1]),
        np.exp(log*2)*1.e-12/(1.+(2.*np.pi*Hz*ns*1.e-9)**2),0.)


@lru_cache(maxsize=512)
def statistics(ns,axes=48,seconds=3600.,events=.01,points=16385):
    grid=np.geomspace(TRACE[0][0],TRACE[-1][0],points)
    w=density(grid,ns)
    var=np.trapezoid(w,grid)
    attempts=math.sqrt(np.trapezoid(w*grid**2,grid)/var)
    # Union/Markov bound over sensors, both signs and the start of the window.
    def exceed(k):
        return 6*axes*(seconds*attempts*math.exp(-.5*k*k)+.5*math.erfc(k/math.sqrt(2)))
    lo=0.;hi=20.
    check(exceed(lo)>events>exceed(hi),'out of scope')
    for _ in range(48):
        mid=(lo+hi)/2
        if exceed(mid)>events:lo=mid
        else:hi=mid
    return dict(ns=ns,sigma_A=math.sqrt(var),attempt_Hz=attempts,
                k=hi,reserve_A=hi*math.sqrt(var),at6=exceed(6),at8=exceed(8),hour=exceed(hi))


def samples(ns,index,every,repeat=8):
    """Fourier synthesis from independent complex variates, one-sided power."""
    n=2**19
    freq=np.fft.rfftfreq(n,d=1/every)
    weight=np.sqrt(.25*density(freq,ns)*every/n)*n
    check(weight[0]==weight[-1]==0.,'endpoints')
    expected=statistics(ns)
    sigma=expected['sigma_A']
    levels=(0.,1.,2.,3.,3.5)
    squared=0.
    rising=np.zeros(len(levels))
    for j in range(repeat):
        g=c.rng('development',index,'noise',j)
        a=g.standard_normal(len(freq))+1j*g.standard_normal(len(freq))
        wave=np.fft.irfft(a*weight)
        squared+=np.mean(wave*wave)/repeat
        for k,target in enumerate(levels):
            rising[k]+=np.count_nonzero((wave[1:]>target*sigma)&(wave[:-1]<=target*sigma))
    span=(n-1)*repeat/every
    for level,value in zip(levels,rising,strict=True):
        theoretical=expected['attempt_Hz']*span*math.exp(-.5*level**2)
        yield dict(filter_ns=ns,sample_Hz=every,repeats=repeat,n=n,seconds=span,
                   expected_A=sigma,observed_A=math.sqrt(squared),level=level,
                   expectation=theoretical,rises=int(value),ratio=value/theoretical)


def run(record=False):
    panel=[statistics(ns*f)for f in (.85,1.,1.15) for ns in FILTERS if ns or f==1.]
    for rec in panel:
        fine=statistics(rec['ns'],points=65537)
        check(abs(rec['reserve_A']-fine['reserve_A'])<1.e-6,'noise quadrature')
    waves=[r for j,ns in enumerate((0,85,340))for mode in (24960000,49920000)
             for r in samples(ns,11500+j,mode)]
    files=cc.write('crest_noise',[('filter',panel,False),('tests',waves,False)],record)
    receipt('crest_noise',INPUTS,dict(panel=len(panel),tests=len(waves),figure=TRACE),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
