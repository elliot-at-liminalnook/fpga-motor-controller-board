"""Independent motion and stationary raw steps at seven effective deadlines."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
from unittest.mock import patch
import argparse
import json

import numpy as np

from . import window_search as ws,slot_check as sc,slot_search as ss,sample_window as sw
from . import slots as s,terminal as t,couple as c,wire,coast_compare as cc
from .records import EVIDENCE,receipt,check

INPUTS=[*ws.INPUTS,ws.__file__,EVIDENCE/'windows.json','docs/rev-e/EARLY-TEST.md',__file__]
NAME='windows_check'
IDS=range(3650,3656)
LOT='challenge'
MODES=['fast_full-25','late_full-25','fast_full-16','fast_full-12',
       'fast_mid-12','fast_soft-8','fast_full-2','fast_full-1']
EXTRA=['fast_sensor','slow_sensor','lagged','interfere','gain_drop']


def modes():
    opt=s.fit.methods()
    selected=set(json.loads((EVIDENCE/'windows.json').read_text())['results']['selected'].values())
    check(selected<=set(MODES),'lock changed')
    return {k:(opt[k.split('-')[0]],int(k.split('-')[1])) for k in MODES}


def profiles(i,k,reader,j):
    yield from sc.profiles(k,i,reader,j)
    base=c.Spec(motor=k,reader=reader,case='positive')
    yield 'fast_sensor',replace(base,filter_us=.9),None
    yield 'slow_sensor',replace(base,filter_us=1.5),None
    yield 'lagged',replace(base,case='reverse',stress='lag'),None
    yield 'interfere',replace(base,case='collision',white=2.),None
    yield 'gain_drop',replace(base,sensor='half'),'scale'


def transition(trace,bias,size,rate):
    def metric(x,step):
        clean=x/step
        misses=np.flatnonzero(abs(clean-1.)>.02)
        final=int(misses[-1]+2) if len(misses) else 1
        ms=final*50./rate*.001 if final+rate*20-1<=len(x) else -1.
        return ms,float(clean.max()-1.),float(max(abs(clean[-rate*100:]-1.)))
    z=trace.reshape(-1)
    high=z[rate*400:rate*700]
    before=z[rate*300:rate*400].mean()
    low=z[rate*700:]
    up,peak,err=metric(high-before,size)
    # Convert the downward leg with the positive amount taken off high.
    down,drop,tail=metric(high[-rate*100:].mean()-low,2.*size)
    h=max(peak,drop)
    return dict(start=before-bias,up=up,down=down,high=h,last=max(err,tail),
                clear=int(min(up,down)>0. and h<=.15))


def step(lib,x,h,d,ctrl,slow,n,key):
    changes=[]
    for fraction in ((1.,.25) if x.b.motor=='BW' else (1.,)):
        size=min(1.,.35*x.b.amp)*fraction
        cmd=c.request(x.b)
        cmd[400:700,0]+=size;cmd[700:,0]-=size
        z,w,y=s.run(lib,x,h,d,ctrl,slow,cmd=cmd,samples=n,policy=c.Policy(field=1))
        cut=sum(w['limited'][400:]>0.)
        valid=not z['fault'] and cut==0 and z['peak']<=c.DUTY[x.b.motor][1] and z['first_wrong']<0.
        row=dict(index=x.index,motor=x.b.motor,reader=x.b.reader,stage=h.stage,
                 mode=key,step=size,fraction=fraction,clip=int(cut),valid=int(valid),**z)
        for tag,source,rate in (('mean',w['q'],1),('end',y['end_q'][:,-1],1),
                             ('slot',y['q'],3),('last',y['end_q'],3)):
            metrics=transition(source,x.b.amp,size,rate)
            for k,v in metrics.items():row[f'{tag}_{k}']=v if not z['fault'] else ''
        row['both']=int(valid and row['mean_clear'] and row['end_clear'])
        row['each']=int(valid and row['slot_clear'] and row['last_clear'])
        changes.append(row)
    return changes


def block(arg):
    fn,lib,obs,options,slow,i,k,stage=arg
    j=list(c.DUTY).index(k)
    reader=c.s.USERS[(i+j)%4]
    fit=c.s.setup(fn,k,reader,LOT,i)
    h=t.power(stage,LOT,i)
    d=t.capture(LOT,i)
    r=c.p.rng(LOT,i,'mechanics',34411)
    initial,phase=r.uniform(0.,np.pi*2.,2)
    rows=[];steps=[]
    for idx,(condition,b,issue) in enumerate(profiles(i,k,reader,j)):
        off=0 if condition.startswith('sweep_') else idx
        take=stage==ss.es.STAGES[(i+j+off)%3]
        if condition not in ss.es.CASES and not take:continue
        x=c.prepare(fn,LOT,i,replace(b,initial=initial,phase=phase),fit)
        if issue=='angle':
            start=b.warm+b.n//2
            x.stream['data'][start:]=x.stream['data'][start-1]
        for key,(p,n) in options.items():
            result=s.trial(lib,x,h,d,p,slow,condition,key,obs,samples=n)
            rows.append(dict(position=initial,phase=phase,length=n,tau=b.filter_us+b.amplifier_us,
                             injected=issue or '-',**result))
            if condition=='rest' and take:
                steps+=step(lib,x,h,d,p,slow,n,key)
    return rows,steps


def report(rows):
    out=[]
    for tags,group in cc.group(rows,['fraction','mode']):
        live=[r for r in group if r['valid']]
        out.append(dict(**tags,total=len(group),valid=len(live),per_tick=sum(r['both'] for r in group),
                  per_carrier=sum(r['each'] for r in group),limit=sum(r['clip']>0 for r in group),
                  tripped=sum(r['fault']!=0 for r in group),largest=max((r['end_high'] for r in live),default=''),
                  miss=cc.quantile(live,'end_last')))
    return out


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    lib,compiler=s.library()
    src,api=wire.library()
    settings=modes()
    tasks=product([wire.connect(src)],[s.connect(lib)],[t.oc.guided()],[settings],
                   [ss.rc.code_to_set('rapid1')],IDS,c.DUTY,ss.es.STAGES)
    rows=[];steps=[]
    with patch.object(c.s,'trajectory',sc.trajectory),ThreadPoolExecutor(max_workers=workers) as pool:
        for j,(group,more) in enumerate(pool.map(block,tasks)):
            rows+=group;steps+=more
            if j%6==0:print(group[0]['index'],group[0]['motor'],len(rows),len(steps),flush=True)
    basic=[x for x in rows if x['condition'] in ss.es.CASES]
    full=len(IDS)*len(c.DUTY)*len(settings)
    check(len(basic)==full*len(ss.es.CASES)*len(ss.es.STAGES),'nominal')
    check(len(rows)-len(basic)==full*(len(sc.OTHER)+len(EXTRA)),'stress')
    check(len(steps)==len(IDS)*(1+len(c.DUTY))*len(settings),'step')
    totals=ss.score(basic,['mode'])
    files=cc.write(NAME,[('trials',rows,True),('modes',totals,False),
                ('details',steps,False),('steps',report(steps),False),
                ('duties',ss.score(rows,['condition','mode']),False),
                ('motors',ss.score(basic,['motor','mode']),False),
                ('stages',ss.score(basic,['stage','mode']),False)],record)
    receipt(NAME,INPUTS,dict(ids=list(IDS),lot=LOT,compiler=compiler,api=api,
                methods=MODES,trials=len(rows),steps=len(steps)),record,files)
    print([(r['mode'],r['meets']) for r in totals])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
