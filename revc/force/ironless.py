"""Axial force and inductance of a cylindrical magnet and opposed windings.

Use surface currents for the design sweep. An independent integral over
magnetic pole faces checks the force. All dimensions are in metres.
"""
import math
from dataclasses import dataclass,replace
from functools import lru_cache

import numpy as np
from scipy.special import ellipk,ellipe
from ..held import need
from . import GF
from .reference import rounded

MU=4.e-7*np.pi
INCH=.0254
FOOT=12.*INCH
TC=.00393
ALPHA=-.0012


@dataclass(frozen=True)
class Magnet:
    code:str
    diameter:float
    length:float
    kg:float
    usd:float
    remanence:float=1.45

    @property
    def radius(self):return .5*self.diameter

    @property
    def moment(self):return self.remanence*np.pi*self.radius**2*self.length/MU

    def axis(self,z):
        h=self.length*.5
        def field(d):return d/np.sqrt(d*d+self.radius**2)
        return .5*self.remanence*(field(z+h)-field(z-h))

    def at(self,degC):
        return replace(self,remanence=self.remanence*(1.+(degC-20.)*ALPHA))


SMALL=Magnet("D55-N52",INCH*5/16,INCH*5/16,.00295,1.43)
LARGE=Magnet("D66-N52",INCH*3/8,INCH*3/8,.00509,2.27)


@dataclass(frozen=True)
class Enamel:
    awg:int
    bare:float
    insulated:float
    maximum:float
    pitch:float
    resistance:float     # bare ohms per 1000 ft at 20 C
    heaviest:float        # upper resistance
    feet:float            # per two ounce spool
    usd:float

    def metres(self):return self.feet*FOOT

    def mass(self):return .05669904625/self.metres()

    def per_m(self,T=20.):return self.resistance/(1000.*FOOT)*(1.+TC*(T-20.))


A30=Enamel(30,.0100*INCH,.0116*INCH,.0121*INCH,.000320,103.7,105.8,391,12.72)
A32=Enamel(32,.0080*INCH,.0095*INCH,.0097*INCH,.000260,162.0,166.2,610,12.83)


def mutual(a,b,z):
    # Mutual inductance of coaxial circular filaments. The elliptic
    # functions take parameter m, the square of Maxwell's modulus.
    m=4.*a*b/((a+b)**2+z*z)
    return MU*np.sqrt(a*b/m)*((2.-m)*ellipk(m)-2.*ellipe(m))


def internal(R,r):
    # Snow 2.15 for uniform volume current, through second order.
    need(np.all(R>4.*r) and r>0.,"loop and wire radii")
    x=(r/R)**2
    return MU*R*((1.+x*.125)*np.log(8.*R/r)-1.75+x/24.)


def turn(m,r,z):
    # Integrate the mutual flux derivative over the cylindrical side.
    # Positive current in the ring above the magnet pulls the magnet up.
    a=m.radius
    h=m.length*.5
    return (m.remanence/MU)*(mutual(a,r,z-h)-mutual(a,r,z+h))


@dataclass(frozen=True)
class Winding:
    magnet:Magnet=SMALL
    wire:Enamel=A32
    layers:int=8
    axial:int=18
    space:float=.0040           # inner face to inner face
    radial:float=.00055         # magnet edge to inner edge of winding cells
    centre:float=0.
    leads:float=.140

    @property
    def turns(self):return 2*self.axial*self.layers

    @property
    def height(self):return self.space+2.*self.wire.pitch*self.axial

    @property
    def outside(self):return self.magnet.diameter+2.*(self.radial+self.layers*self.wire.pitch)

    @property
    def length(self):
        mid=self.magnet.radius+self.radial+.5*self.wire.pitch*self.layers
        return self.turns*math.hypot(2.*np.pi*mid,self.wire.pitch)+self.leads

    def coil(self):
        w=self.wire
        need(w.pitch>=w.maximum>=w.insulated>w.bare>0. and
             0<self.layers<=24 and 0<self.axial<=50 and self.radial>=.0001 and
             self.space>=0. and self.magnet.length>0. and self.magnet.diameter>0.,"coil size")
        radius=self.magnet.radius+self.radial+w.pitch*(np.arange(self.layers)+.5)
        z=self.space*.5+w.pitch*(np.arange(self.axial)+.5)
        r,u=np.repeat(radius,self.axial),np.tile(z,self.layers)
        return np.r_[r,r],np.r_[u,-u],np.r_[np.ones_like(u),-np.ones_like(u)]

    def field(self,x,magnet=None):
        m=self.magnet if magnet is None else magnet
        r,z,d=self.coil()
        a=np.asarray(x)[...,None]+self.centre
        need(np.min(r)>m.radius,"non-intersecting magnet")
        return np.sum(d*turn(m,r,z-a),axis=-1)

    def electrical(self,T=20.,extra=0.):
        return self.length*self.wire.per_m(T)+extra

    def info(self):
        return rounded(dict(magnet=self.magnet.code,awg=self.wire.awg,radial=self.layers,
                axial=self.axial,gap_mm=self.space*1000.,clear_mm=self.radial*1000.,
                offset_mm=self.centre*1000.,turns=self.turns,diameter_mm=self.outside*1000.,
                height_mm=self.height*1000.,copper_m=self.length,R20=self.electrical(),
                wire_g=self.length*self.wire.mass()*1000.,magnet_g=self.magnet.kg*1000.,
                consumed_usd=self.magnet.usd+self.length/self.wire.metres()*self.wire.usd,
                entire_usd=self.magnet.usd+self.wire.usd))


