"""Balance through actual three-phase current feedback on fresh simulated wheel pairs."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import numpy as np

from . import balance_trials as h,rotary as d,rotary_match as match
from .balance_trials import b,choose,check,cc,receipt,EVIDENCE
from .rotary import sc

INPUTS=[*h.INPUTS,*match.INPUTS,h.__file__,match.__file__,__file__,
        'docs/rev-e/WHEEL-BRIDGE-TEST.md',EVIDENCE/'rotary.json',EVIDENCE/'wheel_motion.json']
INDICES=range(8000,8008)


def scenarios(i,case):
    yield 'base',case
    if i<8004:
        yield 'low',replace(case,supply=16.)
        yield 'force',replace(case,push=40.)
        yield 'feedback',replace(case,delay=50,remote=1)


def drives(i,scenario):
    yield 'reduced',1.
    yield 'I',1.
    yield 'S',1.
    if i<=8002 and scenario=='base':yield 'I',0.


def ground(m,q):
    # Total linear momentum of chassis and wheels excludes spin. Horizontal
    # external forces are the push, tire traction and rolling resistance.
    # The envelope allows any rolling resistance within its modeled bound.
    body=m.body
    mass=body.M+2.*body.m
    x=mass*q['v']+body.M*body.h*np.cos(q['theta'])*q['w']
    z=-body.M*body.h*np.sin(q['theta'])*q['w']
    horizontal=np.diff(x,prepend=0.)/b.DT-q['load']
    normal=np.diff(z,prepend=0.)/b.DT+mass*b.G
    check(np.all(normal>.01),'flight outside ground model')
    resistance=mass*b.G*body.rolling
    floor=np.max(np.maximum(abs(horizontal)-resistance,0.)/normal)
    cap=np.max((abs(horizontal)+resistance)/normal)
    speed=.5*(q['v']+np.r_[0.,q['v'][:-1]])
    approximate=np.max(abs(horizontal+resistance*np.tanh(speed/.008))/normal)
    check(floor<=np.max(q['contact'])+1.e-6,'traction below independent impulse bound')
    return dict(floor_mu=float(floor),peak_mean_mu=float(approximate),
                cap_mean_mu=float(cap),mean_min_normal_N=float(min(normal)))


def evaluate(m,q,tag,other,known):
    z=b.score(m,q,tag)
    convert=choose.dev.conversion(q,m)
    maximum=lambda key:float(np.max(np.abs(q[key])))
    if other:
        check(abs(maximum('peak')-other['peak'])<1.e-8,'missing phase-current peak')
        for key,total in [('motor','shaft'),('bus','supply'),('winding','winding')]:
            check(abs(sum(q[key])*b.DT-other[total])<2.e-9,'mechanical tick averages')
    c=known
    mismatch=abs(z['drive_J']-z['load_J'])
    return dict(**z,**ground(m,q),motor_gain=m.K,phase_R=m.ohms,L_mH=m.L*1000.,
           grade_pass=int(z['passed'] and c.accepted),approved_map=int(c.accepted),
           half_initial=z['peak_deg']<6.,magnetic_sign=c.m.phase_sign,
           sensor_sign=c.m.encoder_sign,replay_energy_J=convert,shaft_gap_J=mismatch,
           balance_J=other.get('error',''),ticks=other.get('n',''),
           peak_torque_excess_Nm=maximum('ripple') if other else '',
           reduced_delta_A='' if other else maximum('ripple'))


def prepare():
    decoder,wire=sc.wire.library()
    bridge,implementation=d.library()
    plant,reduced=b.library()
    codes=[c for c in choose.finalists() if c.estimator in ('gyro','offset')]
    for u in codes:u.pack()
    readers=(sc.wire.connect(decoder),d.wheel(bridge),b.connect(plant))
    return readers,codes,dict(wire=wire,drive=implementation,mechanics=reduced)


def measure(i,inputs,profiles):
    lot='confirmation'
    decoder,axis,quick=inputs
    scores=[];waves=[]
    base=b.sample(lot,i)
    noise=b.noise(lot,i)
    x=d.setup(decoder,lot,i,base)
    for name,case in scenarios(i,base):
        case=replace(case,K=x.d.plant.machine.K,subdiv=10)
        motion=replace(x,b=replace(x.b,supply=case.supply))
        for ctrl in profiles:
            for stage,accel in drives(i,name):
                tag=dict(index=i,scenario=name,estimator=ctrl.estimator,model=stage,accel=int(accel))
                if stage=='reduced':
                    q=b.execute(quick,case,ctrl,noise)
                    extra={}
                else:q,extra=d.run(axis,motion,case,ctrl,noise,stage,accel)
                scores.append(evaluate(case,q,tag,extra,x.d))
                if i in [8000,8005] and name in ['base','force']:
                    for sample in b.trace(q,tag,5):
                        value=sample.pop('ripple')
                        waves.append(dict(**sample,peak_torque_excess_Nm=value if extra else '',
                                          reduced_delta_A='' if extra else value))
                print(i,name,ctrl.estimator,stage,accel,scores[-1]['outcome'],scores[-1]['drive_stop'],
                       scores[-1]['peak_deg'],scores[-1]['current_A'],flush=True)
    return scores,waves


def compare(rows):
    out=[]
    for key,batch in cc.group(rows,['index','scenario','estimator']):
        reduced=next(x for x in batch if x['model']=='reduced')
        for row in batch:
            if row is reduced:continue
            out.append(dict(**key,stage=row['model'],accel=row['accel'],
               coarse=reduced['outcome'],feedback=row['outcome'],accepted=row['approved_map'],
               **{name:round(float(row[name]-reduced[name]),10) for name in
                 ('peak_deg','peak_m','friction_required','current_A','current_rms_A','command_A',
                  'link_in_J','link_out_J','winding_J','drive_J','load_J','wheel_rpm')},
               settle_ms=round(1000*(row['resettled_s']-reduced['resettled_s']),6)
                   if row['resettled_s']!='' and reduced['resettled_s']!='' else ''))
    return out


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    readers,ctrl,meta=prepare()
    with ThreadPoolExecutor(workers) as threads:
        trials=list(threads.map(lambda k:measure(k,readers,ctrl),INDICES))
    data=sum((pairs for pairs,_ in trials),[])
    waves=sum((signals for _,signals in trials),[])
    candidates=compare(data)
    outputs=cc.write('wheel_feedback',[('results',data,False),('differences',candidates,False),
                     ('traces',waves,True)],record)
    receipt('wheel_feedback',INPUTS,dict(calls=len(data),compiled=meta,controls=[z.code for z in ctrl],
               updates=sum(x['ticks'] or 0 for x in data)),record,outputs)


if __name__=='__main__':
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument('--record',action='store_true')
    cmd.add_argument('--workers',type=int,default=1)
    run(**vars(cmd.parse_args()))
