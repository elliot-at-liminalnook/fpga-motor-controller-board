"""Predeclared selection using voltage histograms and limited current."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict,dataclass
from itertools import product
import argparse
import numpy as np

from ..controller import station
from ..controller import density,identify,ladder
from . import voltage as v,shapes
from .cohort import rng
from .records import EVIDENCE,check,receipt,compare,csv_text

RULES='docs/rev-e/VOLTAGE-TEST.md'
INPUTS=[RULES,*shapes.INPUTS,shapes.__file__,v.__file__,__file__,
        station.__file__,ladder.__file__,density.__file__,
        EVIDENCE/'shapes.json',EVIDENCE/'grid.json',EVIDENCE/'voltage-sources.json']
DEVICES=range(1530,1548)
LOT='selection'
METHODS=('up','mean','both','common','quadratic','cubic')
RANGES=(1,3)
LEVELS=7
WEIGHT=122.88


@dataclass(frozen=True)
class Recipe:
    cycles:int
    sigma:float
    algorithm:str
    amplitudes:int

    @property
    def divider(self):
        return self.algorithm in ('common','quadratic','cubic')

    def time(self):
        sample=(16384+12288*4+14*8192*self.divider)/v.FS
        waits=4*self.amplitudes*.010+14*.004*self.divider
        return sample+waits+2*self.cycles*v.DURATION

    def key(self):
        return f"{self.algorithm}/{self.cycles}/{self.sigma:.0f}/{self.amplitudes}"


RECIPES=[Recipe(*x) for x in product([4,8,16],[0.,1.,2.,4.],METHODS,RANGES)]


def amp(d,lot,i,T,amplitudes,*,misread=False,err=None,variation=.00002):
    if err is None:err=rng(lot,i,'calibration',26000).uniform(-.0015,.0015)
    # The reference zero can be incorrect. Only the difference is used.
    offset=rng(lot,i,'calibration',26001).uniform(-1e-6,1e-6)/.015
    factors=(1.,) if amplitudes==1 else (1.,.8,.6)
    return [v.scale_data(d,lot,i,T,test_counts=WEIGHT*u,gain_error=err,
                   offset_A=offset,change=variation,n=12288//amplitudes,run=m,
                   wrong=misread) for m,u in enumerate(factors)]


def curves(d,lot,index,spec,*,T=25,e=v.Errors(),parts=v.Bank()):
    hist=v.recording(d,lot,index,T,e,spec.cycles)
    tap=v.taps(d,lot,index,T,parts,e) if spec.divider else None
    return station.shape(hist,tap,spec.algorithm,spec.sigma)


def dark(d,lot,index,T,run=0):
    return v.quiet(d,T,rng(lot,index,'calibration',20000+int(T)+run*100))


def unit(index):
    f=shapes.FAMILIES[(index-DEVICES.start)%3]
    d=shapes.source('H',f,index,LOT)
    diag=v.diagnostic(d,25,'H')
    current={n:amp(d,LOT,index,25,n) for n in RANGES}
    off=dark(d,LOT,index,25)
    taps=v.taps(d,LOT,index,25)
    answer={}
    for stress in (0.,.002 if index%2 else -.002):
        wave=v.Errors(voltage=stress)
        cache={}
        for m in RECIPES:
            if m.cycles not in cache:
                cache[m.cycles]=v.recording(d,LOT,index,25,wave,m.cycles)
            try:
                maps,error=station.shape(cache[m.cycles],taps,m.algorithm,m.sigma)
                fit=station.scale(maps,current[m.amplitudes],d.code,error)
                ratios,_,_=v.evaluate(diag,fit.table(off),d.code,'H')
                item=(int((ratios>1.).sum()),float(ratios.max()),0)
            except identify.Refusal:
                item=(LEVELS,100.,1)
            answer.setdefault(m,[]).append(item)
    return answer


def select(workers):
    check(1<=workers<=4,'thread count')
    with ThreadPoolExecutor(max_workers=workers) as pool:
        trials=list(pool.map(unit,DEVICES))
    result=[]
    for m in RECIPES:
        values=np.array([x for r in trials for x in r[m]])
        check(len(values)==2*len(DEVICES),'missing cases')
        result.append(dict(**asdict(m),key=m.key(),attempts=len(values)*LEVELS,
                 refused=int(values[:,2].sum()),misses=int(values[:,0].sum()),
                 p95=round(float(np.quantile(values[:,1],.95)),9),
                 peak=round(float(values[:,1].max()),9),time_s=round(m.time(),8)))
    result.sort(key=lambda r:(r['misses'],r['p95'],r['time_s']))
    winner=result[0]
    fast=min((r for r in result if r['misses']<=winner['misses']+1 and
              r['p95']<=1.1*winner['p95']),key=lambda r:r['time_s'])
    return result,winner,fast


def run(record=False,workers=1):
    rows,winner,fast=select(workers)
    check(len(rows)==144,'grid')
    print('best',winner,'fast',fast)
    path=EVIDENCE/'voltage-search.csv'
    compare(path,csv_text(rows),record)
    receipt('voltage-search',INPUTS,dict(lot=LOT,numpy=np.__version__,devices=list(DEVICES),
             prioritized=winner,fast=fast,equivalence=v.collision()),record,[path])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
