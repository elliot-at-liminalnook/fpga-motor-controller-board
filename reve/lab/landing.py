"""Couple the commercial motor trial to a two-mass foot and floating body."""
from dataclasses import dataclass,replace,astuple
import ctypes as ct
import numpy as np
from . import push as p
from .push import j,d,check,sc,c,cc,cohort,DT,receipt,EVIDENCE
from .records import OUT,ROOT
from .balance import F64

INPUTS=[*p.INPUTS,p.__file__,__file__,'reve/lab/landing.hpp','reve/lab/leg_axis.hpp',
       'reve/controller/stance.h','docs/rev-e/LAND-TEST.md','reve/reference/landing.tsv',
       EVIDENCE/'landing-sources.json']
COLS=('body foot compression body_rate foot_rate rotor_rate reaction ground contact peak_load '
      'peak_body measured rate alarm requested issued torque push current peak limit voltage '
      'link copper square shaft offset mechanical energy work drag heat external magnetic incident').split()
REASONS=['ok','samples','drive','travel','current','power','invalid','calibration']
ROTORS={'D50':55.e-6,'D63':140.e-6,'M83':320.e-6}
GEARS=(6,8,12,16)
N=8000
G=9.80665


def connect(so=None):
    f=ct.CDLL(str(so or OUT/'bin/leg.so')).leg_landing
    i=ct.c_int
    f.argtypes=[ct.POINTER(d.Buffers),F64,i,F64,i,F64,i,F64,i,p.I32,F64]
    f.restype=i
    return f


def library():
    so,power=d.library('leg_axis.hpp','leg')
    lib,wire=sc.wire.library()
    return connect(so),sc.wire.connect(lib),dict(drive=power,encoder=wire)


@dataclass(frozen=True)
class Body:
    mass:float=8.
    foot:float=.35
    rotor:float=.00032
    gear:float=8.
    reach:float=.14
    ground:float=60000.
    compression:float=45.
    drag:float=8.
    clearance:float=.006
    speed:float=1.20
    poke:float=0.
    begins:float=175.
    ends:float=220.
    parts:int=1


@dataclass(frozen=True)
class Loop:
    mass:float=8.
    gain:float=4.74
    rate:float=50.
    damping:float=.75
    ceiling:float=60.
    hold:float=30.
    threshold:float=.00020
    target:float=.025
    duration:int=400
    delay:int=10
    resolution:float=.000020
    offset:float=0.
    scale:float=1.
    reported:int=500
    output:int=2
    missing:int=-1
    power:int=-1
    frozen:int=-1
    sag_time:int=-1
    sag:float=0.
    bus:float=42.


def bench(encoder,lot,index,name,ratio,speed,control=Loop(),case='base',scatter=False):
    gear=Body(rotor=ROTORS[name],gear=ratio,speed=speed)
    law=replace(control,gain=c.learn.winding(name).K*ratio/gear.reach)
    stage=p.Load(motor=name,stage='S',clean=False,gear=ratio,span=100.)
    if scatter:
        g=cohort.rng(lot,index,'mechanics',71001)
        gear=replace(gear,reach=g.uniform(.137,.143),ground=np.exp(g.uniform(np.log(25000.),np.log(125000.))),
                foot=g.uniform(.25,.45),drag=g.uniform(4.,14.),compression=g.uniform(20.,85.),
                rotor=gear.rotor*g.uniform(.8,1.2),clearance=g.uniform(.004,.009))
        a=cohort.rng(lot,index,'electronics',71002)
        law=replace(law,offset=a.uniform(-.00005,.00005),scale=a.uniform(.995,1.005))
        stage=replace(stage,factor_R=a.uniform(.94,1.22),factor_L=a.uniform(.75,1.05))
    mechanisms={
        'soft':dict(ground=20000.),'hard':dict(ground=160000.),
        'heavy':dict(rotor=gear.rotor*2.),'light':dict(rotor=gear.rotor*.5),
        'extra':dict(poke=25.),'rough':dict(drag=25.,compression=100.),
        'step':dict(clearance=.001),'fine':dict(parts=4),'finest':dict(parts=12),
        'large':dict(mass=10.)}
    changes={'fresh':dict(delay=2,reported=100),'reported':dict(delay=40,reported=2000),
          'lying':dict(delay=40),'stuck':dict(frozen=300),'missing':dict(missing=1400),
          'loss':dict(power=1400),'sag':dict(sag_time=200,sag=12.),
          'five':dict(output=100),'ten':dict(output=200),'twenty':dict(output=400),
          'zero':dict(offset=.00045),'inverted':dict(scale=-1.),'resolution':dict(resolution=.00030)}
    if case in mechanisms:gear=replace(gear,**mechanisms[case])
    elif case in changes:law=replace(law,**changes[case])
    elif case=='hot':stage=replace(stage,factor_K=.9,factor_R=1.3,factor_L=.55)
    else:check(case=='base','landing test')
    x=p.configuration(encoder,lot,index,stage)
    return x,stage,gear,law


