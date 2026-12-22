"""Low-cost mechanical reference, closed-loop simulation and host identification."""
from dataclasses import dataclass,replace,astuple
from functools import lru_cache
import ctypes as ct
from itertools import product
import math
import numpy as np
from .records import EVIDENCE,check,receipt
from .compile import OUT,build
from .cohort import rng
from ..controller import dynamics as fit
from ..controller.identify import Refusal

SOURCE='reve/lab/shaftload.c'
INPUTS=[__file__,SOURCE,fit.__file__,'reve/controller/identify.py',
   'reve/lab/shaftload.h','reve/controller/lesson.h','reve/controller/vector.h',
   'docs/rev-e/DYNAMICS-TEST.md','reve/reference/dynamics.tsv','reve/evidence/dynamics-sources.json',
   'reve/lab/compile.py','reve/lab/cohort.py','reve/reference/contract.json']
# The first figure is an explicit rotor-plus-station inertia scenario at
# the inner position, not a claimed rotor inertia. K is from the motor table.
DESIGNS={'D50':(.00014,.031,7),'D63':(.00024,.055,7),'M83':(.00042,.083,20)}
STATION=fit.Added(.2,.015,.055,.015)
F64=np.ctypeslib.ndpointer(dtype=np.float64,flags=('C_CONTIGUOUS','ALIGNED'))
F32=np.ctypeslib.ndpointer(dtype=np.float32,flags=('C_CONTIGUOUS','ALIGNED'))
FIELDS=('x','v','angle','torque','amps','estimated','iq','iu','copper','shaft','friction',
        'current_peak','source','net','angular_error','limited','end_speed')
DT=.0005
N=1600


@dataclass(frozen=True)
class Load:
    inertia:float
    viscous:float
    sliding:float
    bias:float
    tooth:float
    waves:float
    phase:float
    spring:float
    excess:float
    loosen:float
    K:float
    supply:float=12.
    readout:float=.0009
    proxy:float=1.
    direction:float=1.
    grant_A:float=12.


@dataclass(frozen=True)
class Regulator:
    kp:float
    kd:float
    K:float
    amps:float=8.
    inertia:float=0.
    viscous:float=0.
    sliding:float=0.
    offset:float=0.


@dataclass(frozen=True)
class Scenario:
    lot:str
    identifier:int
    motor:str
    name:str
    setting:int
    true:Load
    control:Regulator
    actual_add:float

    @property
    def key(self):return f'{self.lot}/{self.identifier}/{self.motor}/{self.name}'


def library():
    return build('el_disk',[SOURCE],c=True,shared=True)


def connect(path=None):
    fn=ct.CDLL(str(path or OUT/'bin/el_disk.so')).el_reduce
    fn.argtypes=[ct.c_int,ct.c_int,F32,F64,F64,F64,F64]
    fn.restype=ct.c_int
    return fn


def scenario(lot,i,key,pair,name='plain'):
    check(pair in (0,1),'position')
    inertia,nominal,poles=DESIGNS[key]
    m=rng(lot,i,'mechanics',134001)
    e=rng(lot,i,'observer',134001)
    a=rng(lot,i,'assembly',134001)
    w=rng(lot,i,'motor',134001)
    k=nominal*w.uniform(.925,1.08)
    z=STATION
    mass=z.mass_kg*a.uniform(.995,1.005)
    low,high=np.array([z.inner_m,z.outer_m])+a.uniform(-.00020,.0002,2)
    if name=='printed':low,high=np.array([z.inner_m,z.outer_m])+a.uniform(-.0015,.0015,2)
    if name in ('wrong_slot','paired_error'):high+=.0027
    delta=mass*(high**2-low**2)
    drift=1.+a.uniform(-.04,.04)*pair
    if name=='reload':drift+=pair*.65
    b=m.uniform(.00012,.0012)*drift
    c=m.uniform(.003,.017)*drift
    tooth=w.uniform(.0004,.004)
    if name=='rough':tooth*=4.
    J=inertia*m.uniform(.82,1.18)+delta*pair
    bearing=m.uniform(-.001,.001)
    spring=.11 if name=='spring' else 0.
    hit=.12 if name=='touch'else 0.
    unseen=-.23 if (name=='moved' and pair)else 0.
    gain=e.uniform(.994,1.006)*(.91 if name in ('low','paired_error')else 1.)
    K=k*e.uniform(.997,1.003)
    direction=-1. if name=='reversed'else 1.
    sensor=e.uniform(.00015,.0013)*(4. if name=='warped' else 1.)
    load=Load(J,b,c,bearing,tooth,6*poles,w.uniform(-np.pi,np.pi),spring,hit,unseen,k,
                  readout=sensor,proxy=gain,direction=direction)
    return Scenario(lot,i,key,name,pair,load,Regulator(1.15,.034,K),delta)


