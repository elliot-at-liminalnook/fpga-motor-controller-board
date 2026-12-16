"""Screen possible two-rail bending beams against published span signals.

Dimensions in mm, stiffness in N/mm, rigidity in MPa. This is a
parameterized section, not a reverse engineered manufacturing drawing.
Both stiffness and parasitic sensitivity get independent checks.
"""
from dataclasses import dataclass,replace
from functools import lru_cache

import numpy as np
from scipy.optimize import brentq
from scipy.special import roots_legendre

from ..held import need
from . import GF


@dataclass(frozen=True)
class Beam:
    name: str
    length: float      # full body
    depth: float       # dimension along vertical, normal to face
    width: float       # width in active part
    pitch: float       # between narrowest hinges
    lever: float       # load coordinate from centre
    halfslot: float    # flat half opening
    thin: float        # minimum web in a hinge
    end: float         # length occupied by each mounting tab
    wide: float        # tab width
    span: float        # full-scale N
    signal: float      # advertised mV/V
    tolerance: float
    E: float=69000.
    nu: float=.33
    factor: float=2.0  # constantan-like gauge factor
    window: float=1.4  # active length

    @property
    def r(self):
        return .5*self.depth-self.thin

    @property
    def half(self):
        return .5*self.pitch+self.r

    def aperture(self,x):
        """Half-opening cut by the two circles and a connecting slot."""
        need(0.<self.halfslot<self.r<.5*self.depth and self.pitch>2*self.r,
             "beam section")
        a=abs(x)-.5*self.pitch
        return np.sqrt(np.maximum(np.where(a<0.,self.halfslot**2,0.),self.r**2-a*a))

    def net(self):
        """Body-only estimate. Omit sealant, strain grids, wires, screws."""
        x,w=quadrature(self,80)
        gross=(self.length*self.width+2*self.end*(self.wide-self.width))*self.depth
        volume=gross-2*self.width*(self.aperture(x)@w)-4*np.pi*1.45**2*self.depth
        return volume*.0027


# Only the outside, visible slot pitch on TAL221, and full scale
# information are treated as catalogue data. Internal radii, tab
# constraint, thickness, gauges and actual material are open.
SMALL=Beam("3132",45.,5.95,9.25,7.,14.75,1.28,.55,11.,9.25,780.*GF,.8,.1)
MID=Beam("TAL221",47.,6.,7.6,20.,20.,1.33,.50,7.,12.,1500.*GF,1.,.15)


@lru_cache(maxsize=32)
def points(n):
    return roots_legendre(n)


def quadrature(b,n):
    """Split each half at the flats and notch centres."""
    z,w=points(n)
    half=.5*b.pitch
    bounds=np.array([0.,half-np.sqrt(b.r**2-b.halfslot**2),half,b.half])
    u=.5*np.diff(bounds)[:,None]
    x=(bounds[:-1,None]+u*(1.+z)).ravel()
    a=(u*w).ravel()
    return np.r_[-x,x],np.r_[a,a]


def strain_row(b,x,a,side,section):
    """Map right-end force, shear and moment into outer longitudinal strain."""
    t=b.depth/2.-a
    y=side*(b.depth-t)*.5
    # At a section, the external moment includes x*V + y*N.
    g=np.column_stack((y,b.lever-x,np.ones(len(x))))
    if section:
        v=np.zeros((len(x),3))
        v[:,0]=1.
        return v/(b.width*b.E*t[:,None])-side*6*g/(b.width*b.E*t[:,None]**2)
    return t,g


def flexibility(b,x,w,side,aperture=None):
    """Castigliano compliance of one rail referred to the contact point.

    Rigid mounting blocks. Combine axial, shear and bending strain
    energy. Integrate over vertical sections. No notch factors.
    """
    a=b.aperture(x) if aperture is None else np.full(len(x),aperture)
    t,g=strain_row(b,x,a,side,False)
    ea=b.width*b.E*t
    shear=5./6./(2*(1.+b.nu))
    c=np.sum(w/ea)
    result=g.T@((12*w/(ea*t*t))[:,None]*g)
    result+=np.diag([c,c/shear,0.])
    return result


@dataclass
class Transfer:
    compliance: np.ndarray
    portions: np.ndarray
    gauges: np.ndarray

    @property
    def stiffness(self):
        return 1./self.compliance[1,1]

    def response(self,f,factor=2.,errors=0.):
        """Two possible half bridge taps, relative to excitation.

        Force vector ordered as shear along beam, closing force, and
        moment at load point in N mm. Return differential and common
        signals relative to the unloaded ideal half supply.
        """
        strain=np.einsum("gi,...i->...g",self.gauges,f)
        r=1.+factor*(1.+np.asarray(errors))*strain
        ratio=r[...,1::2]/(r[...,::2]+r[...,1::2])-.5
        return np.stack((ratio[...,0]-ratio[...,1],ratio.sum(axis=-1)),axis=-1)


def elastic(b,n=64,shift=(0.,0.,0.,0.)):
    x,w=quadrature(b,n)
    rails=[1,-1]
    flex=np.array([flexibility(b,x,w,s) for s in rails])
    stiffness=np.linalg.inv(flex)
    compliance=np.linalg.inv(stiffness[0]+stiffness[1])
    force=stiffness@compliance
    z,a=points(n)
    readings=[]
    for j,dx in enumerate(shift):
        side=rails[j%2]
        u=(.5*b.pitch if j>=2 else -.5*b.pitch)+dx+.5*b.window*z
        need(max(abs(u))<b.half,"gauge misses rail")
        r=strain_row(b,u,b.aperture(u),side,True)
        readings.append(.5*a@r@force[j%2])
    return Transfer(compliance,force,np.array(readings))


def rating(b,n=64):
    return elastic(b,n).response([0.,b.span,0.],b.factor)[0]*1.e3


@lru_cache(maxsize=32)
def compatible(b,relative=1.,n=64):
    """Find one possible thickness. This inverse is not unique."""
    def fn(t): return rating(replace(b,thin=t),n)-b.signal*relative
    t=brentq(fn,.20,b.depth*.5-b.halfslot-.05,xtol=1.e-12)
    return replace(b,thin=t)
