"""Challenge open-circuit proposals with a longer relationship, including
late and common failures. No new trajectory or excitation after admission.
"""
import argparse
from dataclasses import replace
from itertools import product
import numpy as np
from . import orient as o,orient_check as oc,couple as c,coast_compare as cc,pickup as p,wire
from .records import EVIDENCE,receipt,check
from .cohort import rng
from ..controller import witness as w

INPUTS=[*oc.INPUTS,w.__file__,oc.__file__,__file__,EVIDENCE/'direction_check.json']
LOT='challenge'
IDS=range(3000,3016)
TASKS=('positive','negative','vibrate','reverse')
CHANGES=(*p.FAULTS,'last_scale','last_dc','last_swap','late_hold','offset','matched_rate')
N=132
CONFIGS={'short':(12,.04,.05,.8),'long':(24,.04,.05,.8),'adaptive':(0,.04,.05,.8),
         'strict':(0,.025,.03,.65),'sensitive':(0,.025,.018,.45)}


def scenarios(tracker,x,receiver):
    base=o.open_record(tracker,x,receiver,N)
    axis=base.encoder_axis
    for name in CHANGES:
        if name=='normal':yield name,base
        elif name in p.FAULTS:yield name,o.open_record(tracker,x,receiver,N,name)
        else:
            trace=base.line.copy()
            if name=='last_scale':trace[-6:]*=.92
            if name=='last_dc':trace[-6:]+=np.array([-.3,0.,.3])
            if name=='last_swap':trace[-6:]=-trace[-6:,[2,1,0]]
            if name=='late_hold':trace[-6:]=trace[-7]
            if name=='offset':trace+=np.array([-.12,.03,.09])
            if name=='matched_rate':
                trace*=.92
                yield name,replace(base,line=trace,encoder_turn=base.encoder_turn*.92,
                              encoder_axis=.92*np.unwrap(axis)+.08*np.unwrap(axis)[-1])
            else:yield name,replace(base,line=trace)


def evaluate(tracker,x,receiver):
    rows=[]
    for issue,s in scenarios(tracker,x,receiver):
        m=x.d.m
        g=o.handoff.fit(w.tail(s),m,6)
        row=dict(index=x.index,motor=x.b.motor,reader=x.b.reader,case=x.b.case,
                 receiver=receiver,issue=issue,**p.compare(x,g))
        rows.append(dict(**row,screen='fit',allowed=int(g.valid),width=6,gain='',
                         radians='',mismatch='',span='',reason=g.warning))
        arc=max(np.median(abs(s.encoder_turn)),.001)
        estimate=max(7,min(int(2.3/arc),60))
        used={}
        for mode,(length,gain,angle,minimum) in CONFIGS.items():
            size=length or estimate
            if size not in used:used[size]=w.error(m,s,g,size)
            err=used[size]
            message=g.warning or err.verdict(gain,angle,minimum)
            rows.append(dict(**row,screen=mode,allowed=int(not message),width=size,gain=err.gain,
                          radians=err.angle,mismatch=err.mismatch,span=err.phase_advance,reason=message))
    return rows


def run(record=False):
    lib,compile_info=wire.library()
    path,decoding=c.s.compile_track()
    fn=wire.connect(lib)
    tracker=c.s.attach(path)
    rows=[]
    for i,k in product(IDS,c.DUTY):
        j=list(c.DUTY).index(k)
        z=i-IDS[0]
        kind=c.s.USERS[(z+j)%4]
        task=TASKS[(z//4+j)%4]
        span=rng(LOT,i,'task',30100+j)
        b=c.Spec(motor=k,reader=kind,case=task,n=40,
                 phase=span.uniform(-np.pi,np.pi),initial=span.uniform(-np.pi,np.pi))
        x=c.prepare(fn,LOT,i,b)
        for ch in p.SOURCES:rows+=evaluate(tracker,x,ch)
    check(len(rows)==len(c.DUTY)*len(IDS)*len(CHANGES)*(len(CONFIGS)+1)*len(p.SOURCES),'flux checks')
    normal=[r for r in rows if r['issue']=='normal']
    issues=p.classify(rows,['receiver','screen','issue'])
    motions=p.classify(normal,['receiver','screen','case'])
    base=p.classify(normal,['receiver','screen'])
    files=cc.write('flux_check',[('trials',rows,True),('issues',issues,False),
                   ('motion',motions,False),('normal',base,False)],record)
    receipt('flux_check',INPUTS,dict(lot=LOT,ids=list(IDS),length=N,tests=len(rows),
            compiler=compile_info,angle=decoding,options=CONFIGS),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
