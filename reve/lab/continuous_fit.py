"""Fault time moves relative to the six-sample fit and consistency window."""
import argparse
from itertools import product
from dataclasses import replace
import numpy as np
from . import flux_check as f,pickup as p,orient as o,couple as c,wire,coast_compare as cc
from ..controller import continuity as step,witness as w
from .records import EVIDENCE,check,receipt
from .cohort import rng

LOT='confirmation'
IDS=range(3080,3112)
INPUTS=[*f.INPUTS,f.__file__,step.__file__,__file__,EVIDENCE/'flux_check.json']
OPTIONS={'strict':None,'middle':(.025,1.65),'precise':(.012,1.12),'generous':(.04,2.)}
INSTANTS=(1,3,6,10,17,24,36,72)


def cases(snapshot,x,tracker,ch):
    yield 'normal',0,snapshot
    for code in ('scale','drift','together','reverse','swap','held','frozen'):
        yield code,0,o.open_record(tracker,x,ch,f.N,code)
    for name,length in product(('change','sudden','slide'),INSTANTS):
        v=snapshot.line.copy()
        if name=='change':v[-length:]*=.92
        if name=='sudden':v[-length:]+=np.array([-.30,0.,.30])
        if name=='slide':v[-length:]*=np.linspace(1.-.08/length,.92,length)[:,None]
        yield name,length,replace(snapshot,line=v)


def evaluate(tracker,x,ch):
    b=x.b
    m=x.d.m
    z=o.open_record(tracker,x,ch,f.N)
    records=[]
    for key,n,snap in cases(z,x,tracker,ch):
        g=o.handoff.fit(w.tail(snap),m,6)
        k=max(7,min(int(2.3/max(.001,np.median(abs(snap.encoder_turn)))),60))
        issue=g.warning or w.error(m,snap,g,k).verdict(*f.CONFIGS['strict'][1:])
        budget=None if issue else step.assess(snap,m,g)
        result=p.compare(x,g)
        for method,gains in OPTIONS.items():
            reason=issue
            if not issue and gains:reason=budget.note(*gains)
            records.append(dict(index=x.index,motor=b.motor,case=b.case,reader=b.reader,
                         channel=ch,kind=key,duration=n,screen=method,allowed=int(not reason),
                         reason=reason,**result))
    return records


def run(record=False):
    lib,flags=wire.library()
    path,dec=c.s.compile_track()
    fn=wire.connect(lib)
    tracker=c.s.attach(path)
    rows=[]
    for i,k in product(IDS,c.DUTY):
        j=list(c.DUTY).index(k)
        r=i-IDS[0]
        d=rng(LOT,i,'task',32500+j)
        spec=c.Spec(motor=k,reader=c.s.USERS[(i+j)%4],
             case=f.TASKS[(r//4+j)%4],phase=d.uniform(-np.pi,np.pi),
             initial=d.uniform(-np.pi,np.pi),n=50)
        x=c.prepare(fn,LOT,i,spec)
        for ch in p.SOURCES:rows+=evaluate(tracker,x,ch)
        if j==len(c.DUTY)-1:print(i,len(rows),flush=True)
    check(len(rows)==len(IDS)*len(c.DUTY)*len(p.SOURCES)*len(OPTIONS)*(8+3*len(INSTANTS)),
           'all change points')
    files=cc.write('continuity',[('trials',rows,True),
         ('events',p.classify(rows,['channel','kind','screen']),False),
         ('lags',p.classify(rows,['channel','kind','duration','screen']),False),
         ('normal',p.classify([r for r in rows if r['kind']=='normal'],
                 ['channel','case','screen']),False)],record)
    receipt('continuity',INPUTS,dict(lot=LOT,ids=list(IDS),compiler=flags,
            angle=dec,thresholds=OPTIONS),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
