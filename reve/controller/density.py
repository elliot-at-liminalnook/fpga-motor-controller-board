"""Offline mapping of raw ADC codes using a pair of capacitor transients.

The only inputs are observations. Capacitor value, winding currents, device
spread and the excitation's true endpoints remain outside this implementation.
This is a factory fit proposal. It cannot authorize a drive.
"""
from dataclasses import dataclass

import numpy as np

from .identify import require

SIZE=4096
STEPS=np.arange(1,SIZE,dtype=float)
X=STEPS/SIZE
RAW=np.arange(SIZE,dtype=float)-2048
REGION=(X>=.05)&(X<=.95)


@dataclass(frozen=True)
class Ladder:
    correction:np.ndarray
    disagreement:float
    p95:float
    largest:float
    samples:int


def normalize(data):
    """Remove the arbitrary slope and intercept of the voltage fit."""
    t=X[REGION]-.5
    v=data[REGION]
    slope=float(t@v/(t@t))
    require(.85<slope<1.15,'Review reference levels and input range.')
    return .5+(data-v.mean())/slope


def estimate_counts(h):
    h=np.asarray(h,dtype=float)
    require(h.shape==(2,SIZE) and np.isfinite(h).all() and (h>=0).all(),
            'Repeat both directions of the voltage check.')
    n=h.sum(axis=1)
    require(n.min()>=50000 and n.max()<=2**30,'Check the duration of the voltage capture.')
    up=np.cumsum(h[0])[:-1]/n[0]
    down=np.cumsum(h[1,::-1])[::-1][1:]/n[1]
    require(np.min(np.minimum(up,down)[REGION])>.001 and
            np.max(np.maximum(up,down)[REGION])<.995 and
            np.mean((h.sum(axis=0)==0)[200:-200])<.02,
            'ADC range incomplete. Check both directions and the sampling clock.')
    return up,down


def pair(up,down,method='both'):
    """Recover transition fractions up to an affine scale and offset.

    Counts below the threshold on a rise and above it on a fall give
    elapsed times relative to their respective sweep durations.
    """
    def line(t,y):
        a,b=np.linalg.lstsq(np.c_[np.ones(REGION.sum()),t[REGION]],
                            np.log(y[REGION]),rcond=None)[0]
        require(-12<b< -1,'Voltage sweep rate outside the test profile.')
        return [a,b]
    p=np.array(line(up,1-X)+line(down,X))
    def solve(p):
        high=np.exp(p[0]+p[1]*up)
        low=np.exp(p[2]+p[3]*down)
        return high,low
    require(method in ('both','up','down','mean'),'Unknown converter test.')
    if method=='both':
        for _ in range(9):
            high,low=solve(p)
            J=np.column_stack([high,up*high,low,down*low])[REGION]
            update,_,rank,_=np.linalg.lstsq(J,1-high[REGION]-low[REGION],rcond=None)
            require(rank==4 and np.max(abs(update))<1.,'Rise and fall disagree. Check the source.')
            p+=update
            if np.max(abs(update))<1.e-10:break
        require(np.max(abs(update))<1.e-6,'Unstable fit. Check monotonic voltage and noise.')
    high,low=solve(p)
    a,b=normalize(1-high),normalize(low)
    mismatch=(a[REGION]-b[REGION])*SIZE
    # At the upper rail the charging waveform moves more slowly. Give its
    # evidence more weight there. Use the falling waveform near the lower rail.
    raw={'both':(X*(1-high)+(1-X)*low),'up':a,'down':b,'mean':(a+b)/2}[method]
    return normalize(raw),mismatch


def smooth_codes(delta,width):
    """Limit interpolation slope without changing the C validation bounds."""
    require(0<=width<=12,'Review smoothing length.')
    if width:
        window=round(4*width)
        g=np.exp(-.5*(np.arange(-window,window+1)/width)**2)
        delta=np.convolve(np.pad(delta,window,mode='edge'),g/g.sum(),mode='valid')
    n=np.arange(len(delta))*.41
    def roof(x):
        return np.maximum(np.maximum.accumulate(x+n)-n,
                          np.maximum.accumulate((x-n)[::-1])[::-1]+n)
    # Halfway between upper and lower 0.41-Lipschitz envelopes. Leave room
    # for gain and rounding before enforcing the existing half-count bound.
    return .5*(roof(delta)-roof(-delta))


