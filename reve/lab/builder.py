"""Offline job descriptions, independent winding cross-check and fault evidence."""
import argparse
import csv
import gzip
from dataclasses import replace
from itertools import product
import math
import numpy as np
from ..controller import profile as p,review
from . import catalog as motors, coast_compare as cc
from .records import check,receipt,EVIDENCE,ROOT

INPUTS=[__file__,motors.__file__,cc.__file__,p.__file__,review.__file__,review.PATH,
        ROOT/'docs/rev-e/BUILDER-TEST.md',ROOT/'reve/examples/unfamiliar.json',
        *(EVIDENCE/u for u in ('motor-interface.csv','catalog.json','intake.json','intake-trials.csv.gz',
          'resolution-new-motors.csv','resolution.json','enrollment.json','observations.json'))]
POINTS={
    'hold':p.Duty(8.64,0.,8.,.90,42.),
    'leg':p.Duty(34.56,12.,8.,.90,42.),
    'speed':p.Duty(34.56,24.,12.,.90,42.),
    'arm':p.Duty(1.60,1.2,12.,.85,24.),
    'direct':p.Duty(1.60,1.2,1.,1.,24.),
    'wheel':p.Duty(2.40,11.,1.,1.,24.),
    'sag':p.Duty(34.56,24.,12.,.90,25.2),
}


def get(key):
    path=EVIDENCE/key
    with (gzip.open(path,'rt') if key.endswith('.gz')else path.open())as source:
        return list(csv.DictReader(source))


def independent(data,duty,computed):
    """Phase-by-phase trapezoidal energy check on a known sine from raw catalog units."""
    target=duty.Nm/duty.efficiency/duty.ratio
    speed=duty.rad_s*duty.ratio
    angle=np.linspace(0,2*np.pi,721)
    phases=angle[:,None]+np.array([0.,-2*np.pi/3,2*np.pi/3])
    iq=target/float(data['K_Nm_A'])
    current=iq*np.sin(phases)
    force_per_amp=(2/3)*float(data['K_Nm_A'])*np.sin(phases)
    heat=current*float(data['R_mohm'])/1.e3
    back=force_per_amp*speed
    inductive=iq*computed['electrical_Hz']*2*np.pi*np.cos(phases)*float(data['L_uH'])/1.e6
    v=heat+back+inductive
    watts=np.trapezoid(np.sum(v*current,axis=1),x=angle)/(2*np.pi)
    mechanical=np.sum(force_per_amp*current,axis=1)
    need=np.max(np.ptp(v,axis=1))
    check(np.max(abs(mechanical-target))<1.e-10 and
          abs(watts-computed['winding_W']-computed['shaft_W'])<1.e-8,'power or torque')
    check(.99998<=need/computed['ideal_dc_V']<=1.00000001,'line versus phase voltage')
    return dict(sampled_V=float(need),electrical_W=float(watts))


def complete(task):
    return p.Request(task,tuple(p.SENSORS),support=True,unloaded_reference=True,
                     veto=True,clock=True,readers=('shaft-a','witness-b'))


def run(record=False):
    models=review.catalog()
    archive=motors.read()
    m={r['key']:r for r in get('motor-interface.csv')}
    checks=get('intake-trials.csv.gz')
    motion={r['motor']:r for r in get('resolution-new-motors.csv') if r['mode']=='exact'}
    check(models.keys()==m.keys()==archive.keys(),'missing motor comparison')
    route=[];devices=[];demands=[];faults=[]
    for k,v in models.items():
        raw=archive[k]
        interface=m[k]
        check(interface['port']==p.PORTS[v.drive]and raw['order']==interface['part'] and
              v.phase==bool(interface['burst3_Nm']),'port or current convention')
        sample=[r for r in checks if r['motor']==k and r['lot']=='confirmation']
        normal=[r for r in sample if r['case']=='plain']
        paired=[r for r in sample if r['case'].startswith('common_')]
        track=motion.get(k,{})
        devices.append(dict(key=k,name=v.name,port=interface['port'],scope=interface['scope'],
            candidate_scale=int(v.phase),plain=len(normal),drafts=sum(int(x['admitted'])for x in normal),
            paired=len(paired),wrong=sum(int(x['incorrect'])for x in paired),
            motion=track.get('attempts',''),met=track.get('meets',''),permission='none'))
        for name in p.TASKS:
            empty=p.review(v,p.Request(name))
            full=p.review(v,complete(name))
            held=p.review(v,replace(complete(name),carries_load=True,support=False))
            check('support'in held['issues']and full['permission']is None,'missing support hold')
            for part in full['required']:
                missing=tuple(r for r in p.SENSORS if r!=part)
                drop=p.review(v,replace(complete(name),sensors=missing))
                check(set(drop['issues'])==set(full['issues'])|{part},'missing role masked')
                faults.append(dict(key=k,job=name,missing=part,detected=int(part in drop['issues'])))
            route.append(dict(key=k,job=name,port=empty['port'],quantity=empty['quantity'],
                        needs=' '.join(empty['required']),loss=empty['loss'],
                        absent=' '.join(empty['issues']),remaining=' '.join(full['issues']),
                        outcome=full['state'],reference=full['evidence'],permission='none'))
        for tag,goal in POINTS.items():
            row=p.review(v,replace(complete('effort'),duty=goal))
            x=row['comparison']
            actual=independent(interface,goal,x)if x else {}
            if x:
                check(abs(x['electrical_Hz']*2*math.pi-goal.rad_s*goal.ratio*raw['pairs'])<1.e-8,
                      'frequency')
                check(abs(x['peak_phase_A']*float(interface['burst3_Nm'])/raw['peak_A']*
                         goal.efficiency*goal.ratio-goal.Nm)<1.e-8,'catalog convention')
            demands.append(dict(key=k,case=tag,Nm=goal.Nm,rad_s=goal.rad_s,ratio=goal.ratio,
                 efficiency=goal.efficiency,bus_V=goal.bus_V,**{z:x.get(z,'')for z in review.UNITS},
                 **{z:actual.get(z,'')for z in ('sampled_V','electrical_W')},
                 issues=' '.join(row['issues']),permission='none'))
    files=cc.write('builder',[('motors',devices,False),('jobs',route,False),
                  ('probes',faults,True),('points',demands,False)],record)
    receipt('builder',INPUTS,dict(motors=len(devices),jobs=len(route),probes=len(faults),
                  points=len(demands),rechecked=sum(r['sampled_V']!=''for r in demands)),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
