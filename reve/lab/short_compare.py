"""Trade the second electrical observation against sensing and scheduling burden."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from itertools import product
from unittest.mock import patch
import argparse
import json

import numpy as np

from . import short_cost,short as d,window_check as wc
from .short import ds,c,s,Plan
from .window_check import sc,ss,cc,t,wire
from .records import receipt,check,EVIDENCE

INPUTS=[*short_cost.INPUTS,short_cost.__file__,EVIDENCE/'short_cpu.json',__file__]
TRIALS=['positive','negative','rest','reverse','collision','vibrate','light']
NAMES=['coarse','fine','full','plain','fuse60','fuse90','fuse98','eight','eight_mix','gentle','mid']
PLANS=[
    Plan('coarse',divider=1),Plan('fine'),Plan('full',0),
    Plan('plain',1),Plan('fuse60',2,.6),Plan('fuse90',2,.9),Plan('fuse98',2,.98),
    Plan('eight',1,n=8),Plan('eight_mix',2,.90,n=8),
    Plan('gentle',2,.90,'fast_soft',8),Plan('mid',2,.90,'fast_mid')]
DEV=range(3956,3958)


def block(arg):
    fn,ctrl,obs,modes,slow,lot,i,k,plans,extended,all_stages=arg
    j=list(c.DUTY).index(k)
    reader=c.s.USERS[(i+j)%4]
    fit=c.s.setup(fn,k,reader,lot,i)
    r=c.p.rng(lot,i,'mechanics',373101)
    start,phase=r.uniform(0.,np.pi*2.,2)
    di=t.capture(lot,i)
    rows=[];steps=[]
    for n,(case,b,issue) in enumerate(wc.profiles(i,k,reader,j)):
        if case not in TRIALS and not extended:continue
        p=0 if case.startswith('sweep_') else n
        stage=ss.es.STAGES[(i+j+p)%3]
        x=c.prepare(fn,lot,i,wc.replace(b,initial=start,phase=phase),fit)
        if issue=='angle':
            idx=b.warm+b.n//2
            x.stream['data'][idx:]=x.stream['data'][idx-1]
        for key in ss.es.STAGES if all_stages and case in TRIALS else [stage]:
            h=t.power(key,lot,i)
            for plan in plans:
                loop=ctrl(plan)
                f=modes[plan.mode]
                row=s.trial(loop,x,h,di,f,slow,case,plan.name,obs,samples=plan.n)
                rows.append(dict(ctrl=plan.kind,bins=plan.n,retain=plan.mix,
                     supply=b.voltage,initial=start,theta=phase,injected=issue or '-',**row))
                if case=='rest' and key==stage:
                    steps+=wc.step(loop,x,h,di,f,slow,plan.n,plan.name)
    return rows,steps


def evaluate(lot,ids,plans,workers,extended,all_stages,lib=d.library,connect=d.connect):
    check(1<=workers<=4 and list(ss.es.CASES)==TRIALS,'unexpected grid')
    binary,compiler=lib()
    src,api=wire.library()
    jobs=product([wire.connect(src)],[connect(binary)],[t.oc.guided()],[s.fit.methods()],
               [s.rc.code_to_set('rapid1')],[lot],ids,c.DUTY,[plans],[extended],[all_stages])
    rows=[];steps=[]
    with patch.object(c.s,'trajectory',sc.trajectory),ThreadPoolExecutor(max_workers=workers) as pool:
        for j,(group,more) in enumerate(pool.map(block,jobs)):
            rows+=group;steps+=more
            if j%4==0:print(j,group[0]['motor'],len(rows),len(steps),flush=True)
    basic=[row for row in rows if row['condition'] in TRIALS]
    size=len(ids)*len(c.DUTY)*len(plans)
    check(len(basic)==size*len(TRIALS)*(3 if all_stages else 1),'wrong motion count')
    check(len(rows)-len(basic)==size*(len(sc.OTHER)+len(wc.EXTRA))*int(extended),'stress')
    check(len(steps)==len(ids)*(1+len(c.DUTY))*len(plans),'step count')
    totals=ss.score(basic,['mode'])
    details=ss.score(rows,['mode','condition'])
    settled=wc.report(steps)
    info=dict(lot=lot,ids=list(ids),plans=[asdict(x) for x in plans],compiler=compiler,
              encoder=api,cases=len(rows),steps=len(steps),extended=extended,all_stages=all_stages)
    tables=[('cases',rows,True),('raw',steps,False),('steps',settled,False),('tasks',details,False),
            ('motors',ss.score(basic,['motor','mode']),False),('modes',totals,False)]
    for v in totals:
        selected=next(x for x in settled if x['mode']==v['mode'] and x['fraction']==1.)
        print(v['mode'],v['meets'],v['attempts'],selected['per_tick'],selected['per_carrier'])
    return info,tables


def run(record=False,workers=1):
    check([x.name for x in PLANS]==NAMES,'methods')
    info,tables=evaluate('development',DEV,PLANS,workers,False,False)
    files=cc.write('prepared',tables,record)
    receipt('prepared',INPUTS,info,record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--workers',type=int,default=1)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
