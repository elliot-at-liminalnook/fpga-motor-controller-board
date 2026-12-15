"""Test whether the progressive face law fits a realizable strip geometry.

Two independent elastic estimates. The fast grip model uses straight
extensible strips and an approximate end-bending stiffness. A planar
clamped rod solve retains finite rotations and distributed curvature.
Neither predicts life or identifies a polymer relaxation spectrum.
"""
import argparse
from dataclasses import dataclass

import numpy as np
from scipy.linalg import solve_banded
from scipy.optimize import brentq

from ..baseline import tab,save
from ..held import need
from . import GF,EVIDENCE
from .reference import rounded


@dataclass(frozen=True)
class Web:
    length: float=.0033       # horizontal length of a radial strip
    width: float=.018         # sum of all strip widths
    thickness: float=90.e-6
    pretension: float=.030    # sum of initial strip tensions, N
    young: float=40.e6
    density: float=1150.
    radius: float=.004

    def __post_init__(self):
        need(min(self.length,self.width,self.thickness,self.young,self.density,self.radius)>0.
             and self.width<2.*np.pi*self.radius and 0.<=self.pretension<self.ea,
             "strip geometry")

    @property
    def ea(self):
        return self.young*self.width*self.thickness

    @property
    def rest(self):
        return self.length/(1.+self.pretension/self.ea)

    @property
    def mass(self):
        return self.density*self.rest*self.width*self.thickness

    @property
    def bending(self):
        # Twelve EI/L^3 for a strip with two horizontal end slopes.
        return self.ea*self.thickness**2/self.length**3

    @property
    def k(self):
        return self.bending+self.pretension/self.length

    @property
    def cubic(self):
        return (self.ea)/(2.*self.length**3)

    def force(self,x,bend=True):
        s=np.hypot(self.length,x)
        tension=self.ea*(s/self.rest-1.)
        return tension*(x/s)+(self.bending*x if bend else 0.)

    def displacement(self,force,bend=True):
        return brentq(lambda d:self.force(d,bend)-force,0.,4.*self.length,xtol=1.e-16)

    def inputs(self):
        return dict(face_span=self.length,face_web=self.cubic,face_spring=self.k)


def rod(geometry,force,n=192):
    """Loaded clamped extensible rod, aggregate of all identical strips.

    Independent axial and bending energies. Force units EA. Use N equal
    rest-length intervals, trapezoidal quadrature and fixed end tangents.
    The horizontal reaction maintains end spacing. The vertical force
    is prescribed. Integrating the tangent gives the vertical travel.
    """
    w=geometry
    need(8<=n<=4096 and force>=0.,"rod parameters")
    f=force/w.ea
    dx=w.rest/n
    k=(w.thickness/dx)**2/12.
    ratio=w.length/w.rest
    # A taut, freely rotating strip initializes a second, clamped solve.
    start=w.displacement(force,bend=False)
    beta=np.arctan(start/w.length)
    h=(np.hypot(w.length,start)/w.rest-1.)*np.cos(beta)
    angle=np.r_[0.,np.full(n-1,beta),0.]

    def avg(x):
        return (x[1:-1].sum()+.5*(x[0]+x[-1]))/n

    def residual(a,horizontal):
        c,s=np.cos(a),np.sin(a)
        e=horizontal*c+f*s
        q=horizontal*s-f*c
        u=1.+e
        torque=-k*np.diff(a,2)+(u*q)[1:-1]
        error=avg(u*c)-ratio
        return max(abs(error),max(abs(torque))),error,torque,c,s,e,q,u

    for step in range(60):
        norm,error,b,c,s,e,q,u=residual(angle,h)
        if norm<2.e-12: break
        mat=np.full((3,n-1),-k)
        mat[1,:]=2.*k+(u*e-q*q)[1:-1]
        cross=(q*c+u*s)[1:-1]
        # Eliminate the interior rotations before solving for the
        # scalar reaction. The coupled row is -cross/n.
        y=solve_banded((1,1),mat,np.column_stack((-b,-cross)))
        dh=(-error+cross@y[:,0]/n)/(avg(c*c)-cross@y[:,1]/n)
        delta=np.r_[0.,y[:,0]+dh*y[:,1],0.]
        alpha=1.
        while alpha>1.e-7:
            if residual(angle+alpha*delta,h+alpha*dh)[0]<norm: break
            alpha*=.5
        need(alpha>1.e-7,"rod did not descend")
        angle+=alpha*delta
        h+=alpha*dh
    need(norm<2.e-12 and h>=-1.e-9 and min(u)>0. and np.max(abs(angle))<np.pi/2.,
         "unresolved clamped strip")
    z=w.rest*avg(u*s)
    work=.5*w.ea*w.rest*(avg(e*e)+k/n*np.sum(np.diff(angle)**2))
    work-=.5*w.ea*w.rest*(ratio-1.)**2
    # The largest curvature can occur at the loaded clamp, between
    # the end and the first midpoint. Include half a cell of applied
    # moment at both boundaries. This is the discrete end reaction.
    half=np.diff(angle)/dx
    curve=np.r_[half[0]-.5*u[0]*q[0]/(dx*k),
                .5*(half[:-1]+half[1:]),half[-1]+.5*u[-1]*q[-1]/(dx*k)]
    extreme=e+.5*w.thickness*abs(curve)
    return dict(displacement=z,energy=work,max_strain=max(extreme),
                mean_strain=avg(e),horizontal=h*w.ea,max_angle=max(angle),
                residual=norm)


