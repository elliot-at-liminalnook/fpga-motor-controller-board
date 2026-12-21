"""Run encoded motion, real C inner control and a physical phase model."""
from dataclasses import dataclass,replace
import ctypes as ct
import json

import numpy as np

from . import moving as s,openrotor as p,wire,track_search as tr,learn
from .records import check,EVIDENCE,OUT
from .compile import build

CPP='reve/lab/couple.cpp'
INPUTS=[*tr.INPUTS,tr.__file__,__file__,CPP,'reve/lab/rotation.hpp','reve/lab/coil.hpp',
        'reve/lab/switched.hpp','reve/lab/transducer.hpp',EVIDENCE/'predict.json',
        *('reve/controller/'+name+'.h' for name in ('cycle','current','field','observe'))]
LATTICE=12
TRACE='''stamp command bus reported_position reported_speed residual read_q read_u kcl act_vq
   act_vu limited q u peak torque instant net_W dissipated_W field_W shaft_W balance rms_sum
   truth_emf_q truth_emf_u avg_a avg_b avg_c rail_a rail_b rail_c width_a width_b width_c accepted clip'''.split()
TRACE+=[f'slot{k}_{j}' for k in range(5) for j in 'abc']
RESULT='fault at peak conservation first_wrong first_high limit_count'.split()
CHOICE=json.loads(EVIDENCE.joinpath('tracking.json').read_text())['results']['configurations']
# Research exercises. None of these voltages or currents are authorizations.
DUTY={
 'M83':(37.8,60.,100.,15.), 'MJ':(32.,25.,50.,8.),
 'BW':(24.,10.,20.,3.), 'GBM':(24.,1.,2.,.34),
 'D50':(42.,60.,100.,14.), 'D63':(42.,60.,100.,15.),
 'N34':(48.,24.,40.,8.),'MAD':(42.,35.,60.,11.)}
FAULT={'none':0,'zero':1,'one':2,'frozen':3,'oneheld':4,'half':5,'rail':6}


def library():
    return build('rotate',[CPP],shared=True)


def connect(lib=None):
    f=ct.CDLL(str(lib or OUT/'bin/rotate.so')).rotate
    u=ct.c_uint
    i=ct.c_int
    x=np.ctypeslib.ndpointer(dtype='f8',flags=('C_CONTIGUOUS','ALIGNED'))
    f.argtypes=[x,i,ct.POINTER(s.CTrack),ct.c_void_p,x,x,x,i,i,u,ct.c_uint64,
                i,i,x,i,x,i]
    f.restype=i
    return f


@dataclass(frozen=True)
class Spec:
    motor:str='M83'
    reader:str='core'
    case:str='positive'
    stress:str='plain'
    field:str='plain'
    v:float|None=None
    n:int=2400
    warm:int=200
    initial:float=1.222
    phase:float=.461
    sensor:str='none'
    contact_R:float=.005
    Rgain:float=1.
    Lgain:float=1.
    power:float=1.
    iso:bool=False
    supply:float|None=None
    limit:float|None=None
    span:float|None=None
    command:float|None=None
    gain:tuple=(0.,0.,0.)
    bias:tuple=(0.,0.,0.)
    white:float=.45
    dead_ns:float=0.
    skew_ns:float=0.
    diode:float=.72
    relative:int=2         # 0 high-resolution, 1 direct, 2 filtered
    lead_us:float=1.
    filter_us:float=1.2
    amplifier_us:float=.15

    @property
    def voltage(self):return DUTY[self.motor][0] if self.supply is None else self.supply
    @property
    def amp(self):return DUTY[self.motor][3] if self.command is None else self.command
    @property
    def angle(self):return self.v if self.v is not None else s.SPEED[self.motor]
    @property
    def age(self):return s.AGE+(.007 if self.relative==2 else 0.)


@dataclass(frozen=True)
class Policy:
    field:int=0
    smooth:float=.05
    hz:float=1100.
    slots:int=3
    ideal:bool=False
    gain:float=1.
    R:float|None=None
    L:float|None=None
    choice:tuple|None=None
    refine:int=1


@dataclass(frozen=True)
class Experiment:
    lot:str
    index:int
    b:Spec
    d:s.Fit
    stream:np.ndarray
    knots:np.ndarray
    bypass:np.ndarray
    orders:tuple
    seed:int


