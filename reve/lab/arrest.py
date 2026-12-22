"""Replay aligned raw shaft and compression samples, then remove all gate drive."""
from dataclasses import dataclass,replace,astuple
import ctypes as ct
import json
import numpy as np
from . import land_trials as t
from .land_trials import l,check,DT,EVIDENCE,cc,receipt
from .landing import ROOT,OUT,F64,p,sc
from .compile import build
from .records import digest

TAP=('shaft_word','end_q','end_u')
TAIL=('y z up down stroke force reaction load energy drag external foot_loss body_loss spring tip '
      'rotor_J heat winding store discrete electric slip mechanical current tail high applied '
      'anchor pad_power friction').split()
INPUTS=[*t.INPUTS,t.__file__,t.FIRST,t.NEXT,EVIDENCE/'land_challenge.json',
        'docs/rev-e/ARREST-TEST.md','reve/controller/tandem.h','reve/lab/tandem.c',
        'reve/lab/passive.cpp','reve/lab/switched.hpp','reve/lab/heave.hpp',__file__]


def tap():
    source,base=sc.d.generate(high=True,early=True)
    # Preserve every computation except for one copy at the actual receipt
    # and two winding coordinates after each full interval.
    generated={}
    def edit(name,rep):
        text=(ROOT/'reve/lab'/name).read_text()
        for old,new in rep:
            check(text.count(old)==1,'tap change '+name)
            text=text.replace(old,new)
        path=source.parent/name
        path.write_text(text)
        generated[name]=digest(path)
    edit('rotary.hpp',[
        ('int enabled=0;', 'int enabled=0;mutable unsigned shaft=0;'),
        ('value|=e_odd16','shaft=value;value|=e_odd16')])
    edit('leg_axis.hpp',[
        ('"landing.hpp"','"../../lab/landing.hpp"'),
        ('"../controller/stance.h"','"../../controller/stance.h"'),
        ('magnetic,incident;','magnetic,incident,shaft_word,q,u;'),
        ('data.balance};','data.balance,double(electric.shaft),'
         'electric.system->core.bridge.winding.state.real(),'
         'electric.system->core.bridge.winding.state.imag()};')])
    simple=source.parent/'arrest.cpp'
    simple.write_text(source.read_text()+'\n#include "leg_axis.hpp"\n#include "../../lab/heave.hpp"\n')
    lib,meta=build('arrest',[simple],shared=True)
    return lib,dict(**meta,generated=base,augmented=generated,program=digest(simple))


def connect():
    lib=OUT/'bin/arrest.so'
    drive=l.connect(lib)
    stop=ct.CDLL(str(lib)).heave_run
    i=ct.c_int
    stop.argtypes=[F64,i]*4+[i,i,F64,i,p.I32]
    stop.restype=i
    voter=ct.CDLL(str(OUT/'bin/tandem.so')).et_match
    voter.argtypes=[i,ct.c_void_p,ct.c_uint,ct.c_void_p]
    voter.restype=ct.c_uint
    return drive,stop,voter,sc.wire.connect()


def library():
    _,a=tap()
    _,b=build('tandem',['reve/lab/tandem.c'],c=True,shared=True)
    _,s=sc.wire.library()
    return connect(),dict(tap=a,voter=b,sensor=s)


def bench(encoder,lot,i,motor,gear,speed,case='base',scatter=False):
    chosen=json.loads(t.FIRST.read_text())['results']['winners'][motor][str(gear)]
    law=l.Loop(rate=t.LAWS[chosen][0],damping=t.LAWS[chosen][1])
    return l.bench(encoder,lot,i,motor,gear,speed,law,case,scatter)


@dataclass
class Episode:
    pack:tuple
    event:int
    reason:int
    energy:np.ndarray
    wave:dict
    rotor:np.ndarray
    active:np.ndarray
    @property
    def n(self):return len(self.wave['body'])
    @property
    def end(self):return l.REASONS[self.event]


