"""Capture raw primary and physically separate current readings. No feedback to the controller."""
import ctypes as ct
from dataclasses import dataclass,replace
from pathlib import Path

import numpy as np

from . import short_select as pick,short as d,slots as s,terminal as t,wire,couple as c
from .records import ROOT,OUT,digest,check,EVIDENCE,receipt
from .compile import build

HEADER='reve/lab/sidecar.hpp'
INPUTS=[*pick.INPUTS,pick.__file__,HEADER,__file__,EVIDENCE/'allocation.json',
         'docs/rev-e/VETO-TEST.md',EVIDENCE/'disagreement-sources.json']
PLAN=next(p for p in pick.PLANS if p.name=='split_mid')
SLOT=c.s.T/3.


def library():
    src,hashes=d.generate(high=True,early=True)
    folder=OUT/'sidecar'
    folder.mkdir(exist_ok=True)
    def patch(name,changes):
        path=src.parent/name
        check(hashes[name]==digest(path),'inconsistent baseline')
        text=path.read_text()
        for before,after in changes:
            check(text.count(before)==1,'instrumentation change '+before)
            text=text.replace(before,after)
        (folder/name).write_text(text)
    patch('carrier.h',[])
    patch('terminal.hpp',[
        ('namespace terminal {','#include "../../lab/sidecar.hpp"\nnamespace terminal {'),
        ('if(filter.first>0.)filter.step(amps,after,width);',
         'if(filter.first>0.)filter.step(amps,after,width);\n'
         '                evidence::port.secondary.step(amps,after,width);')])
    patch('terminal.cpp',[])
    patch('slots.cpp',[('../../lab/prepared_driver.hpp','instrument.hpp')])
    body=(ROOT/d.BASE).read_text().replace('"short_case.h"','"../../lab/short_case.h"')
    for old,new in [('c.front.read(i,seq,adc,in,pole);',
       'c.front.read(i,seq,adc,in,pole);\n            evidence::port.take(i,seq,c.front.block[i%3][seq].adc);'),
       ('auto &u=state.sent;', 'auto &u=state.sent;\n'
        '            evidence::port.write(3*i+j,history.center,u.raw,history.turn);')]:
        check(body.count(old)==1,'observation port')
        body=body.replace(old,new)
    (folder/'instrument.hpp').write_text(body)
    binary,info=build('sidecar',[folder/'slots.cpp'],shared=True)
    return binary,dict(**info,source={name:digest(folder/name) for name in [*hashes,'instrument.hpp']})


@dataclass(frozen=True)
class Observation:
    nominal:object
    end:dict
    wave:dict
    pulses:dict
    inputs:np.ndarray
    planned:np.ndarray
    parameters:np.ndarray
    def length(self):
        return len(self.planned)


def alternative(lot,i,b,mode='separate'):
    r=c.p.rng(lot,i,'electronics',90181)
    maximum=c.DUTY[b.motor][2]
    if mode=='identical':
        return np.array([b.lead_us,b.filter_us,b.amplifier_us,maximum,0.,*b.gain,*b.bias])
    if mode=='separate':
        return np.array([r.uniform(.85,1.15),r.uniform(1.05,1.35),r.uniform(.10,.23),
             maximum,.68,*r.uniform(-.006,.006,3),*r.uniform(-.0015,.0015,3)*maximum])
    if mode=='aged':
        base=alternative(lot,i,b)
        base[:3]=[.75,1.6,.32]
        base[5:8]*=3.;base[8:]*=2.
        return base
    raise ValueError('sensor path')


class Instrument:
    def __init__(self,binary=None,sensor=None):
        path=binary or OUT/'bin/sidecar.so'
        host=ct.CDLL(str(path))
        self.start=host.tap_reads
        self.start.restype=ct.c_int
        self.start.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_uint,ct.c_void_p,ct.c_uint64]
        self.stop=host.tapped
        self.stop.argtypes=[];self.stop.restype=ct.c_uint
        self.sensor=sensor or wire.connect()
        self.loop=d.connect(path)(PLAN)
        self.slow=s.rc.code_to_set('rapid1')
        self.fast=s.fit.methods()[PLAN.mode]
        self.guide=t.oc.guided()

    def run(self,x,h,mode='separate',cmd=None,at=None):
        n=x.b.n
        setup=alternative(x.lot,x.index,x.b,mode)
        a=np.full((n*3,25,6),-5000,dtype=np.int32)
        q=np.full((n*3,3),np.nan)
        check(setup.shape==(11,) and setup.dtype==np.float64 and self.start(a.ctypes.data,
               q.ctypes.data,n,setup.ctypes.data,x.seed^3982158460441),'nested instrumentation')
        z,w,v=s.run(self.loop,x,h,t.capture(x.lot,x.index),self.fast,self.slow,
                         guide=self.guide,cmd=cmd,begin=at,samples=PLAN.n)
        length=self.stop()
        check(length==n*3 if not z['fault'] else (length<=n*3 and int(z['at'])==length//3),
              'wrong pulse count')
        check(np.isfinite(q[:length]).all() and (a[:length]>=-2048).all(),'capture short')
        return Observation(x,z,w,v,a[:length],q[:length],setup)
