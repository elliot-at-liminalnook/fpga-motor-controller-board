"""Compare exact outer algorithms and calibrated drives on the C torque stand."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import argparse
import csv

import numpy as np
from . import joint as j
from .joint import Setting as S,check,cc,receipt,EVIDENCE
from .records import ROOT

REFERENCE='revc/evidence/shortlist-force.csv'
INPUTS=[*j.INPUTS,__file__,REFERENCE,EVIDENCE/'joint_reference.json',
        EVIDENCE/'effort_floor.json']
DRY=j.Profile('dry',edge=1.,us=420.,inverse=1.,gate=.0002)
HARD=j.Profile('hard',edge=1.35,us=300.,inverse=1.,gate=.00001)
PROFILES=(j.LEGACY,j.RAW,j.FOLLOW,j.QUICK,j.LINE,DRY,HARD)
LABELS=('rigid','preloaded','small','spring','play','free','preload_gap')
DEV=range(8460,8464)
EXAMPLES={'H','BW','GBM','P','arm','M83','D63'}
KEEP=('target','delivered','feedback','indicated','average','peak','link','input','reaction',
       'stretch','load','speed','alive','reason','estimated','authorized','watch')


def trace(x,s,profile,z,tag,stride=10):
    for i in range(0,s.n,stride):
        yield dict(index=x.index,setting=tag,task=s.task,motor=s.name,gear=s.transmission,
               condition=s.condition,sign=s.sign,Hz=s.hz,fault=s.fault,policy=profile.name,k=i,
               **{name:round(float(z[name][i]),11) for name in KEEP})


def cases(i):
    for task in j.SYN:
        for sign in (1,-1):
            for scene in LABELS:
                if task!='H' and scene not in LABELS[:3]:continue
                spec=S(task,condition=scene,sign=sign,drive='G' if task=='H' else 'I')
                for code in PROFILES:yield 'compare',spec,code
        if i==8460:
            spec=S(task,drive='G' if task=='H' else 'I')
            for condition in ('preloaded','small','play','spring'):
                s=replace(spec,condition=condition)
                for n in (1,6,12):
                    for code in (j.LEGACY,DRY):yield 'refine',replace(s,parts=n),code
    for task,motor,stage,connection in (
            ('H','M83','G','geared'),('arm','D63','S','geared'),
            ('arm','BW','I','direct'),('P','GBM','I','direct')):
        for scenario in ('preloaded','small','spring'):
            s=S(task,motor,stage,scenario,connection)
            for code in PROFILES:yield 'commercial',s,code
    if i==8461:
        for stage in ('I','S'):
            for method in (j.LEGACY,j.QUICK,j.LINE):
                for level in ('H','arm','P'):
                    for cond in ('preloaded','small'):
                        yield 'probe',S(level,condition=cond,drive=stage),method
    for freq in (12.5,25.,37.5,50.,75.,100.):
        for whom in ('H','P'):
            for cond in ('spring','preloaded'):
                s=S(whom,condition=cond,hz=freq,n=6400)
                for code in (j.LEGACY,DRY,j.LINE):yield 'frequency',s,code
    for task in j.SYN:
        for issue in j.FAULTS[1:]:
            for law in (j.LEGACY,DRY):
                yield 'fault',S(task,fault=issue),law


def one(fn,decoder,i):
    results=[];events=[]
    drives={}
    for tag,s,r in cases(i):
        if s.name not in drives:
            drives[s.name]=j.arrange(decoder,'development',i,s,not s.real)
        x=drives[s.name]
        z=j.execute(fn,x,s,r)
        row=j.statistics(x,s,r,z)
        row.update(setting=tag,parts=s.parts,duration_ms=s.n/20)
        results.append(row)
        if i==8460 and s.sign==1 and ((tag=='compare' and r.name in
           ('legacy','slope','preview','dry','hard')) or
           (tag=='commercial' and r.name in ('legacy','dry','preview')) or
           (s.task=='H' and tag=='fault' and r is DRY)):
            events.extend(trace(x,s,r,z,tag))
    print(i,len(results),sum(a['accepted'] for a in results),flush=True)
    return results,events


def historical():
    # Cross-check the C spreadsheet against the published amplitudes.
    with (ROOT/REFERENCE).open() as f:
        rows=list(csv.DictReader(f))
    table={}
    for row in rows:
        k,desc=row['case'].split('_',1)
        if desc not in LABELS:continue
        ex=S(k,condition=desc)
        flip=1-2*int(row['axis'])
        check(abs(float(row['amplitude_Nm'])-ex.tone*flip)<1.e-8 and
              abs(float(row['target_Nm'])-ex.bias*flip)<1.e-8,'C tone mismatch')
        key=(k,desc,int(row['axis']))
        check(key not in table,'repeated axis')
        table[key]=row
    return table


def aggregate(rows):
    earlier=historical()
    for k,group in cc.group(rows,['setting','motor','task','transmission','condition','drive',
                                  'Hz','sign','policy','parts','fault']):
        active=[r for r in group if r['accepted']]
        prior=earlier.get((k['task'],k['condition'],int(k['sign']==-1)),{}) if k['setting']=='compare' else {}
        def median(name):return float(np.median([u[name] for u in active])) if active else ''
        yield dict(**k,n=len(group),active=len(active),peak_A=max(r['peak_A'] for r in group),
            refused=sum(not r['approved_map'] for r in group),stopped=sum(r['first']>0 for r in group),
            arm_C=prior.get('arm_tracking_error_pct',''),fpga_C=prior.get('fpga_tracking_error_pct',''),
            old_running=prior.get('comparable',''),median_pct=median('total_pct'),bias_Nm=median('bias_Nm'),
            fundamental=median('fundamental_pct'),gain=median('gain'),phase=median('phase'),
            peak_Nm=max(r['peak_load_Nm'] for r in group),winding_J=median('copper_J'),
            worst_pct=max((r['total_pct'] for r in active),default=''))


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    fn,codec,tools=j.library()
    with j.extended(),ThreadPoolExecutor(workers) as stack:
        trials=list(stack.map(lambda i:one(fn,codec,i),DEV))
    rows=sum((r for r,_ in trials),[])
    waves=sum((w for _,w in trials),[])
    summary=list(aggregate(rows))
    files=cc.write('joint_lab',[('trials',rows,True),('conditions',summary,False),
                      ('motion',waves,True)],record)
    receipt('joint_lab',INPUTS,dict(tools=tools,n=len(rows),
            total_frames=sum(r['ticks'] for r in rows),profiles=[vars(x) for x in PROFILES]),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--workers',type=int,default=1)
    run(**vars(cli.parse_args()))
