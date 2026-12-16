"""Use acceleration measured on the forearm to verify local contact independently.

Only measured load path torque and tangential accelerometer words enter the
observer. Score on the independent wall impulse after locking coefficients
on a separate, empty stroke.
"""
from dataclasses import dataclass,replace
from functools import lru_cache
import csv
import json
import numpy as np
from ..held import need
from . import EVIDENCE
from . import percussion as arm

END=arm.END
G=arm.G
DT=arm.DT
PERIOD=125.e-6
NOMINAL=.161984
NOM_POSITION=.154184
CAL="region_normal"
SEED=190735
START=.0135
TA=1./(2.*np.pi*2096.3)
ALAG=.0002-TA
ADC_NM=25.
SPAN=.010
LSB=1.2/64.*ADC_NM/(SPAN*2.**23)
IMU_LSB=G/2048.
SIGMA_A=G*.000065*np.sqrt(2204.6)
SIGMA_T=1.69e-6*ADC_NM/SPAN


def lock(v):
    v.setflags(write=False)
    return v


@lru_cache(2)
def read_meta(experiment="percussion"):
    return json.loads((EVIDENCE/(experiment+".json")).read_text())


@lru_cache(90)
def run(name):
    meta=read_meta("cargo" if name.startswith("cargo_") else "percussion")
    return {k:lock(v) for k,v in arm.load(name,meta).items()}


def cases():
    with (EVIDENCE/"percussion.csv").open() as f:
        return {v["case"]:v for v in csv.DictReader(f)}


@dataclass(frozen=True)
class Device:
    point:float=NOM_POSITION
    skew:float=0.         # rotation of accelerometer in rad
    ag:float=1.
    ab:float=0.           # m/s^2
    tg:float=1.
    tb:float=0.           # Nm
    ta:float=TA
    accel_delay:float=ALAG
    shift:float=0.        # torque converter finishes earlier by this many s
    cutoff:float=4000.
    phase:float=.30       # time of initial update in 125 us periods
    transit:float=25.e-6
    primary_only:bool=False
    noise:float=1.
    wobble:float=0.       # unobserved local vibration peak in g
    hz:float=550.
    wave:float=0.


def device(i,seed=SEED):
    """Assumed residuals and gain errors before an unloaded calibration."""
    x=np.random.default_rng([i,seed,973]).uniform(-1.,1.,13)
    return Device(point=NOM_POSITION+.0005*x[0],skew=.01*x[1],ag=1.+.005*x[2],
             ab=G*.020*x[3],tg=1.+.003*x[4],tb=.010*x[5],ta=TA*(1.+.1*x[6]),
             accel_delay=ALAG+.000025*x[7],shift=.000025*(x[8]+1),
             cutoff=4000.*(1.+.3*x[9]),phase=(x[10]+1)*.5,
             transit=.000025+.000010*x[11],wave=np.pi*x[12])


def cdf3(t):
    x=np.clip(t/PERIOD,0.,3.)
    return (x**3-3.*np.maximum(0.,x-1.)**3+3.*np.maximum(0.,x-2.)**3)/6.


def cdf3pole(t,tau):
    """Step response of the three boxcars with a mechanical pole."""
    if tau==0.:return cdf3(t)
    y=np.zeros_like(t)
    for i,m in enumerate((1.,-3.,3.,-1.)):
        u=np.maximum(0.,t-i*PERIOD)/tau
        y+=m*(u**3-3*u*u+6*u+6*np.expm1(-u))
    return y*(tau/PERIOD)**3/6.


@lru_cache(4096)
def weights(offset,kind,delay,theta):
    t=(offset+np.arange(56))*DT
    pulse=(cdf3pole(t-delay,theta) if kind=="bridge" else
           -np.expm1(-np.maximum(0.,t-delay)/theta))
    need(abs(pulse[-1]-1.)<1.e-7 and min(np.diff(pulse))> -1.e-8,"acquisition kernel")
    return lock(np.diff(pulse,prepend=0.)/pulse[-1])


