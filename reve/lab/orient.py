"""Passive handoff data and angle feedback at the voltage issue edge."""
from dataclasses import dataclass,replace
import ctypes as ct
from functools import lru_cache

import numpy as np

from ..controller import handoff
from . import forecast_check as fc,forecast as t,emf,couple as c,moving as s,openrotor as p
from . import wire
from .compile import build
from .records import check,OUT,EVIDENCE

CPP='reve/lab/orient.cpp'
INPUTS=[*fc.INPUTS,fc.__file__,CPP,'reve/controller/orient.h',handoff.__file__,__file__,
        EVIDENCE/'forecast_check.json',EVIDENCE/'capture-sources.json']
EPOCH=lambda b:(s.FIRST+50*b.warm)%(1<<32)


def library():
    return build('orient',[CPP],shared=True)


def connect(lib=None):
    path=lib or OUT/'bin/orient.so'
    f=ct.CDLL(str(path)).heading
    f.argtypes=t.connect(path).argtypes
    f.restype=ct.c_int
    return f


@dataclass(frozen=True)
class Guidance(t.Forecast):
    prepare:bool=False
    epoch:int=0
    angle:float=0.
    rate:float=0.
    accel:float=0.
    align:float=0.
    voltage:float=.5
    slope:float=.025

    def packet(self,b):
        return np.r_[super().packet(b),float(self.prepare),self.epoch,self.angle,self.rate,
                self.accel,self.align,self.voltage,self.slope]

    def start(self,b,proposal):
        check(proposal.valid,'not aligned')
        return replace(self,prepare=True,epoch=EPOCH(b),angle=proposal.angle,rate=proposal.turn,
                        accel=proposal.acceleration)


@lru_cache
def prior():
    return Guidance(**vars(list(fc.options().values())[-1]))


def open_record(tracker,x,receiver='local',window=12,fault='normal'):
    """Three separately measured voltages, plus *decoded* encoder frames."""
    b=x.b
    dev=x.d.plant
    check(window<b.warm-20,'short encoder history')
    ticks=np.arange(-window,0)
    q=b.warm+ticks
    g=s.definition(x.d.m,b.reader,*c.tr.config(c.CHOICE,b.reader))
    transfer=x.stream[:b.warm].copy()
    if fault=='frozen':transfer['data'][-48:]=transfer['data'][-49]
    readings=s.decode(tracker,g,transfer,back=.5+b.age-s.AGE)
    check(not readings[q,5].any(),'raw angle record')
    axis=s.axis(readings[q])
    rate=readings[q,3]
    trigger=p.rng(x.lot,x.index,'electronics',15142)
    ref=p.rng(x.lot,x.index,'noise',15142)
    hw=p.READS[receiver]
    gain=1.+trigger.uniform(-hw.gain,hw.gain,3)
    offset=trigger.uniform(-hw.offset,hw.offset,3)
    deviation=trigger.uniform(-hw.clock_us,hw.clock_us)*1.e-6
    if fault=='drift':deviation+=35.e-6
    motion=s.trajectory(b.case,b.angle,b.phase,b.initial)
    theta,omega=motion((q-b.age)*s.T-deviation)
    volt=dev.machine.coefficient(theta)*omega[:,None]*b.power
    line=volt-np.roll(volt,-1,axis=1)
    if fault=='reverse':line*=-1.
    if fault=='swap':line=-line[:,[2,1,0]]
    if fault=='missing':line[:,1]=0.
    if fault=='scale':line*=.92
    if fault=='held':line[:]=line[:1]
    if fault=='exchange':axis+=.34
    if fault=='polarity':rate=-rate
    if fault=='together':
        # An independent common encoder-origin error of pi electrical radians
        # and reversal of all voltage channels can cancel each other exactly.
        line*=-1.
        axis+=np.pi
    obs=p.digitize(line,hw,gain,offset,ref)
    noise=hw.noise+hw.range/2**hw.bits+hw.offset
    return handoff.Snapshot(ticks,obs,axis,rate,hw.range,b.voltage,max(.0001,noise),
                fault!='closed',fault!='residual')


def project(tracker,x,receiver='local',n=12,fault='normal',accel=True):
    snap=open_record(tracker,x,receiver,n,fault)
    return handoff.fit(snap,x.d.m,n,accel)


def measure(lib,x,method,guide,policy=None,cmd=None):
    b=x.b
    ctl=policy or fc.fs.POLICY
    end,w,a=emf.simulate(lib,x,guide,ctl,cmd)
    row=emf.scoring(x,a,method,ctl,end,w)
    fixed=dict.fromkeys(('early_pct','early_q_min','early_q_max','early_phase','initial_error',
                          'excess_deg','spread_deg','late_wrong'),'')
    if not end['fault']:
        q=w['torque']/(b.amp*x.d.m.K)
        theta=np.abs(p.delta(w['reported_position'],x.bypass[:,0]))/p.RAD
        fixed.update(early_pct=max(abs(q[:40]-1.))*100.,early_q_min=min(q[:40]),
            early_q_max=max(q[:40]),early_phase=max(theta[:40]),initial_error=theta[0],
            excess_deg=max(theta),spread_deg=p.rms(theta),late_wrong=int(np.any(q[40:]<0.)))
    return dict(**row,**fixed)
