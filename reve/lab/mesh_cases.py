"""Evaluate held-out identification and the cost of trusting a friction model by default."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import argparse
from collections import Counter

import numpy as np

from . import mesh_task as w
from .mesh_task import j,m,t,check
from .microslip import S,Friction,cc,receipt

INPUTS=[*w.INPUTS,__file__,'reve/evidence/preslip.json','reve/evidence/joint_lab.json']
INDICES=range(8600,8604)


def conditions():
    for name in ('H','arm','P'):
        c=S(name,drive='G' if name=='H' else 'I')
        if name=='P':
            yield 'original',c,Friction()
            c=replace(c,stiffness=220.)
        for model in (Friction(),Friction('stop',.02),Friction('stop',.1),
                      Friction('stop',.5),Friction('stop',2.),Friction('dahl',.1),
                      Friction('dahl',.5),Friction('stop',.1,idle=.20)):
            yield 'drawing',c,model
        yield 'milder',replace(c,efficiency=(1.+c.eta)*.5),Friction()
        for model in (Friction(),Friction('stop',.1)):
            yield 'ideal',replace(c,efficiency=1.),model
    for task,coil,stage,link in [('H','M83','G','geared'),('arm','D63','S','geared'),
                                 ('arm','BW','I','direct'),('P','GBM','I','direct')]:
        s=S(task,coil,stage,transmission=link)
        yield 'winding',s,Friction()
        if link=='geared':
            yield 'winding',s,Friction('stop',.1)
        else:
            yield 'preload',replace(s,drag=.02*s.bias_scale),Friction('dahl',.2)


def wave(i,k,z,condition,step,s,policy):
    for a in range(0,s.n,step):
        yield dict(index=i,spec=k,condition=condition,mode=policy,tick=a,
           **{key:round(float(z[key][a]),10) for key in
              ['target','estimated','feedback','reaction','input','stretch','contact_Nm',
               'stored_J','released_J','peak','reason','delivered']})


def score(fn,codec,i):
    keys={}
    readings=[];trials=[];traces=[]
    for k,(tag,s,plant) in enumerate(conditions()):
        if s.name not in keys:keys[s.name]=j.arrange(codec,'development',i,s,not s.real)
        x=keys[s.name]
        z,_,r,a=w.measure(fn,x,s,plant)
        readings.append(dict(spec=k,kind=tag,**a))
        keep=i==8600 and s.name in ('H','P','GBM') and tag in ('drawing','winding')
        if keep:traces.extend(wave(i,k,z,'sweep',10,replace(s,n=t.N),'follow'))
        for test in ('preloaded','small'):
            spec=replace(s,condition=test)
            for mode in w.methods(r):
                q,fields=w.evaluate(fn,x,spec,plant,mode,r)
                trials.append(dict(spec=k,kind=tag,**fields))
                if keep:traces.extend(wave(i,k,q,test,10,spec,mode.name))
    print(i,len(readings),len(trials),Counter(u['choice'] for u in readings),flush=True)
    return readings,trials,traces


def summarize(trials):
    for desc,batch in cc.group(trials,['spec','kind','motor','condition','policy','shape',
                                    'spread','idle','stiffness','loss','drag']):
        live=[q for q in batch if q['accepted']]
        def get(k,op=np.median):return float(op([u[k] for u in live])) if live else ''
        yield dict(**desc,attempts=len(batch),enabled=len(live),selected=sum(t['selected'] for t in batch),
           median_pct=get('total_pct'),worst_pct=get('total_pct',np.max),bias_Nm=get('bias_Nm'),
           rms_Nm=get('total_Nm'),peak_Nm=max(t['peak_load_Nm'] for t in batch),
           first=max(q['first'] for q in batch),current_A=max(q['peak_A'] for q in batch))


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    fn,codec,meta=w.build()
    with j.extended(),ThreadPoolExecutor(workers) as pool:
        data=list(pool.map(lambda i:score(fn,codec,i),INDICES))
    reads,trials,traces=[sum(z,[]) for z in zip(*data,strict=True)]
    summary=list(summarize(trials))
    files=cc.write('mesh_lab',[('sweeps',reads,False),('trials',trials,True),
               ('signals',traces,True),('conditions',summary,False)],record)
    receipt('mesh_lab',INPUTS,dict(tools=meta,stations=len(reads),conditions=len(summary),
          episodes=len(trials),train_ms=t.N*.05),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