def row(w,force,n=512):
    d=rod(w,force,n)
    z=d["displacement"]
    x=w.displacement(force)
    slope=w.displacement(force,False)
    return rounded(dict(force_N=force,span_mm=w.length*1000.,width_mm=w.width*1000.,
        film_um=w.thickness*1e6,modulus_MPa=w.young*1.e-6,preload_mN=w.pretension*1.e3,
        mass_mg=w.mass*1.e6,primary_N_m=w.k,cubic_MN_m3=w.cubic*1.e-6,
        pinned_um=slope*1.e6,primary_um=x*1.e6,clamped_um=z*1.e6,
        difference_pct=100.*(x/z-1.),mean_pct=100.*d["mean_strain"],
        skin_pct=d["max_strain"]*100.,energy_uJ=d["energy"]*1.e6,
        segments=n,angle_deg=np.rad2deg(d["max_angle"]),residual=d["residual"]),8)


def dimensions():
    for length in (.0028,.0033,.0038):
        for t in (60.e-6,90.e-6,120.e-6):
            for e in (30.e6,40.e6,60.e6):
                for preload in (0.,.03,.12):
                    w=Web(length=length,thickness=t,young=e,pretension=preload)
                    for force in (GF,.12,1.,4.):
                        yield row(w,force)


def convergence():
    for w in (Web(),Web(thickness=60.e-6,young=30.e6,pretension=0.)):
        for f in (GF,.12,4.):
            fine=rod(w,f,2048)
            for n in (64,128,256,512,1024):
                coarse=rod(w,f,n)
                yield rounded(dict(force_N=f,film_um=w.thickness*1e6,n=n,
                    travel_pct=100.*(coarse["displacement"]/fine["displacement"]-1.),
                    strain_pct=100.*(coarse["max_strain"]/fine["max_strain"]-1.)),7)


def main(record=False):
    values=list(dimensions())
    err=list(convergence())
    chosen=[r for r in values if r["span_mm"]==3.3 and r["film_um"]==90.
            and r["modulus_MPa"]==40. and r["preload_mN"]==30.]
    print(tab(chosen))
    for key in ("travel_pct","strain_pct"):
        print(key,max(abs(r[key]) for r in err if r["n"]==512))
    need(len(chosen)==4,"missing nominal geometry")
    save(EVIDENCE/"spokes.csv",tab(values),record)
    save(EVIDENCE/"spoke_mesh.csv",tab(err),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
