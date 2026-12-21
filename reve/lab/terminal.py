"""Comparison of lagged block and per-carrier edge compensation."""
from dataclasses import dataclass,replace
import ctypes as ct

import numpy as np

from . import orient_check as oc,orient as o,couple as c,learn,emf,wire
from .cohort import rng
from .compile import build
from .records import check,OUT,EVIDENCE

CPP='reve/lab/terminal.cpp'
INPUTS=[*oc.INPUTS,oc.__file__,EVIDENCE/'direction_check.json',__file__,CPP,
        'reve/lab/terminal.hpp','reve/controller/edge.h','reve/controller/commutation.h',
        EVIDENCE/'capture-sources.json']
BIN=1./(168.e6*8)
HEAD='''est_x est_y before raw change arc across bound
         m_error2 target_error2 digital_error2 m_peak target_peak digital_peak
         m_mean target_mean digital_mean multiple clipped correction events'''.split()
GROUPS=['actual','observed','sent','rise','fall']


def library():
    return build('terminal',[CPP],shared=True)


def connect(lib=None):
    path=lib or OUT/'bin/terminal.so'
    f=ct.CDLL(str(path)).terminals
    y=np.ctypeslib.ndpointer(dtype='f8',flags=('C_CONTIGUOUS','ALIGNED'))
    f.argtypes=[*c.connect(path).argtypes,y,ct.c_int,y,ct.c_int,y,ct.c_int]
    f.restype=ct.c_int
    return f


@dataclass(frozen=True)
class Power:
    stage:str
    cap:float
    curve:float
    diode:float
    delay:float
    gap:float
    ramp:float
    skew:float
    interval:float=12.e-9
    refinement:int=1
    ref:tuple=(.5,.5,.5)


@dataclass(frozen=True)
class Capture:
    step:float=8.             # counter resolution in eighths of a timer tick
    phase:float=0.            # fraction of a count
    offset:float=0.           # falling vs rising error in ns
    noise:float=0.            # RMS random ns on each edge
    lost:int=-1
    stuck:int=-1


@dataclass(frozen=True)
class Method:
    mode:int=0               # 0 issued, 1 sign, 2 block, 3 slot, 4 prediction, 5 hybrid
    sense:bool=False
    compensate:float=0.
    alpha:float=1.
    shape:int=2


def power(k,lot=None,i=0):
    s=learn.STAGES[k]
    h=Power(k,2*s.q_C/50.,.45,s.clamp,s.delay,s.gap,s.rise,0.)
    if lot is None:return h
    d=rng(lot,i,'electronics',72000)
    return replace(h,curve=d.uniform(0.,.7),cap=h.cap*d.uniform(.7,1.3),
       diode=h.diode*d.uniform(.84,1.16),ramp=h.ramp*d.uniform(.7,1.35),
       gap=h.gap*d.uniform(.88,1.12),delay=h.delay*d.uniform(.9,1.1),
       skew=d.uniform(-7.5,7.5)*1.e-9,ref=tuple(d.uniform(.49,.51,size=3)))


def capture(lot,i,step=8.,slope=.8,noise=.4):
    d=rng(lot,i,'observer',72020)
    return Capture(step,d.random(),d.uniform(-slope,slope),noise)


def settings(h,m,d,rail):
    check(m.mode in range(6) and 0.<=m.alpha<=1. and d.noise>=0. and d.step>0. and
          -1<=d.lost<270000 and -1<=d.stuck<270000 and
          (d.lost<0 or d.stuck<0) and 0.<=d.phase<=1.,'invalid timing')
    ref=learn.STAGES[h.stage]
    nominal=round(ref.gap/BIN)
    # fraction of diode drop from the *declared* class and measured supply
    gain=round(1024.*(1.+m.compensate*ref.clamp/rail))
    return np.array([h.cap,h.curve,h.diode,h.delay,h.gap,h.ramp,h.skew,h.interval,
      h.refinement,*h.ref,d.phase*d.step,d.step,d.offset*1.e-9/BIN,d.noise*1.e-9/BIN,
      int(d.lost>=0),int(d.stuck>=0),max(d.lost,d.stuck),m.mode,int(m.sense),nominal,gain,
      round(256*m.alpha),2.*ref.q_C/(50.*BIN),ref.rise/BIN,ref.clamp,ref.delay/BIN,m.shape],dtype=float)


def run(lib,x,h,method=Method(),sensor=Capture(),guide=None,policy=None,cmd=None,begin=None):
    b=x.b
    check(b.skew_ns==0. and b.dead_ns==0.,'move the switch parameters to the driver')
    if guide is None:guide=oc.guided()
    if policy is None:policy=oc.os.fs.POLICY
    check(not policy.ideal and policy.slots==3,'causal path only')
    plan=guide.packet(b)
    q=settings(h,method,sensor,b.voltage)
    size=len(HEAD)+9*len(GROUPS)
    extra=np.zeros((b.n,size))
    def process(*args):
        return lib(*args,plan,len(plan),q,len(q),extra,size)
    end,data=c.simulate(process,x,policy,cmd,begin)
    more=dict(zip(HEAD,extra[:,:len(HEAD)].T,strict=True))
    waves=extra[:,len(HEAD):].reshape(b.n,len(GROUPS),3,3)
    more.update({k:waves[:,i] for i,k in enumerate(GROUPS)})
    return end,data,more


def stats(x,result,title,policy=None,start=400):
    end,data,extra=result
    if policy is None:policy=oc.os.fs.POLICY
    row=emf.scoring(x,extra,title,policy,end,data,start)
    hours=slice(start,None)
    n=extra['events'][hours].sum()
    for code in ('m','target','digital'):
        row[code+'_rms_ns']=np.sqrt(extra[code+'_error2'][hours].sum()/n) if n else ''
        row[code+'_peak_ns']=max(extra[code+'_peak'][hours]) if n else ''
        row[code+'_mean_ns']=extra[code+'_mean'][hours].sum()/n if n else ''
    return dict(**row,multiple=int(extra['multiple'].sum()),edge_saturations=int(extra['clipped'].sum()),
             adjust_ticks=max(extra['correction']),pulses=int(n))