def simulate(fn,x,stage,gear,law):
    data=p.setup(x,stage,N)
    rng=cohort.rng(x.lot,x.index,'noise',71006)
    noise=rng.normal(0.,8.e-6,N//10)
    rig=np.array(astuple(gear),float)
    cfg=np.array(astuple(law),float)
    events=(ct.c_int*2)()
    result=np.zeros(2)
    waves=np.zeros((N,len(COLS)))
    n=fn(ct.byref(data),rig,len(rig),cfg,len(cfg),noise,N,waves,len(COLS),events,result)
    check(n>=0 and ((n==N)==(events[0]==0) or n==N and events[0] in (3,4))
          and np.isfinite(waves[:n]).all(),('leg',n,x.index,tuple(events)))
    return events[0],events[1],result,dict(zip(COLS,waves[:n].T,strict=True))


def report(tag,x,stage,gear,law,v):
    reason,code,energy,w=v
    n=len(w['body'])
    header=dict(**tag,status=REASONS[reason],code=code,n=n)
    if not n:
        return dict(header,bad=1,good=0,impact=0)
    def first(cond):
        ids=np.flatnonzero(cond)
        return int(ids[0]) if len(ids) else -1
    def peak(k):return np.max(abs(w[k]))
    contact=first(w['peak_load']>0.)
    alarm=first(w['alarm'])
    start=first(w['issued']>.001)
    worst=int(np.argmax(w['peak_load']))
    bound=4.*(8.+.35)*G
    stop=n-800
    finish=slice(max(0,stop),n)
    land=w['compression'][finish]
    premature=alarm>=0 and (alarm<=contact or contact<0)
    failure=reason!=0 or premature
    rest=(stop>=0 and np.all(w['foot'][finish]>0.) and np.max(abs(w['body_rate'][finish]))<.03 and
          np.min(land)>=.020 and np.max(land)<=.030 and np.all(w['issued'][finish]<=30.))
    complete=bool(rest and alarm>=0 and start>=0 and not failure)
    coupling=np.sum(w['offset'])
    est=np.sum(w['link']-w['copper']-w['magnetic'])*DT+coupling
    gap=(energy[0]-energy[1]-w['external'][-1]+w['drag'][-1]+w['heat'][-1]-est)
    check(peak('mechanical')<1.e-7 and peak('incident')<1.e-9 and abs(gap)<1.e-7,'coupled energy')
    v=t_rms(w['body_rate'][finish])
    return dict(**header,bad=int(failure),good=int(complete),impact=int(w['peak_load'][worst]>bound),
        alarm=alarm,touch=contact,effort=start,early=int(premature),peak_frame=worst,
        ground=w['peak_load'][worst],reaction=max(w['peak_body']),rebound=min(w['body_rate']),
        foot_mm=np.max(w['foot'])*1000.,
        below_mm=np.min(w['foot'][contact:])*1000. if contact>=0 else 0.,
        y_mm=np.max(w['body'])*1000.,stroke_mm=np.max(w['compression'])*1000.,
        compression_mm=w['compression'][-1]*1000.,extension_mm=1000.*np.min(w['compression']),
        terminal_mm_s=v*1000.,end_max_mm_s=1000.*np.max(abs(w['body_rate'][finish])),
        in_contact=int(np.all(w['foot'][finish]>0.)),resting=int(rest),
        feedback_A=peak('current'),requested_A=peak('requested'),end_A=max(w['issued'][finish]),
        end_low_mm=min(land)*1000.,end_high_mm=max(land)*1000.,
        peak_A=peak('peak'),peak_rad_s=peak('rotor_rate'),turn=peak('rotor_rate')/gear.gear,
        clipped=int(np.sum(w['limit'])),bound=int(np.sum(w['issued']>=59.99)),
        hold_bound=int(np.sum(w['issued'][finish]>=29.99)),
        copper_J=np.sum(w['square'])*DT*c.learn.winding(x.b.motor).R*x.b.Rgain,
        source_J=DT*np.sum(w['link']),source_peak_W=max(w['link']),
        returned_J=DT*np.sum(np.maximum(-w['link'],0.)),return_peak_W=min(0.,min(w['link'])),
        electric_J=peak('incident'),mechanical_J=peak('mechanical'),bridge_J=coupling,
        bridge_abs_J=np.sum(abs(w['offset'])),total_J=gap,
        reflected=gear.rotor*(gear.gear/gear.reach)**2,force_per_A=law.gain,
        body_kg=gear.mass,foot_kg=gear.foot,floor_N_m=gear.ground,damper=gear.compression,
        lever=gear.reach,inertia=gear.rotor,entry=gear.clearance,coefficient=x.d.plant.machine.K*stage.factor_K,
        ratio_check=gear.gear,noise=law.offset)


def t_rms(x):return float(np.sqrt(np.mean(x*x)))


def exercise():
    f=connect()
    for i,(name,ratio) in enumerate([('D50',8),('D50',16),('D63',8),('M83',8),('M83',16)]):
        profile=bench(sc.wire.connect(),'development',9500+i,name,ratio,1.2)
        out=simulate(f,*profile)
        r=report({},*profile,out)
        print(name,ratio,*[round(r.get(k,0),4) if k!='status' else r[k] for k in
           'status n bad good alarm touch effort ground reaction stroke_mm end_max_mm_s peak_A bridge_J'.split()])


if __name__=='__main__':exercise()
