"""Reuse the carrier simulator with plant velocity supplied by the mechanical equations."""
import ctypes as ct
from dataclasses import replace
import numpy as np

from . import sidecar as sc,balance as b
from .records import check,digest,OUT
from .compile import build

c=sc.c
T=c.s.T
VECTOR=ct.POINTER(ct.c_double)
BODY=['settings','guide','applied','law','motor','noise']
INPUTS=[*sc.d.INPUTS,sc.d.__file__,sc.__file__,sc.pick.__file__,*sc.pick.INPUTS,
        'reve/lab/rotary.hpp',__file__]
WHEEL=[*INPUTS,*b.INPUTS,b.__file__,'reve/lab/wheel_axis.hpp']
PROBE=['n','error','peak','shaft','supply','winding','fault']


class Buffers(ct.Structure):
    _fields_=[(key,VECTOR) for key in BODY]+[('tracker',ct.POINTER(c.s.CTrack)),
              ('seed',ct.c_uint64),('sizes',ct.c_int*6)]


def library(header='wheel_axis.hpp',name='wheel_bridge'):
    source,info=sc.d.generate(high=True,early=True)
    full=source.parent/(name+'.cpp')
    full.write_text(source.read_text()+'\n#include "../../lab/'+header+'"\n')
    path,meta=build(name,[full],shared=True)
    return path,dict(**meta,generated=info,compiled=digest(full))


def wheel(lib=None):
    task=ct.CDLL(str(lib or OUT/'bin/wheel_bridge.so')).drive_balance
    task.argtypes=b.ARGS+[ct.POINTER(Buffers),b.F64]
    task.restype=ct.c_int
    return task


def waveform(x,n):
    """Age at application matches moving.observations, including the reader's clock."""
    sensor=x.d.plant.sensor
    n+=x.b.warm
    clock=c.p.rng(x.lot,x.index,'link',15400)
    periods=c.p.rng(x.lot,x.index,'electronics',8301)
    noise=c.p.rng(x.lot,x.index,'noise',15400)
    average=1./3+(8.e-6+sensor.age)/T
    t=np.arange(n)*T
    when=t-T*average+clock.uniform(-1.,1.,n)*sensor.time_uncertainty
    lattice=sensor.interval*(1.+periods.uniform(-.01,.01))
    phase=clock.uniform(0.,lattice)
    when=np.floor((when+phase)/lattice)*lattice-phase
    change=(t-when)/T-average
    check(np.all(np.diff(when)>0.) and (when<t).all(),'invalid capture intervals')
    return average,np.column_stack((noise.normal(0.,sensor.sigma,n),change))


def package(x,stage,n,scale=1.):
    r=x.b
    m=x.d.plant.machine
    a=x.d.plant.sensor
    check(r.warm==200 and a.kind=='core' and m.pitch==0. and r.stress=='plain' and
          r.sensor=='none' and len(m.wave)==5 and len(a.bias)==4,'rotary profile')
    policy=sc.t.oc.os.fs.POLICY
    check(not policy.ideal and policy.slots==3 and sc.PLAN.kind==0 and sc.PLAN.n==12,
          'causal current law')
    tracker=c.s.definition(x.d.m,r.reader,*(policy.choice or c.tr.config(c.CHOICE,r.reader)))
    check(tracker.transport==8,'time base')
    slow=sc.s.rc.code_to_set('rapid1')
    guide=slow.guide(sc.t.oc.guided()).packet(r)
    applied=sc.t.settings(sc.t.power(stage,x.lot,x.index),sc.t.Method(4,shape=1),
                          sc.t.capture(x.lot,x.index),r.voltage)
    law=sc.s.packet(r,sc.s.fit.methods()[sc.PLAN.mode],slow,sc.PLAN.n)
    delay,noise=waveform(x,n)
    motor=np.r_[r.initial,m.pairs*m.order,m.K,m.zero,np.asarray(m.wave).ravel(),
                a.zero,a.sign,np.asarray(a.bias).ravel(),delay,16384.,r.power,scale]
    arrays=[np.ascontiguousarray(v,dtype='f8') for v in (c.args(x,policy),guide,applied,law,motor,noise)]
    check(all(np.isfinite(v).all() for v in arrays),'invalid plant')
    entries=(v.ctypes.data_as(VECTOR) for v in arrays)
    data=Buffers(*entries,ct.pointer(tracker),x.seed,tuple(map(len,arrays)))
    data.owners=(tracker,arrays)
    return data


def setup(encoder,lot,index,case):
    nominal=c.learn.winding('BW')
    rng=c.p.rng(lot,index,'electronics',35002)
    spec=c.Spec(motor='BW',case='rest',reader='core',n=20,initial=rng.uniform(0.,2.*np.pi),
        Rgain=(case.ohms-.005)/nominal.R,Lgain=case.L/nominal.Lq,supply=case.supply,
        gain=tuple(rng.uniform(-.003,.003,3)),bias=tuple(rng.uniform(-.0004,.0004,3)))
    return c.prepare(encoder,lot,index,spec)


def run(fn,x,case,ctrl,noise,stage='I',scale=1.):
    check(abs(case.supply-x.b.voltage)<1.e-8,'voltage')
    data=package(x,stage,b.COUNT*10,scale)
    totals=np.zeros(len(PROBE))
    m=replace(case,subdiv=10,K=x.d.plant.machine.K*x.b.power)
    q=b.execute(fn,m,ctrl,noise,(ct.byref(data),totals))
    check(np.isfinite(totals).all() and totals[0]<=len(q['x'])*10,'wheel readout')
    return q,dict(zip(PROBE,totals,strict=True))


def exercise():
    enc,_=sc.wire.library()
    binary,info=library()
    print(info,flush=True)
    k=7900
    m=b.Scenario()
    x=setup(sc.wire.connect(enc),'development',k,m)
    q,z=run(wheel(binary),x,m,b.Control(),b.noise('development',k))
    print(z)
    print(b.score(m,q,{}))


if __name__=='__main__':exercise()
