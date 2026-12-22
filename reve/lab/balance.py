"""Scenario generation, independent linear controller synthesis and physical score."""
from dataclasses import dataclass,replace
import ctypes as ct
from functools import lru_cache
from collections import Counter
import argparse
import numpy as np
from scipy.linalg import solve_discrete_are,expm

from ..examples import wheel
from ..examples.wheel import WHEEL,Body
from . import cohort,coast_compare as cc
from .compile import build
from .records import EVIDENCE,OUT,check,digest,receipt

CPP='reve/lab/upright.cpp'
INPUTS=[CPP,'reve/lab/upright.hpp','reve/lab/pendulum.hpp','reve/controller/balance.h',
       wheel.__file__,cohort.__file__,cohort.PATH,__file__,'docs/rev-e/BALANCE-TEST.md',
       EVIDENCE/'balance-sources.json','reve/reference/balance.tsv','reve/reference/motors.psv']
SS=cohort.PLAN['tasks']['balance']
G=9.80665
DT=.0005
COUNT=3600
RAD=np.pi/180.
COLUMNS=('time command requested raw pitch position speed rate imu imu_stamp enc age '
         'status live reject torque mean peak bus winding motor rms clip ripple '
         'load theta x v w omega contact weight energy output external friction drift substep').split()
MODES=('gyro','vertical','rolling','offset')
ESTIMATORS=(*MODES,)
F64=np.ctypeslib.ndpointer(dtype='f8',flags=('C_CONTIGUOUS','ALIGNED'))
ARGS=[F64,ct.c_int,F64,ct.c_int,ct.c_int,F64,F64,ct.c_int]


@dataclass(frozen=True)
class Scenario:
    body:Body=WHEEL.body
    start:float=3.*RAD
    push:float=20.
    lever:float=.06
    offset:float=0.
    slope:float=0.
    drift:float=0.
    mislevel:float=0.
    uncertainty:float=0.
    accel_error:float=0.
    imu_lag:float=.001
    encoder_lag:float=.00008
    phase:float=.237
    counts:int=3200
    encoder_bias:float=.28
    supply:float=24.
    hold:int=4
    drop_begin:int=-1
    drop_end:int=-1
    remote:int=0
    delay:int=0
    subdiv:int=5
    cut:int=-1
    loss:float=0.
    blind:int=0
    ohms:float=WHEEL.R_ohm
    L:float=WHEEL.L_H
    K:float=WHEEL.N_m_A
    bandwidth:float=1960.
    friction_amp:float=.009
    friction_phase:float=.437

    def pack(self):
        return np.asarray([*vars(self.body).values(),*list(vars(self).values())[1:]],dtype='f8')


def sample(lot,i):
    m=cohort.rng(lot,i,'mechanics',35001)
    a=cohort.rng(lot,i,'observer',35001)
    e=cohort.rng(lot,i,'motor',35001)
    b=Body(m.uniform(6.,10.),m.uniform(.235,.335),m.uniform(.2,.36),2.2,
           m.uniform(.084,.087),m.uniform(.006,.011),m.uniform(.36,.49),
           m.uniform(.004,.023),m.uniform(.008,.032),m.uniform(.0008,.004),m.uniform(.42,.98))
    # Static upright and still calibration residuals. The controller gets
    # the resulting readings, never the simulated scale or true inertia.
    level=a.uniform(-.18,.18)*RAD
    error=a.uniform(-.004,.004)
    return Scenario(body=b,lever=a.uniform(.04,.08),offset=a.uniform(-.08,.08)*RAD,
            slope=a.uniform(-.005,.005),drift=a.uniform(-.04,.04)*RAD,
            mislevel=level,uncertainty=level-error+a.normal(0.,.03)*RAD,
            accel_error=error*G,imu_lag=a.uniform(.00045,.00165),
            encoder_lag=a.uniform(.00003,.00023),phase=a.uniform(),encoder_bias=a.uniform(-.5,.5),
            ohms=WHEEL.R_ohm*e.uniform(.88,1.30),L=WHEEL.L_H*e.uniform(.80,1.18),
            K=WHEEL.N_m_A*e.uniform(.92,1.06),bandwidth=e.uniform(1200.,2800.),
            friction_amp=e.uniform(.001,.022),friction_phase=e.uniform(-np.pi,np.pi))


def noise(lot,index):
    rng=cohort.rng(lot,index,'noise',35001)
    return rng.normal(size=(COUNT,2))*np.sqrt(416.)*np.array([.0038*RAD,.00012*G])


def linear(b=WHEEL.body):
    mass=np.array([[b.M+2.*b.m+2.*b.J/b.r**2,b.M*b.h],
                   [b.M*b.h,b.I+b.M*b.h**2]])
    a=np.zeros((4,4));a[:2,2:]=np.eye(2)
    a[2:,1]=np.linalg.solve(mass,[0.,b.M*G*b.h])
    unit=np.r_[0.,0.,np.linalg.solve(mass,[1./b.r,-1.])*2.*WHEEL.N_m_A]
    return a,unit


@lru_cache(None)
def gains(x_scale=.10,tilt=.10,weight=2.):
    # Quadratic trade with discrete zero-order hold. One input commands
    # both motors. Output includes feedback sign, units amp per wheel.
    a,b=linear()
    hold=expm(DT*np.vstack([np.column_stack([a,b]),np.zeros(5)]))
    Ad=hold[:4,:4];Bd=hold[:4,[4]]
    q=np.diag(np.array([x_scale,tilt,1.5,2.])**-2)
    r=np.array([[1./weight**2]])
    P=solve_discrete_are(Ad,Bd,q,r)
    K=-np.linalg.solve(r+Bd.T@P@Bd,Bd.T@P@Ad)
    check(max(abs(np.linalg.eigvals(Ad+Bd@K)))<1,'linear control')
    return tuple(K.ravel())


