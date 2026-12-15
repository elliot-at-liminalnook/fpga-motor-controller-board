"""Check a parallel compressive load path and challenge the axial assumption.

The independent static model allows lateral translation and tipping.
The dynamic finger in the grip study is restricted to a normal line.
"""
import argparse
from dataclasses import dataclass,replace
from functools import lru_cache

import numpy as np
from scipy.optimize import brentq, root

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,GF
from .reference import rounded
from .spokes import Web,rod


@dataclass(frozen=True)
class Support:
    web: Web=Web()
    radius: float=.0033   # outer radius of the backing
    gap: float=.00026     # smallest gap
    ramp: float=.00035    # largest gap minus smallest
    stiffness: float=24000.
    depth: float=.002     # assumed compressible height
    order: int=2          # backing force exponent until full contact
    profile: int=1        # +1 closes centre first, -1 closes rim first
    cover: float=.0006    # contact point above rigid plate
    count: int=8
    spacing: float=0.      # optional second diaphragm, same total strip area

    def __post_init__(self):
        need(self.web.radius>self.radius>0. and self.ramp>0. and self.gap>=0.
             and self.stiffness>=0. and self.profile in (1,-1) and self.count>=4
             and self.order in (2,4) and self.spacing>=0. and self.depth>0. and self.cover>=0.,"load path")

    def at(self,z):
        v=max(0.,z-self.gap)
        if self.order==4:
            if v>=self.ramp: return self.stiffness*(v-.75*self.ramp)
            return self.stiffness*v*(v/self.ramp)**3/4.
        if v>=self.ramp: return self.stiffness*(v-.5*self.ramp)
        return .5*self.stiffness*v*v/self.ramp

    def normal(self,z):
        return self.at(z)+self.web.force(z)

    def invert(self,force):
        return brentq(lambda z:self.normal(z)-force,0.,4.*self.web.length,xtol=1.e-15)

    def inputs(self):
        return self.web.inputs()|dict(face_stiff=self.stiffness,face_knee=self.gap,face_ramp=self.ramp,
                                    face_grade=float(self.order==4))


@lru_cache(maxsize=24)
def cells(s,n,m):
    # Equal-area samples. A parabolic height profile either brings the
    # edge in first or the centre. Both give the same axial force law.
    u=(np.arange(n)+.5)/n
    angle=(np.arange(m)+.5)*2.*np.pi/m
    x=s.radius*np.sqrt(u[:,None])*np.cos(angle)[None,:]
    y=s.radius*np.sqrt(u[:,None])*np.sin(angle)[None,:]
    fraction=u if s.profile==1 else 1.-u
    gap=s.gap+s.ramp*(np.cbrt(fraction) if s.order==4 else fraction)
    angle=2.*np.pi*np.arange(s.count)/s.count
    return x,y,gap[:,None],np.cos(angle),np.sin(angle)


def balance(state,s,force,lever,shear,n,m,details=False):
    # Coordinates in metres. The load applies at a fixed point in the
    # plate frame. A positive lever and load rotate the right edge in.
    u,z,tilt=state
    r=s.web.radius
    phi=tilt/r
    c,b=np.cos(phi),np.sin(phi)
    x,y,gap,co,si=cells(s,n,m)
    a=r*co
    length=s.web.length
    # Tensile strips can go slack in compression. Keep a small separate
    # bending spring. It neglects rotation of the end clamps.
    half=s.spacing*.5
    heights=np.array([-half,half] if half else [0.])[:,None]
    h=u+(c-1.)*a-length*co-b*heights
    p=z+b*a+(c-1.)*heights
    span=np.sqrt(h*h+(length*si)**2+p*p)
    e=np.maximum(0.,span/s.web.rest-1.)
    t=e*s.web.ea/(span.size*span)
    dx=t*h
    dz=t*p+s.web.bending/span.size*p
    moment=((c*a-b*heights)*dz-(b*a+c*heights)*dx).sum()
    # Vertical plungers fixed to the carrier see the tilted underside.
    # The horizontal component follows from the frictionless normal.
    arm=x-u
    indent=z+(b/c)*arm+half*(1./c-1.)-gap
    compression=np.maximum(0.,indent)
    load=compression*(s.stiffness/(n*m))
    backed=load.sum()
    point=c*lever+b*(s.cover+half)
    height=b*lever-c*(s.cover+half)
    tip=point*force-height*shear
    torque=moment+(load*(arm+b*half)).sum()/(c*c)-tip
    gradient=np.array([dx.sum()-(b/c)*backed-shear,dz.sum()+backed-force,torque/r])
    if not details: return gradient
    foot=np.hypot(arm/c,y)
    escaped=np.sum(load[foot>r])
    energy=.5*s.web.ea*s.web.rest*np.mean(e**2)+.5*s.web.bending*np.mean(p**2)
    energy+=.5*np.sum(load*compression)
    potential=energy-force*(z+height+s.cover+half)-shear*(u+point-lever)
    return dict(residual=gradient,pressure=backed,outer=escaped,worst=np.max(e),slack=np.sum(e==0.),
        tilt=phi,deflect=np.max(p),compression=(np.max(compression) if s.stiffness else 0.),
        travel=z+height+s.cover+half,
        potential=potential,point=point)


