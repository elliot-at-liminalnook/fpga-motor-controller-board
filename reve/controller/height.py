"""Service-side lever-arm identification. No motor output or trusted physical direction."""
from dataclasses import dataclass
import numpy as np

from .identify import require

GRAVITY=9.80665


@dataclass(frozen=True)
class Data:
    clock:np.ndarray              # sample times from one monotonic capture domain
    rad_s:np.ndarray
    forward:np.ndarray
    counts:np.ndarray
    valid:bool
    upright_rad:float


@dataclass(frozen=True)
class Estimate:
    lever:float
    delta:float
    rms:float
    excitation:float
    intervals:int

    def warning(self):
        if self.excitation<2. or self.intervals<24:
            return 'Too little measured rotation to identify the mounting height.'
        if self.delta>.020 or self.rms>.065:
            return 'Wheel and body movement disagree. Check for slipping or a loose sensor.'
        if not .015<=self.lever<=.4:
            return 'Estimated sensor height is outside the installation profile.'
        return ''


def moments(row,radius,resolution,width=.29):
    t=row.clock
    v=row.rad_s
    f=row.forward
    q=row.counts
    require(row.valid is True and .05<=radius<=.12 and
          2000<=resolution<=20000 and abs(row.upright_rad)<.10,
          'Review sensor sign, wheel size, level reference and timestamp quality.')
    require(len(t)>=2000 and len(t)<=20000 and all(x.shape==(len(t),) and
              np.isfinite(x).all() for x in (t,v,f,q)) and q.dtype.kind=='i' and
              np.max(np.abs(v))<3. and np.max(np.abs(f))<20.,
            'Missing or invalid recordings. Check the stationary reference.')
    dt=(t[-1]-t[0])/(len(t)-1)
    require(.0003<=dt<=.0012 and np.max(abs(np.diff(t)-dt))<=2.e-6
            and np.max(abs(np.diff(q.astype(float))))<=6.,
           'Sampling clock or wheel count jumped. Check that the records share a timebase.')
    pitch=row.upright_rad+np.r_[0.,np.cumsum(.5*dt*(v[1:]+v[:-1]))]
    require(np.max(np.abs(pitch))<=.4,'Outside the small rotation range.')
    x=(q.astype(float)-float(q[0]))*(radius*2*np.pi/resolution)
    # Integrate accelerations by parts. Both weight and slope vanish
    # at the endpoints. Work on overlapping windows for noise rejection.
    n=round(width/dt)
    w=np.pi/(n*dt)
    z=w*np.arange(n+1)*dt
    a=np.sin(z)
    weight=a**4
    rate=4.*w*a**3*np.cos(z)
    curvature=4.*w*w*(3.*a*a-4.*a**4)
    result=[]
    for i in range(0,len(t)-n,n//2):
        loc=slice(i,i+n+1)
        center=i+n//2
        angular=-rate@v[loc]
        wheel=curvature@(x[loc]-x[center])
        body=weight@(f[loc]+GRAVITY*np.sin(pitch[loc]))
        result.append((angular,body-wheel))
    return np.asarray(result)/weight.sum()


def fit(blocks):
    # Estimate the angular coefficient after removing offset and
    # slow drift. This is conditional on the wheels rolling without slip.
    t=np.linspace(-1.,1.,len(blocks))
    design=np.stack((np.ones_like(t),t),axis=1)
    residual=blocks-design@np.linalg.lstsq(design,blocks,rcond=None)[0]
    motion,forward=residual.T
    strength=motion@motion
    slope=float(motion@forward/max(strength,1.e-12))
    return slope,float(np.mean((forward-slope*motion)**2)**.5),float((strength/len(t))**.5)


def height(row,radius=.0855,resolution=3200):
    table=moments(row,radius,resolution)
    require(len(table)>=16,'Need a longer stationary and rocking record.')
    coefficient,rms,excitation=fit(table)
    halves=np.array_split(table,2)
    (a,_,u),(b,_,v)=map(fit,halves)
    return Estimate(coefficient-radius,abs(a-b),rms,min(u,v,excitation),len(table))
