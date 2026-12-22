"""Evaluate a recorder-only estimate of an object's motion. Never change the alarm."""
import argparse
from collections import Counter
from dataclasses import replace
from multiprocessing import get_context
import ctypes as ct
import numpy as np
from . import rebound as r
from .rebound import base,h,P,check,write,receipt,EVIDENCE,cohort,build
from .handpanel import read,target
from .coast_compare import group,quantile

INPUTS=[*r.INPUTS,r.__file__,__file__,'reve/controller/fall.h','reve/lab/fall.c',
        'docs/rev-e/FALL-TEST.md',target('robust',True),EVIDENCE/'grip_robust.json',
        target('reference',True),EVIDENCE/'grip_reference.json']
CFG=r.panel.rapid.CONFIG
STRESS=dict(unchanged={},gain={'gain':.85},offset={'bias':.12},drift={'drift':-.065},
    cable={'residual':.075,'cable_hz':22.},external={'unload':.48},
    lift={'jolt_s':2.156,'jolt_width':.105,'jolt':.00075},
    wrist={'jolt_s':2.156,'jolt_width':.105,'jolt':.00075,'carried':.18})
COLS='reject available fast alarm speed displacement ahead extrapolation lo hi weight n'.split()
G=9.80665
NATIVE=None


def native():
    so,meta=build('shear',['reve/lab/fall.c'],c=True,shared=True)
    f=ct.CDLL(str(so)).diagnostic
    u=ct.c_uint
    f.argtypes=[r.NAT,u,u,r.NAT,u];f.restype=ct.c_int
    return f,meta


def evaluate(fn,a):
    z=np.zeros((len(a),len(COLS)))
    check(np.isfinite(a[:,1:]).all() and np.isin(a[:,1:],[0.,1.,2.]).all(),'flags')
    check(not fn(a,len(a),a.shape[1],z,len(COLS)) and np.isfinite(z).all(),'estimator')
    return np.rec.fromarrays(z.T,names=COLS)


def signal(y,start,end,average,gain):
    samples=np.arange(start,end,dtype=int)*20
    data=y.reading[samples].copy()
    if average:
        # A second integrating shear sensor with the same gain, external load,
        # retained carrier pickup and noise. Apply the same 1 mN quantization.
        impulse=y.shear[(start-2)*20:(end-2)*20].reshape(-1,20).mean(1)
        data=np.round(data+gain*(impulse-y.shear[samples-21]),3)
    return np.column_stack([data,*[np.ones(len(data))]*3,y.alarm[samples],np.full(len(data),average)])