@lru_cache(maxsize=8)
def reference(style):
    t=np.arange(N)*DT
    if style=='learn':pattern=[(.22,3),(.066,5),(.020,8)]
    elif style=='test':pattern=[(.135,4),(.045,7),(.031,9)]
    elif style=='soft':pattern=[(.145,2),(.05,4),(.012,8)]
    else:raise ValueError(style)
    a=np.zeros((N,4))
    for h,j in pattern:
        w=2*math.pi*j/(N*DT)
        a[:,0]+=h*(1.-np.cos(w*t))
        a[:,1]+=h*w*np.sin(w*t)
        a[:,2]+=h*w*w*np.cos(w*t)
    a[:,3]=1.
    a.setflags(write=False)
    return a


def arguments(case,style):
    g=rng(case.lot,case.identifier,'noise',230000+case.setting+10*('learn','test','soft').index(style))
    noise=g.normal(size=(N,4))*np.array([.00029,.016,.0004,.0007])
    law=np.array(astuple(case.control),dtype=np.float32)
    data=np.array(astuple(case.true),dtype=np.float64)
    check(law.shape==(8,) and data.shape==(16,),'mechanism configuration')
    return law,data,reference(style),noise,np.zeros((N,len(FIELDS)))


def split(result):
    return {key:v for key,v in zip(FIELDS,result.T,strict=True)}


def simulate(fn,case,style='learn',sub=10):
    a=arguments(case,style)
    rc=fn(N,sub,*a)
    return rc,split(a[-1])


def estimate(case,rc,signals,kind='weak',radius=.020,obs='estimated',robust=2,delay=.00036):
    check(obs in ('estimated','request','simple'),'operating measurements only')
    if obs=='estimated':proxy=signals[obs]
    else:proxy=case.control.K*signals['amps'if obs=='request'else'iq']
    q=fit.Motion(case.key,case.setting,DT,signals['angle'],fit.align(proxy,DT,delay),rc==0)
    return fit.fit(q,radius,kind,robust)


def metrics(case,q,style):
    goal=reference(style)[:,0]
    err=q['x']-goal
    return dict(rms_mrad=1.e3*np.sqrt(np.mean(err**2)),peak_mrad=1.e3*np.max(abs(err)),
          largest_speed=max(abs(q['v'])),motion=max(abs(q['x'])),amp=q['current_peak'][-1],
          max_torque=np.max(abs(q['torque'])),rms_amp=np.sqrt(np.mean(q['amps']**2)),
          cost_J=q['copper'].sum(),avg_bias=np.mean(err),end_speed=q['end_speed'][-1],
          saturated=int(np.sum(abs(q['amps'])>=case.control.amps-1e-6)),
          command_span=max(abs(q['amps'])),peak_angle=max(abs(q['angular_error'])))


def tuned(estimate,p,rate,policy):
    if policy=='original':return p
    if estimate.reason():raise Refusal(estimate.reason())
    check(policy in ('gains','drag','both','accel') and 3.<=rate<=32.,'tuning')
    w=2.*math.pi*rate
    j=estimate.inertia
    b=max(0.,estimate.viscous)
    drag=policy in ('drag','both')
    return Regulator(j*w*w,max(.001,1.7*w*j-b),p.K,p.amps,
              j if policy in ('accel','both')else 0.,b if drag else 0.,
              max(0.,estimate.sliding) if drag else 0.,estimate.bias if drag else 0.)
