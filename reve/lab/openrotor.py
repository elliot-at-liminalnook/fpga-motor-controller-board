"""Independent turn records and magnetic truth for a passive setup comparison.

Operate only on generated numbers. Unloaded field kinematics are imposed.
No controller output drives the reference movement. Resistive loading and
a missing shaft reference invalidate the open-circuit derivation.
"""
from dataclasses import dataclass,replace
from functools import lru_cache
import numpy as np

from ..controller import coast
from . import wire,catalog,learn
from .cohort import rng
from .records import EVIDENCE,check

INPUTS=[*wire.INPUTS,__file__,coast.__file__,'reve/controller/identify.py',*catalog.OWN,
        'reve/lab/cohort.py','reve/reference/contract.json','reve/lab/learn.py',
        EVIDENCE/'wire.json',EVIDENCE/'magnetic.json','docs/rev-e/COAST-TEST.md']
T=np.pi*2
RAD=np.pi/180.
FREQ=4000.
SCHEDULE=(5.,-5.,13.,-13.,9.,-9.)
JOBS=('M83','D50','N34','BW','MJ','MAD','GBM','P','H')
SENSORS={
    # decoder, quantized bits, static error bound °, Gaussian RMS °,
    # age relative to trigger in µs, internal refresh interval µs.
    # OA and unpublished values are modeling assumptions.
    'core': ('AS',14,.8,.068,100.,.222),
    'poll': ('AMT14',14,.20,.015,5.,100.),
    'OA': ('OA_CRC',12,.70,.060,12.,20.),
    'light': ('AMT12',12,.20,.025,5.,25.),
    'reference': ('AS',14,0.,0.,0.,0.),
}


@dataclass(frozen=True)
class Pickup:
    name:str
    range:float
    bits:int
    gain:float
    noise:float
    offset:float
    clock_us:float


READS={
    'fine':Pickup('fine',30.,24,.0015,.00045,.001,2.),
    'divider':Pickup('divider',60.,12,.003,.018,.040,4.),
    'local':Pickup('local',30.,16,.002,.002,.005,2.),
    'exact':Pickup('exact',30.,30,0.,0.,0.,0.),
}


@dataclass(frozen=True)
class Motor:
    label:str
    pairs:int
    K:float
    order:int                 # positive physical direction vs electrical handedness
    zero:float
    wave:tuple                 # sines derived from three separate phase linkages
    pitch:float=0.

    def axis(self,angle):
        return self.zero+self.pairs*self.order*angle

    def coefficient(self,angle):
        # Permanent-magnet flux gradients in each phase. Harmonics are
        # three shifted replicas of the same phase waveform. A triplen
        # component vanishes in the terminal differences of a star.
        a=self.axis(angle)+self.pitch*np.sin(angle+1.7)
        value=np.stack([np.cos(a),np.cos(a-T/3),np.cos(a+T/3)],axis=-1)
        for order,amplitude,phase in self.wave:
            x=a*order+phase
            value+=amplitude*np.stack([np.cos(x),np.cos(x-T*order/3),
                                       np.cos(x+T*order/3)],axis=-1)
        return value*(self.K/1.5)


@dataclass(frozen=True)
class Reader:
    kind:str
    sign:int
    zero:float
    bias:tuple
    age:float
    interval:float
    sigma:float
    time_uncertainty:float

    def angle(self,theta):
        err=0.
        for scale,phase,n in self.bias:err+=scale*np.sin(n*theta+phase)
        return self.zero+self.sign*theta+err

    def raw(self,value):
        size=1<<SENSORS[self.kind][1]
        return np.rint(value*(size/T)).astype(np.int64)%size

    def quantized(self,theta):
        return self.raw(self.angle(theta))*(T/(1<<SENSORS[self.kind][1]))


@dataclass(frozen=True)
class Device:
    machine:Motor
    sensor:Reader
    interface:Pickup
    scale:np.ndarray
    offset:np.ndarray
    delay:float
    case:coast.Context

    def mean_age(self):
        return self.sensor.age+.5*self.sensor.interval-self.delay


