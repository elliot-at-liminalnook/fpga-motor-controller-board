"""Drive the historical torque stand from an E controller and a different winding model."""
from contextlib import contextmanager
from dataclasses import dataclass,replace
from unittest.mock import patch
import ctypes as ct
import numpy as np

from revc import ranges,dyno
from . import rotary as d,cohort,coast_compare as cc
from .rotary import c,sc,b,check
from .records import EVIDENCE,receipt,ROOT

HEAD='joint_axis.hpp'
INPUTS=[*d.INPUTS,__file__,*['revc/plant/'+k+'.hpp' for k in
       ('effort','link','servo','loadcell','torque_guard','trim','dynamometer')],
       'reve/lab/'+HEAD,'reve/lab/joint_reference.hpp','reve/controller/effort.h','docs/rev-e/JOINT-TEST.md',
       'revc/dyno.py','revc/ranges.py','revc/stage.py','revc/evidence/dyno-arm.csv',
       'revc/evidence/dyno-fpga.csv','reve/reference/contract.json',EVIDENCE/'rotary.json']
FAULTS=('ok','invert','half','missing','common','joint','rotor','withdraw','link')
SIGNALS=('target sent constrained delivered feedback estimated age angle output '
         'average peak indicated normal force amplitude volts thermal shaft '
         'input link reaction top stretch rotor load speed velocity balance update discrepancy '
         'clipped reason drive watch traction authorized clamp lag delay alive actual rotor_work electrical').split()
SYN={'P':(24.,5.,8.,1.),'arm':(36.,30.,40.,5.),'H':(48.,60.,80.,15.)}
SENSOR={'P':(1.,3000.),'arm':(15.,300.),'H':(50.,100.)}
RATE=20000
N=3200
EVENT=2000
T=1./RATE
TAU=2.*np.pi
SCORE=1600


@contextmanager
def extended():
    """Confine the three reference fixture profiles to a single lab process."""
    get=c.learn.winding
    def historical(key):
        if key not in SYN:return get(key)
        spec=ranges.PROF[key]
        return c.learn.catalog.Winding(key,'three','C fixture',spec['R'],spec['L'],spec['L'],
                                      spec['kt'],7,None)
    with patch.object(c.learn,'winding',historical),patch.dict(c.DUTY,SYN):
        yield


@dataclass(frozen=True)
class Profile:
    name:str
    law:int=2
    kp:float=.05
    ki:float=.015707963
    travel:float=0.
    edge:float=0.
    us:float=0.
    inverse:float=0.
    gate:float=.001

    def pack(self,s):
        return [self.gate*s.bias_scale,self.kp,self.ki,self.travel,self.edge,self.us*1.e-6,
                self.inverse/(TAU*175.)**2]


LEGACY=Profile('legacy',0)
FOLLOW=Profile('follow',1)
QUICK=Profile('slope',edge=1.)
LINE=Profile('preview',us=400.,inverse=1.)
RAW=Profile('copy')


@dataclass(frozen=True)
class Setting:
    task:str
    motor:str=''
    drive:str='I'
    condition:str='preloaded'
    transmission:str='geared'
    sign:int=1
    fault:str='ok'
    amplitude:float|None=None
    hz:float=50.
    n:int=N
    mass:float=1.
    rotor:float=1.
    stiffness:float=175.
    zeta:float=.12
    efficiency:float|None=None
    drag:float=0.
    delay:int=2
    zero:float=0.
    gain:float=1.
    noise:float=.37
    parts:int=3
    event:int=EVENT
    scale:float=1.
    temp:float=1.
    contact:float|None=None
    shift:float=0.

    @property
    def name(self):return self.motor or self.task
    @property
    def c(self):return ranges.PROF[self.task]
    @property
    def real(self):return self.name not in SYN
    @property
    def nominal(self):return self.c['continuous']*self.c['kt']*self.c['gear']*self.c['eff']
    @property
    def bias_scale(self):return .5*self.nominal
    @property
    def bias(self):return 0. if self.condition in ('play','free') else self.bias_scale
    @property
    def tone(self):
        if self.amplitude is not None:return self.amplitude
        if self.condition=='small':return self.nominal*ranges.TINY[self.task]/self.c['continuous']
        return .2*self.nominal
    @property
    def gear(self):return 1. if self.transmission=='direct' else float(self.c['gear'])
    @property
    def fixture(self):return 25. if self.condition=='spring' else 0.
    @property
    def clearance(self):
        return np.deg2rad(.33) if self.condition in ('play','preload_gap') else 0.
    @property
    def eta(self):return self.c['eff']
    @property
    def loss(self):
        if self.efficiency is not None:return self.efficiency
        return 1. if self.condition=='rigid' or self.transmission=='direct' else self.eta