def static(s,force,lever=0.,ratio=0.,n=48,m=96):
    need(force>0. and abs(lever)<=s.web.radius,"load point")
    def eq(v,progress=1.,details=False):
        return balance(v,s,force,progress*lever,progress*force*ratio,n,m,details)
    guess=np.array([0.,s.invert(force),0.])
    for progress in (.25,.5,.75,1.):
        sol=root(eq,guess,args=(progress,),tol=1.e-10)
        guess=sol.x
        need(np.max(abs(sol.fun))<2.e-8 and abs(guess[-1])<s.web.radius,
             "plate equilibrium")
    h=1.e-9
    tangent=np.column_stack([(eq(guess+h*p)-eq(guess-h*p))/(2.*h) for p in np.eye(3)])
    margin=np.linalg.eigvalsh(.5*(tangent+tangent.T))[0]
    info=eq(guess,details=True)
    return guess,info,margin


def score(s,force,lever=0.,ratio=0.,n=48,m=96):
    (u,z,_),d,margin=static(s,force,lever,ratio,n,m)
    # Calibrate a single central pickup under centred compression only.
    inferred=s.normal(z)
    return rounded(dict(backing=("centre" if s.profile==1 else "rim") if s.stiffness else "none",
        diameter_mm=2.*s.web.radius*1.e3,spacing_mm=s.spacing*1.e3,force_N=force,offset_mm=lever*1000.,shear_ratio=ratio,rings=n,sectors=m,
        axial_um=s.invert(force)*1.e6,centre_um=z*1.e6,travel_um=d["travel"]*1.e6,
        vertical_um=d["deflect"]*1e6,tilt_deg=np.rad2deg(d["tilt"]),
        side_um=1.e6*u,estimated_N=inferred,error_gf=(inferred-force)/GF,
        error_pct=100.*(inferred/force-1.),slack=d["slack"],max_axial_pct=d["worst"]*100.,
        support_pct=100.*d["pressure"]/force,edge_gf=d["outer"]/GF,
        compression_pct=d["compression"]/s.depth*100.,stability_N_m=margin,
        residual_nN=1.e9*max(abs(d["residual"])),model_ok=int(margin>0. and d["outer"]<1.e-9)),8)


def scan():
    for s in (Support(),Support(profile=-1),Support(stiffness=0.)):
        for f in (GF,.12,1.,4.):
            for lever in (0.,.001,.002,.003):
                for ratio in (0.,.5,-.5):
                    yield score(s,f,lever,ratio)


def stack():
    # Independently load the rod and displacement-matched support.
    # Find the force split that gives the same travel on both paths.
    for s in (Support(),Support(gap=.0002),Support(gap=.00036),
              Support(stiffness=12000.),Support(stiffness=48000.)):
        for force in (GF,.12,1.,4.):
            def residual(f):
                return f+s.at(rod(s.web,f,512)["displacement"])-force
            a=brentq(residual,0.,force,xtol=1.e-13)
            d=rod(s.web,a,512)
            z=d["displacement"]
            yield rounded(dict(force_N=force,gap_um=s.gap*1.e6,final_N_m=s.stiffness,
                through_film_gf=a/GF,support_pct=100.*(1.-a/force),
                primary_um=s.invert(force)*1e6,clamped_um=z*1e6,
                mean_pct=100.*d["mean_strain"],outer_pct=100.*d["max_strain"],
                compression_pct=100.*max(0.,z-s.gap)/s.depth,
                compressed_area_pct=min(100.,100.*max(0.,z-s.gap)/s.ramp),
                modulus_MPa=1.e-6*s.stiffness*s.depth/(np.pi*s.radius**2)),8)


def convergence():
    for s in (Support(),Support(profile=-1)):
        for f in (GF,.12,1.,4.):
            for n in (12,24,48,96):
                yield score(s,f,.003,.5,n,n*2)


def compare():
    for radius in (.004,.005,.006):
        for spacing in (0.,.003,.006):
            for profile in (1,-1):
                s=Support(web=replace(Web(),radius=radius),radius=radius*.825,
                          profile=profile,spacing=spacing)
                for f in (GF,.12,1.,4.):
                    for ratio in (0.,-.5,.5):
                        yield score(s,f,.003,ratio)


def main(record=False):
    rows=list(scan())
    extra=list(stack())
    mesh=list(convergence())
    alternatives=list(compare())
    need(len(rows)==144 and all(d["stability_N_m"]>0. for d in rows),"unstable tilted plate")
    for name,data in (("plate",rows),("support_path",extra),("plate_mesh",mesh),("plate_guide",alternatives)):
        save(EVIDENCE/(name+".csv"),tab(data),record)
    print(tab(extra[:4]))
    print(tab([r for r in rows if r["offset_mm"]==3. and r["shear_ratio"]==.5]))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
