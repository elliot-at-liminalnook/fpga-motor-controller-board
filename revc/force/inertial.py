"""Two-dimensional rigid-platform motion and a sampled accelerometer.

Closing is along x. The motor turns a pulley on the base. The carrier
slides with respect to the same base as the contact surface. True
acceleration is never wired to a practical controller. "ideal" exposes
a deliberately privileged comparison. SI internally.
"""
from dataclasses import dataclass
from functools import lru_cache
import math

import numpy as np
from scipy.signal import lfilter,lfilter_zi

from ..held import need
from . import GF
from .finger import FS,INPUT

G=1000.*GF
STEP=.000244*G
RATE=1600
BAND=400.
DENSITY=.00009*G
MOUNT=np.array([.012,.058])
NEAR=np.array([.001,.003])
DEG=math.pi/180.


@dataclass(frozen=True)
class Platform:
    theta: np.ndarray
    velocity: np.ndarray
    angular_accel: np.ndarray
    linear: np.ndarray
    radius: np.ndarray

    def at(self,radius):
        """Specific force, including acceleration due to rotation."""
        a,b=radius
        omega2=self.velocity**2
        return np.column_stack((G*np.sin(self.theta)+self.linear-a*omega2-b*self.angular_accel,
                                G*np.cos(self.theta)+a*self.angular_accel-b*omega2))

    def apply(self,frame,reading):
        frame[:,list(INPUT).index("base_accel")]=self.at(self.radius)[:,0]
        frame[:,list(INPUT).index("spin")]=self.velocity
        frame[:,list(INPUT).index("spin_rate")]=self.angular_accel
        frame[:,list(INPUT).index("reference_a")]=reading


def pose(n,task,offset=0.,factor=1.):
    t=np.arange(n)/FS-offset
    zeros=np.zeros(n)
    a,v,w,y=zeros,zeros,zeros,zeros
    r=MOUNT
    if task in ("away","toward"):
        # Turn about the pad. Finish at a constant orientation.
        duration=.34
        peak=(1. if task=="away" else -1.)*.5*math.pi
        p=np.clip(t/duration,0.,1.)
        a=peak*p**3*(10.-15.*p+6.*p*p)
        v=peak*30.*p**2*(1.-p)**2/duration
        w=peak*60.*p*(1.-p)*(1.-2.*p)/duration**2
        r=np.zeros(2)
    elif task in ("turn","quick"):
        # sin^3 starts with zero angle, angular rate and acceleration.
        peak,f=(55.*DEG,.45) if task=="turn" else (35.*DEG,1.)
        z=math.tau*f
        x=np.maximum(0.,t)*z
        a=peak*np.sin(x)**3
        v=peak*z*3.*np.sin(x)**2*np.cos(x)
        w=peak*z*z*3.*np.sin(x)*(2.-3.*np.sin(x)**2)
    elif task=="shake":
        y=1.3*np.sin(math.tau*4.*np.maximum(0.,t))
    elif task=="jolt":
        # Equal and opposite impulses over 30 ms.
        y=10.*np.sin(math.tau*np.clip((t-.315)/.03,0.,1.))
    else:
        need(task=="still","unknown base motion")
    return Platform(a*factor,v*factor,w*factor,y*factor,r)


def lag(x,rate,cutoff):
    k=-math.expm1(-math.tau*cutoff/rate)
    a,b=np.array([1.,k-1.]),np.array([k])
    # Use a stationary prehistory at the first value. See sample().
    zi=lfilter_zi(b,a).reshape((1,)+(1,)*(x.ndim-1))*x[:1]
    return lfilter(b,a,x,axis=0,zi=zi)[0]


def clock(n,rate,phase,delay):
    """Hold only delivered measurements. Times refer to frame starts."""
    need(0.<rate<=FS and 0.<=phase<1. and 0.<=delay<.01,"sample setup")
    k=np.arange(-math.ceil(.02*rate),int(n*rate/FS)+2)
    t=(k+phase)/rate
    # A sample uses the previous frame value. The controller uses
    # the latest acquisition that has had time to cross the wire.
    arrival=t+delay
    chosen=np.searchsorted(arrival,np.arange(n)/FS+1.e-13,side="right")-1
    need(chosen.min()>=0,"short acquisition prehistory")
    take=np.minimum(n-1,np.floor(t*FS+1.e-10).astype(int))
    return take,chosen


def digitize(x,step,limit):
    # Limit both polarities, including the asymmetric positive endpoint.
    return np.rint(np.clip(x/step,-limit,limit-1.))*step


@dataclass(frozen=True)
class Unit:
    matrix: np.ndarray
    bias: np.ndarray
    drift: np.ndarray
    gain: np.ndarray
    phase: float
    transit: float


@lru_cache(maxsize=256)
def unit(seed):
    rng=np.random.default_rng(seed)
    a=rng.uniform(-1.5,1.5)*DEG
    matrix=np.array([[math.cos(a),math.sin(a)],[-math.sin(a),math.cos(a)]])
    matrix=(np.eye(2)+rng.uniform(-.01,.01,(2,2)))@matrix
    return Unit(matrix,G*rng.uniform(-.02,.02,2),G*rng.uniform(-.0002,.0002,2),
                rng.uniform(-.0001,.0001,2),rng.uniform(),rng.uniform(.00005,.00025))