def sample(x,n,d,kind):
    # The x[k] impulse covers [k,k+1]. Apply the measured average only
    # AFTER the whole interval has elapsed. Both channels incur one
    # additional 50 us acquisition delay. No overlap with a future frame.
    need(d.shift>=0. and 0.<=d.phase<1. and d.accel_delay>=0.,"causal timing")
    if kind=="bridge":
        delay=d.shift
        theta=0. if not d.cutoff else 1./(2*np.pi*d.cutoff)
    else:
        delay=d.accel_delay
        theta=d.ta
    out=np.empty(n)
    for g in range(2):
        base=(d.phase+g)*2.5
        pos=int(base)
        h=weights(round(base-pos,12),kind,delay,theta)
        v=np.convolve(np.pad(x,(len(h),0),mode="edge"),h,mode="valid")
        out[g::2]=v[pos::5][:len(out[g::2])]
    return out


def noise(x,kernel):
    h=np.asarray(kernel)
    return np.convolve(x,h/np.linalg.norm(h),"full")[:len(x)]


@dataclass
class Packet:
    time:object
    moment:object
    acceleration:object
    clip:object


def read(name,d,i=0,seed=SEED):
    a=run(name)
    tau=a["main"] if d.primary_only else a["main"]+a["reserve"]
    f=arm.sense(a,d.point,d.skew)
    if d.wobble:
        t=(.5+np.arange(len(f)))*DT
        f=f+d.wobble*G*np.sin(2*np.pi*d.hz*t+d.wave)
    n=int(len(f)/2.5)
    emission=(d.phase+np.arange(n))*PERIOD
    rng=np.random.default_rng([seed,i,*name.encode("ascii")])
    mt=d.tg*sample(tau,n,d,"bridge")+d.tb
    accel=d.ag*sample(f,n,d,"accel")+d.ab
    # Adjacent correlated samples approximate the converter and IMU spectra.
    mt+=SIGMA_T*d.noise*noise(rng.standard_normal(n),[1.,.48,.019])
    accel+=SIGMA_A*d.noise*noise(rng.standard_normal(n),[1.,.21])
    clip=(abs(mt)>=ADC_NM)|(abs(accel)>=G*16.)
    mt=np.rint(np.clip(mt,-ADC_NM,ADC_NM)/LSB)*LSB
    accel=np.clip(np.rint(accel/IMU_LSB),-32768.,32767.)*IMU_LSB
    return Packet(emission+d.transit,mt,accel,clip)


def taps(x,n):
    return np.lib.stride_tricks.sliding_window_view(np.pad(x,(n-1,0),mode="edge"),n)[:,::-1]


@dataclass(frozen=True)
class Coefficients:
    weight:tuple=(NOMINAL,)
    bias:float=0.
    gap:int=0

    def predict(self,p):
        lag=np.maximum(0,np.arange(len(p.time))-self.gap)
        return (p.moment[lag]-taps(p.acceleration,len(self.weight))@self.weight-self.bias)/END


def fit(p,n=6,gap=1):
    """Use a separate unloaded movement. Never adapt on contact data."""
    k=np.flatnonzero((p.time>START+PERIOD*max(n,gap)) & ~p.clip)
    need(len(k)>100 and not any(p.clip[k[0]:]),"missing free motion")
    x=taps(p.acceleration,n)[k]
    y=p.moment[k-gap]
    u=x-x.mean(0)
    v=np.linalg.solve(u.T@u+len(u)*.12**2*np.eye(n),u.T@(y-y.mean()))
    need(np.isfinite(v).all() and abs(sum(v)-NOMINAL)<.01 and sum(abs(v))<.45,
         "unrecognised configuration")
    return Coefficients(tuple(map(float,v)),float(y.mean()-x.mean(0)@v),gap)


def window(name,r,pack):
    a=run(name)
    first=np.flatnonzero(a["touch"]>.0001)
    impact=first[0]*DT if len(first) else np.inf
    if name=="extras_other":impact=.12
    end=(int(r["stop"]) if int(r["stop"])>=0 else len(a["touch"]))*DT
    score=(pack.time>=START)&(pack.time<end)
    idle=score&(pack.time<impact)
    contact=score&(pack.time>=impact)
    return impact,end,score,idle,contact
