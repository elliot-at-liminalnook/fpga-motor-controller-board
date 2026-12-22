"""Mechanical estimates from recordings. No hardware access or limits inference.

Model T=J*d²x/dt²+b*dx/dt+c*sign(dx/dt)+d. All estimates inherit the
scale of the supplied torque proxy. A change in known inertia can test it.
"""
from dataclasses import dataclass
from functools import lru_cache
import numpy as np
from .identify import require


@dataclass(frozen=True)
class Motion:
    unit:str                    # same assembly and timebase
    trial:int
    dt:float
    position:np.ndarray          # unwrapped radians
    effort:np.ndarray            # estimated motor torque in N m
    valid:bool

    def check(self):
        n=len(self.position)
        require(type(self.unit)is str and self.unit.strip() and type(self.trial)is int and
                self.trial>=0 and self.valid is True and 25e-6<=self.dt<=.001 and
                self.position.shape==self.effort.shape==(n,) and
                n<=100000 and n*self.dt>=.28 and
                np.isfinite(self.position).all() and np.isfinite(self.effort).all() and
                np.max(abs(self.position))<20. and np.max(abs(self.effort))<100. and
                np.max(abs(np.diff(self.position)))<.2,
                'Use intact synchronized angle and effort recordings from one supported service sweep.')


@lru_cache(maxsize=48)
def weights(n,dt,kind):
    """Return centered derivative, second derivative and effort weights.

    The weak form integrates against a compact window with its value and
    first derivative zero at the ends. The alternative is a conventional
    local cubic fit. Both are exact on quadratics with the given timestamps.
    """
    require(4<=n<=4096 and 25e-6<=dt<=.001,
            'Use enough points across the measurement window.')
    u=np.arange(-n,n+1,dtype=float)/n
    t=n*dt*u
    if kind=='weak':
        q=1-u*u
        w=q**4
        first=u*q**3
        second=(7*u*u-1)*q*q
        # Eliminate discrete DC error without changing endpoint weights.
        second-=w*(np.sum(second)/np.sum(w))
    elif kind=='cubic':
        # Savitzky-Golay derivatives using a third-degree polynomial.
        co=np.linalg.pinv(np.vander(u,4,increasing=True))
        w,first,second=co[:3]
    else:raise ValueError('Unknown dynamics fit')
    windows=np.column_stack((first/(first@t),second/(second@(.5*t*t)),w/w.sum()))
    windows.setflags(write=False)
    return windows


def moments(record,radius=.02,kind='weak'):
    record.check()
    dt=record.dt
    require(.004<=radius<=.045,'Check the duration of the mechanical fitting window.')
    n=round(radius/dt)
    hop=max(1,round(.004/dt))
    basis=weights(n,dt,kind)
    centers=np.arange(n,len(record.position)-n,hop,dtype=int)
    def blocks(y):return np.lib.stride_tricks.sliding_window_view(y,2*n+1)[::hop]
    # Centering avoids amplification of a large coordinate origin.
    x=blocks(record.position)-record.position[centers,None]
    v,acc=(x@basis[:,:2]).T
    torque=blocks(record.effort).copy()@basis[:,2]
    # A window crossing a reversal has no single sliding direction.
    width=max(2,n//2)
    f=(record.position[centers+width]-record.position[centers])/(dt*width)
    b=(record.position[centers]-record.position[centers-width])/(dt*width)
    useful=(abs(v)>1.1)&(f*b>0.)&(np.sign(v)==np.sign(f))&(abs(f)>.45)&(abs(b)>.45)
    return centers*dt,acc,v,torque,useful


def align(series,dt,delay):
    """Align a later effort aperture to position, for offline fitting only.

    First and last two samples can use endpoint extension. They must be
    outside the centers used for point validation.
    """
    require(series.ndim==1 and len(series)>=5 and np.isfinite(series).all()
            and 25.e-6<=dt<=.001 and abs(delay)<=2.*dt,
            'Check the measurement timestamps before identifying friction.')
    index=np.arange(len(series))
    return np.interp(index-delay/dt,index,series)


@dataclass(frozen=True)
class Estimate:
    unit:str
    trial:int
    inertia:float               # kg m²
    viscous:float               # N m per rad/s
    sliding:float               # N m
    bias:float                  # N m
    fitted:int
    held:int
    condition:float
    residual:float
    validation:float

    def reason(self):
        if self.inertia<=0 or self.condition>25.:
            return 'The sweep cannot distinguish drag from inertia. Review coupling, timing and travel.'
        if self.validation>.18 or self.residual>.18:
            return 'Effort is inconsistent across the sweep. Check contact, drag, play and sensor alignment.'
        if self.sliding<-.001 or self.viscous<-.0001:
            return 'The load appears to supply energy. Inspect external motion and sensing before fitting.'
        return ''


def fit(record,radius=.02,kind='weak',outliers=2):
    t,a,v,y,take=moments(record,radius,kind)
    span=len(record.position)*record.dt
    train=take&(t<span*.68-radius)
    held=take&(t>span*.68+radius)
    require(np.count_nonzero(train)>=28 and min(np.sum(v[train]>0),np.sum(v[train]<0))>=6
            and np.count_nonzero(held)>=8,
            'No independent moving segment. Check the signal, the travel and the mechanical connection.')
    design=np.column_stack((a,v,np.sign(v),np.ones_like(v)))
    X=design[train];z=y[train]
    scale=np.linalg.norm(X,axis=0)
    require(min(scale)>1.e-6 and np.linalg.norm(z)>1.e-6 and outliers in (0,1,2,3,4),
            'The motion is too small to estimate the attached load.')
    B=X/scale
    condition=np.linalg.cond(B)
    require(np.isfinite(condition) and condition<1.e4,
            'The motion cannot separate inertia, sliding and speed-dependent friction.')
    w=np.ones(len(z))
    for _ in range(1+outliers):
        result=np.linalg.lstsq(B*w[:,None],z*w,rcond=1.e-10)[0]/scale
        err=abs(X@result-z)
        # Bound influence of isolated disturbances, retain them in scoring.
        w=np.sqrt(np.minimum(1.,2.25*np.median(err)/np.maximum(err,1e-12)+1.e-6))
    def relative(index):
        return np.linalg.norm(design[index]@result-y[index])/max(1.e-8,np.linalg.norm(y[index]))
    return Estimate(record.unit,record.trial,*map(float,result),int(train.sum()),int(held.sum()),
                    float(condition),float(relative(train)),float(relative(held)))


@dataclass(frozen=True)
class Added:
    mass_kg:float
    inner_m:float
    outer_m:float
    tolerance:float

    def change(self):
        require(0.<self.mass_kg<=1. and 0.<=self.inner_m<self.outer_m<=.25
                 and 0.<self.tolerance<.2,'The reference mass, radii or tolerance are missing.')
        return self.mass_kg*(self.outer_m**2-self.inner_m**2)


def ratio(inner,outer,reference):
    require(inner.unit==outer.unit and inner.trial!=outer.trial and
            np.isfinite([inner.inertia,outer.inertia]).all() and outer.inertia>inner.inertia>0.,
            'Reference inertia did not increase. Verify unit identity, friction, fixture and direction.')
    return (outer.inertia-inner.inertia)/reference.change()


def witness(inner,outer,reference):
    k=ratio(inner,outer,reference)
    for item in (inner,outer):
        require(not item.reason(),item.reason())
    require(abs(k-1.)+reference.tolerance<=.05,
            'The inferred torque scale differs from the reference. Inspect the current, timing and mount.')
    return k