def schedule(s):
    check(s.n>=N and s.n<=200000 and s.sign in (-1,1) and 0.<s.hz<=250. and
          abs(round(s.hz*SCORE/RATE)-s.hz*SCORE/RATE)<1.e-10 and 0<s.tone<100. and
          s.delay in range(64) and s.parts in range(1,13) and s.event>=20,
          'joint command')
    when=T*np.arange(s.n)
    u=np.clip((when-.005)/.035,0.,1.)
    moving=(u>0.)&(u<1.)
    angle=TAU*s.hz
    t=angle*(when-.060)
    wave=(np.arange(s.n)>=1200)
    target=s.bias*u*u*(3.-2.*u)+s.tone*wave*np.sin(t)
    rate=s.bias*6.*u*(1.-u)/.035+s.tone*angle*wave*np.cos(t)
    curvature=s.bias*moving*6.*(1.-2.*u)/.035**2-s.tone*angle**2*wave*np.sin(t)
    return np.ascontiguousarray(np.column_stack((target,rate,curvature))*s.sign)


def hardware(lot,i,s):
    key=s.name
    v,limit,span,_=c.DUTY[key]
    draw=cohort.rng(lot,i,'electronics',47001)
    contact=ranges.WIRE[key]+s.c['shunt'] if not s.real else .005
    if s.contact is not None:contact=s.contact
    initial=draw.uniform(-np.pi,np.pi)+s.shift
    return c.Spec(motor=key,case='rest',supply=v,v=1.,n=20,initial=initial,contact_R=contact,
                limit=limit,span=span,power=s.scale,Rgain=s.temp,
                gain=tuple(draw.uniform(-.002,.002,3)),bias=tuple(draw.uniform(-span,span,3)*.00010))


def arrange(enc,lot,i,s,clean=False):
    v=hardware(lot,i,s)
    if not clean:return c.prepare(enc,lot,i,v)
    # Exact magnetic constants, no magnetic ripple. Calibration still
    # uses the six observed turn records, with their timing and noise.
    x=c.p.setup(v.motor,v.reader,'local',lot,i)
    actual=replace(x.machine,K=c.learn.winding(v.motor).K,
                   wave=tuple((j,0.,a) for j,_,a in x.machine.wave))
    rotor=replace(x,machine=actual)
    history=c.p.observations(enc,rotor,lot,i,'plain')
    a=c.s.coast.review(history[:4],history[4:],rotor.case,'detail')
    status=a.warning(rotor.case)
    return c.prepare(enc,lot,i,v,c.s.Fit(rotor,a.model,not status,status))


def pack(x,s,profile):
    # A source command is transmitted in the C units. The inner drive
    # reserves 20% of the source command for possible field correction.
    units=32768./x.b.span
    cap=np.floor(units*x.b.limit/1.2)/units
    calibrated=x.d.m.K
    span,sensitivity=SENSOR[s.task]
    check((s.bias+s.tone)<cap*calibrated*s.gear,'joint demand outside calibrated guard')
    a=cohort.rng(x.lot,x.index,'noise',47001)
    return np.asarray([cap,units,x.b.span,calibrated,s.c['inertia'],s.gear,s.eta,s.loss,
             s.mass,s.rotor,s.stiffness,s.zeta,s.clearance,s.fixture,s.drag,
             span,sensitivity,s.noise,s.zero,s.gain,a.integers(1,2**32),
             s.delay,FAULTS.index(s.fault),s.event,profile.law,s.parts,*profile.pack(s)],float)


def library():
    lib,info=d.library(HEAD,'joint_plant')
    p=ct.CDLL(str(lib)).joint_task
    p.argtypes=[ct.POINTER(d.Buffers),b.F64,ct.c_int,b.F64,ct.c_int,ct.c_int,b.F64,ct.c_int]
    p.restype=ct.c_int
    enc,decoder=sc.wire.library()
    return p,sc.wire.connect(enc),dict(lab=info,wire=decoder)


def execute(p,x,s,profile):
    check(x.b.motor==s.name and x.b.power==s.scale and x.b.Rgain==s.temp,'rotor identity')
    inputs=pack(x,s,profile)
    command=schedule(s)
    data=d.package(x,s.drive,s.n)
    output=np.empty((s.n,len(SIGNALS)))
    output.fill(np.nan)
    rc=p(ct.byref(data),inputs,len(inputs),command,len(command),3,output,len(SIGNALS))
    check(not rc and np.all(np.isfinite(output)),('joint run',s,x.index,rc))
    return dict(zip(SIGNALS,output.T,strict=True))

