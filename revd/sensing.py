"""Paired commissioning and acquisition interventions on two reference mechanisms."""
from __future__ import annotations
from dataclasses import replace
import argparse
import math
import numpy as np
from . import profile as M,study as T,survey as V
from revc.force.affordable import pairs as P

SEED=570951943
N=192
ARMS={
    'current':V.STAGED,
    'short':replace(V.STAGED,path='drum100s',guide=125.),
    'stiff':replace(V.STIFF,path='drum100s',guide=125.),
}
LEVELS=['full','single','zero_only','mass_plus','mass_minus','coins','span_1pc',
        'half_memory','twice_memory','slow_drift','noisy','cheap_chain','2k','1k','delay',
        '12bit','10bit','8bit','quad','10k','pickup','play','microslip','angle']
# Interventions are isolated. The last few challenge assumptions behind price savings.
POINT_NAMES={1:'gentle',2:'release',3:'adjust',4:'pressure',5:'strength',8:'obstacle',10:'track'}


def instrument(case,design,level):
    T.require(level in LEVELS,'unknown intervention')
    n=design.nominal(case)
    w,r=M.C.A.draw(case,n)
    q=n.modify(world=w,rig=r)
    rig,plant={},{}
    span_error=0.
    if level in ['12bit','10bit','8bit','quad']:
        cpr={'12bit':4096,'10bit':1024,'8bit':256,'quad':12}[level]
        rig['resolution']=2*math.pi/(cpr*n.world['ratio'])
    if level=='10k': rig['encoder_hz']=10000.
    if level=='2k': rig['force_period']=10
    if level=='1k': rig['force_period']=20
    if level=='delay': rig['latency']=20 # one extra ms
    if level=='noisy': rig['force_rms']=.0046
    if level=='twice_memory': rig['memory']=.00390
    if level=='half_memory': rig['memory']=.000975
    if level=='cheap_chain':
        rig.update(force_period=20,force_rms=.0046,force_code=.001,memory=.0039)
    if level=='mass_plus': span_error=.02
    if level=='mass_minus': span_error=-.02
    if level=='span_1pc': span_error=.01
    if level=='coins':
        # Conditional on ten independent 5 g units, error uniform +/- 0.194 g.
        # This is a sensitivity case. Shared scale and wear need separate challenges.
        gen=np.random.default_rng([case.seed,13248,case.index])
        span_error=gen.uniform(-.194,.194,10).mean()/5.
    if level=='pickup': rig['pickup']=1.
    if level=='play': plant['gap']=q.world['gap']+.00015
    if level=='microslip': plant.update(pre=5.e-6,hard_share=.25)
    if level=='angle': plant.update(shape_deg=1.2,third_deg=.2)
    return q.modify(world=plant,rig=rig),span_error


def load_estimate(q,case,level,err):
    if level=='zero_only': return 1.
    if not err:
        return M.S.gain(*M.S.observations(q.rig,case.seed+37*case.index))
    # Force is applied to the outside of the pad while the joint is supported.
    # Only the two readings and nominal weight are released to the estimator.
    stated=M.S.WEIGHT*(.25 if level=='coins' else 1.)
    actual=stated*(1.+err)
    r=M.I.lab.RIG|q.rig
    v=r['beta']*actual+r['nonlin']*(actual/r['sensor_range'])**2+r['memory']
    gen=np.random.default_rng([case.seed+37*case.index,885])
    gen.normal() # align with C's fixture draw
    zero,loaded=r['bias']+gen.normal(0.,r['force_rms']/np.sqrt(800.),2)
    measured=loaded+v-zero
    T.require(.5*stated<measured<1.5*stated,'outside gain range')
    return float(stated/measured)


def prepare(case,design,level):
    q,err=instrument(case,design,level)
    scale=load_estimate(q,case,level,err)
    p,a=M.commission(q,design,scale,retune=(level!='single'))
    if level=='slow_drift':
        p=p.modify(rig=dict(bias=p.rig['bias']-.039*M.I.GF*5.))
    return p,a


def evaluate(item):
    arm,i=item
    c=M.J.sample(SEED,i)
    rows=[]
    for level in LEVELS:
        x=dict(arm=arm,device=i,level=level)
        try:
            p,a=prepare(c,ARMS[arm],level)
            x['station']=a._asdict()
            jobs={k:M.I.one(p,k) for k in M.J.PRESS}
            stop=P.obstacle(p,i//2,SEED,False)
            free=P.obstacle(p,i//2,SEED,True)
            jobs[8]=dict(success=stop['success']*free['success'],
                         trip=max(stop['trip'],free['trip']),peak_N=stop['peak_N'])
            x.update({POINT_NAMES[k]:jobs[k]['success'] for k in jobs})
            x.update(trip=max(k['trip'] for k in jobs.values()),
                     all=int(all(k['success'] for k in jobs.values())),
                     peak8=stop['peak_N'],wrong_free=free['alarm'],
                     worst_balance=max(jobs[k]['energy_error_J'] for k in M.J.PRESS))
        except (ValueError,RuntimeError,FloatingPointError) as e:
            x['exception']=str(e)
        rows.append(x)
    return rows


def summary(rows):
    for arm in ARMS:
        print(arm, 'errors heldAtStation trips',*POINT_NAMES.values(),'all-seven')
        for level in LEVELS:
            z=[x for x in rows if x['arm']==arm and x['level']==level]
            a=[x for x in z if 'exception' not in x]
            print(level,len(z)-len(a),sum(x['station']['trip'] or x['station']['travel_mm']>8 for x in a),
                  *(sum(x[k] for x in a) for k in ['trip',*POINT_NAMES.values(),'all']))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    p.add_argument('--summary',action='store_true')
    opt=p.parse_args()
    if opt.summary:
        result=T.data('sensing')
    else:
        M.I.build()
        result=T.collect(evaluate,[(a,i) for i in range(N) for a in ARMS],every=6)
        T.evidence('sensing',result,opt.record)
    summary(result)
