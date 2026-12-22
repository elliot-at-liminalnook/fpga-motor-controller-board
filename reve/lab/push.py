"""Dynamometer with the compiled winding controller, separate motion and a measured supply."""
from dataclasses import dataclass,replace
import ctypes as ct
import numpy as np
from . import joint as j
from .joint import d,c,sc,cc,b,check,cohort,EVIDENCE,receipt
from .records import ROOT,digest,OUT

HEAD='push_axis.hpp'
INPUTS=[*j.INPUTS,j.__file__,__file__,'reve/lab/'+HEAD,'docs/rev-e/PUSH-TEST.md',
        'revc/winding_cycle.py','revc/evidence/winding-matched.csv']
DT=c.s.T
RATE=20000
COLS='last_q last_u ia ib ic tail_q tail_u magnetic'.split()
I32=ct.POINTER(ct.c_int)
FIELD=27
READ=8
PERIOD=1./60000.


@dataclass(frozen=True)
class Load:
    motor:str='H'
    stage:str='S'
    gear:int=8
    velocity:float=12.
    ceiling:float=60.
    call:float=60.
    plateau:float=.20
    bus:float=42.
    factor_L:float=1.
    factor_R:float=1.
    factor_K:float=1.
    contact:float=.005
    slew:float=0.           # A/ms. Zero means no slew limit.
    shape:int=1              # 1 magnetic voltage only. 7 also shapes torque.
    measured:float=1.        # controller-side multiplier of nominal L
    clean:bool=True
    lag_us:float=1.
    bits:int=12              # sample count, not ADC width
    span:float=80.
    shift:float=0.
    time_scale:float=1.
    sag:float=0.
    response:float=3150.
    clock:float=0.           # Offset of analog samples, in us
    fast:float=.035
    early:float=.03
    hold:float=.03
    down:float=.03
    end:float=.025


def connect(prog=None):
    p=ct.CDLL(str(prog or OUT/'bin/loaded.so')).loaded_run
    i=ct.c_int
    p.argtypes=[ct.POINTER(d.Buffers),i,b.F64,i,b.F64,i,b.F64,i,I32]
    p.restype=i
    return p


def library():
    lib,hardware=d.library(HEAD,'loaded')
    encoder,sensor=sc.wire.library()
    return connect(lib),sc.wire.connect(encoder),dict(pulse=hardware,encoder=sensor)


def configuration(encoder,lot,index,z):
    check(z.motor in ('H','D50','D63','M83') and 0.<z.bus<=54. and 1<=z.gear<=16,
          'load setup')
    setting=j.Setting('H',z.motor,condition='preloaded',transmission='geared',
                      contact=z.contact,shift=z.shift)
    x=j.arrange(encoder,lot,index,setting,z.clean)
    plant=replace(x.b,supply=z.bus,Rgain=z.factor_R,Lgain=z.factor_L,power=z.factor_K,
                  lead_us=z.lag_us,limit=z.ceiling,span=z.span,contact_R=z.contact,
                  # Preserve sensor nonidealities in the sinusoidal reference.
                  initial=x.b.initial)
    return replace(x,b=plant)


def setup(x,z,n):
    data=d.package(x,z.stage,n)
    settings,guide,plant,tuning,rotor,noise=data.owners[1]
    s=x.b
    w=c.learn.winding(s.motor)
    check(s.voltage==z.bus and settings[FIELD]==7. and abs(settings[0]-w.R*z.factor_R-z.contact)<1.e-10
          and abs(settings[20]-w.R-z.contact)<1.e-12 and abs(settings[21]-min(w.Lq,w.Ld))<1.e-12
          and z.shape in (1,7) and s.limit==z.ceiling and z.bits in (8,12,16,20,25)
          and z.measured>0. and 500.<=z.response<=4000.,'settings order or range')
    settings[FIELD]=z.shape
    settings[21]*=z.measured
    s0=sc.s.rc.code_to_set('rapid1')
    law=sc.s.fit.methods()[sc.PLAN.mode]
    tuning[:]=sc.s.packet(s,replace(law,hz=z.response),s0,z.bits)
    for i,L in enumerate((w.Lq,w.Ld),2):
        expected=tuning[4]/np.expm1((w.R+z.contact)*PERIOD/L)
        check(abs(expected-tuning[i])<1.e-9,'proportional gain')
        tuning[i]=tuning[4]/np.expm1((w.R+z.contact)*PERIOD/(L*z.measured))
    # Offset of actual current conditioning. The ADC aperture in the
    # implementation stays put. No truth about changed timing is sent.
    settings[READ]+=z.clock*1.e-6
    if z.time_scale!=1.:
        check(z.time_scale>0.,'resolution')
        plant[7]*=z.time_scale
    return data