def setup(key,reader,interface,lot,i,fault='plain'):
    m=learn.winding(key)
    a=rng(lot,i,'motor',4500)
    b=rng(lot,i,'observer',4500)
    c=rng(lot,i,'electronics',4500)
    p=rng(lot,i,'assembly',4500)
    e=rng(lot,i,'drift',4500)
    right=int(p.choice([-1,1]))
    count=int(p.choice([-1,1]))
    K=m.K*a.uniform(.925,1.08)
    angle=float(a.uniform(-np.pi,np.pi))
    spectrum=tuple((k,a.uniform(0,peak),a.uniform(0,T))
                     for k,peak in ((3,.12),(5,.075),(7,.07),(11,.025),(13,.02)))
    if fault=='sinusoidal':spectrum=()
    if fault=='distorted':spectrum+=((17,.07,.5),(19,.04,-1.1))
    if fault=='flat':spectrum=((5,.06,0.),(7,.05,0.),(11,.015,0.))
    pitch=.12 if fault=='pitch' else 0.
    machine=Motor(key,m.pairs,K,right,angle,spectrum,pitch)
    _,_,peak,sigma,age,step=SENSORS[reader]
    if fault=='crooked':peak=2.0
    if fault=='periodic':peak=1.2
    weights=np.asarray([.42,.48,.065,.035])
    if fault=='periodic':weights=np.asarray([.22,.20,.24,.34])
    weights*=b.uniform(.5,1.,4)
    amplitudes=peak*RAD*weights
    if fault=='extra':amplitudes=np.r_[amplitudes,.54*RAD]
    bias=tuple((v,b.uniform(0,T),n+1) for n,v in enumerate(amplitudes))
    age*=b.uniform(.9,1.1)
    if fault=='lag':age+=215.
    sensor=Reader(reader,count,b.uniform(0,T),bias,age*1e-6,step*1e-6,sigma*RAD,
                  0. if reader=='reference' else .4e-6)
    v=READS[interface]
    scale=1.+c.uniform(-1.,1.,3)*v.gain
    shift=c.uniform(-1.,1.)*v.clock_us*1.e-6
    off=e.uniform(-v.offset,v.offset,3)
    if fault=='coil_low':scale[0]*=.8
    elif fault=='scale':scale*=.87
    elif fault=='invert':scale*=-1
    ctx=coast.Context(key+'_'+reader,v.range*.985,30.,.00015,True,True,True,
                      fault!='unbound')
    if fault=='unmarked':ctx=replace(ctx,reference_direction=False)
    return Device(machine,sensor,v,scale,off,shift,ctx)


def trajectory(duration,requested,gen,condition):
    # Smooth non-uniform hand or fixture rotation. One index crossing
    # at each end. Departure speed and acceleration can be nonzero.
    start=gen.uniform(0,T) if condition=='random_index' else .617
    variations=((1,gen.uniform(.07,.28),gen.uniform(0,T)),
                (2,gen.uniform(.01,.14),gen.uniform(0,T)),
                (5,gen.uniform(.005,.08),gen.uniform(0,T)),
                (19,gen.uniform(0.,.03),gen.uniform(0,T)))
    scale=1 if requested>0 else -1
    if condition=='limited':scale*=.22
    def angle(t):
        u=t*T/duration
        speed=np.ones_like(u)
        position=u.copy()
        for order,ratio,shift in variations:
            speed+=ratio*np.cos(order*u+shift)
            position+=(ratio/order)*(np.sin(order*u+shift)-np.sin(shift))
        return start+scale*position,scale*T/duration*speed
    return angle


def digitize(sample,hw,scale,offset,g):
    v=hw.range/2**(hw.bits-1)
    y=sample*scale+offset+g.normal(0.,hw.noise,sample.shape)
    return np.clip(np.rint(y/v),-2**(hw.bits-1),2**(hw.bits-1)-1)*v


