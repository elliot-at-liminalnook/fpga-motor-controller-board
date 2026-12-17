"""One inferred repair and retest. Never route actions using the hidden fault."""
from __future__ import annotations
import argparse
from dataclasses import replace
import numpy as np
from . import assembly as A, diagnosis as D
from .study import check_or_save,pack,EVIDENCE,require

# Rebuild only the indicated subassembly. Fields are independently paired
# between actions. A correctly applied change can cause another defect.
MODULE={
 D.SEAT: ('fastener nut seat bearing thrust brake end', 'unseated washer loose bind'),
 D.WIRE: ('eccentric', 'reverse polarity backwards sensor_gap swapped missing'),
 D.ROUTE: ('cable', 'routing snag'),
 D.CELL: ('adhesive angle position gain zero offset amplifier memory bias',
          'bridge polarity missing stuck_side snag'),
 D.PAD: ('cast cavity cavity2 mix face relax', 'pad'),
 D.DRIVE: ('magnet copper dry flank viscous loss bearing eccentric', 'wrong weak bind sensor_gap'),
 D.FRAME: ('first second thin long wide location plate setting section guide strip blade2 support',
           'unseated'),
}
MINUTES=np.array([0.,4.,2.,4.,8.,3.,6.,10.,0.])
CASH=np.array([0.,.15,.10,.50,8.,1.50,28.,4.,0.])


def repair(z,f,new,newfault,d,worked,modules=MODULE):
    a=d.action
    alter=(a>0)&(a<D.STOP)&worked
    z2=z.copy()
    f2=f.copy()
    for code,(names,labels) in modules.items():
        mask=alter&(a==code)
        for key in names.split():
            z2[key]=np.where(mask if z[key].ndim==1 else mask[:,None],new[key],z2[key])
        for key in labels.split():
            f2[key]=np.where(mask,newfault[key],f2[key])
    return z2,f2


def assess(b,z,m,f,s,w,tool):
    observation=D.observe(b,z,m,f,s,tool)
    r=D.decide(observation,tool,s.guide,w.axial)
    return r,D.accepted(m,f,r,w)


def series(b,s,w,tool,*,force=None,compliance=.94,assessor=assess,modules=MODULE):
    z=A.variables(b,w)
    m,f=A.construct(z,s,w,force)
    r,x=assessor(b,z,m,f,s,w,tool)
    # A separate replacement lot is shared across each robot. The reference
    # weight and machine identity are not magically repaired by changing cells.
    new=replace(b,seed=b.seed+74219,episode=b.episode+1)
    z1=A.variables(new,w)
    z1['skill']=z['skill']
    f1=A.issues(z1,s,w)
    z2,f2=repair(z,f,z1,f1,r,b.u(701)<compliance,modules)
    m2,_=A.realize(z2,s,w,f2)
    retry=replace(b,episode=b.episode+1)
    r2,y=assessor(retry,z2,m2,f2,s,w,tool)
    attempt=(r.action!=D.READY)&(r.action!=D.STOP)
    final={k:np.where(attempt,y[k],x[k]) for k in x}
    metrics=dict(initial=x,final=final,action=r.action,retest=np.where(attempt,r2.action,r.action),
        seconds=r.seconds+attempt*r2.seconds,paid=MINUTES[r.action],cash=CASH[r.action],
        first_scale=r.scale,scale=np.where(attempt,r2.scale,r.scale),attempt=attempt)
    return metrics,(z,m,f),(z2,m2,f2)


def table(values,b):
    def count(q):
        n={k:int(v.sum()) for k,v in q.items()}
        n.update(starts=b.size,systems=b.robots)
        for size in (24,48):
            g=q['good'].reshape(-1,b.width)[:,:size]
            r=q['ready'].reshape(-1,b.width)[:,:size]
            n[f'system{size}']=int(g.all(1).sum())
            n[f'reported{size}']=int(r.all(1).sum())
            n[f'needs{size}']=np.bincount((~g).sum(1),minlength=size+1).tolist()
        return n
    after=values['final']
    return dict(initial=count(values['initial']),final=count(after),
            action=np.bincount(values['action'],minlength=len(D.MESSAGES)).tolist(),
            retest=np.bincount(values['retest'],minlength=len(D.MESSAGES)).tolist(),
            seconds=np.percentile(values['seconds'],[50,95,99,100]).tolist(),
            avg_seconds=float(values['seconds'].mean()),extra_min=float(values['paid'].mean()),
            replacement=float(values['cash'].mean()))


def solo(b,s,w,tool):
    z=A.variables(b,w)
    report={}
    for k in ('none',*A.FAULTS,'double'):
        force=() if k=='none' else ('reverse','backwards') if k=='double' else (k,)
        m,f=A.construct(z,s,w,force)
        r,x=assess(b,z,m,f,s,w,tool)
        report[k]=dict(accepted=int(x['ready'].sum()),danger=int(x['unsafe'].sum()),
            miss=int(x['miss'].sum()),action=np.bincount(r.action,minlength=len(D.MESSAGES)).tolist())
    return report


def trial(params):
    b,k,case,tool,w,adherence=params
    out=table(series(b,A.ALL[k],w,tool,compliance=adherence)[0],b)
    return dict(layout=k,case=case,procedure=tool,**out)


def scenarios():
    b=A.shop.Batch(788150197,1500)
    w=A.World()
    cases={'baseline':(w,.94),'triple':(replace(w,errors=3.),.94),
           'exposed':(replace(w,workflow='exposed'),.94),'hard':(replace(w,variability=1.35),.94),
           'full':(w,1.),'poor':(w,.65),'worn':(replace(w,wear=1.),.94),
           'wrong_weight':(replace(w,bad_jig=.04),.94),'substitute':(replace(w,cell_sd=.08),.94),
           'clean':(replace(w,errors=0.),1.)}
    scores=[]
    for k in A.ALL:
        for case,(world,adherence) in cases.items():
            for tool in D.TOOLS:
                if k not in ('cassette','seat') and case!='baseline': continue
                if case not in ('baseline','wrong_weight','substitute') and tool!='strip': continue
                x=trial((b,k,case,tool,world,adherence))
                scores.append(x)
                if case=='baseline':
                    a,c=x['initial'],x['final']
                    print(k,tool,a['good'],c['good'],a['miss'],a['unsafe'],c['unsafe'],c['system48'],flush=True)
    smaller=replace(b,robots=100,start=b.robots)
    faults={k:solo(smaller,A.WIDE,w,k) for k in D.TOOLS}
    return dict(results=scores,forced_count=smaller.size,forced=faults)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    opt=ap.parse_args()
    check_or_save(EVIDENCE/'repair.json',pack(scenarios()),opt.record)
