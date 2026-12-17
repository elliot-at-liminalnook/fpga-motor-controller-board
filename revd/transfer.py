"""Challenge the damped correction on the original wide mechanism.

Permission is scored at the first affected request only, on the causal
prefix. A blocked trajectory gets no credit. There is no post-trip model.
"""
from __future__ import annotations
import argparse
from dataclasses import dataclass,replace
from functools import partial
import numpy as np
from . import catch as K,study as T,roll as R

SEED=931624159
N=96
COMMON=K.Case(design='default',mount='bisect')
SCENES={'bump':COMMON,'soft':replace(COMMON,ratio=1.),'creep':replace(COMMON,bump='creep'),
        'clutter':replace(COMMON,bump='cable'),'rough':replace(COMMON,bump='rough'),
        'fixed':replace(COMMON,fixed=True),'loose':replace(COMMON,mount='misbuilt'),
        'spin':COMMON}
METHODS=('detect','cap','soft')


@dataclass(frozen=True)
class Lease:
    # Simulated permission after a startup test and explicit authorization.
    tested:bool=True
    armed:bool=True
    link:bool=True
    session:int=7
    axis_pair:int=1
    prior_fault:bool=False
    authority:bool=True


def first_grant(lease,session,pair,age,previous,request,level,reading,normal,*,max_N,step):
    """Witness logic. No time of slip, mass or true force arguments."""
    return bool(lease.tested and lease.armed and lease.authority and lease.link and
        not lease.prior_fault and lease.axis_pair==pair and lease.session==session and
        0<=age<=2 and np.isfinite([previous,request,level,reading,normal]).all() and
        4.499999<=previous<=4.500001 and previous<=request<=min(previous+step+1.e-8,max_N) and
        .4<level<7.649 and 0.<reading<.96*level and 3.5<normal<5.5)


def witness(y,seed,i):
    # Synthetic second input is the sum of two separately read face loads.
    # Expose 1 and 2 ms latency variants. Neither sees the hidden friction.
    g=np.random.default_rng([seed,i,735207])
    frames=np.arange(37000,56000,20)
    a=np.column_stack([y.shearL[frames-1],y.shearR[frames-1]])
    motion=y.lift_accel[frames-1]
    raw=a*g.normal(1.,.008,(1,2))+g.normal(0.,.009,(1,2))+g.normal(0.,.007,a.shape)
    raw+=motion[:,None]*.004
    return np.round(raw.sum(1),3)


def replay(y,design,seed,i,*,fake=False):
    # Authorization for the very first change. Observe only available frames.
    where=np.flatnonzero(y.alarm[38000::20])
    if fake:
        # A plausible but false sample on the shared path, with a correct
        # envelope and commission. Score only pre-command histories.
        offset=250
        if len(where) and where[0]<offset:return dict(injected=0)
    else:
        if not len(where):return dict(alarm=0)
        offset=int(where[0])
    k=38000+20*offset
    step=design.rate*.001
    seen=y.reading[k]
    level=float(np.mean(y.reading[37000:38000:20]))
    command=y.command[k]
    if fake:
        seen=.67*level
        command=4.5+step
    normal=max(y.estimated[k-1],y.estimatedR[k-1])
    v=witness(y,seed,i)
    ref=np.mean(v[:48])
    lease=Lease(axis_pair=i)
    def accept(a,b,age):
        return int(first_grant(lease,7,i,age,y.command[k-1],command,a,b,normal,
                        max_N=design.high,step=step))
    return dict(injected=1) | dict(shared=accept(level,seen,1),one=accept(ref,v[50+offset-1],1),
           two=accept(ref,v[50+offset-2],2),alarm=1,start=k/20,request=float(command))


def observe(design,seed,i,z,y):
    return dict(permit=replay(y,design,seed,i),unchanged=replay(z,design,seed,i),
            phantom=replay(z,design,seed,i,fake=True),
            max_angle=float(np.rad2deg(abs(y.angle).max())))


def run(i):
    out=[]
    for scene,case in SCENES.items():
        for name in METHODS:
            design=K.ARMS[name]
            data=dict(pair=i,method=name,scene=scene)
            disk=R.MODES['body' if scene=='spin' else 'locked']
            try:
                data.update(K.simulate(SEED,i,design,case,observer=partial(observe,design,SEED,i),
                             disk=disk,place=scene=='bump'))
                T.pack(data)
            except (FloatingPointError,ValueError,RuntimeError) as e:data.update(exception=str(e))
            out.append(data)
    return out


def report(q):
    T.require(len(q)==N*len(SCENES)*len(METHODS),'missing starts')
    print('exceptions',sum('exception' in r for r in q))
    for scene in SCENES:
        for name in METHODS:
            x=[r for r in q if r['method']==name and r['scene']==scene and 'permit' in r]
            print(scene,name,len(x),*[sum(r.get(k,0) for r in x) for k in
                 ('carry','got','false','excessive','trip','over','place')],
              'grants',*[sum(r['got']*r['permit'].get(k,0) for r in x) for k in ('shared','one','two')],
              'phantom',*[sum(r['phantom'].get(k,0) for r in x) for k in
                        ('injected','shared','one','two')])


if __name__=='__main__':
    a=K.args()
    if a.summary:rows=T.data('transfer')
    else:
        K.G.build()
        rows=T.collect(run,range(N),every=4)
        T.evidence('transfer',rows,a.record)
    report(rows)
