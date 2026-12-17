"""Isolate current acquisition, resistance and loss of short pulses on a D motor."""
import argparse
from contextlib import contextmanager
import ctypes as ct
from dataclasses import dataclass,replace,astuple
from functools import lru_cache
import numpy as np
from revc.force.affordable import lab
from . import kernel as K, coupled as C, study as T, assembly as A

B=C.M.B
SEED=7431589
N=96


@dataclass(frozen=True)
class Acquisition:
    mode:int=0              # full frame, one per carrier averaged, last only
    phase:float=.5          # time / PWM period from start of centered carrier
    pole:float=400000.      # hypothetical first-order pickup bandwidth, Hz
    previous:int=0          # insert one whole frame of measurement delay
    threshold:float=0.      # s, minimum accepted pulse (unknown)
    missing:float=0.        # s, effective deadtime sensitivity
    asymmetry:float=0.      # s, width skew by polarity
    modulate:float=0.       # s, accumulate commanded sub-minimum area


@dataclass(frozen=True)
class Setup:
    sampler:Acquisition=Acquisition()
    series:float=.49
    rate:int=4
    inductance:float=.00025
    nominal_R:float=4.16
    design_L:float=.00025
    trim:int=0


def validate(s):
    T.require(s.mode in (0,1,2) and 0<=s.phase<1. and 0<=s.pole<=5.e6 and
      s.previous in (0,1) and min(s.threshold,s.missing,s.asymmetry,s.modulate)>=0 and
      max(s.threshold,s.missing,s.asymmetry,s.modulate)<=3.e-6,'sensor settings')


@lru_cache
def library():
    so=K.native('sample')
    so.d_set.argtypes=[ct.c_int,lab.A]
    so.d_set.restype=ct.c_int
    so.d_sample.argtypes=[ct.c_int,lab.A,lab.A]
    so.d_sample.restype=None
    so.trial.argtypes=[ct.c_int,lab.A,ct.c_int,lab.A,ct.c_int,ct.c_int,lab.A,ct.c_int,lab.A,
                       ct.c_char_p,ct.c_uint]
    so.trial.restype=ct.c_int
    return so


@contextmanager
def route(s):
    # Single-threaded experiment adapter. Restore C dispatch even on an
    # exception. The earlier free-air legacy implementation runs separately.
    validate(s)
    v=np.array(astuple(s),float)
    so=library()
    T.require(not so.d_set(len(v),v),'sensor config')
    saved=B.native
    def engine(name):
        return so if name=='sim' else saved(name)
    B.native=engine
    try:
        yield so
    finally:
        B.native=saved


def options():
    c=Acquisition(mode=1)
    frame=Setup(c)
    lost=replace(c,threshold=.35e-6,missing=.10e-6)
    conservative=replace(c,threshold=1.1e-6,missing=.30e-6,asymmetry=.04e-6)
    return {'archived':Setup(series=.16),'wire':Setup(),'hot':Setup(series=.74),
        'center':frame,'edge':Setup(replace(c,phase=0.)),'quarter':Setup(replace(c,phase=.25)),
        'last':Setup(replace(c,mode=2)),'filter':Setup(replace(c,pole=35000.)),
        'latency':Setup(replace(c,previous=1)),'short':Setup(lost),
        'lost':Setup(conservative),'density':Setup(replace(conservative,modulate=1.2e-6)),
        'slow':Setup(conservative,rate=2),'slowest':Setup(conservative,rate=1),
        'thin':Setup(lost,inductance=65.e-6),'matched':Setup(lost,inductance=65.e-6,design_L=65.e-6),
        'thin_slow':Setup(lost,rate=2,inductance=65.e-6),'thick':Setup(lost,inductance=650.e-6),
        'thick_match':Setup(lost,inductance=650.e-6,design_L=650.e-6),
        'tuned':Setup(lost,nominal_R=4.49),
        'retuned':Setup(lost,nominal_R=4.49,trim=1)}


def experiment(i,k,*,refine=None):
    s=options()[k]
    p,r=C.unit(SEED,i)
    w=dict(l=s.inductance,feed=s.series)
    if refine is not None:w['refine']=refine
    law=dict(phase_L=s.design_L,phase_R=s.nominal_R)
    # Default: control always starts with the same constants as the
    # ideal run. Retuned: repeat contact tuning with the degraded feedback.
    with route(s.sampler):
        if s.trim:
            z,m=C.parts(SEED,i//48,A.WIDE,A.World())
            q=C.instrument(C.M.J.sample(SEED,i),A.WIDE,A.World(),z,m,i%48)
            q=q.modify(world=w,law=law,rig={'carrier':s.rate})
            p,r=C.calibrate(q,A.WIDE,scale=r.scale)
        else:
            p=p.modify(world=w,law=law,rig={'carrier':s.rate})
        tests=C.jobs(p,i,SEED)
        return dict(wins={str(k):v['success'] for k,v in tests.items()},
            tune_bad=int(r.trip or r.travel_mm>8.),trip=int(any(x['trip'] for x in tests.values())),
            step_gf=tests[3]['relative_gf'],tail_gf=tests[5]['tail_worst_gf'],false=tests[8]['false'],
            worst_A=max(x.get('phase_A',0.) for x in tests.values()),
            max_J=max(x.get('winding_J',0.) for x in tests.values()),
            residual=max(x.get('energy_error_J',0.) for x in tests.values()))


def job(i):
    rows=[]
    for name in options():
        x=dict(trial=name,axis=i)
        try:
            x.update(experiment(i,name))
        except (RuntimeError,ValueError,FloatingPointError) as ex:
            x.update(exception=str(ex))
        rows.append(x)
    return rows


def summary(rows):
    for k in options():
        all_cases=[v for v in rows if v['trial']==k]
        valid=[v for v in all_cases if 'exception' not in v]
        print(k,len(valid),'trip',sum(x['trip'] for x in valid),
            'clean',sum(all(x['wins'].values()) and not x['trip'] and not x['tune_bad'] for x in valid),
            'F1 3 5 8',*[sum(x['wins'][j] for x in valid) for j in ('1','3','5','8')])


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--build',action='store_true')
    ap.add_argument('--summary',action='store_true')
    args=ap.parse_args()
    if args.summary: rows=T.data('sample')
    else:
        K.build('sample')
        if args.build: raise SystemExit
        C.M.I.build()
        rows=T.collect(job,range(N),every=4)
        T.evidence('sample',rows,args.record)
    summary(rows)
