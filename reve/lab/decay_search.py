"""Choose supported standstill estimators on independent simulated records."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
import gzip
import numpy as np

from ..controller import decay,service,identify
from . import learn as lab,pulse
from .records import check,compare,csv_text,EVIDENCE,receipt

LOT='selection'
DEVICES=range(1820,1832)
MOTORS=('M83','D50','N34','BW','MJ','MAD','GBM','P')
STAGES=('G','S')
SIZES=(1,4,8,16,32)
MODES=(*decay.MODES,'oracle_edge','oracle_area')
INPUTS=[*lab.INPUTS,__file__,'docs/rev-e/DECAY-TEST.md']
CONDITIONS=('normal','low')


def allowed(h,count):
    # Do not extend a timing or energy budget. Never try a different envelope
    # after observing the fitted matrix or the actual motor's peak current.
    for n in reversed(SIZES):
        if n>count:continue
        try:return service.budget(h,n)
        except identify.Refusal as exc:
            if n==1:raise exc
    raise ValueError('repeats')


def prefix(data,w):
    if data.capture is None:return data
    n=w.repeats
    x=data.capture
    record=replace(x,amp=x.amp[:,:,:n],bus=x.bus[:,:,:n],falling_s=x.falling_s[:,:,:n],
                   energy_J=w.energy,duration_s=w.duration)
    return lab.Evidence(record,data.right_edges[:,:,:n],data.area[:,:,:n],{})


def summarize(rows,keys):
    data={}
    for r in rows:data.setdefault(tuple(r[k] for k in keys),[]).append(r)
    result=[]
    for k,group in data.items():
        estimated=[r for r in group if r['estimated']]
        good=[r for r in estimated if r['credible']]
        accepted=[r for r in estimated if r['accepted']]
        ok=sum(r['credible'] for r in accepted)
        no=sum(r['preflight'] for r in group)
        errors=[max(r['error_R'],r['error_L'])*100. for r in accepted]
        ran=[r for r in group if r['seconds']!='']
        def percentile(values,q):
            return round(float(np.quantile(values,q)),7) if values else ''
        result.append(dict(**dict(zip(keys,k)),attempts=len(group),preflight=no,
                proposed=len(accepted),admitted_good=ok,bad=len(accepted)-ok,
                refused_good=len(good)-ok,refused_bad=len(estimated)-len(good)-len(accepted)+ok,
                refused_unknown=len(group)-len(estimated),
                median_pct=percentile(errors,.5),p95_pct=percentile(errors,.95),
                worst_pct=percentile(errors,1.),median_s=percentile([r['seconds'] for r in ran],.5),
                worst_s=percentile([r['seconds'] for r in ran],1.)))
    return result


def compare_runs(fn,i,key,stage,low):
    h,b=lab.draw(key,stage,LOT,i,low)
    try:
        w=allowed(h,32)
        data=lab.bench(fn,key,h,b,w,LOT,i)
        check(not data.stats['stop'],'cannot infer a prefix after a trip')
        reason=''
    except identify.Refusal as exc:
        data=lab.Evidence(None,None,None,{})
        reason=str(exc)
    rows=[]
    for count,g in [*((n,8) for n in SIZES),(4,1)]:
        actual=allowed(h,count) if data.capture else None
        part=prefix(data,actual)
        for method in MODES:
            fit=lab.verdict(part,h,b,method,g)
            if reason:fit['reason']=reason
            rows.append(dict(index=i,motor=key,switch=stage,supply='low' if low else 'normal',
                        repeats=count,block=g,used=actual.repeats if actual else 0,
                        seconds=actual.duration if actual else '',preflight=int(bool(reason)),**fit))
    return rows


def batch(args):
    fn,i=args
    rows=[]
    for k,s,l in product(MOTORS,STAGES,(False,True)):
        rows+=compare_runs(fn,i,k,s,l)
    return rows


def priorities(groups,supply,allow_timing):
    choices=[g for g in groups if g['supply']==supply and g['method'] in decay.MODES and
             (allow_timing or g['method']!='timed')]
    best=max(g['admitted_good'] for g in choices)
    # Prevent a perfectly selective but near-idle procedure from winning.
    eligible=[g for g in choices if g['admitted_good']>=.95*best and g['p95_pct']!='']
    check(best>0 and eligible,'no measurement path')
    return min(eligible,key=lambda x:(x['bad'],-x['admitted_good'],x['p95_pct'],x['worst_s']))


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    exe,flags=pulse.library()
    fn=pulse.connect(exe)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for block in pool.map(batch,product([fn],DEVICES)):
            rows+=block
            print(block[0]['index'],len(rows),flush=True)
    check(len(rows)==13824,'selection coverage')
    groups=summarize(rows,['supply','method','repeats','block'])
    selected={supply:priorities(groups,supply,True) for supply in CONDITIONS}
    no_capture={supply:priorities(groups,supply,False) for supply in CONDITIONS}
    paths=[]
    for suffix,source in [('search',groups),('search-trials',rows)]:
        p=EVIDENCE/('decay-'+suffix+('.csv.gz' if source is rows else '.csv'))
        body=csv_text(source)
        compare(p,gzip.compress(body.encode(),mtime=0,compresslevel=6) if source is rows else body,record)
        paths.append(p)
    print(selected,no_capture)
    receipt('decay-search',INPUTS,dict(build=flags,lot=LOT,devices=list(DEVICES),selected=selected,
             no_capture=no_capture),record,paths)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--workers',type=int,default=1)
    run(**vars(p.parse_args()))
