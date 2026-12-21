"""Generate timestamped encoder transfers under realistic motion, deploy the C observer."""
from dataclasses import dataclass,replace
import ctypes as ct

import numpy as np

from ..controller import encoder,coast
from . import openrotor as p,wire
from .compile import build
from .records import OUT,check,EVIDENCE

INPUTS=[*p.INPUTS,__file__,encoder.__file__,'reve/controller/track.h','reve/controller/vector.h',
        'reve/lab/track.c','docs/rev-e/TRACK-TEST.md',EVIDENCE/'coordinate.json']
INTERFACES={
  'core': (wire.FORMAT['AS'],8),
  'poll': (wire.FORMAT['AMT14'],19),
  'light': (wire.FORMAT['AMT12'],19),
  'OA': (wire.FORMAT['OA_CRC'],35),
  'reference': (wire.FORMAT['AS'],8)
}
SPEED={'M83':144.,'D50':475.,'D63':320.,'MJ':450.,'GBM':26.,'N34':240.,'BW':11.,'MAD':135.}
WORD=np.dtype([('kind','u4'),('serial','u4'),('capture','u4'),('received','u4'),
               ('length','u4'),('bus_error','u4'),('data','u1',5)],align=True)
T=.00005
AGE=5./6.                     # latch time after aperture midpoint, ticks
BACK=.5
FIRST=0xfffff000
MOTIONS=('rest','positive','negative','reverse','collision','vibrate','creep')
USERS=('core','OA','poll','light')


class CTrack(ct.Structure):
    _fields_=[(k,ct.c_uint) for k in ('kind','pairs','transport','algorithm')]+[
          ('sensor_sign',ct.c_int),('phase_sign',ct.c_int),
          ('phi',ct.c_float),('delay',ct.c_float),('step',ct.c_float),('max_step',ct.c_float),
          ('map',ct.c_int16*256)]


def compile_track():
    return build('track',['reve/lab/track.c'],c=True,shared=True)


def attach(lib=None):
    fn=ct.CDLL(str(lib or OUT/'bin/track.so')).evaluate
    fn.argtypes=[ct.POINTER(CTrack),ct.c_uint,ct.c_void_p,ct.c_uint,ct.c_float,
                 np.ctypeslib.ndpointer(dtype='f4',ndim=2,flags=('C_CONTIGUOUS','ALIGNED'))]
    fn.restype=ct.c_int
    return fn


def definition(controller,reader,hz,coefficient,limit=None):
    bound=.014+.90/controller.pairs if limit is None else limit
    a=encoder.profile(controller,*INTERFACES[reader],hz,coefficient,bound)
    return CTrack(*list(vars(a).values())[:-1],(ct.c_int16*256)(*a.curve))


def decode(fn,cfg,frames,first=FIRST,back=BACK):
    out=np.zeros((len(frames),6),np.float32)
    check(frames.dtype==WORD and frames.flags['C_CONTIGUOUS'] and
          frames.dtype.itemsize==32 and ct.sizeof(cfg)==552,'adapter')
    check(fn(ct.byref(cfg),len(frames),frames.ctypes.data,first,back,out)==0,'track inputs')
    return out.astype(float)


@dataclass(frozen=True)
class Fit:
    plant:p.Device
    m:coast.Map
    accepted:bool
    reason:str


def setup(fn,motor,reader,lot,i,fault='plain'):
    d=p.setup(motor,reader,'local',lot,i,fault)
    t=p.observations(fn,d,lot,i,fault)
    a=coast.review(t[:4],t[4:],d.case,'detail')
    why=a.warning(d.case)
    return Fit(d,a.model,not why,why)


def trajectory(case,v0,phase,initial):
    def move(t):
        value=np.full_like(t,v0,dtype=float)
        if case=='rest':return value*0+initial,value*0
        if case in ('positive','negative','creep'):
            scale={'positive':v0,'negative':-v0,'creep':.37}[case]
            return initial+t*scale,np.full_like(t,scale,dtype=float)
        if case=='reverse':
            w=p.T*11
            return initial+v0*np.sin(w*t+phase)/w,v0*np.cos(w*t+phase)
        if case=='collision':
            # Smooth approach to a sudden imposed 85 percent slowdown.
            u=(t-.055)/.00075
            x=t-.85*.00075*(.5*(u+np.logaddexp(u,-u)))
            return initial+v0*x,v0*(1.-.425*(1.+np.tanh(u)))
        if case=='vibrate':
            w=p.T*417
            return initial+.1*v0*(t+.5*np.sin(w*t+phase)/w),.1*v0*(1.+.5*np.cos(w*t+phase))
        raise KeyError(case)
    return move


@dataclass(frozen=True)
class Reading:
    events:np.ndarray
    sampled:np.ndarray
    last_seen:np.ndarray
    speed:np.ndarray
    angle:np.ndarray
    target:np.ndarray
    timing:np.ndarray
    raw:np.ndarray
    fault_at:int