def learn(h,method='both',width=1.,limit=.6):
    a,b=estimate_counts(h)
    y,e=pair(a,b,method)
    err=(y-X)*SIZE
    rms=float(np.sqrt(e@e/e.size))
    p95=float(np.quantile(abs(e),.95))
    peak=float(max(abs(err[REGION])))
    require(rms<limit and peak<8.,'Check ramp consistency, supply ripple and ADC calibration.')
    center=np.interp(np.arange(SIZE)+.5,STEPS[REGION],err[REGION])
    # Interior code centers are averages of successive transition levels.
    return Ladder(smooth_codes(center,width),rms,p95,peak,int(np.sum(h)))


def bank(histograms,**kw):
    observations=np.asarray(histograms)
    require(observations.shape==(3,2,SIZE),'Verify all three current-readout converters.')
    return [learn(item,**kw) for item in observations]


def reduce_count(counts,maps):
    """Return mean corrected codes. The caller supplies observed histograms."""
    n=np.asarray(counts,dtype=float)
    require(n.shape[-2:]==(3,SIZE) and np.isfinite(n).all() and n.min()>=0 and
            np.min(n.sum(axis=-1))>=512 and n[...,:3].sum()+n[...,4094:].sum()==0,
            'Incomplete or clipped current readings. Check range and support.')
    data=np.stack([RAW+t.correction for t in maps])
    return np.sum(n*data,axis=-1)/n.sum(axis=-1)


def tables(maps,dark_counts,slopes):
    """Build tables for the nominal scale, preserving the old C limits."""
    gain=np.asarray(slopes)
    require(gain.shape==(3,) and (.95<gain).all() and (gain<1.05).all(),
            'Gain does not match the current range. Check the sensor installation.')
    z=reduce_count(dark_counts,maps)
    require(z.shape==(3,) and max(abs(z))<24.,'Quiet current changed. Recheck the sensor.')
    y=np.stack([RAW+t.correction for t in maps])
    delta=np.rint(((y-z[:,None])*gain[:,None]-RAW)*32)
    require(np.max(abs(delta))<=5120 and np.max(abs(delta[:,2048]))<=1024 and
            np.max(abs(np.diff(delta,axis=1)))<=16,'Correction exceeds the installed limits.')
    out=delta.astype(np.int16)
    out[:,:3]=-32768
    out[:,4094:]=-32768
    return out


def bridge(maps,counts,station,nominal):
    """Two plateaus in each direction on the UV and UW test pairs.

    The station must have isolated and restrained the motor separately. Each
    reference is a measurement in the common series path, positive into U.
    A shared reference error remains invisible.
    """
    seen=reduce_count(counts,maps)
    require(1.e-6<nominal<1.,'Check nominal amperes per code.')
    actual=np.asarray(station)/nominal
    require(seen.shape==(2,2,3) and actual.shape==(2,2) and np.isfinite(actual).all() and
            np.max(actual[:,0])< -60 and np.min(actual[:,1])>60,
            'Check the two independent readings and test direction.')
    diff=seen[:,1,:]-seen[:,0,:]
    span=actual[:,1]-actual[:,0]
    active=np.array([diff[0,1],diff[1,2]])
    off=np.array([diff[0,2],diff[1,1]])
    require(np.min(diff[:,0])>110 and np.max(active)< -110 and max(abs(off))<.4,
            'Check U, V and W identity, the idle return and reference polarity.')
    vu=span/diff[:,0]
    gain=np.r_[vu.mean(),-span/active]
    require(abs(vu[1]-vu[0])<.004 and max(abs(gain-1.))<.04,
            'The two reference sweeps disagree. Verify the range and setup.')
    return gain
