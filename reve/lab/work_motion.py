"""Recover the external work required by a speed-controlled dynamometer."""
import argparse
import csv
import gzip
from math import pi,cos,tanh
import numpy as np

from . import couple as c,window_check as wc,slot_check as sc,coast_compare as cc
from .records import EVIDENCE,check,receipt

DATA=EVIDENCE/'windows_check-trials.csv.gz'
INPUTS=[__file__,wc.__file__,*wc.INPUTS,DATA,EVIDENCE/'windows_check.json']
SCALE=1.e-5
CASES=['reverse','vibrate','collision',*('sweep_'+str(f) for f in sc.FREQ)]


def acceleration(case,v):
    if case=='collision':return .425*v/.00075
    if case=='reverse':return 2*pi*11*v
    if case=='vibrate':return 2*pi*417*.05*v
    if case.startswith('sweep_'):return 2*pi*int(case.split('_')[1])*.05*v
    raise ValueError(case)


def states(case,v,t,phase):
    if case=='collision':
        x=(t-.055)/.00075
        velocity=v*(.575-.425*tanh(x))
        return velocity,-acceleration(case,v)*(1.-tanh(x)**2)
    if case=='reverse':f,g,k=11,1.,0.
    else:f,g,k=(417 if case=='vibrate' else int(case.split('_')[1])),.05,.1
    rate=2*pi*f
    return (v*(k+g*cos(rate*t+phase)),v*g*rate*cos(rate*t+phase+pi/2))


def limits(motor,case):
    b=c.Spec(motor=motor)
    a=acceleration(case,b.angle)
    m=c.learn.winding(motor)
    effort=m.K*b.amp
    j=m.J if m.J is not None else SCALE
    return dict(motor=motor,case=case,speed_rad_s=b.angle,torque_Nm=effort,
                peak_accel_rad_s2=a,J_kg_m2=j,source='MPAT' if m.J else 'unit',
                peak_inertia_Nm=a*j,peak_opposing_Nm=a*j+effort,equal_J_kg_m2=effort/a,
                factor=a*j/effort)


def work(r):
    k,case=r['motor'],r['condition']
    b=c.Spec(motor=k)
    rate=float(r['speed_request'])
    check(b.angle==rate and b.amp==float(r['request']) and r['fault'] in ('0','0.0'),'duty mismatch')
    v=limits(k,case)
    t0=b.warm*c.s.T
    t1=t0+b.n*c.s.T
    w0,w1=[states(case,rate,t,float(r['phase']))[0] for t in (t0,t1)]
    rotor=.5*v['J_kg_m2']*(w1**2-w0**2)
    drive=float(r['shaft_J'])
    return dict(motor=k,case=case,index=r['index'],stage=r['stage'],source=v['source'],
           start=w0,finish=w1,rotor_J=rotor,motor_J=drive,external_J=rotor-drive,source_J=float(r['net_J']))


def run(record=False):
    rows=[limits(k,x) for k in c.DUTY for x in CASES]
    with gzip.open(DATA,'rt') as f:
        cases=[work(row) for row in csv.DictReader(f) if row['mode']=='fast_full-12'
               and row['condition'] in CASES]
    check(len(cases)==144*3+len(sc.FREQ)*48,'work count')
    files=cc.write('imposed',[('loads',rows,False),('work',cases,False)],record)
    receipt('imposed',INPUTS,dict(profile='fast_full-12',unit=SCALE,
                                  cases=len(cases),motions=CASES),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
