"""An electrical continuity comparison. Common code histories cannot prove independence."""
from dataclasses import dataclass
import numpy as np
from . import checks as c


def take(table):
    """Central window and lookback both end at sample 18 of the *prior* carrier."""
    if table.ndim!=3 or table.shape[1:]!=(25,3):raise ValueError('ADC geometry')
    prior=table[:-1].astype(np.int32,copy=False).reshape(-1,3)
    out=np.zeros_like(table,dtype=np.int32)
    if len(prior):
        out[1:].reshape(-1,3)[6:]=prior[:-6]
        out[1,:6]=prior[0]     # no known preceding tail
    return out


def angle_shift(a,period):
    return c.distance(a,c.lag(a,period))


def motion_test(sig,n):
    # No wrap ambiguity is accepted as proof. Compare mismatch on the
    # circle. A whole turn of missing movement can be invisible.
    sensor=sig.angle-c.lag(sig.angle,n)
    output=sig.optical-c.lag(sig.optical,n)
    rate=c.units(c.accumulated(sig.motion,n)/3.)
    residual=c.distance(rate,sensor)
    # Do not give the first instantaneous velocity an entire history.
    residual[:n]=0
    return c.distance(sensor,output),residual


def indicators(sig,triples):
    if len(sig.angle)!=len(triples):raise ValueError('sequence length')
    view=take(triples)
    # First and second current differences across *and* inside pulse
    # boundaries. The first sample has no measured predecessor.
    flat=view.reshape(-1,3)
    diff=np.diff(flat,axis=0,prepend=flat[:1])
    jerk=np.diff(diff,axis=0,prepend=diff[:1])
    def peak(v):return np.max(abs(v.reshape(view.shape)),axis=(1,2))
    velocity=angle_shift(sig.angle,12)
    plateau=(np.ptp(view,axis=1)==0).all(axis=1)
    plateau[:2]=False
    out=dict(jump=peak(diff),kink=peak(jerk),motion_flat=np.where(plateau,velocity,0),
             frozen_voltage=np.where(plateau,c.distance(c.units(sig.motion),0),0))
    # Address 12, 48 and 144 periods. They span 200, 800 and 2400 us.
    for n in (12,48,144):
        out['travel'+str(n)],out['rates'+str(n)]=motion_test(sig,n)
    out['coincidence']=np.where(c.repeated(sig.raw)>=8,out['rates48'],0)
    return out
