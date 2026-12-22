"""Independent cradle kinematics with axis and clock imperfections."""
from dataclasses import replace
import argparse
import numpy as np
from . import balance as b,balance_trials as h
from .balance import RAD,cohort,check,receipt,cc,EVIDENCE
from ..controller import height as z,identify

INPUTS=[*h.INPUTS,h.__file__,__file__,z.__file__,identify.__file__,
        'docs/rev-e/HEIGHT-TEST.md',EVIDENCE/'wheel_motion.json']
SCENES=('ordinary','tall','still','slow','moved','slip','wobble','stale','lag','weak_grip','wrong_R')
G=b.G
W=2*np.pi
F=1666


def ground(lot,i,scene):
    body=b.sample(lot,i)
    gen=cohort.rng(lot,i,'assembly',38001)
    lever=body.lever if scene=='ordinary' else gen.uniform(.205,.335)
    guess=round(lever+gen.uniform(-.01,.01),2)
    return replace(body,lever=lever),guess


def observation(lot,i,m,scene):
    gen=cohort.rng(lot,i,'task',38001)
    instrument=cohort.rng(lot,i,'noise',38001)
    size=gen.uniform(.055,.085)
    if scene=='still':size=0.
    if scene=='slow':size*=.12
    base=gen.uniform(1.05,1.36)
    rotation=[(1.,base),(.34,gen.uniform(1.9,2.15))]
    travel=[(gen.uniform(.002,.014),gen.uniform(.9,1.6),gen.uniform(-np.pi,np.pi)),
             (.003,gen.uniform(1.65,2.25),gen.uniform(-np.pi,np.pi))]
    t=np.arange(F*5+1)/F
    def orientation(time,derivative):
        return size*sum(c*(W*k)**derivative*np.sin(W*k*time+derivative*np.pi*.5)
                        for c,k in rotation)
    def roll(time,derivative):
        return sum(c*(W*f)**derivative*np.cos(W*f*time+p+derivative*np.pi*.5)
                   for c,f,p in travel)
    y=orientation(t,0)
    w=orientation(t,1)
    lever=m.lever+(.05*(t>2.5) if scene=='moved' else 0.)
    point=y+m.mislevel
    forward=np.cos(point)*roll(t,2)-G*np.sin(point)+lever*orientation(t,2)
    if scene=='wobble':forward+=.25*np.sin(2*np.pi*1.05*t+.6)
    delay=m.encoder_lag-m.imu_lag+(.025 if scene=='lag' else 0.)
    clock=t-delay
    translation=roll(clock,0)
    alpha=orientation(clock,0)
    if scene=='slip':translation+=.115*alpha
    if scene=='weak_grip':translation*=.60
    if scene=='stale':translation[4000:]+=1.
    shaft=translation/m.body.r-alpha
    count=np.rint((shaft+.0008*np.sin(4.*shaft+.41))*m.counts/W+m.encoder_bias).astype(np.int64)
    peak=np.sqrt(416.)
    gyro=w*(1.+m.slope)+m.offset+m.drift*t+instrument.normal(0.,.0038*RAD*peak,len(t))
    gravity=forward+m.accel_error+instrument.normal(0.,.00012*G*peak,len(t))
    def code(x,q):return q*np.clip(np.rint(x/q),-32768.,32767.)
    return z.Data(t,code(gyro,.0175*RAD),code(gravity,.000122*G),count,True,m.uncertainty)


def model(lot,i,scene):
    check(scene in SCENES,'mount trial')
    m,ruler=ground(lot,i,scene)
    measured=observation(lot,i,m,scene)
    try:
        fit=z.height(measured,.095 if scene=='wrong_R' else .0855)
        reason=fit.warning()
    except identify.Refusal as ex:
        reason=str(ex)
        fit=None
    return m,ruler,fit,reason


def tests(lot,indices,scenes=SCENES):
    for i in indices:
        for scene in scenes:
            case,ruler,hypothesis,problem=model(lot,i,scene)
            predicted=hypothesis.lever if hypothesis else None
            err=1000.*(predicted-case.lever) if hypothesis else None
            yield dict(index=i,scene=scene,actual_m=case.lever,ruler_m=ruler,
                   manual_error_mm=1000.*(ruler-case.lever),fitted_m=predicted if hypothesis else '',
                   estimate_error_mm=err if hypothesis else '',accepted=int(not problem),reason=problem,
                   excited=hypothesis.excitation if hypothesis else '',
                   disagreement_mm=1000.*hypothesis.delta if hypothesis else '',
                   rms_m_s2=hypothesis.rms if hypothesis else '',
                   missed=int(not problem and abs(err)>20.))


def summary(entries):
    for key,group in cc.group(entries,['scene']):
        values=[r for r in group if r['accepted']]
        delta=np.array([r['estimate_error_mm'] for r in values])
        yield dict(**key,n=len(group),ok=len(values),bad=sum(x['missed'] for x in values),
             avg_mm=np.mean(delta) if values else '',peak_mm=np.max(abs(delta)) if values else '',
             highest_ruler_mm=max(abs(r['manual_error_mm']) for r in group))


def run(record=False):
    data=list(tests('challenge',range(8350,8382)))
    stats=list(summary(data))
    for x in stats:print(x,flush=True)
    files=cc.write('height',[('fit',data,True),('summary',stats,False)],record)
    receipt('height',INPUTS,dict(cases=len(data),readings=F*5+1,rate=F),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