def prepare(fn,lot,i,b,fit=None):
    if fit is None:fit=s.setup(fn,b.motor,b.reader,lot,i,b.field)
    dev=fit.plant
    plant=dev.machine
    check(b.warm>=20 and b.n>=20 and plant.label==b.motor and dev.sensor.kind==b.reader,'device')
    r=s.observations(fit,lot,i,b.case,b.stress,b.angle,b.n+b.warm,b.initial,
                     b.age,.5+(b.age-s.AGE),b.phase)
    coord=s.trajectory(b.case,b.angle,b.phase,b.initial)
    # Extend the independently sampled magnetic model before and after the
    # test so interpolation at the first and last PWM need no extrapolation.
    time=s.T*(b.warm+np.arange(-1,LATTICE*b.n+2)/LATTICE)
    theta,omega=coord(time)
    e=plant.axis(theta)
    phase=plant.coefficient(theta)*b.power
    A=(2*phase[:,0]-phase[:,1]-phase[:,2])/3
    B=(phase[:,1]-phase[:,2])/np.sqrt(3.)
    hidden=np.column_stack([omega,np.cos(e),np.sin(e),A,B])
    tag=plant.order*plant.axis(r.angle[b.warm:])
    bypass=np.column_stack((p.delta(tag,0.),r.speed[b.warm:]*plant.pairs*s.T))
    # Only the explicit perfect-velocity comparison will access that array.
    terms=fit.m.terms[1:]
    if fit.m.phase_sign==-1:terms=tuple(z.conjugate() for z in terms)
    seed=int(p.rng(lot,i,'electronics',15131).integers(1,2**63))
    return Experiment(lot,i,b,fit,r.events,hidden,bypass,terms,seed)


def args(x,policy):
    b=x.b
    w=learn.winding(b.motor)
    motor=x.d.plant.machine
    profile=x.d.m
    _,limit,span,_=DUTY[b.motor]
    amp=b.limit if b.limit is not None else limit
    rail=b.span if b.span is not None else span
    h=policy
    R=w.R+b.contact_R if h.R is None else h.R
    L=min(w.Ld,w.Lq) if h.L is None else h.L
    return np.array([w.R*b.Rgain+b.contact_R,w.Lq*b.Lgain,(w.Lq if b.iso else w.Ld)*b.Lgain,
           motor.pairs*motor.order,b.voltage,b.dead_ns*1.e-9,b.diode,b.skew_ns*1.e-9,
           b.lead_us*1.e-6,b.filter_us*1.e-6,b.amplifier_us*1.e-6,rail,b.white,*b.gain,*b.bias,
           amp,R,L,profile.K*h.gain,h.hz,2.,60.,h.smooth,h.field,b.relative,h.slots,
           0.,float(h.ideal),h.refine,*[v for z in x.orders for v in (z.real,z.imag)]],np.float64)


def request(b):
    return np.tile([b.amp,b.voltage,b.voltage,1.],(b.n,1))


def simulate(fn,x,cfg=Policy(),cmd=None,begin=None):
    b=x.b
    params=args(x,cfg)
    method,u=cfg.choice or tr.config(CHOICE,b.reader)
    g=s.definition(x.d.m,b.reader,method,u)
    waveform=np.zeros((b.n,len(TRACE)),np.float64)
    end=np.zeros(len(RESULT))
    if cmd is None:cmd=request(b)
    cmd=np.ascontiguousarray(cmd,dtype='f8')
    check(cmd.shape==(b.n,4) and np.isfinite(cmd).all() and
          np.isin(cmd[:,3],[0.,1.]).all() and x.stream.shape==(b.n+b.warm,) and
          x.knots.shape==(b.n*LATTICE+3,5) and x.bypass.shape==(b.n,2) and
          x.stream.dtype==s.WORD and x.stream.flags.c_contiguous,'data sizes')
    where=b.n//2 if begin is None else int(begin)
    bypass=x.bypass if cfg.ideal else np.full_like(x.bypass,np.nan)
    result=fn(params,len(params),ct.byref(g),x.stream.ctypes.data,x.knots,
              bypass,cmd,b.n,b.warm,s.FIRST,x.seed,FAULT[b.sensor],where,
              end,len(RESULT),waveform,len(TRACE))
    check(result==0,'physical simulation or configuration failure '+str(result))
    if cfg.ideal:
        check(x.b.stress=='plain','bypass not for fault cases')
    valid=dict(zip(RESULT,end.tolist(),strict=True))
    return valid,{key:col for key,col in zip(TRACE,waveform.T,strict=True)}