def command(z):
    parts=[('accelerate',z.fast,0.),('small',z.early,.050),('hold',z.hold,30.),
            ('push',z.plateau,z.call),('brake',z.down,-30.),('release',z.end,.050)]
    sections={};requests=[];n=0
    start=0.
    for name,time,target in parts:
        k=round(time*RATE)
        check(k>=20 and abs(k*DT-time)<1.e-10,'time lattice')
        sections[name]=(n,n+k)
        if z.slew>0.:
            increment=np.arange(1,k+1)*z.slew*(DT*1000.)
            ramp=start+np.clip(target-start,-increment,increment)
            check(abs(ramp[-1]-target)<1.e-8,'insufficient duration')
            requests.append(ramp)
        else:requests.append(np.full(k,target))
        n+=k;start=target
    t=np.arange(n)*DT
    k=sections['accelerate'][1]
    w=z.gear*z.velocity
    # A half-cosine increase of speed with zero initial and final acceleration.
    phi=np.pi*np.minimum(1.,t/z.fast)
    theta=w*.5*(t-z.fast/np.pi*np.sin(phi)+np.maximum(t-z.fast,0.))
    velocity=w*.5*(1.-np.cos(phi))
    acc=w*.5*(np.pi/z.fast)*np.sin(phi)
    acc[k:]=0.
    requested=np.concatenate(requests)
    supply=np.full(n,z.bus)
    start,stop=sections['push']
    if z.sag:supply[start:stop]-=z.sag
    read=np.roll(supply,1)
    traj=np.column_stack((theta,velocity,acc,requested,supply,read))
    return sections,traj


def evaluate(fn,x,z,inputs):
    n=len(inputs)
    check(inputs.shape==(n,6) and np.isfinite(inputs).all(),'dynamometer input')
    data=setup(x,z,n)
    block=np.full((n,len(c.TRACE)),np.nan)
    aux=np.full((n,len(COLS)),np.nan)
    fail=ct.c_int(-9)
    k=fn(ct.byref(data),n,inputs,6,block,block.shape[1],aux,len(COLS),ct.byref(fail))
    check(0<=k<=n and ((k<n)==bool(fail.value)) and np.isfinite(block[:k]).all()
          and np.isfinite(aux[:k]).all(),('motion',z,k,fail.value))
    sheet=dict(zip(c.TRACE,block[:k].T,strict=True))
    sheet.update(zip(COLS,aux[:k].T,strict=True))
    if k:
        check(abs(sheet['balance']).max()<1.e-9,'winding conservation')
        check(np.max(abs(sheet['ia']+sheet['ib']+sheet['ic']))<1.e-8,'star')
        check(np.max(np.abs(sheet['dissipated_W']-data.owners[1][0][0]*sheet['rms_sum']))<1.e-7,
              'series resistance')
        check(abs(np.sum(sheet['field_W'])*DT-sheet['magnetic'][-1])<1.e-8,'storage')
    return fail.value,sheet


def trial():
    fn,enc,meta=library()
    print(meta['pulse']['compiler'],flush=True)
    with j.extended():
        for profile in (Load(),Load(factor_L=.55),Load(motor='M83',clean=False),
                         Load(factor_L=.55,measured=.55),Load(motor='D50',clean=False),
                         Load(shape=7),Load(slew=10.,shape=7,call=50.)):
            x=configuration(enc,'development',9200,profile)
            parts,inputs=command(profile)
            fault,v=evaluate(fn,x,profile,inputs)
            print(profile.motor,profile.factor_L,profile.shape,profile.measured,
                 x.d.accepted,len(v['q']),fault,max(v['peak'],default=0.),
                 [(name,round(float(np.mean(v['q'][i+30:k])),4)) for name,(i,k) in parts.items()
                     if k<=len(v['q'])],flush=True)


if __name__=='__main__':trial()