def sample(physical,seed,temp=0.,noise=True):
    """A LIS2DW12-like ±2 g high performance path with a one-pole approximation."""
    rng=np.random.default_rng(seed+109)
    sensor=unit(seed)
    x=(physical@sensor.matrix.T)*(1.+np.asarray(temp)[...,None]*sensor.gain)
    x+=sensor.bias+np.asarray(temp)[...,None]*sensor.drift
    warm=int(.02*FS)
    take,issue=clock(len(x),RATE,sensor.phase,sensor.transit)
    signal=np.vstack((np.broadcast_to(x[0],(warm,2)),x))
    if noise: signal+=rng.normal(0.,DENSITY*math.sqrt(FS*.5),signal.shape)
    filtered=lag(signal,FS,BAND)[take+warm]
    codes=digitize(filtered,STEP,8192)
    return codes[issue],np.max(abs(filtered))>=8191.*STEP


@lru_cache(maxsize=256)
def calibration(seed):
    """Eight indexed orientations. Never read the true fitted offset or scale."""
    sensor=unit(seed)
    rng=np.random.default_rng(seed+201)
    nominal=np.arange(8)*math.pi/4.
    actual=nominal+rng.uniform(-.12,.12,8)*DEG
    field=G*np.column_stack((np.sin(actual),np.cos(actual)))
    analog=field@sensor.matrix.T+sensor.bias
    # 100 ms readings at rest. Integrating white input noise over
    # the window has variance PSD/(2*duration). Include quantization.
    raw=analog[:,None,:]+rng.normal(0.,DENSITY*math.sqrt(.5*RATE),(8,160,2))
    mean=digitize(raw,STEP,8192).mean(axis=1)
    aim=G*np.sin(nominal)
    fit=np.linalg.lstsq(np.column_stack((mean,np.ones(8))),aim,rcond=None)[0]
    return fit,aim,mean


def weigh(seed,carried,voltage,range_N,noise_uV=.37):
    """Weigh a suspended pad on the same indexing fixture.

    Assume an already calibrated bridge span here. Each force average
    has a common zero and independent placement uncertainty. Estimate
    the effective supported mass and intercept, never the true pose.
    """
    fit,aim,mean=calibration(seed)
    rng=np.random.default_rng(seed+201)
    actual=np.arange(8)*math.pi/4.+rng.uniform(-.12,.12,8)*DEG
    nominal=mean@fit[:2]+fit[-1]
    err=noise_uV*range_N/(math.sqrt(720)*voltage)
    zero=rng.uniform(-.2,.2)*GF
    output=carried*G*np.sin(actual)+zero+rng.normal(0.,np.hypot(err,.01*GF),8)
    mass,z=np.linalg.lstsq(np.column_stack((nominal,np.ones(8))),output,rcond=None)[0]
    return mass,z


def gyro(motion,seed,rx,ry,cutoff=75.):
    """Remote sensor with a separate sampled angular-rate correction."""
    rng=np.random.default_rng(seed+43)
    b=rng.uniform(-.5,.5)*DEG
    spin=motion.velocity*(1.+rng.uniform(-.005,.005))+b
    warm=int(.02*FS)
    rate=2000.
    take,issue=clock(len(spin),rate,rng.uniform(),.00012)
    x=np.r_[np.full(warm,b),spin]+rng.normal(0.,.0028*DEG*math.sqrt(FS/2.),len(spin)+warm)
    v=digitize(lag(x,FS,300.)[take+warm],DEG/65.5,32768)
    estimate=lag(v,rate,cutoff)
    # Backward difference only. Calibration of the two lever arms
    # is independent of the introduction of acceleration errors.
    alpha=np.diff(estimate,prepend=estimate[0])*rate
    acc=-estimate**2*(rx+rng.uniform(-.0005,.0005))-alpha*(ry+rng.uniform(-.0005,.0005))
    return acc[issue]


def reference(motion,seed,source,temp=0.,noise=True,placement=0.):
    if source=="ideal":
        return motion.at(motion.radius)[:,0],False
    need(source in ("raw","near","remote","gyro","exact","pair"),"reference placement")
    dr=motion.radius if source in ("remote","gyro") else np.zeros(2) if source=="exact" else NEAR
    rng=np.random.default_rng(seed+68385)
    d1,d2=rng.uniform(-placement,placement,(2,2))
    raw,clipped=sample(motion.at(motion.radius-dr+d1),seed,temp,noise)
    if source=="raw": return raw[:,0],clipped
    fit,_,_=calibration(seed)
    acceleration=raw@fit[:2]+fit[-1]
    if source=="gyro":
        acceleration+=gyro(motion,seed,*dr)
    if source=="pair":
        other,clipped2=sample(motion.at(motion.radius+dr+d2),seed+117753,temp,noise)
        fit,_,_=calibration(seed+117753)
        acceleration=.5*(acceleration+other@fit[:2]+fit[-1])
        clipped |= clipped2
    return acceleration,clipped
