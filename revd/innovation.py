"""Learn only the expected effect of inertial movement on shear.
Train on separate devices without friction changes. Score in closed loop.
"""
from __future__ import annotations
import argparse
import ctypes as ct
from contextlib import contextmanager
from dataclasses import replace
from functools import lru_cache
import json
import subprocess
import tempfile
import numpy as np
from . import study as T,fixture as F,events as E,transfer as X,roll as R

K=X.K.G.K
TRAIN=304912873
TEST=632880467
COUNT=96
TAPS=32
POLICIES=('previous','instant','learn','linear')
TASKS=('bump','rough','creep','rough_slow','concurrent','rough_weak','disk','opposite')
MODEL=T.EVIDENCE/'acceleration.json'


def manifest():
    return T.pack(dict(code=K.digest(T.HERE/'innovation.hpp'),runner=K.digest(T.HERE/'innovation.py'),
                fixture=F.manifest(),options=K.finger.OPTIONS))


def build():
    info=manifest()
    target=K.location('innovation',info)
    stamp=target.parent/'sha256'
    target.parent.mkdir(exist_ok=True,parents=True)
    if not target.is_file() or not stamp.is_file() or K.digest(target)!=stamp.read_text():
        with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
            here=K.Path(tmp)
            (here/'m4').mkdir()
            for filename in ('step.c','execute.hpp'):
                (here/'m4'/filename).write_bytes((K.finger.M4/filename).read_bytes())
            K.finger.carry(here)
            (here/'m4/step.c').rename(here/'carried.inc')
            src=F.CPP.read_text()
            for a,b in [('#include "visco.hpp"','#include "visco.hpp"\n#include "innovation.hpp"'),
                    ('Supervisor c;','Supervisor c; innovation::Response observer;'),
                    ('c.update(i,placing,value,','c.update(i,placing,observer.clean(i,value,measured_a),')]:
                T.require(src.count(a)==1,'fixture injection changed')
                src=src.replace(a,b)
            (here/'entry.cpp').write_text(src)
            subprocess.run(['nice','-n','12',*K.finger.OPTIONS,'-I',tmp,'-I',str(K.SIM),'-I',str(T.HERE),
                            'entry.cpp','-o',target.name],cwd=tmp,timeout=300,check=True)
            T.require(info==manifest(),'changed during build')
            (here/target.name).replace(target)
            stamp.write_text(K.digest(target))
        (target.parent/'inputs.json').write_text(info)
    return target


@lru_cache
def module():
    path=K.location('innovation',manifest())
    T.require(path.exists() and K.digest(path)==(path.parent/'sha256').read_text(),'build innovation')
    so=ct.CDLL(str(path))
    so.d_innovation.argtypes=[ct.c_int,F.lab.A]
    so.d_innovation.restype=ct.c_int
    so.d_grip.argtypes=F.native().argtypes
    so.d_grip.restype=ct.c_int
    return so


@contextmanager
def route(name,model):
    so=module()
    key=POLICIES.index(name)
    weights=model[name] if key>=2 else [0.]*(2*TAPS)
    values=np.array([key,*weights],dtype=float)
    T.require(np.isfinite(values).all() and not so.d_innovation(len(values),values),'bad filter')
    old=F.native
    F.native=lambda:so.d_grip
    try:yield
    finally:F.native=old


def history(x):
    return np.lib.stride_tricks.sliding_window_view(np.pad(x,(TAPS-1,0)),TAPS)[:,::-1]


def synthesis(i):
    args=E.build(i,'either','rough',TRAIN)
    g=np.random.default_rng([TRAIN,512,i])
    args['settings']=replace(args['settings'],jolt=g.uniform(.00008,.00042)*g.choice([-1,1]),
                    jolt_s=g.uniform(2.,2.12),jolt_width=g.uniform(.048,.135),
                    trigger=.01,samples=20)
    args['edge']=F.Edge()
    if i%2==0:
        args.update(E.R.V.options('medium',4.,replace(args['settings'],drag=0.)))
        args.update(weakening=(35.e-6,.03),refine=2)
    ps=E.R.V.inputs(i,E.R.R.STAGED,TRAIN)
    # Every training trajectory is an unchanged surface. Remove only
    # records that never reached the initial hold or lost contact.
    y=F.grip(ps,i,TRAIN,**args)
    t=slice(38000,49000,20)
    if (y.height[t]<.018).any() or y.alarm[t].any() or y.trip[t].any():
        return [dict(serial=i,held=False)]
    return [dict(serial=i,held=True,a=y.measured_accel[t].tolist(),v=y.reading[t].tolist())]