def compute(y,weight,gain,tag):
    k=int(np.argmax(y.alarm))//20
    check(96<=k<len(y)//20-31,'trigger outside replay')
    # Eight history intervals, ending at the first alarm minus 2 ms.
    # First report includes the ninth, ending at alarm minus 1 ms.
    initial=(k-10)*20
    v0=y.speed[initial-1]*1000.
    h0=y.height[initial-1]*1.e6
    out=[];trace=[]
    for kind in (0,1):
        src=signal(y,k-80,k+31,kind,gain)
        run=evaluate(NATIVE,src)[80:]
        for delay,a in enumerate(run):
            now=20*(k+delay);left=now-20
            curr=1000.*y.speed[now-1];speed=1000.*y.speed[left-1]
            distance=1.e6*y.height[left-1]-h0
            actual=1.e6*y.height[now-1]-h0
            balance=v0+G*np.sum((y.shear[initial:left]+y.floor[initial:left])/weight-1.)/20.
            err=abs(balance-speed)
            if tag['stress']!='external':check(err<1.e-7,('vertical force',tag,err))
            ready=bool(a.available)
            low=bool(speed< -15.)
            ok=ready and a.lo<=speed<=a.hi
            row=dict(**tag,channel='interval' if kind else 'point',ms=delay,
                 usable=int(ready),reason=int(a.reject),newton=a.weight,actual_N=weight,
                 unbalanced=err,v0=v0,truth_mms=speed,current_mms=curr,um=distance,now_um=actual,
                 measured_mms=a.speed,estimated_um=a.displacement,forecast_mms=a.ahead,
                 speed_error=a.speed-speed,position_error=a.displacement-distance,
                 predicted_error=a.ahead-curr,at_now=a.speed-curr,
                 ahead_um=a.extrapolation-actual,true_fast=int(low),fast=int(a.fast),
                 guarded=int(a.alarm),inside=int(ok),lower=a.lo,upper=a.hi,
                 floor=int(np.any(y.floor[initial:now]>0.)),abnormal=int(abs(v0)>1.),
                 height_mm=y.height[now-1]*1000.)
            if delay in (8,14,22):out.append(row)
            if tag['set']=='extra' and tag['page']==0 and tag['stress']=='unchanged':
                trace.append(row)
    return out,trace


def key(stage,page):
    return int(cohort.rng(stage,19200+page,'task',32107).integers(1,1<<30))


def plan():
    prior={base.seed(s,i) for s in cohort.LOTS for i in base.NORMAL+base.EXTRA}
    draws=set()
    for stage,n in (('challenge',1),('confirmation',6)):
        for page in range(n):
            seed=key(stage,page)
            check(seed not in prior|draws,'cohort separation')
            draws.add(seed)
            o=P.bank(seed)
            need=G*o['m'][:120]/(.55*o['mu'][:120].sum(1))
            kinetic=need/o['kin'][:120]
            ids=np.flatnonzero((need>4.55)&(kinetic>=6.1)&(kinetic<=6.8)&(np.arange(120)>=24))
            if stage=='confirmation':
                for i in range(24):yield 'ordinary',page,seed,i
            for i in ids[:12]:yield ('extra' if stage=='confirmation' else 'stress'),page,seed,int(i)
    for old in read('robust',True):
        yield 'historic',old['page'],base.seed('confirmation',old['page']),old['pair']


def job(case):
    panel,page,seed,i=case
    pair=[h.L.hardware(seed,2*i+a,base.stock())[0] for a in (0,1)]
    ok=all(d is not None for d in pair)
    tag=dict(set=panel,page=page,pair=i,seed=seed,ready=int(ok))
    if not ok:return [dict(**tag,stress='absent',trigger=0,moved=0,detected=0,false=0,
          held=0,alarm_ms=-1.)],[],[]
    weight=P.bank(seed)['m'][i]*G
    roster=[];data=[];trace=[]
    for name in STRESS if panel=='stress' else ['unchanged']:
        cfg=replace(CFG,**STRESS[name])
        y,z=[base.f.grip(pair,i,seed,cfg,drop=d,delay=-1.,rate=r.panel.rapid.SLEW) for d in (.55,1.)]
        check(np.array_equal(y[:P.EVENT],z[:P.EVENT]),'anticipation')
        result=P.traction(y,z)
        label=dict(**tag,stress=name,trigger=int(y.alarm.any()),moved=int(result['moved']),
              detected=int(result['detected']),false=int(result['false']),
              held=int(bool(result['success'] and result['moved'] and result['detected'])),
              alarm_ms=result['alarm_ms'])
        roster.append(label)
        if not label['trigger']:continue
        a,b=compute(y,weight,cfg.gain,label)
        data.extend(a);trace.extend(b)
    return roster,data,trace


def summarize(data):
    for keys,rows in group(data,('set','stress','ms','channel')):
        a=[v for v in rows if v['usable']]
        yield dict(**keys,alarms=len(rows),available=len(a),below=sum(v['true_fast'] for v in a),
               wrong=int(sum(v['fast']>v['true_fast'] for v in a)),
               missed=int(sum(v['fast']<v['true_fast'] for v in a)),
               guarded_false=int(sum(v['guarded']>v['true_fast'] for v in a)),
               guarded_miss=int(sum(v['guarded']<v['true_fast'] for v in a)),
               outside=sum(1-v['inside'] for v in a),floor=sum(v['floor'] for v in a),
               start_moving=sum(v['abnormal'] for v in a),
               mms=quantile(a,'speed_error'),worst=quantile(a,'speed_error',1.),
               displacement_um=quantile(a,'position_error'),advance=quantile(a,'predicted_error'),
               uncompensated=quantile(a,'at_now'),motion_um=quantile(a,'ahead_um'),
               balance=quantile(rows,'unbalanced',1.))


def run(workers=1,record=False):
    global NATIVE
    check(1<=workers<=4,'workers')
    NATIVE,meta=native()
    with base.linked():
        base.load()
        with get_context('fork').Pool(workers) as pool:
            batch=[]
            for k,v in enumerate(pool.imap(job,plan()),1):
                if k%20==0:print('impulse',k,flush=True)
                batch.append(v)
    roster,rows,traces=[sum(x,[]) for x in zip(*batch,strict=True)]
    checks=list(summarize(rows))
    files=write('descent',[('roster',roster,False),('events',rows,True),('groups',checks,False),
                           ('trace',traces,True)],record)
    receipt('descent',INPUTS,dict(compiler=meta,attempts=len(batch),history=len(traces),
           variants=STRESS,readings=len(rows),groups=dict(Counter(q['set'] for q in roster))),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
