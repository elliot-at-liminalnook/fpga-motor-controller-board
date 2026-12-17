"""Reject ordinary arm movement while still responding to sudden and gradual slip."""
from __future__ import annotations
from dataclasses import replace
import argparse
import numpy as np
from . import reaction as R,study as T,fixture as F
from revc.force.affordable import pairs as P

SEED=263621873
SCENARIOS=['quiet','bump','coincide','rough','cable','slow','creep','heavy','yield','fixed']
POLICIES=['level','late','edge','either','long','cheap','local']
EDGE=F.Edge(.06,1,.055)
BOTH=replace(EDGE,slow=.80,samples=6)
LONG=F.Edge(.079,2,.060,.82,10)


def build(i,label,scene,seed=SEED):
    T.require(label in POLICIES and scene in SCENARIOS,'event setup')
    g=np.random.default_rng([seed,i,1939])
    source='local' if label=='local' else 'clutter' if scene=='cable' else 'heavy' if scene=='heavy' else 'remote'
    f=R.policy(i,source,0. if scene in ('quiet','fixed') else R.BUMP,seed)
    compensate=0 if label in ('cheap','local') else 1
    s=replace(f,trigger=.94,samples=1,compensate=compensate)
    if scene in ('coincide','rough','yield','creep'):
        s=replace(s,jolt_s=2.2-g.uniform(.010,.095))
    if scene=='rough': s=replace(s,jolt=g.uniform(.00018,.00036),jolt_width=g.uniform(.055,.089))
    if scene=='slow': s=replace(s,fall_time=.008)
    if scene=='creep':s=replace(s,fall_time=.045)
    if label=='late':s=replace(s,samples=2,trigger=.86)
    e=dict(level=F.Edge(),late=F.Edge(),edge=EDGE,either=BOTH,
           long=LONG,cheap=BOTH,local=BOTH)[label]
    args=dict(settings=s,edge=e,rate=440.)
    if scene=='yield':
        args.update(R.V.options('medium',4.,replace(s,drag=0.)))
        args.update(weakening=(35.e-6,.03),refine=2)
    return args


def evaluate(ps,i,seed,scene,label):
    args=build(i,label,scene,seed)
    o=P.bank(seed)
    goal=4.7+1.2*((37*i+11)%101)/100.
    fraction=.55 if scene=='fixed' else min(1.,o['m'][i]*9.80665/(goal*sum(o['mu'][i])))
    z=F.grip(ps,i,seed,**args)
    y=F.grip(ps,i,seed,drop=fraction,**args)
    t=P.traction(y,z)
    c=P.carry(z)
    raw=max(abs(y.raw_reaction).max(),abs(z.raw_reaction).max())
    # One shared cell takes the full wrist load. Dual sensors split
    # the local load. Score individual channels in the latter case.
    if label=='local':
        raw=max(float(abs(trace[k]).max()) for trace in (y,z) for k in ('shearL','shearR'))
    overload=bool(raw>7.649)
    # Separate real pre-event slips on the unchanged surface from detector
    # errors, but preserve the frozen rule that rejects both.
    j=38000
    diff=max(float(abs(z[k][j:P.EVENT]-z[k][j-1]).max()) for k in ('slideL','slideR'))
    ctrl_motion=diff>.000020
    return dict(t,overload=int(overload),raw_N=float(raw),ctrl_motion=int(ctrl_motion),
          false_quiet=int(t['false'] and not ctrl_motion),
          hold=int(c['success'] and not overload),ctrl_peak=c['peak_N'],
          rescue=int(t['success'] and t['detected'] and t['moved'] and not overload))


def job(i):
    ps=R.V.inputs(i,R.R.STAGED,SEED)
    rows=[]
    for scene in SCENARIOS:
        for label in POLICIES:
            ident=dict(scene=scene,method=label,pair=i)
            try:
                ident.update(evaluate(ps,i,SEED,scene,label))
            except (RuntimeError,ValueError,FloatingPointError) as e:
                ident['exception']=str(e)
            rows.append(ident)
    return rows


def summary(rows):
    print('Exceptions',sum('exception' in x for x in rows))
    print('False alarms / rescues / held / overload',*POLICIES)
    for s in SCENARIOS:
        line=[]
        for m in POLICIES:
            rec=[x for x in rows if x['scene']==s and x['method']==m]
            line.append('/'.join(str(sum(x.get(q,0) for x in rec)) for q in
                      ['false','rescue','hold','overload']))
        print(s,*line)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--summary',action='store_true')
    p.add_argument('--record',action='store_true')
    o=p.parse_args()
    if o.summary:
        rows=T.data('events')
    else:
        R.M.I.build()
        F.build()
        rows=T.collect(job,range(128),every=4)
        T.evidence('events',rows,o.record)
    summary(rows)
