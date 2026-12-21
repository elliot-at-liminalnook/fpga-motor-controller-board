"""Drive the actual C observer with a separately sampled electronic transfer."""
import ctypes as ct
from dataclasses import dataclass,replace
from functools import lru_cache

import numpy as np

from . import aperture as ap
from . import relative as rf
from .cohort import rng
from .compile import build
from .records import check,OUT,EVIDENCE

CPP='reve/lab/meter.cpp'
INPUTS=[*ap.INPUTS,*rf.INPUTS,__file__,CPP,'reve/controller/linearize.h',ap.__file__,
        EVIDENCE/'aperture.json',EVIDENCE/'calibration.json',EVIDENCE/'instrument.json']
HEADER='''peak steady_peak field_peak instant mean observed mean_u
          band sensor_band worst sse i2 power balance extreme noise_probe
          limited age spare hold abs95'''.split()
SIGNALS='seconds request actual_q estimate_q actual_u estimate_u peak i2 watts vq vu limited'.split()


def compile_meter():
    return build('meter',[CPP],shared=True)


def attach(program=None):
    lib=ct.CDLL(str(program or OUT/'bin/meter.so'))
    vec=lambda dt: np.ctypeslib.ndpointer(dtype=dt,flags=('C_CONTIGUOUS','ALIGNED'))
    lib.measure.argtypes=[vec(np.float64),ct.c_int,vec(np.float32),ct.c_int,vec(np.int16),
                           ct.c_int,ct.c_uint64,vec(np.float64),ct.c_int,ct.c_void_p,ct.c_int]
    lib.measure.restype=ct.c_int
    return lib.measure


@dataclass(frozen=True)
class Capture:
    model:str='M83'
    motion:float=12.
    angle:float=.705
    target:float=.05
    approach:float=0.
    # Acquisition and PWM
    c:int=3
    mode:int=2
    samples:int=75
    used:int=50
    delay_us:float=6/42
    lag_us:float=6/42
    skew_us:float=0.
    # Physical extras: residual switching error in each raw sense voltage
    # in equivalent amperes, normalized voltage response and channel timing.
    lead_us:float=1.
    filter_us:float=1.2
    amplifier_us:float=.15
    hold_us:float=0.
    even_A:float=0.
    odd_A:float=0.
    tau_us:float=.2
    injection_A_V:float=0.
    common_ns:float=0.
    difference_ns:float=0.
    extra_gain:float=0.
    correlation:float=.01
    # Observed mechanical position and speed
    angle_rad:float=0.
    rate_error:float=0.
    counts:int=0
    # Provisional feedback configuration
    rate:float=1100.
    R_error:float=0.
    L_error:float=0.
    K_error:float=0.

    @property
    def job(self):
        return 'P' if self.model=='P' else 'H'

    def args(self,hardware,code):
        x=ap.machine(self.model,self.motion)
        return np.array([x.R,x.L,x.K,x.pairs,x.V,x.speed,self.angle,
             self.lead_us*1e-6,self.filter_us*1e-6,self.amplifier_us*1e-6,
             self.hold_us*1e-6,self.even_A,self.odd_A,self.tau_us*1e-6,
             hardware.code,hardware.short,self.correlation,self.injection_A_V,
             self.c,self.mode,self.samples,self.used,self.delay_us*1e-6,self.lag_us*1e-6,
             self.skew_us*1e-6,self.rate,x.R*(1+self.R_error),x.L*(1+self.L_error),
             x.K*(1+self.K_error),self.angle_rad,self.rate_error,
             code,hardware.code*2048,x.limit,self.approach,self.target,
             self.common_ns*1e-9,self.difference_ns*1e-9,self.extra_gain,self.counts],
            dtype=np.float64)


@dataclass(frozen=True)
class Path:
    physical:rf.Hardware
    actual:np.ndarray
    correction:np.ndarray
    code:float


def front(hardware,temperature):
    # Samples spanning each code of an unperturbed 12 bit grid. Linear
    # interpolation in the fixture approximates the physical transfer only.
    grid=np.repeat(np.arange(-2048,2049)[:,None],3,axis=1)
    e=hardware.analog(grid*hardware.code,temperature)-grid
    return np.ascontiguousarray(e.T,dtype=np.float32)


def polish(d,T,observations,zero=None):
    base=dict(rf.identify(d,observations))
    if zero is not None:
        fresh=rf.alg.zero(zero,d.code,inhibited=True,still=True,supported=True,witness=True)
        base['fresh']=fresh
        for k,name in [('curve','relative'),('curve+ref','recheck')]:
            base[name]=replace(base[k],zero=fresh.zero) if base[k] is not None else None
    actual=front(d,T)
    return {k:(None if v is None else Path(d,actual,v.table(),v.code_A)) for k,v in base.items()}


@lru_cache(maxsize=128)
def calibrate(job,kind,lot,index,T,other=False):
    d=rf.draw(job,kind,lot,index,other)
    settings=rf.setting(d,rng(lot,index,'calibration'))
    fresh=d.quiet(T,rng(lot,index,'calibration',T+100))
    return polish(d,T,settings,fresh if kind!='hall' or job!='P' else None)


def simulate(fn,setting,path,seed,trace=False):
    if path is None:
        return {'stop':-10}
    args=setting.args(path.physical,path.code)
    out=np.empty(len(HEADER))
    wave=np.empty((2400,len(SIGNALS))) if trace else None
    ec=fn(args,args.size,path.actual,path.actual.size,path.correction,path.correction.size,
           seed,out,out.size,wave.ctypes.data if trace else None,0 if wave is None else wave.size)
    check(ec>=0,'simulation invalid '+str(ec))
    check(np.isfinite(out).all(),'non-finite feedback')
    result={'stop':ec,**dict(zip(HEADER,map(float,out),strict=True))}
    if trace:
        check(ec==0 and np.isfinite(wave).all(),'partial trace')
        result['series']=dict(zip(SIGNALS,wave.T,strict=True))
    return result