def simulate(fn,pack):
    x,stage,r,s=pack
    check(x.d.accepted,'needs a valid start')
    data=p.setup(x,stage,l.N)
    rng=l.cohort.rng(x.lot,x.index,'noise',71006)
    noise=rng.normal(0.,8.e-6,l.N//10)
    rig=np.array(astuple(r),float)
    cfg=np.array(astuple(s),float)
    events=(ct.c_int*2)()
    result=np.zeros(2)
    fields=l.COLS+list(TAP)
    waves=np.zeros((l.N,len(fields)))
    n=fn(ct.byref(data),rig,len(rig),cfg,len(cfg),noise,l.N,waves,len(fields),events,result)
    check(n>=0 and (n==l.N or events[0]!=0) and np.isfinite(waves[:n]).all(),
          ('tap',n,x.index,tuple(events)))
    wave=dict(zip(fields,waves[:n].T,strict=True))
    setting,guide,plant,tune,rotor,noise=data.owners[1]
    field=.75*(wave['end_q']**2*setting[1]+wave['end_u']**2*setting[2])
    check(np.allclose(field,np.cumsum(wave['magnetic'])*DT,atol=1.e-8,rtol=0.),'end flux')
    return Episode(pack,events[0],events[1],result,wave,rotor,setting)


def packets(ep,hold=-1,mask=False,bend=0.,lag=8):
    x,stage,r,s=ep.pack
    ticks=np.arange(0,ep.n,10)
    records=np.empty((len(ticks),6),'i4')
    records[:,0]=ticks//10
    records[:,1]=1
    records[:,2]=ep.wave['shaft_word'][np.maximum(0,ticks-lag)]
    if hold>=0:records[ticks>=hold,2]=records[np.argmax(ticks>=hold)-1,2]
    records[:,3]=s.reported
    records[:,4]=525
    # Counterexample to a rigid calibration. An elastic contribution to
    # the auxiliary channel under motor load. The plant stays unchanged.
    load=ep.wave['push'][np.maximum(0,ticks-10)]
    records[:,5]=np.rint(ep.wave['measured'][ticks]*1.e6+bend*load)
    if mask:records[:,1]=0
    return records


def observe(fn,ep,records,invert=1):
    x,stage,r,s=ep.pack
    # Independent of actual lever length and sensor sign.
    scale=round(-invert*x.d.m.encoder_sign*.14/stage.gear*2.*np.pi/16384.*1.e6*4096.)
    check(records.flags.c_contiguous and records.dtype==np.int32 and records.shape[1]==6,'inputs')
    result=np.empty((len(records),4),'i4')
    final=fn(scale,records.ctypes.data,len(records),result.ctypes.data)
    bad=np.flatnonzero(result[:,0])
    check((not final and not len(bad)) or (final and np.all(result[bad[0]:,0]==final)),
           'veto latch')
    return int(bad[0])*10 if len(bad) else -1,int(final),result


@dataclass(frozen=True)
class Stop:
    wait:int=40
    gap:float=0.
    stiffness:float=12000.
    damping:float=440.
    cap:float=.000470
    esr:float=.010
    diode:float=.9
    resistance:float=.005
    slices:int=200
    substeps:int=1


def withdraw(fn,ep,cut,d):
    x,stage,r,s=ep.pack
    w=ep.wave
    check(0<cut<=ep.n and cut<l.N,'passive handoff')
    seed=np.r_[[w[k][cut-1] for k in ('body','foot','body_rate','foot_rate','end_q','end_u','voltage')],
               ep.active[:3]]
    output=np.empty((l.N-cut,len(TAIL)))
    stop=ct.c_int(-1)
    args=[]
    for a in (ep.rotor,np.array(astuple(r),float),np.array(astuple(d),float),seed):
        args.extend((a,len(a)))
    n=fn(*args,cut,l.N-cut,output,len(TAIL),ct.byref(stop))
    check(0<n<=l.N-cut and np.isfinite(output[:n]).all() and
          (n==l.N-cut or stop.value>0),('coupled descent',x.index,cut,n,stop.value))
    wave=dict(zip(TAIL,output[:n].T,strict=True))
    y=w['energy'][cut-1]
    check(np.max(abs(wave['energy']-y-wave['external']+wave['drag']+wave['foot_loss']+
          wave['spring']-wave['rotor_J']-wave['slip']))<1.e-7,'mechanical handoff')
    return stop.value,wave


def tryout():
    (drive,stop,voter,enc),_=library()
    for m,g in t.PAIRS:
        ep=simulate(drive,bench(enc,'challenge',9580,m,g,1.2,'stuck'))
        j,status,_=observe(voter,ep,packets(ep))
        print(m,g,ep.end,ep.n,j,status,end=' ',flush=True)
        for d in [Stop(stiffness=0.,damping=0.),Stop(stiffness=0.),Stop(),Stop(wait=200),Stop(wait=600)]:
            e,w=withdraw(stop,ep,j+1,d)
            print(e,round(max(w['stroke'])*1000.,1),round(max(w['force'])),round(max(w['high']),2),end=' | ')
        print()


if __name__=='__main__':tryout()