def generate(fn,dev,lot,i,j,requested,fault,rate=FREQ):
    n=round(rate*T/abs(requested))
    t=np.arange(n+1)/rate
    dt=t[-1]
    k=j+8300
    ran=rng(lot,i,'task',k)
    g=rng(lot,i,'noise',k)
    sensor_error=rng(lot,i,'link',k)
    noise=rng(lot,i,'observer',k)
    movement=trajectory(dt,requested,ran,fault)
    motor,reader=dev.machine,dev.sensor
    # Voltage at its own effective time. Third time series is a redundant
    # physical input here, not computed in the controller from the first two.
    theta,speed=movement(t-dev.delay)
    phase=motor.coefficient(theta)*speed[:,None]
    line=phase-np.roll(phase,-1,axis=1)
    if fault=='voltage_exchange':line=-line[:,[2,1,0]]
    if fault=='open':line[:,1]=0.
    if fault=='disconnected':line*=0.
    if fault=='jump_gain' and j==4:line*=1.2
    observed=digitize(line,dev.interface,dev.scale,dev.offset,g)
    dark=digitize(np.zeros((128,3)),dev.interface,dev.scale,dev.offset,g)
    # The DAQ records clocks. The actual encoder conversion instant also
    # includes unknown skew and possibly an unobservable update lattice.
    captured=t-reader.age+sensor_error.uniform(-1.,1.,len(t))*reader.time_uncertainty
    if reader.interval:
        period=reader.interval*(1.+rng(lot,i,'electronics',8301).uniform(-.01,.01))
        captured-=np.remainder(captured+sensor_error.uniform(0.,period),period)
    position=movement(captured)[0]
    signal=reader.angle(position)+noise.normal(0.,reader.sigma,len(position))
    if fault=='slip' and j>=4:signal+=.1
    if fault=='stuck':signal.fill(.0123)
    if fault=='ratio':signal*=.5
    if fault=='late_frame':signal[36:69]=signal[35]
    reading=reader.raw(signal)
    format= SENSORS[reader.kind][0]
    packets=wire.encode(format,reading)
    if fault=='noisebit' and j==4:packets[9,1]^=1
    response=wire.receive(fn,format,packets)
    direction=1 if requested>0 else -1
    if fault=='flipped_mark':direction*=-1
    valid=bool(not response.status.any())
    samples=coast.Turn(dev.case.label,direction,1./rate,response.turn,observed,dark,valid,j)
    return samples


def observations(fn,dev,lot,i,fault='plain',schedule=SCHEDULE,rate=FREQ):
    return [generate(fn,dev,lot,i,j,v,fault,rate) for j,v in enumerate(schedule)]


def delta(a,b):
    return (a-b+np.pi)%T-np.pi


def rms(x):
    return float(np.sqrt(np.mean(x**2)))


def score(dev,model,n=8192):
    shaft=np.arange(n)*(T/n)
    truth=dev.machine
    reader=dev.sensor
    virtual=reader.quantized(shaft)
    error=delta(model.axis(virtual),truth.axis(shaft))/RAD
    R=rms(error)
    M=float(np.max(abs(error)))
    k=model.K/truth.K-1.
    identity=model.pairs==truth.pairs and model.phase_sign==truth.order and model.encoder_sign==reader.sign
    return dict(p_est=model.pairs,sign_est=model.phase_sign,encoder_est=model.encoder_sign,K_est=model.K,
            skew_us=model.skew_s*1.e6,time_error_us=(model.skew_s-dev.mean_age())*1.e6,
            identity=int(identity),actual_scale_error_pct=100*k,angle_rms_deg=R,angle_peak_deg=M,
            credible=int(identity and R<=3. and M<=5. and abs(k)<=.05))


def spinning(dev,model,lot,index,speed,n=8192,causal=False,shift=0.):
    t=np.arange(n)/20000.
    sensor=dev.sensor
    g=rng(lot,index,'noise',8791)
    event=t-sensor.age+g.uniform(-1.,1.,len(t))*sensor.time_uncertainty
    if sensor.interval:
        div=sensor.interval*(1.+rng(lot,index,'electronics',8301).uniform(-.01,.01))
        event-=np.remainder(event+g.uniform(0.,div),div)
    actual=speed*t+1.232
    position=sensor.angle(speed*event+1.232)+g.normal(0.,sensor.sigma,len(t))+shift
    x=sensor.raw(position)*(T/(1<<SENSORS[sensor.kind][1]))
    # Either use commanded constant encoder rate (an explicitly ideal test)
    # or a causal estimate from observations one millisecond apart.
    rate=speed*sensor.sign
    start=0
    if causal:
        start=20
        rate=delta(x[start:],x[:-start])/.001
    err=delta(model.axis(x[start:],rate),dev.machine.axis(actual[start:]))/RAD
    return dict(rms_deg=rms(err),peak_deg=float(np.max(abs(err))),offset_deg=float(np.mean(err)))
