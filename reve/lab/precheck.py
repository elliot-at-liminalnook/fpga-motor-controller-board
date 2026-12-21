"""Test a refusal screen and a deliberately different, idealized cutoff model."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
import gzip

import numpy as np

from ..controller import precheck as pc
from . import decay_check as dc,decay_search as ds,learn as lab,pulse
from .records import check,EVIDENCE,receipt,csv_text,compare

LOT='confirmation'
DEVICES=range(2000,2012)
MODELS=dc.MODELS+[(k,'S') for k in lab.PROFILES if k not in dict(dc.MODELS)]
KINDS=('plain','weak','35','21','10','05','saturating','loaded','silent','half','slope')
INPUTS=[*dc.INPUTS,dc.__file__,__file__,pc.__file__,'docs/rev-e/GUARD-TEST.md',
        EVIDENCE/'decay-check.json','docs/rev-c/TRIP-PAIR.md']


def device(i,key,stage,kind,mesh):
    h,base=lab.draw(key,stage,LOT,i,True,kind,mesh=mesh)
    if kind.isdigit() or kind in ('silent','half','slope'):
        f=int(kind)/100 if kind.isdigit() else .21
        m=lab.winding(key)
        base=replace(base,q_H=m.Lq*f,u_H=m.Ld*f)
    if kind=='slope':
        # Sudden loss of incremental inductance after the smallest pulse.
        # Start from the actual prior boundary, not the .21 fault.
        m=lab.winding(key)
        base=replace(base,q_H=.55*m.Lq,u_H=.55*m.Ld,knee_A=base.limit*.33,remaining=.12)
    return h,base


def exercise(fn,i,key,stage,kind,mesh=1):
    h,base=device(i,key,stage,kind,mesh)
    w=ds.allowed(h,32)
    options=[pc.schedule(h,w,n) for n in range(3)]
    q=options[-1]
    scale=lab.PROFILES[key][0]
    outcomes={}
    for width in q.widths:
        # Independent solutions for a bank of identically reset coupons.
        # Interrupt the interpreted sequence at the *first* event below.
        unit=replace(w,lengths=(width,),repeats=1)
        cases=lab.jobs(base,unit,LOT,i,run=17+round(168.e6*width))
        times=np.r_[width+4.e-6+np.arange(4)/pulse.HZ,w.samples[0]]
        r=pulse.simulate(fn,cases,times)
        peak=float(max(r.data['peak']))/base.limit
        if r.stopped.any():
            outcomes[width]=('Trip','Trip',peak)
            continue
        series=lab.readings(r.measured,LOT,i,scale,run=17+round(168.e6*width))
        y=lab.convert(series)
        if kind=='silent':y*=0.
        elif kind=='half':y*=.5
        outcomes[width]=(*(pc.warning(h,width,m,series.code) for m in np.split(y,2,axis=1)),peak)
    result=[]
    for count,op in enumerate(options):
        for ch,mode in enumerate(('fast','late')):
            history=[]
            end='none'
            explain=''
            for width in op.widths:
                message=outcomes[width][ch]
                history.append(outcomes[width][2])
                if message:
                    end='trip' if message=='Trip' else 'warning'
                    explain=message.split('.')[0]
                    break
            # Would the original bank trip? Would the enlarged bank trip?
            # A "none" that passes a fault is not a fit or an authorization.
            trip=any(outcomes[x][0]=='Trip' for x in w.lengths)
            added=any(outcomes[x][0]=='Trip' for x in op.widths)
            first=outcomes[op.widths[0]][0]=='Trip'
            result.append(dict(index=i,motor=key,stage=stage,kind=kind,
                 requested=count,actual=len(op.widths)-3,mode=mode,
                 baseline_trip=int(trip),enlarged_trip=int(added),first_trip=int(first),
                 width_start_us=op.widths[0]*1.e6,width_end_us=width*1.e6,
                 step=len(history),peak_ratio=max(history),end=end,reason=explain,
                 saved=int(trip and end=='warning'),missed=int(end=='trip' and not first),
                 trip=int(end=='trip'),warned=int(end=='warning'),
                 extra_s=op.extra_time,extra_J=op.extra_energy))
    return result


def batch(pair):
    fn,i=pair
    return [r for key,stage in MODELS for kind in KINDS for r in exercise(fn,i,key,stage,kind)]


def summarize(rows):
    by={}
    for r in rows:by.setdefault((r['kind'],r['requested'],r['mode']),[]).append(r)
    answer=[]
    for (k,n,m),group in by.items():
        counts={field:sum(r[field] for r in group) for field in
                ('baseline_trip','enlarged_trip','saved','first_trip','missed','trip','warned')}
        check(counts['trip']==counts['first_trip']+counts['missed'],'case count')
        answer.append(dict(kind=k,requested=n,mode=m,attempts=len(group),
            fewer=sum(r['actual']<n for r in group),**counts,
            unflagged=len(group)-counts['trip']-counts['warned'],
            invisible=sum(r['end']=='none' and k not in ('plain','weak') for r in group),
            worst_add_s=max(r['extra_s'] for r in group),worst_ratio=max(r['peak_ratio'] for r in group)))
    return answer


def tolerance(inductance,volts,limit,normal,trigger_error):
    # For a stationary, isolated, isotropic winding with time-invariant scalar
    # L and R, di/dt at zero current upper-bounds current growth to a threshold.
    # Reference only. A verified lower bound on L would be necessary.
    check(inductance>0 and volts>0 and 0<normal<limit and trigger_error>=0,'cutoff')
    return (limit-normal-2*trigger_error)*inductance/(2*volts/3)


def cutoff():
    rows=[]
    for key,stage in MODELS:
        h,_=lab.external(key,stage,True)
        l=lab.winding(key)
        for scale in (.55,.35,.21,.10,.05):
            L=min(l.Lq,l.Ld)*scale
            e=h.approved
            limit=e.current_ceiling
            for keep in (.65,.90):
                for error in (.02,.05):
                    delay=tolerance(L,e.bus_ceiling,limit,keep*limit,error*limit)*1.e9
                    rows.append(dict(motor=key,stage=stage,scale=scale,L_uH=L*1.e6,
                                 bus_V=e.bus_ceiling,max_A=limit,normal_fraction=keep,
                                 one_error_fraction=error,budget_ns=round(delay,6),
                                 fits_175ns=int(delay>175.),fits_425ns=int(delay>425.)))
    return rows


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    lib,meta=pulse.library()
    fn=pulse.connect(lib)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for block in pool.map(batch,product([fn],DEVICES)):
            rows+=block
            print(block[0]['index'],len(rows),flush=True)
    summary=summarize(rows)
    check(len(rows)==len(DEVICES)*len(MODELS)*len(KINDS)*6,'coverage')
    compare_mesh=[]
    for key,stage in MODELS:
        for kind in ('plain','weak','21','slope'):
            a=exercise(fn,DEVICES[0],key,stage,kind)
            b=exercise(fn,DEVICES[0],key,stage,kind,4)
            check(all(x['kind']==y['kind'] and x['requested']==y['requested']
                      for x,y in zip(a,b,strict=True)),'mesh')
            compare_mesh.append(dict(motor=key,stage=stage,kind=kind,
                changed=sum((x['end'],x['step'])!=(y['end'],y['step']) for x,y in zip(a,b)),
                change=max(abs(x['peak_ratio']-y['peak_ratio']) for x,y in zip(a,b))))
    outputs=[]
    for suffix,part in [('screen',summary),('cutoff',cutoff()),('refine',compare_mesh),('trials',rows)]:
        data=csv_text(part)
        name='guard-'+suffix+'.csv'
        if part is rows:
            data=gzip.compress(data.encode(),mtime=0,compresslevel=6)
            name+='.gz'
        path=EVIDENCE/name
        compare(path,data,record)
        outputs.append(path)
    receipt('guard',INPUTS,dict(lot=LOT,devices=list(DEVICES),models=MODELS,steps=KINDS,
            build=meta,attempts=len(rows)),record,outputs)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
