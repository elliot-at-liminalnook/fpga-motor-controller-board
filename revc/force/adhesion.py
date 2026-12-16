"""Dry adhesion of a spherical contact on a bonded elastic layer.

See Forsbach (2023), doi:10.3390/machines11040474, equations 4, 10 and
40-41. Compute the displacement at prescribed contact radius directly
from the elastic operator. Compare with an independent free edge solve.
"""
from dataclasses import dataclass
from functools import lru_cache
from math import pi
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq,minimize_scalar
from scipy.integrate import quad
from . import layer,GF
from ..held import need
from .reference import rounded

NU=.49
TOP=8.


def response(ratio,n,nu=NU):
    # The punch has unit radius. Integrate tractions for a flat unit
    # indentation and a parabolic gap of r^2/2 over the same disk.
    x,w,k=layer.operator(n,1.,ratio,nu)
    p=np.linalg.solve(k,np.column_stack((np.ones_like(x),.5*x*x)))
    return w,p


@lru_cache(maxsize=6)
def data(n=256,divisions=32,bulk=False):
    t=np.linspace(0.,TOP,int(TOP*divisions)+1)
    if bulk:
        c=t*0.+2.
        l=t*0.+2./3.
    else:
        table=[]
        for j in t:
            w,p=response(j,n)
            table.append(w@p)
        c,l=np.array(table).T
    # Fit the coefficients before multiplying by the powers of radius.
    # Keep the half-space limit accurate down to zero contact radius.
    return CubicSpline(t,c),CubicSpline(t,l)


@dataclass(frozen=True)
class Joint:
    radius:float=.008
    h:float=.0002
    young:float=200000.
    adhesion:float=.02   # J/m^2
    bulk:bool=False
    n:int=256
    divisions:int=32

    @property
    def coeff(self):return data(self.n,self.divisions,self.bulk)
    @property
    def length(self):return self.h**2/self.radius
    @property
    def modulus(self):return self.young/(1.-NU**2)
    @property
    def load(self):return self.h*self.modulus*self.length
    @property
    def bond(self):return 4.*pi*self.radius*self.adhesion/self.load

    def state(self,t):
        # t=a/h. Scale length by h^2/R, force by E* h^3/R and
        # stiffness by E* h. Net F = K delta - L. In the absence of
        # adhesion dF/da at fixed delta vanishes at the loaded edge.
        x,y=self.coeff
        c,l=x(t),y(t)
        kp=c+t*x(t,1)
        g=t*t*(3.*l+t*y(t,1))/kp
        extension=np.sqrt(self.bond*t/kp)
        z=g-extension
        force=t*(c*z-t*t*l)
        return z,force,g,extension

    def energy(self,t):
        # At fixed displacement, elastic energy is the sum of a flat
        # indentation, its cross term with the gap, and a shape term.
        # Include the work of adhesion on area pi*a^2.
        z=self.state(t)[0]
        k,l=self.coeff
        def integrand(a):
            return (z-self.state(a)[2])**2*(k(a)+a*k(a,1))*.5
        return quad(integrand,0.,t,epsabs=1.e-11,epsrel=1.e-8,limit=150)[0]-.25*self.bond*t*t

    @lru_cache(maxsize=1024)
    def endpoints(self):
        if self.adhesion==0.:return 0.,0.,0.
        solve=lambda j:minimize_scalar(lambda v:self.state(v)[j],bounds=(0.,TOP),
            method="bounded",options=dict(xatol=1.e-11)).x
        detach=solve(0)
        pull=solve(1)
        arrived=brentq(lambda x:self.state(x)[0],detach,TOP)
        need(0.<detach<min(arrived,pull) and max(arrived,pull)<TOP,"stable adhesive branch")
        return detach,arrived,pull

    def invert(self,force):
        return brentq(lambda t:self.state(t)[1]-force/self.load,self.endpoints()[2],TOP)

    def stress(self,t,n=384):
        # Direct strain-to-stress solution. The tensile singularity
        # at the edge has a finite integral, no resolved point peak.
        z,f,*_=self.state(t)
        area,basis=response(0. if self.bulk else t,n)
        traction=basis@np.array([z/t,-t])
        normal=(area@np.maximum(traction,0.))*t*t
        total=(area@traction)*t*t
        return dict(force_gf=total*self.load/GF,positive_gf=normal*self.load/GF,
               negative_gf=(normal-total)*self.load/GF,centre_kPa=traction[0]*
               self.modulus*self.length/self.h/1000.,residual_gf=(total-f)*self.load/GF)

    def summary(self,goal=.025):
        detach,arrived,pull=self.endpoints()
        z=self.invert(goal*GF)
        delta,f,g,d=self.state(z)
        h,b=self.h,self.radius
        stress=self.stress(z,384)
        finer=self.stress(z,768)
        t=self.load/GF
        scale=1.e9*self.load*self.length
        return rounded(dict(goal_gf=goal,radius_mm=b*1.e3,h_um=h*1.e6,E_kPa=self.young/1000.,
            W_mJ_m2=self.adhesion*1000.,bulk=int(self.bulk),mesh=self.n,
            patch_um=z*h*1.e6,ratio=z,patch_R=z*h/b,depth_h=g*self.length/h,
            within=int(z*h<=.20*b and max(g,d)*self.length<=h*.10),
            shift_um=delta*self.length*1.e6,pull_gf=-t*self.state(pull)[1],
            classic_gf=1.5*pi*b*self.adhesion/GF,join_gf=t*self.state(arrived)[1],
            detach_um=self.state(detach)[0]*self.length*1.e6,
            join_nJ=-scale*self.energy(arrived),tear_nJ=scale*self.energy(detach),
            compression_delta_gf=stress["positive_gf"]-finer["positive_gf"],**finer))


@lru_cache(maxsize=4)
def pressure_grid(n,interval):
    # Interpolate the dimensionless ring loads and then take positive
    # parts. Interpolating a clipped pressure directly smears its zero.
    t=np.linspace(0.,TOP,int(TOP*interval)+1)
    fields=[]
    for x in t:
        w,p=response(x,n)
        fields.append(p*w[:,None])
    return CubicSpline(t,fields)


def curve(joint,count=1024):
    a,arrival,pull=joint.endpoints()
    # Include the points of contact, minimum NET force and release.
    # The table also covers heavy pressure. Extrapolation is forbidden.
    t=np.unique(np.r_[np.linspace(a,4.,count+1),arrival,pull])
    x,f,g,b=joint.state(t)
    need(np.all(np.diff(x)>0.) and x[0]<=0. and x[-1]>0. and not joint.bulk,"branch order")
    radial=pressure_grid(joint.n,joint.divisions)(t)
    parts=radial[:,:,0]*(x*t)[:,None]-radial[:,:,1]*(t**3)[:,None]
    integrals=np.maximum(parts,0.).sum(axis=1)
    positive=np.maximum(f,integrals) if joint.adhesion>0. else np.maximum(f,0.)
    need(np.max(abs(parts.sum(axis=1)-f))<1.e-8,"pressure integral")
    energy0=joint.energy(a)
    areas=.5*(f[1:]+f[:-1])*np.diff(x)
    energy=energy0+np.r_[0.,np.cumsum(areas)]
    released=-np.interp(0.,x,energy)
    need(released>=0. and energy0>=0.,"passive transitions")
    unit=joint.load*joint.length
    err=joint.energy(arrival)+released
    table=np.column_stack([x*joint.length,f*joint.load,positive*joint.load,
                         energy*unit,t*joint.h,g*joint.length,b*joint.length])
    return table,released*unit,err*unit
