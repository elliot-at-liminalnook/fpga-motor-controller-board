"""Host proposal from two unloaded runs. No control, motion or authority output."""
from dataclasses import dataclass
import numpy as np
from .identify import require


@dataclass(frozen=True)
class LowLoad:
    serial:np.ndarray
    position:np.ndarray        # raw AS5047, sensor direction as configured
    voltage:np.ndarray         # reconstructed q, after compensated switch timing
    q:np.ndarray
    u:np.ndarray
    command:np.ndarray
    limited:np.ndarray
    fresh:bool


def estimate(record,sign,pairs,resistance):
    r=record
    n=len(r.serial)
    require(sign in (-1,1) and 1<=pairs<=64 and .001<=resistance<=5.,
            'Load a signed, independently calibrated winding profile.')
    require(r.fresh is True and 400<=n<=20000 and r.position.dtype.kind in 'iu' and
            r.serial.dtype.kind in 'iu' and all(x.shape==(n,) and np.isfinite(x).all()
                  for x in (r.serial,r.position,r.voltage,r.q,r.u,r.command,r.limited)) and
            np.all(np.diff(r.serial.astype(np.int64))==1) and
            r.position.min()>=0 and r.position.max()<16384 and not np.any(r.limited),
            'Save a continuous, unclipped 20 kHz recording with valid encoder data.')
    require(abs(r.command).max()<=.06 and abs(r.voltage).max()<60. and
            max(abs(r.q).max(),abs(r.u).max())<10. and
            max(abs(np.mean(r.q)),abs(np.mean(r.u)))<1.,
            'Too much load or current variation. Leave the existing profile in place.')
    x=np.unwrap(r.position.astype(float)*2.*np.pi/16384.)*sign
    delta=np.diff(x)
    travel=x[-1]-x[0]
    require(abs(travel)>=3. and abs(travel)*pairs>=12.*np.pi and
            abs(delta).max()*pairs<=.48 and np.min(delta*np.sign(travel))>0. and
            np.std(delta)<.25*abs(np.mean(delta)),
            'Need one direction at a consistent rate. Check angle records and speed.')
    return float(1.5*50.e-6*np.sum((r.voltage-resistance*r.q)[:-1])/travel),travel


def suggest(prior,positive,negative):
    a,u=positive
    b,v=negative
    require(0.<prior<10. and np.isfinite([a,u,b,v]).all() and u>0. and v<0. and
            min(a,b)>0. and abs(a-b)<=.015*prior,
            'Directions disagree. Recheck angle, voltage scale, drag and load.')
    change=(a+b)*.5/prior-1.
    require(max(abs(a/prior-1.),abs(b/prior-1.))<=.06,
            'Large magnetic change. Stop and verify the motor and voltage measurement independently.')
    return prior if abs(change)<.005 else prior*(1.+change)
