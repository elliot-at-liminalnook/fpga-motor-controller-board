"""Combine the width guard and winding estimate on a new set of observations."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
import argparse
import gzip

import numpy as np

from ..controller import staged as test
from . import precheck as first,learn as lab,pulse
from .records import check,EVIDENCE,receipt,compare,csv_text


LOT='challenge'
DEVICES=range(2050,2062)
INPUTS=[*first.INPUTS,first.__file__,__file__,test.__file__,'docs/rev-e/GUARD-CHALLENGE.md',
        EVIDENCE/'guard.json']


def exercise(fn,i,key,stage,kind,portion,mesh=1):
    h,base=lab.draw(key,stage,LOT,i,True,kind,mesh)
    if kind.isdigit() or kind in ('silent','half'):
        f=int(kind)/100 if kind.isdigit() else .21
        m=lab.winding(key)
        base=replace(base,q_H=m.Lq*f,u_H=m.Ld*f)
    if kind=='slope':
        m=lab.winding(key)
        base=replace(base,q_H=.55*m.Lq,u_H=.55*m.Ld,knee_A=base.limit*.33,remaining=.12)
    w,q=test.allocate(h,portion)
    events=[]
    for n,width in enumerate(q.widths):
        sample=replace(w,lengths=(width,),repeats=1)
        cases=lab.jobs(base,sample,LOT,i,run=812+n)
        r=pulse.simulate(fn,cases,width+4.e-6+np.arange(32)/pulse.HZ)
        peak=float(max(r.data['peak']))/base.limit
        if r.stopped.any():
            events.append((peak,'Trip','Trip'))
            continue
        s=lab.readings(r.measured,LOT,i,lab.PROFILES[key][0],run=812+n)
        y=lab.convert(s)
        if kind=='silent':y*=0.
        if kind=='half':y*=.5
        events.append((peak,first.pc.warning(h,width,y[:,:4],s.code),test.review(h,width,y,s.code)))
    bank=None
    # Compute even refused normal fits on *independent* reset models.
    # No output is passed to the guard or used to change a criterion.
    stats={}
    if kind=='plain':
        bank=lab.bench(fn,key,h,base,w,LOT,i,run=912)
        if bank.capture:
            scored=replace(bank.capture,energy_J=w.energy+q.extra_energy,
                           duration_s=w.duration+q.extra_time)
            bank=replace(bank,capture=scored)
    for method in ('gap','timed'):
        hit=lab.verdict(bank,h,base,method,8) if bank else None
        stats[method]=int(hit['accepted']) if hit else ''
        stats[method+'_good']=int(hit['accepted'] and hit['credible']) if hit else ''
        stats[method+'_wrong']=int(hit['false_accept']) if hit else ''
        stats[method+'_error']=max(hit['error_R'],hit['error_L']) if hit else ''
    result=[]
    for col in (1,2):
        saw=[]
        for event in events:
            saw.append(event[0])
            reason=event[col]
            if reason:break
        result.append(dict(index=i,motor=key,stage=stage,kind=kind,portion=portion,
            readings=(4 if col==1 else 32),prefix=len(q.widths)-3,first_us=q.widths[0]*1e6,
            trip_first=int(events[0][1]=='Trip'),trip=int(reason=='Trip'),
            refused=int(reason not in ('','Trip')),unflagged=int(not reason),
            event=reason.split('.')[0],step=len(saw),peak_ratio=max(saw),
            possible_trip=int(any(x[1]=='Trip' for x in events)),**stats,
            repeats=w.repeats,time_s=w.duration+q.extra_time,energy_J=w.energy+q.extra_energy,
            bank_trip=bank.stats['stop'] if bank else '',
            bank_peak=bank.stats['max_peak_fraction'] if bank else ''))
    return result


def batch(pair):
    fn,i=pair
    return [r for (k,s),kind,p in product(first.MODELS,first.KINDS,(.9,.65))
            for r in exercise(fn,i,k,s,kind,p)]


def summary(rows):
    data={}
    for r in rows:data.setdefault((r['kind'],r['portion'],r['readings']),[]).append(r)
    results=[]
    for (k,p,n),q in data.items():
        got=[a for a in q if a['unflagged']]
        actual=k=='plain'
        fits={x:sum(d[x] for d in got) if actual else ''
              for x in ('gap_good','timed_good','timed_wrong','gap_wrong','bank_trip')}
        results.append(dict(kind=k,portion=p,readings=n,cases=len(q),
            fewer=sum(d['prefix']<2 for d in q),would_trip=sum(a['possible_trip'] for a in q),
            first=sum(a['trip_first'] for a in q),trip=sum(a['trip'] for a in q),
            warning=sum(a['refused'] for a in q),unflagged=len(got),**fits,
            gap_alone=sum(a['gap_good'] for a in q) if actual else '',
            longest_s=max(a['time_s'] for a in q),peak=max(a['peak_ratio'] for a in q),
            largest_normal=max(a['bank_peak'] for a in q) if actual else ''))
    return results


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    lib,meta=pulse.library()
    fn=pulse.connect(lib)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for block in pool.map(batch,product([fn],DEVICES)):
            rows+=block
            print(block[0]['index'],len(rows),flush=True)
    check(len(rows)==4*len(DEVICES)*len(first.MODELS)*len(first.KINDS),'coverage')
    repeat=[]
    for (key,s),kind in product(first.MODELS,('plain','weak','05','slope')):
        a=exercise(fn,DEVICES[0],key,s,kind,.65)
        b=exercise(fn,DEVICES[0],key,s,kind,.65,4)
        for x,y in zip(a,b,strict=True):
            repeat.append(dict(motor=key,stage=s,kind=kind,readings=x['readings'],
                changed=int((x['event'],x['step'])!=(y['event'],y['step'])),
                delta=abs(x['peak_ratio']-y['peak_ratio']),estimate_changed=int(
                    (x['gap_good'],x['timed_good'])!=(y['gap_good'],y['timed_good']))))
    paths=[]
    for suffix,chunk in [('challenge',summary(rows)),('step',repeat),('all',rows)]:
        filename='guard-'+suffix+'.csv'
        body=csv_text(chunk)
        if chunk is rows:
            filename+='.gz'
            body=gzip.compress(body.encode(),mtime=0,compresslevel=6)
        path=EVIDENCE/filename
        paths.append(path)
        compare(path,body,record)
    receipt('guard-stage',INPUTS,dict(lot=LOT,devices=list(DEVICES),axes=first.MODELS,
            build=meta,attempts=len(rows)),record,paths)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