def fit(q):
    # Predict the component of a shear reading attributable to motion
    # from acceleration only, conditioned on the initial measured support.
    x=[];y=[]
    for row in q:
        if not row['held']:continue
        v=np.asarray(row['v'])
        a=np.asarray(row['a'])
        level=float(np.clip(v[0],.4,4.))
        u=history(a)
        x.append(np.column_stack([u,u*level]))
        y.append(v-v[:50].mean())
    A=np.vstack(x)
    target=np.hstack(y)
    def solve(B):
        # Penalize the squared tap norm. Fixed before evaluation.
        return np.linalg.solve(B.T@B+1.5*np.eye(B.shape[1]),B.T@target).round(10).tolist()
    return dict(learn=solve(A),linear=([0.]*TAPS)+solve(A[:,TAPS:]),
                kept=[r['serial'] for r in q if r['held']],ridge=1.5,training=TRAIN,test=TEST)


def options(i,task):
    T.require(task in TASKS,'unknown perturbation')
    args=E.build(i,'either','bump' if task=='bump' else 'creep' if task=='creep' else 'rough',TEST)
    s=args['settings']
    if task=='rough_slow': s=replace(s,fall_time=.045)
    if task=='opposite': s=replace(s,jolt=-s.jolt)
    if task=='concurrent': s=replace(s,jolt_s=2.20-.52*s.jolt_width)
    args['settings']=s
    if task in ('rough_weak','disk'):
        args.update(E.R.V.options('medium',1. if task=='rough_weak' else 4.,replace(s,drag=0.)))
        args.update(weakening=(35.e-6,.03),refine=2,roll=R.MODES['body' if task=='disk' else 'locked'])
    return args


def trial(item):
    i,model=item
    ps=E.R.V.inputs(i,E.R.R.STAGED,TEST)
    o=E.P.bank(TEST)
    fraction=min(1.,o['m'][i]*9.80665/((4.7+1.2*((37*i+11)%101)/100.)*sum(o['mu'][i])))
    rows=[]
    for label in TASKS:
        args=options(i,label)
        for method in POLICIES:
            d=dict(pair=i,scene=label,controller=method)
            try:
                with route(method,model):
                    z=F.grip(ps,i,TEST,**args)
                    y=F.grip(ps,i,TEST,**args,drop=fraction)
                x=E.P.traction(y,z)
                trip=x['trip']
                control=E.P.carry(z)
                over=max(abs(z.raw_reaction).max(),abs(y.raw_reaction).max())>7.649
                j=np.flatnonzero(z.alarm)
                end=int(j[0]) if len(j) else len(z)-1
                moved=max(abs(z[k][38000:end+1]-z[k][37999]).max() for k in
                          ('slideL','slideR'))>.000020
                d.update(x,pre_alarm=int(bool(len(j)) and not moved),over=int(over),
                    high=int(x['peak_N']>7.5),held=int(control['success'] and not over),
                    got=int(x['success'] and x['detected'] and x['moved'] and not over))
                T.pack(d)
            except (ValueError,RuntimeError,FloatingPointError) as ex:d.update(exception=str(ex))
            rows.append(d)
    return rows


def report(q):
    print('exceptions',sum('exception' in r for r in q))
    print('false, before movement, held, rescued, over force, tripped, overload')
    for s in TASKS:
        for p in POLICIES:
            r=[a for a in q if a['scene']==s and a['controller']==p]
            print(s,p,*[sum(x.get(k,0) for x in r) for k in
                  ('false','pre_alarm','held','got','high','trip','over')])


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--build',action='store_true')
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--summary',action='store_true')
    a=parser.parse_args()
    if a.summary:results=T.data('innovation')
    else:
        E.R.M.I.build()
        F.build()
        build()
        if a.build:raise SystemExit
        q=T.collect(synthesis,range(128))
        m=fit(q)
        T.check_or_save(MODEL,T.pack(m),a.record)
        print('Training records kept',len(m['kept']))
        results=T.collect(trial,[(i,m) for i in range(COUNT)],every=4)
        T.evidence('innovation',results,a.record)
    report(results)