@dataclass(frozen=True)
class Control:
    estimator:str='offset'
    pole:float=1.5
    smoothing:float=.18
    correction:float=.045
    distance:float=.10
    tilt:float=.10
    effort:float=2.
    current:float=4.50

    @property
    def code(self):
        return f'{self.estimator}_{self.pole:g}_{self.smoothing:g}_{self.correction:g}_{self.distance:g}_{self.tilt:g}_{self.effort:g}_{self.current:g}'

    def pack(self):
        return np.asarray([*gains(self.distance,self.tilt,self.effort),self.pole,self.smoothing,
                        self.correction,WHEEL.height_m,WHEEL.body.r,2.*np.pi*WHEEL.body.r/WHEEL.counts,
                        self.current,MODES.index(self.estimator)],dtype='f8')


def library():
    return build('upright',[CPP],shared=True)


def connect(path=OUT/'bin/upright.so'):
    fn=ct.CDLL(str(path)).balance
    fn.argtypes=ARGS
    fn.restype=ct.c_int
    return fn


def execute(fn,scenario,program,inputs,params=()):
    p=scenario.pack();u=program.pack()
    check(inputs.shape==(COUNT,2),'sensor history')
    out=np.full((COUNT,len(COLUMNS)),np.nan)
    n=fn(p,len(p),u,len(u),COUNT,inputs,out,out.shape[1],*params)
    check(0<n<=COUNT and np.isfinite(out[:n]).all(),('invalid pendulum trajectory',n))
    return dict(zip(COLUMNS,out[:n].T,strict=True))


def score(m,q,tag):
    # Physical state is recorded at the end of the interval. The estimate
    # is computed from sensors delivered at its beginning.
    peak=lambda x:float(np.max(np.abs(x)))
    n=len(q['x'])
    pitch=q['theta']/RAD
    unobserved=np.r_[m.start,q['theta'][:-1]]
    allowed=SS['settled_deg']
    begin=1300                         # first tick after push is removed
    when=begin+round(SS['recover_s']/DT)
    ex=max(abs(m.start/RAD),peak(pitch))
    ok=n==COUNT
    out=np.flatnonzero(np.abs(pitch[begin:])>allowed)
    settle=round((int(out[-1])+1)*DT,6) if ok and len(out) else 0. if ok else ''
    settled=bool(ok and peak(pitch[when-1:])<=allowed)
    active=np.flatnonzero(q['live']==0)
    stopped=len(active)>0
    cut=int(active[0]) if stopped else -1
    if stopped:
        check(not q['live'][cut:].any() and not q['command'][cut+1:].any(),'returned after fault')
    gravity=np.max(q['contact'])
    travel=peak(q['x'])
    adequate=gravity<=m.body.grip and min(q['weight'])>0.
    within=bool(ex<=SS['excursion_deg'] and settled and travel<=SS['travel_m'])
    rate=peak(q['omega'])*60/(2*np.pi)
    current=peak(q['peak'])
    # Rated speed is a warning, not a known mechanical speed limit.
    reason=('trip' if stopped else 'incomplete' if not ok else 'excursion' if ex>SS['excursion_deg']
          else 'travel' if travel>SS['travel_m'] else 'recovery' if not settled else 'traction'
          if not adequate else 'current' if current>10. else 'pass')
    dt=DT
    record=dict(steps=n,done=int(ok),passed=int(reason=='pass'),outcome=reason,balance=int(within),
       traction=int(adequate),supply=m.supply,push=m.push,tilt=m.start/RAD,grip=m.body.grip,
       lease_ms=m.hold*.5,drop_ms=max(0.,m.drop_end-m.drop_begin)*.5,remote=m.remote,delay_ms=m.delay*.5,
       cut=cut,status=int(q['status'][-1]),drive_stop=int(q['reject'][-1]),
       peak_deg=ex,peak_m=travel,end_deg=float(pitch[-1]),end_m=float(q['x'][-1]),
       pre_deg=float(pitch[1199]) if n>=1200 else '',resettled_s=settle,
       last_deg=peak(pitch[when-1:]) if ok else '',pitch_error_deg=peak(q['pitch']-unobserved)/RAD,
       wheel_rpm=rate,above_rated=int(rate>110.),friction_required=float(gravity),
       current_A=current,current_rms_A=float(np.sqrt(q['rms'].mean()/1.5)),
       command_A=peak(q['command']),limit_pct=100.*float(q['clip'].mean()),
       link_in_J=float(np.maximum(q['bus'],0.).sum()*dt*2),
       link_out_J=float(np.maximum(-q['bus'],0.).sum()*dt*2),winding_J=float(q['winding'].sum()*dt*2),
       drive_J=float(q['motor'].sum()*dt*2),load_J=float(q['output'].sum()),
       mechanical_error_J=peak(q['drift']),max_step_error_J=peak(q['substep']))
    return dict(**tag,**{k:round(float(v),10) if isinstance(v,(float,np.floating)) else v for k,v in record.items()})


def trace(q,tag,stride=10):
    for j in range(0,len(q['x']),stride):
        yield dict(**tag,k=j,**{k:round(float(v[j]),9) for k,v in q.items()})
