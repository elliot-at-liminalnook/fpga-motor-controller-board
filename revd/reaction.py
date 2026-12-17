"""Can two fingers share one shear reading? A vertically translating gripper only."""
from __future__ import annotations
from dataclasses import replace
import argparse
import numpy as np
from . import profile as M, study as T, fixture as F, recovery as R,polymer as V
from revc.force.affordable import pairs as P

SEED=193000717
BUMP=.00025
MODES=['local','remote','correct','normalize','robust','slow','clutter','heavy']
DRIVES=['frozen','staged']


def policy(i,key,bump,seed=SEED):
    # Modal parameters known to design, unit variations hidden from control.
    g=np.random.default_rng([seed,i,1704])
    gain=g.normal(1.,.009)
    tare=g.normal(0.,.012)
    # Base, mounts and moving mass borne by a single vertical force cell.
    # Compare with the SUM of the two post-transmission fingertip readings.
    local=key=='local'
    mass=.008 if local else (.43 if key=='heavy' else .18)
    measured=mass*(1.+g.normal(0.,.04))
    cable=.004 if local else (.07 if key=='clutter' else .013)
    model=F.Policy(trigger=.94,samples=1,delay_ms=1,drag=6.,
        noise=.010 if local else .008,jolt=bump,jolt_s=2.005+g.uniform(0.,.03),
        jolt_width=.105,carried=mass,estimated_mass=measured,
        accelerometer_gain=g.normal(1.,.02),gain=gain,bias=tare,
        residual=cable,cable_phase=g.uniform(0.,6.28),cable_hz=g.uniform(24.,61.),
        drift=g.normal(0.,.005),tau=.0005,leak=g.normal(0.,.011 if local else .003))
    if key in ('local','remote'): return model
    if key=='correct':return replace(model,compensate=1)
    if key=='normalize':return replace(model,compensate=2)
    return replace(model,compensate=1,trigger=.86,samples=2,accel_latency=6 if key=='slow' else 2)


def score(ps,i,seed,c,rate=440.,*,refine=1):
    o=P.bank(seed)
    needed=4.7+1.2*((37*i+11)%101)/100.
    frac=min(1.,o['m'][i]*9.80665/(needed*sum(o["mu"][i])))
    def run(drop=1.):
        return F.grip(ps,i,seed,c,rate=rate,refine=refine,drop=drop)
    z=run()
    y=run(frac)
    v=P.traction(y,z)
    # Sensor rating and mechanical integrity are scored independently.
    max_N=max(np.max(abs(vv.raw_reaction)) for vv in (z,y))
    overloaded=bool(max_N>.780*9.80665)
    upper=max(float(z.lift_accel.max()),float(-z.lift_accel.min()))
    carry=P.carry(z)
    return dict(v,rescued=int(not overloaded and v['success'] and v['detected'] and v['moved']),
            held=int(not overloaded and carry['success']),overload=int(overloaded),raw_N=float(max_N),
            acceleration=upper,false_drop=int(z.alarm.max()),false_ms=None if not z.alarm.max()
            else float(M.J.first(z.alarm>0)/20),clean_slide_mm=carry['slide_mm'])


def experiment(item):
    i,arm=item
    d=R.MECH['C' if arm=='frozen' else 'staged']
    ps=V.inputs(i,d,SEED)
    results=[]
    for name in MODES:
        for bump in (0.,BUMP):
            x=dict(pair=i,drive=arm,method=name,bump=bump)
            try:
                x.update(score(ps,i,SEED,policy(i,name,bump)))
            except (ValueError,RuntimeError,FloatingPointError) as e:
                x['exception']=str(e)
            results.append(x)
    return results


def summary(rows):
    for arm in DRIVES:
        for bump in (0.,BUMP):
            print(arm,bump,'errors / held / control false / rescued / overload / trip / overforce')
            for key in MODES:
                q=[x for x in rows if x['drive']==arm and x['bump']==bump and x['method']==key]
                ok=[x for x in q if 'exception' not in x]
                print(key,len(q)-len(ok),*(sum(x[k] for x in ok) for k in
                        ('held','false_drop','rescued','overload','trip')),sum(x['peak_N']>7.5 for x in ok))


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--summary',action='store_true')
    a=cli.parse_args()
    if not a.summary:
        M.I.build()
        F.build()
        rows=T.collect(experiment,[(i,d) for i in range(128) for d in DRIVES],every=8)
        T.evidence('reaction',rows,a.record)
    else:
        rows=T.data('reaction')
    summary(rows)
