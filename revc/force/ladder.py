"""Read total pressure directly while keeping slower auxiliary information."""
from dataclasses import dataclass
import numpy as np

from ..held import need
from .post import SIGMA

# Typical input voltage noise, treated as independent at the nominal
# converter output rate in the first comparison. See the separate drift test.
COARSE=1.69e-6
VOLTS=4.8
RATES=np.array([8000.]*6+[7200.])


def taps(r,exc=VOLTS):
    # Two four-resistor strings. Start on the low side. The x arms put
    # their top grids together first, while the y pair reverses the order.
    # This makes the middle-to-middle voltage sum all four bends.
    a,b,c,d=r
    groups=np.array([[a[0],c[0],a[1],c[1]],[b[1],d[1],b[0],d[0]]])
    full=np.cumsum(groups,axis=1)
    return exc*(full[:,:3]/full[:,3:4]).reshape(6,-1).T


REFERENCE=np.array([.25,.5,.75]*2)


def sample(wire,strain,shift=0.,exc=VOLTS):
    resistance=wire.resist[:,:,None]*(1.+wire.gain[:,:,None]*(strain+shift))
    t=taps(resistance,exc)
    return np.column_stack((t-exc*REFERENCE,t[:,1]-t[:,4]))


def convert(v):
    quarters=v[:,:6].reshape(-1,2,3)
    a=2.*quarters[:,:,0]-quarters[:,:,1]
    b=2.*quarters[:,:,2]-quarters[:,:,1]
    moment=.5*(a-b)*[1.,-1.]
    axial=.5*(a+b)
    # The auxiliary mean is small for equal arms under symmetric loads.
    return v[:,6],moment,axial,.5*(v[:,1]+v[:,4])


def design(raw,form="six"):
    load,tilt,side,twist=convert(raw)
    z=load/.005
    t=tilt/.002
    s=side/.00010
    u=twist/.0002
    p=np.sum(t*t,axis=1)
    q=np.sum(s*s,axis=1)
    v=np.sum(s*t,axis=1)
    shape=np.column_stack((z,z*z,z*z*z))
    if form=="one": return shape
    if form=="moment": return np.column_stack((shape,t,p,z*p))
    linear=np.column_stack((z,t,s))
    if form=="linear": return linear
    base=np.column_stack((linear,z*z,z*z*z,p,z*p,q,z*q,v,z*v))
    if form=="six": return base
    products=np.column_stack((base,z[:,None]*t,z[:,None]*s))
    if form=="vectors":return products
    if form=="residual":return np.column_stack((products,u))
    if form=="cubic":
        return np.column_stack((products,(z*z)[:,None]*s,(z*z)[:,None]*t))
    raise ValueError(form)


def learn(v,truth,form="six",lam=1.e-5):
    D=design(v,form)
    # Penalize only corrections to the small-deflection result.
    basic=np.linalg.lstsq(D[:,:min(5,D.shape[1])],truth,rcond=1.e-8)[0]
    initial=np.zeros((D.shape[1],3))
    initial[:len(basic)]=basic
    weights=np.linalg.solve(D.T@D+lam*np.eye(D.shape[1]),D.T@(truth-D@initial))+initial
    return lambda x:design(x,form)@weights


def adjacent(kernel,decimation,n):
    # Noise inflation from overlapping windows of a white input, relative
    # to equally noisy but independent samples at the *output* rate.
    signal=np.asarray(kernel,dtype=float)
    n=np.asarray(n)
    k=signal@signal
    extra=np.zeros_like(n,dtype=float)
    for m in range(1,(len(signal)-1)//decimation+1):
        lag=m*decimation
        extra+=2.*np.maximum(0.,1.-m/n)*(signal[lag:]@signal[:-lag])/k
    return np.sqrt(1.+extra)


def correlation(n,all_precision=False):
    from functools import reduce
    # A third-order decimator on the auxiliary stream and an order-five
    # first stage decimating 64:1 followed by a 2:1 rectangular average.
    auxiliary=reduce(np.convolve,[np.ones(512)]*3)
    primary=np.convolve(reduce(np.convolve,[np.ones(64)]*5),np.r_[1.,np.zeros(63),1.])
    if all_precision:return adjacent(primary,128,n)
    return np.r_[adjacent(auxiliary,512,n[:6]),adjacent(primary,128,n[6:])]


@dataclass(frozen=True)
class Conversion:
    name: str="mixed"
    aux: float=COARSE
    primary: float=SIGMA
    ms: float=10.
    no_precision: bool=False
    overlap: bool=False

    def __post_init__(self):
        need(self.ms>=0. and self.aux>=0. and self.primary>=0.,"conversion")

    @property
    def sr(self):
        return RATES if self.aux!=SIGMA else np.full(7,7200.)

    def apply(self,values,source,duration):
        n=np.maximum(1.,np.floor(duration*.001*self.sr))
        if self.overlap and duration:
            factor=correlation(n,all_precision=self.aux==SIGMA)
        else:
            factor=np.ones(7)
        y=values+source*np.r_[np.full(6,self.aux),self.primary]*factor/np.sqrt(n)
        if self.no_precision: y[:,6]=y[:,1]-y[:,4]
        return y


MIX=Conversion()
FAST=Conversion("raw",ms=0.)
LOW=Conversion("simple",no_precision=True)
HIGH=Conversion("parallel",aux=SIGMA,no_precision=True)
CLEAN=Conversion("ideal",0.,0.)
LONG=Conversion("hold",ms=45.)
