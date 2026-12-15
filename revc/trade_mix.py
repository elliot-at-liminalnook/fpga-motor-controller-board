"""Compare gate loss options across enabled jobs with the same winding heat."""
import argparse
from dataclasses import dataclass
import json
import math
import itertools
from . import trade_result as tr,heat_map as hm,gate_result
from .held import HERE,EVIDENCE,need,digest,data_hash,canonical
from .baseline import rounded,save,tab


@dataclass(frozen=True)
class Job:
    amp:float
    large_gate:float
    small_rc:float
    enabled:bool=True

    @property
    def cost(self):return self.small_rc-self.large_gate

    @property
    def copper(self):return self.amp*self.amp


def distribution(jobs,limit):
    # Fractions are nonnegative, sum to one, and obey one mean-square
    # ceiling. Every vertex has either one nonzero fraction or a pair
    # straddling the ceiling. No reliability or thermal dynamics here.
    need(jobs and limit>=0. and min(q.amp for q in jobs)>=0.,'Current distribution input')
    sq=limit*limit
    for i in jobs:
        if i.copper<=sq:yield i,i,0.
    for a,b in itertools.product(jobs,repeat=2):
        if a.copper<sq<b.copper:yield a,b,(sq-a.copper)/(b.copper-a.copper)


def bound(jobs,limit):
    choices=list(distribution(jobs,limit))
    need(choices,'No feasible intensity')
    def value(x):
        a,b,f=x
        return a.cost*(1.-f)+b.cost*f
    for tag,op in [('min',min),('max',max)]:
        s=op(choices,key=value)
        a,b,f=s
        squared=a.copper*(1.-f)+b.copper*f
        need(squared<=limit*limit+1.e-8 and 0<=f<=1,'Duty calculation')
        yield dict(bound=tag,low_A=a.amp,enabled_low=int(a.enabled),high_A=b.amp,high_weight=f,
            enabled_high=int(b.enabled),square_A2=squared,gate_W=(1.-f)*a.large_gate+f*b.large_gate,
            RC_W=(1.-f)*a.small_rc+f*b.small_rc,RC_minus_gate_W=value(s),vertices=len(choices))


def accepted():
    report=tr.retry.read_data('trade-resolution')
    need(not {'hot47','hotRC'}.intersection(report['thermal_missing']),'Missing hot loss data')
    original=tr.retry.read_data('trade-verify')
    more,failed=tr.retry.reconcile(gate_result.read('trade-fine'),original['failed'],gate_result.read('trade-retry'))
    grid,records=tr.evaluated(gate_result.read('trade-grid'),gate_result.read('trade-verify'),
                               more,failed,gate_result.read('trade-probe'))
    need(data_hash(tab(records).encode())==report['tables']['trade-resolution'],'Unmatched trade results')
    tables=[]
    for k in ('hot47','hotRC'):
        rows=[q for q in grid if q['profile']==k]
        need(all(q['eligible'] for q in rows) and len(rows)==57,'Unusable loss grid')
        tables.append(hm.Axis(rows))
    return tables


def compare(tables,linear=False,count=720):
    for j in range(121):
        a=.5*j
        losses=[hm.losses(t,60000.,a,speed=12.,points=count,linear=linear)['bridge_W'] for t in tables]
        yield Job(a,*losses)


def analyze(jobs):
    for limit in (10.,20.,25.,30.,35.,40.,45.,60.):
        for off in (False,True):
            batch=jobs+([Job(0.,0.,0.,False)] if off else [])
            for x in bound(batch,limit):
                yield rounded(dict(rms_ceiling_A=limit,allow_off=int(off),**x))


def verify(record=False):
    tables=accepted()
    jobs=list(compare(tables))
    survey=list(compare(tables,True))
    steps=list(compare(tables,False,1440))
    cross=[]
    result=[]
    for x,y,z in zip(jobs,survey,steps,strict=True):
        result.append(rounded(dict(amp=x.amp,gate_W=x.large_gate,RC_W=x.small_rc,
            difference_W=x.cost,linear_delta_W=y.cost-x.cost,angle_delta_W=z.cost-x.cost)))
        if len(result)>1:
            previous=jobs[len(result)-2]
            if previous.cost*x.cost<=0:cross.append([previous.amp,x.amp])
    sensitivity=list(analyze(survey))
    mix=list(analyze(jobs))
    for row,other in zip(mix,sensitivity,strict=True):
        row['linear_W']=other['RC_minus_gate_W']
    need(len(mix)==32 and max(abs(q['angle_delta_W']) for q in result)<.001,'Integration sensitivity')
    proof=dict(recipe=digest(HERE/'trade_mix.py'),source=digest(EVIDENCE/'trade-resolution.json'),
          curve=data_hash(tab(result).encode()),duty=data_hash(tab(mix).encode()),crossings_A=cross,
          positions=720,speed=12.,switching_Hz=60000.,temperature_C=125.)
    save(EVIDENCE/'trade-duty.csv',tab(mix),record)
    save(EVIDENCE/'trade-curve.csv',tab(result),record)
    save(EVIDENCE/'trade-duty.json',canonical(proof),record)
    print('Crossings',cross)
    print([x for x in mix if x['rms_ceiling_A']==30.])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
