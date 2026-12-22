"""Replay measured thermal adjustments on Arm and check both deadlines including carry."""
from pathlib import Path
from unittest.mock import patch
import argparse
import struct
import tempfile
from . import idle as v,short_cost as m,slot_order as order
from .idle import np,check,receipt,OUT,EVIDENCE
from .slot_order import c

ENTRY='reve/lab/idle_case.c'
INPUTS=[*v.INPUTS,v.__file__,*order.INPUTS,order.__file__,ENTRY,EVIDENCE/'idle.json']


def capture(image):
    tags=[]
    with image.open('wb',buffering=0) as sink,v.p.j.extended():
        for idx,(i,*opts) in v.jobs():
            if i not in (9970,9975):continue
            x,z,cmd,parts=v.p0.bench(i,*opts)
            marks=np.zeros(len(cmd),'i4')
            j=parts['push'][0]
            b=parts['brake'][0]
            marks[[0,19,39,40,j,j+19,j+20,j+21,j+59,j+60,b,b+19,b+20]]=1
            if opts[-1]=='forced':marks[[j+1459,j+1460,j+1559,j+1560]]=1
            v.MEASURE(sink.fileno(),int(not tags),marks.ctypes.data)
            try:
                code,_,_,shifts=v.s.run_one(x,z,cmd,5)
                check(code==0 and v.TRACE()==10*marks.sum(),('missing calls',idx,code))
            finally:v.MEASURE(-1,0,None)
            for tick in np.flatnonzero(marks):
                for n,task in enumerate(m.TASKS):
                    slot=(n-1)//3
                    tags.append(dict(id=idx,tick=int(tick),task=task,slot=slot,
                              slow=int(tick%20==19),shift=int(shifts[tick*3+max(slot,0)])))
    with image.open('r+b') as sink:
        sink.seek(4);sink.write(struct.pack('<I',len(tags)))
    check(any(t['shift']<0 for t in tags)and any(t['shift']>0 for t in tags),'shift history')
    return tags


def charges(calls):
    records=[]
    for base,subset in c.cc.group(calls,['task','slot']):
        for scope in ('ordinary','periodic'):
            group=[r for r in subset if not r['slow'] or scope=='periodic']
            for kind in c.b.COSTS:
                jobs=c.settings(kind,'report_clock')[0]
                prior=jobs[base['task'],base['slot']]
                observed=max(r[kind]for r in group)
                records.append(dict(**base,scope=scope,kind=kind,old=prior,new=observed,
                                    cycles=max(prior,observed)))
    return records


def assess(cost):
    outcomes=[]
    for scope in ('baseline','ordinary','periodic'):
        for kind in c.b.COSTS:
            base,loads,ev=c.settings(kind,'report_clock')
            tasks=dict(base)
            for r in cost:
                if r['scope']==scope and r['kind']==kind:
                    tasks[r['task'],r['slot']]=r['cycles']
            for link in c.PATHS[:2]:
                with patch.object(c,'settings',return_value=(tasks,loads,ev)):
                    row,_=order.rank(kind,'report_clock',link)
                outcomes.append(dict(scope=scope,**row))
                if kind=='table': print(scope,row,flush=True)
    return outcomes


def run(record=False):
    tool=v.compile_instrument()
    v.connect()
    with tempfile.TemporaryDirectory(dir=OUT) as scratch:
        image=Path(scratch)/'calls.dat'
        calls=capture(image)
        print('captured',len(calls),flush=True)
        traces,meta=m.thumb.execute(image,ENTRY,[*m.HEADERS,'reve/controller/advance.h',
               v.s.SHIFT,v.CONTROL],[m.d.API,v.WRAP],save='idle.asm',cpu='m7')
    for call,r in zip(calls,traces,strict=True):call.update(r)
    summary=charges(calls)
    outcomes=assess(summary)
    files=c.cc.write('idle_cpu',[('calls',calls,True),('tasks',summary,False),
                                  ('plans',outcomes,False)],record)
    receipt('idle_cpu',INPUTS,dict(instrument=tool,calls=len(calls),target=meta),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
