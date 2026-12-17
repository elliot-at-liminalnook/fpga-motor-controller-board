"""Retrofit springs without repeating C's commissioning. Development cases only."""
from __future__ import annotations
import argparse
import numpy as np
from revc.force.affordable import integrate as I, pairs as P, station as S
from . import study as T

DRAW = 630613111
# N/m, N/m², extra N/m, knee m, backing stiffness multiplier. These are
# interventions on a commissioned unit. Step 1 isolates the stroke problem.
SETTINGS = {
    'C': (2000.,0.,0.,0.,1.),
    'stiff': (3800.,0.,0.,0.,1.),
    'wire': (6500.,0.,0.,0.,1.),
    'soft': (900.,0.,0.,0.,1.),
    'curve': (850.,3.e6,0.,0.,1.),
    'stop': (1250.,0.,6500.,.00075,1.),
    'shoe': (2000.,0.,0.,0.,3.),
    'both': (3800.,0.,0.,0.,3.),
}


def retrofit(p,arm):
    if arm=='C': return p
    k,c,extra,knee,back=SETTINGS[arm]
    u=p.world
    w=dict(series=u['series']*(k/2000.),curve=c,progressive=extra,
           knee=knee,face_stiff=back*u['face_stiff'])
    # The existing controller has a quadratic compliance schedule only.
    # Match the high force compliance approximately for the two-stage arm.
    return p.modify(world=w,law=dict(spring=k,spring_curve=c if not extra else 3.e6))


def cohort(i):
    raw=[]
    for j in (2*i,2*i+1):
        q,_=S.own(I.J.sample(DRAW,j))
        raw.append(q.modify(law=dict(hold_delay=.80)))
    rows=[]
    for name in SETTINGS:
        ps=[retrofit(p,name) for p in raw]
        def trial(drop):
            return P.grip(ps,i,DRAW,drop=drop,rate=240.)
        try:
            y,z=trial(.55),trial(1.)
            grip=P.traction(y,z)
            grasp=dict(carry=P.carry(z),traction=grip,
                       rescue=int(grip['detected'] and grip['success']),
                       min_height_mm=float(1e3*y.height[P.EVENT:].min()),
                       end_speed_mm_s=float(1e3*abs(y.speed[P.EVENT+5000:]).max()))
            jobs=[{str(k):I.one(p,k) for k in (1,2,3,5,10)} for p in ps]
            rows.append(dict(pair=i,arm=name,jobs=jobs,**grasp))
        except (ValueError,RuntimeError,FloatingPointError) as e:
            rows.append(dict(pair=i,arm=name,exception=str(e)))
    return rows


def summary(rows):
    for a in SETTINGS:
        picks=[x for x in rows if x['arm']==a]
        valid=[x for x in picks if 'exception' not in x]
        out=dict(started=len(picks),errors=len(picks)-len(valid))
        for k in (1,2,3,5,10):
            out[I.J.NAMES[k]]=sum(j[str(k)]['success'] for x in valid for j in x['jobs'])
        out.update(lift=sum(x['carry']['success'] for x in valid),
                   moved=sum(x['traction']['moved'] for x in valid),
                   rescue=sum(x['rescue'] for x in valid),
                   short=sum(x['traction']['travel_mm']>8 for x in valid),
                   trips=sum(x['traction']['trip'] for x in valid),
                   keeps_height=sum(x['traction']['moved'] and x['min_height_mm']>=18 for x in valid))
        print(a,T.pack(out).strip(),flush=True)


if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('--record',action='store_true')
    cmd.add_argument('--summary',action='store_true')
    args=cmd.parse_args()
    if args.summary:
        r=T.data('pilot')
    else:
        I.build()
        r=T.collect(cohort,range(64),every=4)
        T.evidence('pilot',r,args.record)
    summary(r)
