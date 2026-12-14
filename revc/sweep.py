"""Assess precision, loss and overload in the same executed current-loop trials."""
from dataclasses import replace
from statistics import fmean as mean,pstdev
import argparse
import math
from . import model,drive,stage
from .drive import Power,Job
from .held import HERE,EVIDENCE,digest,need,canonical
from .baseline import rounded,tab,save

ROTATION=187
WARM=400
LAPS=2
SCORE=LAPS*ROTATION


def ramp(amps,frames=50):
    return [(v,-v) for v in
        [0.]*40+[amps*k/frames for k in range(1,frames+1)]+[amps]*(SCORE+WARM-40-frames)]


def high():
    for corner in range(3):
        for periods in [ROTATION,0]:
            label=('rotate' if periods else 'hold')+str(corner)
            yield Job(label,periods=periods,corner=corner),ramp(60.)
    yield Job('early55',corner=0),ramp(55.)
    yield Job('low_L',volts=50.4,uH=8.8),ramp(60.)
    yield Job('step',periods=0,corner=1),ramp(60.,1)


def score(spec,job,seq,z,axis):
    direction=1 if axis=='a' else -1
    wanted=seq[-1][int(direction<0)]
    stage_model=stage.CHOICES[job.stage]
    def field(x): return axis+'_'+x
    def raw(rows,x): return [r[field(x)] for r in rows]
    first=next((r for r in z if r['live']!=3 or r['grant']!=1 or r['feedback']!=3),None)
    tripped=first is not None
    accepted=direction*max(direction*v for v in raw(z,'received'))
    sent=direction*max(direction*v for v in raw(z,'limited'))
    peak=max(raw(z,'peak'))
    start_peak=max(raw(z[:40],'peak'))
    onset=next((r['over'] for r in z if r['over']),0.)
    scored=z[-SCORE:]
    power_fields='q_A d_A cycle_sd_A rms_A ripple_A sixth_A W_on W_charge W_diode W_overlap W_recovery W_drive W_bridge W_wind W_ripple'.split()
    head=dict(variant=spec.name,case=job.name,stage=job.stage,axis=axis.upper(),V=job.volts,uH=job.uH,
              joint_rad_s=direction*math.tau/(56*50e-6*job.periods) if job.periods else 0.,
              kHz=spec.mult*20,target_A=wanted,accepted_extreme_A=accepted,limited_extreme_A=sent,
              ramp_peak_A=start_peak,max_phase_A=peak,first_trip_us=onset/36 if onset else '',
              lost_frame=first['tick'] if first else '',result='stopped' if tripped else
              'command clipped' if abs(wanted-sent)>.002 else 'continued')
    if tripped:
        return rounded(dict(head,**dict.fromkeys(power_fields,'')))
    def avg(k): return mean(raw(scored,k))
    need(len(scored)==SCORE and all(v==6*spec.mult for v in raw(scored,'events')),'Lost switch edges')
    if job.periods:
        need(SCORE%job.periods==0,'Noninteger revolutions')
        delta=direction*(scored[-1][field('angle')]-scored[0][field('angle')])
        need(abs(delta-math.tau*(SCORE-1)/job.periods)<2.e-6,'Incomplete rotation')
    q=raw(scored,'q')
    theta=raw(scored,'angle')
    sine=mean(u*math.sin(6*t) for u,t in zip(q,theta))
    cosine=mean(u*math.cos(6*t) for u,t in zip(q,theta))
    sixth=2*math.hypot(sine,cosine) if job.periods else ''
    hz=spec.mult*20000
    overlap=job.volts*avg('hard')*20000*stage_model.edge_ns*1.e-9
    recovery=3*hz*job.volts*stage_model.parallel*stage_model.sw['Qrr_nC']*1.e-9
    gate=stage.drive(stage_model,job.volts,hz)[0]
    bridge=avg('on')+avg('cap')+avg('reverse')+overlap+recovery+gate
    ripple=avg('winding')-1.5*job.R*(avg('q')**2+avg('d')**2)
    need(ripple>=-.001,'Negative extra copper loss')
    return rounded(dict(head,q_A=avg('q'),d_A=avg('d'),cycle_sd_A=pstdev(q),rms_A=math.sqrt(avg('q2')),
                    ripple_A=avg('hi')-avg('lo'),sixth_A=sixth,W_on=avg('on'),W_charge=avg('cap'),
                    W_diode=avg('reverse'),W_overlap=overlap,W_recovery=recovery,W_drive=gate,
                    W_bridge=bridge,W_wind=avg('winding'),W_ripple=ripple))


def sweep(spec,batch):
    z,info=drive.execute(spec,batch)
    rows=[score(spec,c,seq,z[c.name],a) for c,seq in batch for a in 'ab']
    return rows,info


def test_cases(spec):
    if spec.name=='limited':
        return [(Job('capped'),ramp(60.))]
    if spec.name=='s16':
        return list(high())
    if spec.name=='round':
        return [(Job('zero'),ramp(0.)),(Job('tiny'),ramp(.05)),(Job('strong'),ramp(30.))]
    group=['small','twin'] if spec.silicon else ['gan36','integrated']
    cases=[]
    for part in group:
        for label,i in [('zero',0.),('tiny',.05),('strong',30.)]:
            cases.append((Job(part+'_'+label,stage=part),ramp(i)))
        cases.append((Job(part+'_48',stage=part,volts=48.),ramp(30.)))
    if spec.silicon:
        cases.append((Job('twin_peak',stage='twin'),ramp(60.)))
    elif spec.mult==2:
        cases+=list(high())
        cases.extend([
            (Job('worst_hold',periods=0,angle=90.,corner=0),ramp(60.)),
            (Job('worst_angle',periods=0,angle=90.),ramp(60.)),
            (Job('fine',steps=4),ramp(30.)),
            (Job('contaminated',noise=.02,bias=.1),ramp(.05)),
            (Job('early50',corner=0),ramp(50.)),
            (Job('slow',delay=120),ramp(60.))])
    else:
        cases.extend([(Job('rotate1'),ramp(60.)),(Job('low_L',volts=50.4,uH=8.8),ramp(60.))])
    return cases


VARIANTS=[Power('limited',ceiling=30,wide=False),Power('s16',wide=False),Power('m2'),
          Power('m1',1),Power('m5',5),Power('round',5,distribute=False),
          Power('si1',1,True),Power('si2',2,True)]


def reproduce(record=False):
    result=[]
    cases={}
    model.check_sources()
    for spec in VARIANTS:
        z,meta=sweep(spec,test_cases(spec))
        result+=z
        cases[spec.name]=meta
        print(spec.name,len(z),'axis cases,',sum(r['result']=='stopped' for r in z),'stopped',flush=True)
    meta=dict(controller=cases,files={str(p.relative_to(HERE)):digest(p) for p in
         (HERE/'drive.py',HERE/'sweep.py',HERE/'tune.py',HERE/'variants.py',HERE/'clarke.py',
          HERE/'stage.py',stage.PARTS)})
    save(EVIDENCE/'sweep.csv',tab(result),record)
    save(EVIDENCE/'sweep.json',canonical(meta),record)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    reproduce(parser.parse_args().record)