@lru_cache(maxsize=220)
def inductance(w,opposed=True):
    r,z,d=w.coil()
    if not opposed:d=np.ones_like(d)
    # Discrete turns allow the real decrease in inductance due to
    # opposing flux. The diagonal term is a round conductor.
    total=0.
    for j in range(0,len(r),96):
        a=np.arange(j,min(j+96,len(r)))
        u=z[a,None]-z
        u[np.arange(len(a)),a]=1.e-3
        k=mutual(r[a,None],r,u)
        k[np.arange(len(a)),a]=internal(r[a],w.wire.bare*.5)
        total+=np.sum(k*d[a,None]*d)
    need(total>0.,"nonpositive stored magnetic energy")
    return total


def disk_field(m,r,z,n=20,p=128):
    # Independently integrate the radial field of the two end faces.
    # Quadrature uses only pole density and Cartesian distances.
    u,v=np.polynomial.legendre.leggauss(n)
    b=(u+1.)*m.radius*.5
    c=np.cos(2.*np.pi*(np.arange(p)+.5)/p)
    x=b[:,None]*c
    y=b[:,None]**2*(1.-c*c)
    out=[]
    need(r.shape==z.shape and r.ndim==1 and np.min(r)>m.radius,"pole coordinates")
    for j in range(0,len(r),64):
        dx=r[j:j+64,None,None]-x
        q=z[j:j+64,None,None]
        dist2=dx*dx+y
        top,bottom=(q-m.length*.5)**2,(q+m.length*.5)**2
        horizontal=dx*((dist2+top)**-1.5-(dist2+bottom)**-1.5)
        out.extend(m.remanence*.25*m.radius*np.sum((v*b)*horizontal.mean(axis=-1),axis=-1))
    return np.array(out)


def poles(w,x=0.,**params):
    r,z,d=w.coil()
    field=disk_field(w.magnet,r,z-x-w.centre,**params)
    return float(np.sum(2.*np.pi*r*field*d))


def reference_flux(w,x,n=40):
    # Total flux linked by the series winding from the magnet's
    # surface current. Used in a finite difference work check.
    r,z,d=w.coil()
    u,v=np.polynomial.legendre.leggauss(n)
    magnet=w.magnet
    h=magnet.length*.5
    a=z-x-w.centre-h*u[:,None]
    return magnet.remanence/MU*h*np.sum(mutual(magnet.radius,r,a)*v[:,None]*d)


def neighbor(w,separation):
    # Identical coaxial magnets with their centres separated by a fixed
    # distance. Coaxial here is an adverse geometry, not a universal bound.
    m=w.magnet
    need(separation>m.length,"distinct magnets")
    v,a=np.polynomial.legendre.leggauss(50)
    z=separation+.5*m.length*v
    tilt=turn(m,m.radius,z)
    return (m.remanence/MU)*m.length*.5*float(np.dot(a,tilt))


def cylinder(nr,nz,thickness,offset=.010):
    # Robertson et al., Figures 4 and 5. Integrate a continuous winding.
    m=Magnet("paper",.018,.010,0.,0.,1.)
    r,u=np.polynomial.legendre.leggauss(48)
    x,v=np.polynomial.legendre.leggauss(48)
    radius=.010+(r+1.)*.5*thickness
    z=offset+.010*x
    return nr*nz*.25*np.sum(v[:,None]*u*turn(m,radius,z[:,None]))
