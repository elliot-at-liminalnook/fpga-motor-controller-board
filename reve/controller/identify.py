"""Identify the relative response of three current sensors from terminal data.

Run on the setup host. No machine, simulation or fixture internals are inputs.
A returned calibration is a proposal. Absolute scale, safe excitation, phase
order and independent protection are outside the scope of this calculation.
"""
from dataclasses import dataclass, replace

import numpy as np


class Refusal(ValueError):
    """Supply an actionable reason for declining an identification attempt."""


def require(test, message):
    if not test:
        raise Refusal(message)


def readings(values):
    x=np.asarray(values,dtype=float)
    require(x.ndim==2 and x.shape[1]==3 and len(x) and np.isfinite(x).all(),
            'Read all three phases on the same clock and retry the incomplete capture.')
    require(np.max(np.abs(x))<2046,'A channel reached its limit. Check gain and current range.')
    return x


def hats(x, knots):
    """Compact linear interpolation, constant corrections beyond measured knots."""
    pos=np.clip(np.asarray(x),knots[0],knots[-1])
    k=np.clip(np.searchsorted(knots,pos,side='right'),1,len(knots)-1)
    fraction=(pos-knots[k-1])/(knots[k]-knots[k-1])
    table=np.eye(len(knots))
    return (1-fraction[...,None])*table[k-1]+fraction[...,None]*table[k]


@dataclass(frozen=True)
class Fit:
    zero:np.ndarray
    slope:np.ndarray
    code_A:float
    knots:np.ndarray
    correction:np.ndarray
    span:np.ndarray
    absolute:bool=False
    residual:float | None=None

    def convert(self,raw):
        x=readings(raw)-self.zero
        y=x*self.slope
        if self.knots.size:
            for i in range(3):
                y[:,i]+=np.interp(x[:,i],self.knots,self.correction[i])
        return self.code_A*y

    def inside(self,raw):
        x=readings(raw)-self.zero
        return ((x>=self.span[0]) & (x<=self.span[1])).all(axis=1)

    def anchored(self,samples,reference_A):
        """Scale by two readings from a separately calibrated U-phase instrument."""
        x=self.convert(samples)[:,0]
        ref=np.asarray(reference_A,dtype=float)
        require(not self.absolute and x.shape==ref.shape==(2,) and np.isfinite(ref).all()
                and self.inside(samples).all() and min(-ref[0],ref[1])>32*self.code_A
                and x[0]<0<x[1],'Check the reference polarity, range and certificate.')
        scale=(ref[1]-ref[0])/(x[1]-x[0])
        require(.96<scale<1.04,'Reference disagrees. Check the shunt or sensor version.')
        return replace(self,code_A=float(self.code_A*scale),absolute=True)

    def table(self,subcodes=32):
        """Signed ADC indexing plus 2048. Forbid rail codes on every use."""
        require(subcodes in (8,16,32),'Select a supported fractional scale.')
        x=np.arange(-2045,2046,dtype=float)
        z=self.convert(np.column_stack((x,x,x)))/self.code_A
        corrections=np.rint((z-x[:,None])*subcodes)
        require(np.abs(corrections).max()<32767,'Discard an unrepresentable calibration.')
        out=np.full((3,4096),-32768,dtype=np.int16)
        out[:,3:4094]=corrections.astype(np.int16).T
        return out


def zero(samples,code_A,*,inhibited,still,supported,witness):
    """Witness means an independent indication of negligible winding current."""
    require(all(x is True for x in (inhibited,still,supported,witness)),
            'Verify support, stopped motion, inhibited drive and a separate current check.')
    x=readings(samples)
    require(.000001<code_A<1 and len(x)>=512,'Check the scale and capture a longer quiet window.')
    v=x.mean(axis=0)
    require(np.max(np.abs(v))<16 and np.max(x.std(axis=0))<12,
            'A quiet input is noisy or displaced. Check connections and supply rails.')
    return Fit(v,np.ones(3),code_A,np.empty(0),np.empty((3,0)),np.zeros((2,3)))


def relative(base,trial,*,curve=False):
    """Use Kirchhoff's current law to fit one slope plus optional detail per leg.

    Fix the arbitrary common scale by setting the average slope to one. Never
    claim absolute amperes on that basis. Reserve every fifth frame for checking.
    """
    require(not base.absolute and base.residual is None,'Start with the quiet calibration.')
    raw=readings(trial)
    x=raw-base.zero
    require(len(x)>=240,'Need more independent current settings for this calibration.')
    verify=np.arange(len(raw))%5==0
    train=x[~verify]
    extent=np.vstack((train.min(axis=0),train.max(axis=0)))
    require(np.min(-extent[0])>120 and np.min(extent[1])>120,
            'Insufficient variation in both directions. Keep the last qualified setup.')
    a=train[:,:2]-train[:,2:]
    values=np.linalg.svd(a,compute_uv=False)
    require(values[-1]>.12*values[0],
            'The measurements vary in only one direction. Check for a missing phase.')
    # Constraint ds[2] = -ds[0]-ds[1]. Keep transfer monotone and close to linear.
    knots=np.array([],dtype=float)
    n=0
    design=a
    ridge=np.array([5.,5.])
    if curve:
        cap=min(1600.,float(min(-extent[0].max(),extent[1].min()))*.95)
        positive=np.unique(np.r_[np.arange(24.,cap-12,24.),cap])
        knots=np.r_[-positive[::-1],0.,positive]
        nz=(knots!=0)
        n=nz.sum()
        bases=hats(train,knots)[:,:,nz].reshape(len(train),3*n)
        design=np.column_stack((a,bases))
        ridge=np.r_[ridge,np.full(3*n,.6)]
    y=-train.sum(axis=1)
    weights=np.linalg.solve(design.T@design+np.diag(ridge**2),design.T@y)
    slope=1+np.r_[weights[:2],-weights[:2].sum()]
    correction=np.zeros((3,len(knots)))
    if curve:
        correction[:,nz]=weights[2:].reshape(3,n)
        local=slope[:,None]+np.diff(correction,axis=1)/np.diff(knots)
        require(np.max(np.abs(correction))<9 and np.min(local)>.65 and np.max(local)<1.35,
                'Inconsistent sensor response. Inspect connectors, channel order and clipping.')
    require(np.min(slope)>.94 and np.max(slope)<1.06,
            'Relative gains disagree. Check sensor markings and shunt connections.')
    fitted=replace(base,knots=knots,slope=slope,correction=correction,span=extent)
    check=fitted.convert(raw[verify]).sum(axis=1)/base.code_A
    error=float(np.sqrt(np.mean(check**2)))
    require(error<3.,'The three readings do not balance on fresh points. Inspect wiring and timing.')
    return replace(fitted,residual=error)
