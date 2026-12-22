"""Passive check of a station recording. This can refuse, never authorize."""
from dataclasses import dataclass
import numpy as np
from .identify import require


@dataclass(frozen=True)
class Prior:
    bound:str
    captured:str
    dt:float
    delay:float
    angle:np.ndarray
    line:np.ndarray
    calibrated:np.ndarray
    stop:bool
    clamp:bool
    isolated:bool


def measures(p):
    require(type(p.bound)is str and p.bound.strip() and p.bound==p.captured and
            p.clamp is True and p.stop is True and p.isolated is True,
            'Keep the drive off. A separate monitor must confirm restraint, isolation and standstill.')
    n=len(p.angle)
    require(type(p.dt)is float and type(p.delay)is float and 0.<p.dt<=.0005 and
            0.<=p.delay<=.0005 and 50<=n<=2000 and .024<=p.dt*(n-1)<=.060
            and p.line.shape==(n,3) and p.calibrated.shape==(3,) and p.angle.shape==(n,)
            and p.angle.dtype.kind in 'ui' and np.min(p.angle)>=0 and np.max(p.angle)<65536 and
            np.isfinite(p.calibrated).all() and np.isfinite(p.line).all() and np.max(abs(p.line))<60.,
            'Require recent synchronized shaft and terminal readings with calibrated zero.')
    t=(np.arange(n)-(n-1)*.5)*p.dt
    x=np.unwrap(p.angle.astype(float)*(2*np.pi/65536.))
    speed=(x-x.mean())@t/(t@t)
    v=p.line-p.calibrated
    return dict(slope=float(speed),span=float(np.ptp(x)),
           end=float(np.mean(x[-5:])-np.mean(x[:5])),
           line_peak=float(np.max(abs(v))),line_rms=float(np.sqrt(np.mean(v*v))))


def alarm(p):
    m=measures(p)
    if abs(m['slope'])>.10 or m['span']>.012 or abs(m['end'])>.004:
        return 'The shaft appears to move. Check support and the mechanical connection.'
    if m['line_rms']>.006 or m['line_peak']>.015:
        return 'The motor is generating voltage or picking up interference. Check isolation and support.'
    return ''
