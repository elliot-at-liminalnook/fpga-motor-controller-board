"""Measure instructions by release time before ranking optimized implementations."""
from pathlib import Path
import argparse
import struct
import tempfile

import numpy as np

from . import short as d,thumb,wire
from .short import ds,c,s
from .records import OUT,EVIDENCE,check,receipt
from . import coast_compare as cc

IDS=range(3952,3956)
CASES=('collision','vibrate','reverse','rest')
METHODS=('prepared','direct','integrate')
JOB7='reve/lab/short7_case.c'
INPUTS=[*d.INPUTS,__file__,JOB7]
HEADERS=[*ds.HEADERS,d.CODE]
TASKS=('angle',*('prepare issue retire'.split()*3))


def capture(fn,ctrl,path,plans,ids=IDS):
    sfit=s.fit.methods()
    slow=s.rc.code_to_set('rapid1')
    obs=ds.t.oc.guided()
    items=[]
    with path.open('wb',buffering=0) as out:
        for i in ids:
            for k,motor in enumerate(c.DUTY):
                mode=CASES[(k+i)%4]
                reader=c.s.USERS[(k//2+i)%4]
                n=935 if mode=='collision' else 130
                x=c.prepare(fn,'development',i,c.Spec(n=n,motor=motor,reader=reader,case=mode))
                h=ds.t.power('GIS'[(k+2*i)%3],'development',i)
                z=ds.t.capture('development',i)
                marks=np.zeros(n,np.int32)
                marks[[0,1,4,9,18,80,129]]=1
                if n==935:marks[[886,899,902,919]]=1
                for plan in plans:
                    a,b,w=s.run(ctrl(plan,marks,out,not items),x,h,z,sfit[plan.mode],slow,
                                guide=obs,samples=plan.n)
                    check(not a['fault'],'captured control rejected '+str(a))
                    for tick in np.flatnonzero(marks):
                        for j,task in enumerate(TASKS):
                            items.append(dict(index=i,motor=motor,reader=reader,stage=h.stage,
                                       case=mode,tick=int(tick),plan=plan.name,n=plan.n,
                                       task=task,slot=(j-1)//3))
    with path.open('r+b') as out:
        out.seek(4);out.write(struct.pack('<I',len(items)))
    return items


def schedule(rows):
    summary=[];frames=[]
    keys=['optimistic','table','busy']
    for tags,g in cc.group(rows,['plan','task']):
        summary.append(dict(**tags,count=len(g),**{k:max(u[k] for u in g) for k in (
                         *keys,'instructions','transfers','divides')}))
    for tags,g in cc.group(rows,['index','motor','tick','plan']):
        check(tuple(x['task'] for x in g)==TASKS,'incomplete frame')
        data=dict(**tags,n=g[0]['n'])
        for key in keys:
            def cost(i,j):return sum(r[key] for r in g[i:j])
            n0=cost(0,3)
            prep=max(cost(3,6),cost(6,9))
            data[key+'_begin']=n0
            data[key+'_steady']=prep
            data[key+'_frame']=cost(0,10)
            data[key+'_issue']=max(g[i][key] for i in (2,5,8))
            data[key+'_first']=n0+g[9][key]
        frames.append(data)
    return summary,frames


def measure(binary,program,headers,api,plans,methods,name,ids=IDS,cpu='m4'):
    lib,compiler=binary()
    encoder,tool=wire.library()
    with tempfile.TemporaryDirectory(dir=OUT) as folder:
        path=Path(folder)/'input.dat'
        cases=capture(wire.connect(encoder),methods(lib),path,plans,ids)
        print('emulating',len(cases),'calls',flush=True)
        results,meta=thumb.execute(path,program,headers,[api],save=name+'.asm',cpu=cpu)
    for r,z in zip(cases,results,strict=True):r.update(z)
    tasks,frames=schedule(cases)
    summary=dict(compiler=compiler,encoder=tool,target=meta,ids=list(ids),lot='development',
                 candidates=[vars(p) for p in plans],calls=len(cases))
    for tags,g in cc.group(frames,['plan']):
        print(tags['plan'],{k:max(r[k] for r in g) for k in g[0] if k.startswith('table_')})
    return cases,tasks,frames,summary


def run(record=False,quick=False,cpu='m4'):
    check(not (record and quick),'partial test')
    plans=[d.Plan(key,i,.9,n=12 if i==0 else 8) for i,key in enumerate(METHODS)]
    name='short_cpu' if cpu=='m4' else 'high_cpu'
    rows,tasks,frames,info=measure(lambda:d.library(high=cpu=='m7'),JOB7 if cpu=='m7' else d.JOB,
                        HEADERS,d.API,plans,d.connect,name,
                        (IDS[0],) if quick else IDS,cpu)
    if quick:return
    files=cc.write(name,[('calls',rows,True),('tasks',tasks,False),('frames',frames,False)],record)
    receipt(name,INPUTS,info,record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--quick',action='store_true')
    ap.add_argument('--cpu',choices=('m4','m7'),default='m4')
    run(**vars(ap.parse_args()))
