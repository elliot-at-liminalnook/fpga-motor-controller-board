"""Fresh angles, phases and first pulses. Never substitute for a refused fit."""
from dataclasses import replace
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import argparse
import json

import numpy as np

from . import wire,orient as o,orient_search as os,pickup as p,couple as c
from . import forecast_check as fc,coast_compare as cc
from .cohort import rng
from .records import EVIDENCE,check,receipt

DECISION=EVIDENCE/'direction.json'
SCHEDULE=EVIDENCE/'pickup_fit.json'
INPUTS=[*p.INPUTS,p.__file__,DECISION,SCHEDULE,__file__]
LOT='challenge'
IDS=range(2950,2962)
EXTRA=('faint','L52','charge','mild','hot','paired')
RATED=('positive','negative','reverse','collision','vibrate')


def guided():
    info=json.loads(DECISION.read_text())['results']
    return o.Guidance(**info['methods'][info['winner']['mode']])


def setting():
    return json.loads(SCHEDULE.read_text())['results']['selected']


def sample_from(x,variant,i):
    if variant=='faint':return replace(x,command=.10*x.amp)
    if variant=='L52':return replace(x,Lgain=.52)
    if variant=='charge':return replace(x,dead_ns=60.,diode=2.5)
    if variant=='mild':return fc.change('minor',x,i)
    if variant=='hot':return replace(x,Rgain=1.32)
    if variant=='paired':return replace(x,command=.10*x.amp,Rgain=1.20,Lgain=.82,
                    gain=(-.003,.006,-.004),dead_ns=60.,diode=2.5,skew_ns=8.)
    raise KeyError(variant)


def block(arg):
    fn,tracker,lib,obs,settings,i,k=arg
    j=list(c.DUTY).index(k)
    read=c.s.USERS[(i+j)%4]
    setup=c.s.setup(fn,k,read,LOT,i)
    choice=rng(LOT,i,"task",17051+j).uniform
    # Only task fixture orientation and timing change. All electrical and
    # mechanical process draws use the pre-registered cohort family.
    theta=float(choice(-np.pi,np.pi))
    clock=float(choice(-np.pi,np.pi))
    def sample(task):
        return c.Spec(motor=k,case=task,reader=read,initial=theta,phase=clock)
    cases=[('plain',sample(name)) for name in os.fs.f.CASES]
    for d,key in enumerate(EXTRA):
        cases.append((key,sample_from(sample(RATED[(i+j+d)%len(RATED)]),key,i)))
    rows=[]
    fits=[]
    surprise=[]
    for change,b in cases:
        x=c.prepare(fn,LOT,i,b,setup)
        plan={'focus':o.prior(),'direction':obs}
        if b.case!='rest':
            for tag,profile in settings.items():
                e,r=p.assess(tracker,x,tag,profile['n'],bool(profile['accelerate']))
                fits.append(dict(variation=change,**r))
                if e.valid:plan[tag]=obs.start(b,e)
                if change=='plain' and b.case==RATED[(i+j)%len(RATED)]:
                    for event in p.FAULTS:
                        _,q=p.assess(tracker,x,tag,profile['n'],bool(profile['accelerate']),event)
                        surprise.append(q)
        for name,g in plan.items():
            score=o.measure(lib,x,name,g)
            rows.append(dict(variation=change,origin=b.initial,offset=b.phase,**score))
    return rows,fits,surprise


def matched(rows,fits):
    result=[]
    for key,group in cc.group(fits,['variation','receiver']):
        which=key['variation']
        active={(r['index'],r['motor'],r['case']) for r in group if r['allowed']}
        for method in ('focus','direction',key['receiver']):
            comp=[r for r in rows if r['variation']==which and r['mode']==method
                         and (r['index'],r['motor'],r['motion']) in active]
            check(len(comp)==len(active),'paired handoff rows')
            score=os.summary(comp,['mode'])[0]
            span=sum(r['early_q_min']<0 for r in comp if not r['fault'])
            clean=sum(bool(r['good'] and r['first_wrong']<0 and r['early_q_max']<=1.15) for r in comp)
            result.append(dict(**key,built=len(group),**score,early_wrong=span,
                    clean=clean,alignment_refusals=len(group)-len(active)))
    return result


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    obs=guided()
    settings=setting()
    path,compute=o.library()
    shot,api=c.s.compile_track()
    source,enc=wire.library()
    fn=wire.connect(source)
    tracker=c.s.attach(shot)
    lib=o.connect(path)
    tasks=product([fn],[tracker],[lib],[obs],[settings],IDS,c.DUTY)
    rows=[]
    fits=[]
    surprise=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for group,attempts,errors in pool.map(block,tasks):
            rows+=group
            fits+=attempts
            surprise+=errors
            print(group[0]['index'],group[0]['motor'],len(rows),flush=True)
    n=len(c.DUTY)*len(IDS)
    check(len(rows)==n*2*(len(os.fs.f.CASES)+len(EXTRA))+sum(r['allowed'] for r in fits) and
          len(fits)==2*n*(len(RATED)+len(EXTRA)) and len(surprise)==n*2*len(p.FAULTS),'coverage')
    condition=os.summary([r for r in rows if r['mode'] in ('focus','direction')],['variation','mode'])
    paired=matched(rows,fits)
    files=cc.write('direction_check',[('trials',rows,True),('starts',fits,True),
                  ('faults',surprise,True),('classes',p.classify(fits,['variation','receiver']),False),
                  ('issues',p.classify(surprise,['receiver','issue']),False),
                  ('starter',paired,False),('comparisons',condition,False)],record)
    receipt('direction_check',INPUTS,dict(lot=LOT,ids=list(IDS),wire=enc,angle=api,compiler=compute,
            trials=len(rows),attempts=len(fits),faults=len(surprise)),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
