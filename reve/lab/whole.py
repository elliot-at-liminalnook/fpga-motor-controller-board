"""Independent whole-angle holdout and non-identifiability counterexample."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import numpy as np

from . import coast_challenge as before,coast_compare as cc,reciprocity,wire,openrotor as p
from ..controller import spatial,coast,identify
from .records import check,receipt,EVIDENCE

LOT='confirmation'
DEVICES=range(2250,2266)
KINDS=('plain','sinusoidal','trapezoid','distorted','unequal','pitch','extra')
INPUTS=[*before.INPUTS,before.__file__,__file__,spatial.__file__,EVIDENCE/'passive.json',
        'docs/rev-e/INDEX-TEST.md',EVIDENCE/'indexing-sources.json']


def collision(order=6,error=.08,n=32768):
    # Motor 1 has theta, motor 2 has psi=g(theta). A full turn gives the
    # same two marks even though instantaneous angular speed differs.
    t=np.arange(n)*2*np.pi/n
    theta=t+.15*np.sin(t)+.07*np.sin(2*t-.15)-.07*np.sin(-.15)
    omega=1.+.15*np.cos(t)+.14*np.cos(2*t-.15)
    psi=theta+error*np.sin(order*theta)/order
    scale=1.+error*np.cos(order*theta)
    y=psi.copy()
    # Recover theta numerically from psi instead of copying it to sensor 2.
    for _ in range(7):
        y-=(y+error*np.sin(order*y)/order-psi)/(1.+error*np.cos(order*y))
    ph=np.array([.031,-2*np.pi/3+.031,2*np.pi/3+.031])
    c1=np.cos(20*theta[:,None]+ph)
    c2=np.cos(20*y[:,None]+ph)/(1+error*np.cos(order*y[:,None]))
    v1=c1*omega[:,None]
    v2=c2*(scale*omega)[:,None]
    normal=(c1*(2./3.)*c1).sum(axis=1)
    strange=(c1*(2./3.)*c2).sum(axis=1)
    sensor_error=float(np.max(abs(y-theta)))
    voltage_error=float(np.max(abs(v2-v1)))
    gap=float(np.max(abs(psi-theta)))
    check(sensor_error<1.e-12 and voltage_error<1.e-11 and
           max(abs(normal-1.))<1.e-12 and max(abs(strange-1./scale))<1.e-11,'ambiguity')
    return dict(order=order,peak_speed_difference_pct=100*error,samples=n,turn_deg=gap/p.RAD,
             max_encoder_difference_rad=sensor_error,max_phase_difference=voltage_error,
             min_torque_ratio=float(min(strange)),max_torque_ratio=float(max(strange)),
             error_rms_pct=100.*p.rms(strange-1.))


def pair(fn,i,k,s,fault):
    # Same field constructions as the previous challenge, independently seeded.
    device=p.setup(k,s,'local',LOT,i,fault)
    if fault in ('unequal','trapezoid'):
        m=before.Foreign(**vars(device.machine),shape=fault)
        device=p.replace(device,machine=m)
    turns=p.observations(fn,device,LOT,i,fault)
    base=coast.review(turns[:4],turns[4:],device.case,'detail')
    prior=reciprocity.physical(device,base.model,'magnitude',4)
    angle=p.score(device,base.model)
    known=bool(not base.warning(device.case) and angle['credible'])
    try:
        full=spatial.learn(turns[:4],turns[4:],device.case,base)
    except identify.Refusal as exc:
        reason=str(exc)
        full=None
    else:
        reason=full.warning()
    score=reciprocity.physical(device,full,'magnitude',0) if full else {}
    return dict(index=i,motor=k,reader=s,kind=fault,angle_ok=int(known),
            unshaped=reciprocity.physical(device,base.model,'magnitude',0)['rms_pct'],
            prior_rms=prior['rms_pct'],prior_peak=prior['worst_pct'],prior_ok=int(known and prior['within']),
            issued=int(not reason),why=reason,terms=len(full.cycles) if full else 0,
            predicted_rms=100*full.held_rms if full else '',
            predicted_peak=100*full.held_peak if full else '',
            actual_rms=score.get('rms_pct',''),actual_peak=score.get('worst_pct',''),
            heat=score.get('cu_pct',''),peak=score.get('peak_ratio',''),
            within=score.get('within',''),success=int(not reason and known and score['within']),
            wrong=int(not reason and not (known and score['within'])))


def batch(args):
    fn,i=args
    return [pair(fn,i,k,s,f) for (k,s),f in product(before.PORTS,KINDS)]


def summarize(rows):
    groups=[]
    for key,group in cc.group(rows,['kind']):
        chosen=[r for r in group if r['issued']]
        q=lambda name,f=.5:cc.quantile(chosen,name,f,False)
        groups.append(dict(**key,attempts=len(group),
                prior_good=sum(r['prior_ok'] for r in group),
                proposed=len(chosen),success=sum(r['success'] for r in group),
                wrong=sum(r['wrong'] for r in group),
                no_angle=sum(not r['angle_ok'] for r in group),
                prior_med=cc.quantile(group,'prior_rms',.5),median=q('actual_rms'),
                rms95=q('actual_rms',.95),worst=q('actual_peak',1),
                upper_heat=q('heat',.95),max_current=q('peak',1),terms=q('terms')))
    return groups


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    collision_rows=[collision(n) for n in (1,3,4,5,6,8,12,20)]
    lib,meta=wire.library()
    fn=wire.connect(lib)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for block in pool.map(batch,product([fn],DEVICES)):
            rows+=block
            print(block[0]['index'],len(rows),flush=True)
    check(len(rows)==448,'coverage')
    groups=summarize(rows)
    paths=cc.write('whole',[('trials',rows,True),('summary',groups,False),
                            ('ambiguity',collision_rows,False)],record)
    receipt('whole',INPUTS,dict(ids=list(DEVICES),lot=LOT,build=meta,
            kinds=KINDS,config=before.PORTS),record,paths)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
