"""Challenge the force signal with an unknown contact point and shear.

Analyze changes relative to a centred load. Keep this error separate
from slow strain history and from the unknown surface normal. Units for
structural calculations are N, mm, MPa and radians.
"""
from dataclasses import dataclass
import numpy as np

from ..held import need
from . import GF
from .beam import SMALL,compatible
from .section import solve


@dataclass(frozen=True)
class Platform:
    height: float=11.
    length: float=10.
    span: float=4.
    width: float=3.
    thickness: float=.15
    modulus: float=185000.  # spring steel
    axis: float=.001       # possible mounting angular error
    accuracy: float=.040   # position error in mm


@dataclass
class Guided:
    """Rigid platform on four leaves, with one central force pickup.

    Linear tangent stiffness. The carrier and tabs are rigid and the
    axial pickup transmits no transverse force or couple. The lateral
    loads are carried by the guides. Large angle and buckling checks
    remain separate.
    """
    C: np.ndarray
    projection: np.ndarray
    motion: np.ndarray
    reaction: np.ndarray
    limit: np.ndarray
    kg: float

    def read(self,f):
        return np.asarray(f)@self.projection

    def axial(self,f):
        return np.einsum("...j,ij->...i",f,self.reaction[:,0,:])


def guide(shape=Platform(),seed=None,k=1100.):
    """Two mounting points per side. The sensor is on a separate link."""
    rng=np.random.default_rng(seed)
    def err(width):
        return rng.uniform(-width,width) if seed is not None else 0.
    need(k>0. and shape.thickness>0. and shape.length>0.,"divider geometry")
    a=shape
    pickup=np.array([0.,1.,err(a.accuracy)])
    stiffness=k*np.outer(pickup,pickup)
    transforms=[]
    roots=[]
    limit=[]
    volume=0.
    for sign in (-1.,1.):
        for row in (-1.,1.):
            x=-sign*a.span/2.+err(a.accuracy)
            y=row*a.height/2.+err(a.accuracy)
            phi=err(a.axis)
            c=sign*np.cos(phi)
            s=sign*np.sin(phi)
            J=np.array([[c,s,-y*c+x*s],[-s,c,y*s+x*c],[0.,0.,1.]])
            l=a.length+err(a.accuracy)
            b=a.width*(1.+err(.02))
            t=a.thickness*(1.+err(.03))
            volume+=b*t*l
            normal=a.modulus*b*t/l
            EI=a.modulus*b*t**3/12.
            limit.append(np.pi**2*EI/l**2)
            H=np.array([[normal,0.,0.],[0.,12*EI/l**3,-6*EI/l**2],
                        [0.,-6*EI/l**2,4*EI/l]])
            transforms.append(J)
            roots.append(H)
            stiffness+=J.T@H@J
    C=np.linalg.inv(stiffness)
    pickup_gain=k*pickup@C
    mats=np.asarray(transforms)@C
    return Guided(C,pickup_gain,mats,np.asarray(roots)@mats,
                  np.asarray(limit),volume*7.9e-6)


def wrench(f,e,q,arm=7.):
    """Unknown offset e, shear ratio q and height arm from sensing plane."""
    return np.stack(np.broadcast_arrays(f*q,f,f*(e-arm*q)),axis=-1)


def lever(w,arm=10.):
    return (w[...,1]+w[...,2]/arm)/2.


def grid(load=10.5,arm=7.,span=3.,friction=.6,n=3):
    u=np.linspace(-span,span,n)
    v=np.linspace(-friction,friction,n)
    offset,shear=np.meshgrid(u,v)
    return wrench(load,offset.ravel(),shear.ravel(),arm)


def machine(b,n=14):
    return solve(compatible(b),n)


def test_case(fe,j,load,seed=407990,scatter=.12,extra=.005):
    """Independent mounting and gain scatter on one fixed instrument."""
    id=seed+73*j
    rng=np.random.default_rng(id)
    unit=fe.state(rng.uniform(-scatter,scatter,4))
    errors=rng.uniform(-extra,extra,4)
    one=np.array([10./unit.response([0.,10.,0.],errors=errors)[0],0.])
    cases=grid(load)
    zero=unit.response([0.,load,0.],errors=errors)
    off=grid(load,friction=0.)
    simple=lever(cases)
    result=dict(eccentric=np.max(abs((unit.response(cases,errors=errors)-zero)@one))/GF,
        lever=2.*np.max(abs(simple-load/2.))/GF,
        overload=int(max(simple)>SMALL.span))
    for name,a in (("guides",Platform()),("loose",Platform(axis=.005,accuracy=.10)),
                   ("precise",Platform(axis=.0001,accuracy=.010)),
                   ("short",Platform(height=5.)),("wide",Platform(height=14.,width=5.))):
        g=guide(a,id)
        value=g.read(cases)/g.projection[1]
        vertical=g.read(off)/g.projection[1]
        actual=g.read(cases)/2.  # ideal 2:1 lever, after force shunting
        result[name]=max(abs(value-load))/GF
        result[name+"_offset"]=max(abs(vertical-load))/GF
        result[name+"_slope"]=g.projection[0]/g.projection[1]
        result[name+"_turn"]=g.projection[2]/g.projection[1]
        result[name+"_fraction"]=np.max(-g.axial(cases)/g.limit)
        result[name+"_over"]=int(max(actual)>SMALL.span)
    return result