def transfers(reader,angles,interval=0,first=FIRST):
    word,delay=INTERFACES[reader.kind]
    frame=wire.encode(p.SENSORS[reader.kind][0],reader.raw(angles))
    data=np.zeros(len(angles),dtype=WORD)
    data['kind']=word
    data['length']=frame.shape[1]
    data['data'][:,:frame.shape[1]]=frame
    ticks=np.arange(len(angles),dtype=np.uint64)
    data['serial']=ticks+0xfffffedc
    data['capture']=first-interval+50*ticks-delay
    data['received']=first-interval+50*ticks
    return data


def observations(fit,lot,i,case,stress='plain',v0=None,n=2400,initial=None,age=AGE,
                 back=BACK,phase=None):
    sensor=fit.plant.sensor
    m=fit.plant.machine
    _,transport=INTERFACES[sensor.kind]
    clock=p.rng(lot,i,'link',15400)
    periods=p.rng(lot,i,'electronics',8301)
    noise=p.rng(lot,i,'noise',15400)
    mech=p.rng(lot,i,'mechanics',15400)
    v=SPEED[m.label] if v0 is None else v0
    begin=mech.uniform(0.,p.T) if initial is None else initial
    phi=mech.uniform(0.,p.T) if phase is None else phase
    motion=trajectory(case,v,phi,begin)
    t=np.arange(n)*T
    center=t-age*T
    request=center+back*T-transport*1.e-6
    moment=request-sensor.age+clock.uniform(-1.,1.,n)*sensor.time_uncertainty
    if stress=='lag':moment-=.00009
    if stress=='drift':moment-=.000025*np.sin(11.*p.T*t)
    jitter=clock.uniform(-6.,6.,n)*1.e-6 if stress=='trigger' else 0.
    moment+=jitter
    unique=np.arange(n)
    if sensor.interval:
        lattice=sensor.interval*(1.+periods.uniform(-.01,.01))
        if stress=='locked':lattice=sensor.interval
        offset=clock.uniform(0.,lattice)
        sequence=np.floor((moment+offset)/lattice).astype(np.int64)
        moment=sequence*lattice-offset
        _,unique=np.unique(sequence,return_inverse=True)
    sample=motion(moment)[0]
    sigma=sensor.sigma*(2. if stress=='noisy' else 1.)
    perturb=noise.normal(0.,sigma,n)
    if stress=='colored':
        # A causal low-pass AR(1). Preserve marginal variance.
        for j in range(1,len(perturb)):
            perturb[j]=.95*perturb[j-1]+np.sqrt(1.-.95**2)*perturb[j]
    val=sensor.angle(sample)+perturb[unique]
    if stress=='thermal':val+=.004*np.cos(sample+1.8)
    at=n//2
    if stress=='moved':val[at:]+=.035
    if stress=='stale':val[at:]=val[at-1]
    data=transfers(sensor,val)
    if stress=='garbled':data['data'][at,0]^=1
    if stress=='drop':data['serial'][at]+=1
    if stress=='late':data['received'][at]+=1
    if stress=='open':data['data'][at:]=0
    if stress=='cross':data['kind'][at]=6
    x,v=motion(center)
    return Reading(data,moment,sample,v,x,motion(t+.5*T)[0],t,val,at)


def axis(a):
    return np.arctan2(a[:,1],a[:,0])


def score(d,observation,a,start=200,age=AGE):
    r=observation
    tag=a[:,5]
    failed=np.flatnonzero(tag.astype(int)&4095)
    expected=d.plant.machine
    cut=int(failed[0]) if len(failed) else len(tag)
    delay=(cut-r.fault_at)*50 if cut>=r.fault_at and cut<len(tag) else ''
    out=dict(committed=int(d.accepted),reason=d.reason,usable=int(not len(failed)),
          failed=int(tag[cut]) if cut<len(tag) else 0,first=cut,delay_us=delay)
    fields='angle_rms angle_peak upcoming_rms upcoming_peak speed_rms speed_max emf_rms shaft_rms early_peak max_loss'.split()
    if cut<=start:
        return dict(**out,**dict.fromkeys(fields,''),within=0)
    # Normalize physical angle to positive phase order exactly once.
    unit=expected.pairs
    elec=expected.order*expected.axis(r.angle)
    estimate=axis(a)
    take=slice(start,cut)
    e=p.delta(estimate,elec)/p.RAD
    f=p.delta(estimate+a[:,3]*(age+.5),expected.order*expected.axis(r.target))/p.RAD
    v=a[:,3]/unit/T-r.speed
    loss=(1.-np.cos(f[take]*p.RAD))*100.
    shaft=p.delta(a[:,2],r.angle+d.plant.sensor.sign*d.plant.sensor.zero)/p.RAD
    values=dict(angle_rms=p.rms(e[take]),angle_peak=np.max(abs(e[take])),
         upcoming_rms=p.rms(f[take]),upcoming_peak=np.max(abs(f[take])),
         speed_rms=p.rms(v[take]),speed_max=np.max(abs(v[take])),
         emf_rms=p.rms(v[take])*expected.K/1.5,shaft_rms=p.rms(shaft[take]),
         early_peak=np.max(abs(e[19:min(start+1,cut)])),
         max_loss=np.max(loss))
    good=max(values['angle_rms'],values['upcoming_rms'])<=3. and max(
            values['angle_peak'],values['upcoming_peak'])<=10.
    return dict(**out,**values,within=int(good and out['usable'] and d.accepted))
