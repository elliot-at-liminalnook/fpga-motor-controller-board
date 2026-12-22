"""Combine response-time errors with electrical spread on an unchanged motor program."""
import argparse
from dataclasses import replace
import json
from . import chop as b
from .chop import t,group,r,check,EVIDENCE,digest,receipt,write,get_context,TIGHT,TEST,INPUTS,OFF

CHOICES=TEST[2:]
STEM=EVIDENCE/'interrupt_selection.json'


def options(stage):
    if stage=='selection':return CHOICES
    picked=json.loads(STEM.read_text())['results']['picks']
    return [OFF]+[c for c in CHOICES if c.label in picked]


def modes(x):
    yield x,TIGHT,'same'
    if not x.threshold:return
    if x.method=='internal':
        low=replace(x,overlap=1,multiplier=(470./510.)/(1.06*1.01))
        high=replace(x,blank_us=2.5,delay_us=2.5,multiplier=(550./510.)/(.94*.99))
    else:
        low=replace(x,delay_us=.6,multiplier=(x.value-.015)/(1.03*x.value))
        high=replace(x,delay_us=3.,multiplier=(x.value+.015)/(.97*x.value))
    yield high,replace(TIGHT,extreme='low_L'),'late_thin'
    yield high,TIGHT,'late'
    yield low,TIGHT,'early'
    yield low,replace(TIGHT,extreme='hot',sample=t.SLOW),'early_hot'


def job(case):
    stage,(lot,page,i)=case
    seed,dev,_=r.devices(lot,page,i)
    tag=dict(lot=lot,page=page,pair=i)
    roster=dict(**tag,ready=int(bool(dev)),seed=seed)
    rows=[]
    if not dev:return roster,rows
    for opt in options(stage):
        for cfg,drive,label in modes(opt):
            m,x,_,_=b.evaluate(dev,i,seed,cfg,drive)
            reject=bool(not m['control_valid'] or m['over_force'] or m['gated'] or m['over'] or
                        m['trip'] or m['false'])
            rows.append(dict(**tag,mode=cfg.method,device=cfg.label,stress=label,**m,**x,
                         threshold=cfg.threshold,invalid=int(reject),credit=int(not reject and m['usable'])))
    print(stage,page,i,len(rows),sum(o['invalid'] for o in rows),flush=True)
    return roster,rows


def rank(data):
    def priority(a):
        subset=[o for o in data if o['device']==a.label]
        per=[sum(t['credit'] for t in samples) for _,samples in group(subset,['stress'])]
        check(len(per)==5,'conditions')
        return (sum(t['invalid'] for t in subset),-min(per),-sum(per),
              -sum(t['min_mm']>=18. for t in subset),max(t['physical_A'] for t in subset))
    return [min([a for a in CHOICES if a.method==name],key=priority).label
            for name in ('internal','external')]


def run(stage,workers=1,record=False):
    check(1<=workers<=4,'workers')
    inputs=[*INPUTS,b.__file__,__file__,b.SELECTION,'docs/rev-e/TIMING-TEST.md']
    if stage=='selection':cases=list(t.grid_jobs())
    else:
        inputs.append(STEM)
        cases=[z for p in range(10,14) for z in t.targeted('challenge',p,6,4.55,6.4,6.7)]
    with b.linked():
        binary=digest(b.bench.directory()/'brush.so')
        check(binary==json.loads(b.SELECTION.read_text())['results']['binary'],'rebuild chop')
        with get_context('fork').Pool(workers) as pool:
            roster,groups=zip(*pool.imap(job,[(stage,c) for c in cases]),strict=True)
    data=sum(groups,[])
    totals=list(b.analyze(data))
    for o in totals:
        subset=[s for s in data if (o['device'],o['stress'])==(s['device'],s['stress'])]
        o.update(invalid=sum(a['invalid'] for a in subset),passed=sum(a['credit'] for a in subset))
        o['eligible']=int(not o['invalid'])
    picks=rank(data) if stage=='selection' else []
    key='interrupt_'+stage
    files=write(key,[('roster',list(roster),False),('grips',data,True),('summary',totals,False)],record)
    receipt(key,inputs,dict(picks=picks,source=binary,attempts=len(roster)),record,files)
    print(stage,picks,flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=('selection','confirmation'))
    p.add_argument('--workers',type=int,default=1)
    p.add_argument('--record',action='store_true')
    run(**vars(p.parse_args()))