def statistics(x,s,ctrl,z):
    frames=len(z['target'])
    # Independent center-of-interval analytical reference. Phase
    # assumes an integer number of periods, checked in schedule().
    take=slice(frames-SCORE,frames)
    angles=TAU*s.hz*T*(np.arange(frames-SCORE,frames)+.5-1200)
    intended=s.sign*(s.bias+s.tone*np.sin(angles))
    def evaluate(signal):
        a=z[signal][take]
        projection=2.*np.mean(a*np.exp(-1j*angles))*1j*s.sign
        gain=abs(projection)/s.tone
        delay=np.angle(projection)
        bias=float(np.mean(a)-s.sign*s.bias)
        norm=s.tone/np.sqrt(2.)
        harmonic=abs(projection/s.tone-1.)
        rms=np.mean((a-intended)**2)**.5
        residual=float(np.mean((a-np.mean(a)-s.sign*gain*s.tone*np.sin(angles+delay))**2)**.5)
        check(abs(rms*rms-bias*bias-residual**2-(norm*harmonic)**2)<1.e-10*max(rms*rms,1.),
              'joint decomposition')
        return dict(gain=gain,phase=float(np.rad2deg(delay)),bias_Nm=bias,total_Nm=rms,
                 ripple_Nm=residual,fundamental_pct=100.*harmonic,total_pct=100.*rms/norm)
    stopped=np.flatnonzero(z['reason'])
    stop=int(stopped[0]) if len(stopped) else frames
    if stop<frames:
        check(not np.any(z['alive'][stop:]) and not np.any(z['delivered'][stop+1:]),'restart')
    cap=float(x.b.limit)
    check(np.all(z['delivered']*z['authorized']>=0.) and
          np.all(abs(z['delivered'])*s.eta<=abs(z['authorized'])+1.e-12)
          and np.max(abs(z['delivered']))<=cap/1.2+1.e-12,'authority')
    def maximum(key):return float(max(abs(z[key])))
    info=evaluate('reaction')
    verify=evaluate('link')
    return dict(task=s.task,motor=s.name,drive=s.drive,condition=s.condition,
        transmission=s.transmission,sign=s.sign,fault=s.fault,policy=ctrl.name,Hz=s.hz,
        index=x.index,approved_map=int(x.d.accepted),map_reason=x.d.reason,
        bias=s.bias,tone_Nm=s.tone,phase_sign=x.d.m.phase_sign,
        sensor_sign=x.d.m.encoder_sign,KT=x.d.plant.machine.K*s.scale,KT_fit=x.d.m.K,
        peak_A=maximum('peak'),cap_A=cap,peak_load_Nm=maximum('top'),peak_link_Nm=maximum('link'),
        peak_source_A=maximum('delivered'),peak_last_slot_A=maximum('actual'),
        clipped=int(max(z['clipped'])),rounded=int(sum(z['clamp'])),ticks=stop,
        first=int(z['reason'][stop]) if stop<frames else 0,
        drive_error=int(max(z['drive'])),watch=maximum('watch'),
        maximum_stretch=maximum('stretch'),speed=maximum('speed'),
        estimated_peak_Nm=maximum('estimated'),monitor_Nm=maximum('feedback'),
        accepted=int(x.d.accepted and stop==frames and maximum('peak')<=cap),
        mechanical_J=maximum('update'),electrical_J=maximum('balance'),coupling_J=maximum('discrepancy'),
        supply_J=float(z['volts'].sum()*T),copper_J=float(z['thermal'].sum()*T),
        clipped_slots=int(sum(z['lag'])),gear_error=verify['total_pct'],**info)


def exercise():
    fn,codec,tools=library()
    with extended():
        for s in (Setting('H'),Setting('P',condition='small'),Setting('arm'),
                Setting('H','M83','G'),Setting('arm','D63','S'),
                Setting('arm','BW',transmission='direct'),
                Setting('P','GBM',transmission='direct')):
            x=arrange(codec,'development',8461,s,not s.real)
            for ctrl in (LEGACY,FOLLOW,RAW,QUICK,LINE):
                y=statistics(x,s,ctrl,execute(fn,x,s,ctrl))
                print(s.name,ctrl.name,y['first'],y['drive_error'],y['ticks'],
                       *[round(y[key],6) for key in
                       ('total_pct','gain','phase','bias_Nm','peak_A','coupling_J')],flush=True)


if __name__=='__main__':exercise()
