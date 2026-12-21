"""Keep identical sensor and transistor histories through two control deadlines."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
from unittest.mock import patch
import argparse
import json

import numpy as np

from . import slot_search as ss,regulation_check as rc,slots as s,couple as c,terminal as t
from . import coast_compare as cc,edge_search as es
from .records import EVIDENCE,receipt,check

DECISION=EVIDENCE/'slots.json'
INPUTS=[*ss.INPUTS,ss.__file__,DECISION,__file__]
LOT='challenge'
IDS=range(3480,3486)
FREQ=(105,242,417,663,1000,1660)
OTHER=(*rc.OTHER,'filter','settle',*('sweep_'+str(x) for x in FREQ))
prior=c.s.trajectory


def trajectory(case,v0,phase,initial):
    if not case.startswith('sweep_'):return prior(case,v0,phase,initial)
    def mode(time):
        rate=2.*np.pi*int(case.split('_')[1])
        return (initial+.1*v0*(time+.5*np.sin(rate*time+phase)/rate),
                .1*v0*(1.+.5*np.cos(rate*time+phase)))
    return mode


def selection():
    q=s.fit.methods()
    return {p['mode']:q[p['mode']] for p in json.loads(DECISION.read_text())['results']['picked']}


def profiles(k,i,u,j):
    yield from rc.tasks(k,i,u,j)
    b=c.Spec(motor=k,reader=u,case='reverse')
    yield 'filter',replace(b,filter_us=1.55,amplifier_us=.20),None
    yield 'settle',replace(b,filter_us=1.95,amplifier_us=.28,case='collision'),None
    for hz in FREQ:yield 'sweep_'+str(hz),replace(b,case='sweep_'+str(hz)),None


def block(arg):
    fn,cl,lib,obs,methods,settings,i,k,stage=arg
    j=list(c.DUTY).index(k)
    reader=c.s.USERS[(i+j)%4]
    fit=c.s.setup(fn,k,reader,LOT,i)
    rows=[]
    h=t.power(stage,LOT,i)
    d=t.capture(LOT,i)
    r=c.p.rng(LOT,i,'mechanics',9016)
    pos=r.uniform(0.,2.*np.pi)
    phase=r.uniform(0.,2.*np.pi)
    for index,(kind,b,issue) in enumerate(profiles(k,i,reader,j)):
        # Compare different vibration frequencies on the same stage.
        offset=0 if kind.startswith('sweep_') else index
        if kind in OTHER and stage!=es.STAGES[(i+j+offset)%3]:continue
        x=c.prepare(fn,LOT,i,replace(b,initial=pos,phase=phase),fit)
        if issue=='angle':
            start=b.warm+b.n//2
            x.stream['data'][start:]=x.stream['data'][start-1]
        batch=ss.compare_full(cl,lib,x,h,d,methods,settings,obs,kind)
        for row in batch:
            rows.append(dict(position=pos,phase=phase,tau=b.filter_us+b.amplifier_us,
                             L=b.Lgain,R=b.Rgain,K=b.power,injected=issue or '-',**row))
    return rows


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    live,info=ss.environment()
    methods=selection()
    settings={n:rc.code_to_set(n) for n in ss.BASE}
    tasks=product(*([x] for x in live),[methods],[settings],IDS,c.DUTY,es.STAGES)
    rows=[]
    # This process runs the dynamics sweep alone. Both sensor acquisition and
    # the motor's interpolated rotor flux must consume the same trajectory.
    with patch.object(c.s,'trajectory',trajectory),ThreadPoolExecutor(max_workers=workers) as pool:
        for ix,group in enumerate(pool.map(block,tasks)):
            rows+=group
            if ix%6==0:print(group[-1]['index'],group[-1]['motor'],len(rows),flush=True)
    basic=[r for r in rows if r['condition'] in es.CASES]
    full=len(IDS)*len(c.DUTY)*(len(methods)+len(settings))
    check(len(basic)==full*len(es.CASES)*len(es.STAGES),'nominal')
    check(len(rows)-len(basic)==full*len(OTHER),'stress')
    totals=ss.score(basic,['mode'])
    name='slots_check'
    files=cc.write(name,[('trials',rows,True),('methods',totals,False),
             ('motions',ss.score(rows,['condition','mode']),False),
             ('motors',ss.score(basic,['motor','mode']),False),
             ('stages',ss.score(basic,['stage','mode']),False)],record)
    receipt(name,INPUTS,dict(lot=LOT,ids=list(IDS),**info,selected=list(methods),Hz=list(FREQ),
                 trials=len(rows)),record,files)
    print('challenge',[(r['mode'],r['meets'],r['eligible']) for r in totals])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
