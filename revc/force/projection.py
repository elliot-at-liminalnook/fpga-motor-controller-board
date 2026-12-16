"""Can two contacts carry the specified load AND meet both normal targets?

This calculation concerns planar static equilibrium. Use an independent
basis of normal and shear at each point, then satisfy horizontal balance,
weight and moment exactly. Contacts can push, with bounded friction.
"""
import argparse
from dataclasses import dataclass
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import GF,EVIDENCE
from .reference import rounded


def local(closing,vertical,angle):
    a=np.deg2rad(angle)
    return (closing*np.cos(a)+vertical*np.sin(a),
            vertical*np.cos(a)-closing*np.sin(a))


def finger(normal,traction,angle):
    return local(normal,traction,-angle)


@dataclass(frozen=True)
class Geometry:
    # Angles in degrees. A positive angle on either side tilts the force
    # normal upwards. World position in metres, positive right and up.
    a: float=0.
    b: float=0.
    left: tuple=(-.02,0.)
    right: tuple=(.02,0.)
    mu_a: float=.55
    mu_b: float=.55
    drive_limit: float=8.

    def wrench(self):
        cols=[]
        for angle,(x,y),sign in ((self.a,self.left,1.),(self.b,self.right,-1.)):
            c,s=np.cos(np.deg2rad(angle)),np.sin(np.deg2rad(angle))
            for l,v in ((c,s),(-s,c)):
                h=sign*l
                cols.append([h,v,x*v-y*h])
        return np.array(cols).T

    def inequalities(self):
        M=self.wrench()
        A=[]
        b=[]
        for j,mu in enumerate((self.mu_a,self.mu_b)):
            ix=2*j
            n,q=np.eye(4)[ix:ix+2]
            pressure=np.zeros(4)
            pressure[ix:ix+2]=(-1.)**j*M[0,ix:ix+2]
            A.extend((-n,q-mu*n,-q-mu*n,-pressure,pressure))
            b.extend((0.,0.,0.,0.,self.drive_limit))
        return np.array(A),np.array(b)


def best(shape,weight,target=4.,horizontal=0.,moment=0.):
    # With two point contacts and no free couples, the remaining freedom
    # after balance is one scalar. Enumerate the exact breakpoints of the
    # convex maximum of four affine errors on its feasible interval.
    M=shape.wrench()
    load=np.array([horizontal,weight,moment])
    need(np.linalg.matrix_rank(M)==3,"distinct contacts required")
    x=np.linalg.lstsq(M,load,rcond=None)[0]
    v=np.linalg.svd(M)[2][-1]
    A,b=shape.inequalities()
    lower,upper=-np.inf,np.inf
    for d,w in zip(A@v,b-A@x,strict=True):
        if abs(d)<1.e-12:
            if w< -1.e-10: return None
        elif d>0.: upper=min(upper,w/d)
        else: lower=max(lower,w/d)
    if lower>upper+1.e-10: return None
    need(np.isfinite(lower+upper),"unbounded grip")
    n=v[::2]
    e=x[::2]-target
    choices=[lower,upper]
    for a in np.array([[1.,0.],[0.,1.],[1.,-1.],[1.,1.]]):
        if abs(a@n)>1.e-12:
            t=-(a@e)/(a@n)
            if lower<=t<=upper: choices.append(t)
    ans=min((x+k*v for k in choices),key=lambda z:max(abs(z[::2]-target)))
    need(max(abs(M@ans-load))<1.e-10 and max(A@ans-b)<1.e-9,"balance")
    return ans


def projection_uncertainty(load_N,shear_N,error_deg):
    # Largest absolute error for the two candidate normals at ±error_deg.
    return max(abs(local(load_N,shear_N,d)[0]-load_N) for d in (-error_deg,error_deg))


def parallel(mass_g,angle,target=4.,mu=.55):
    W=mass_g*GF
    s=np.sin(np.deg2rad(angle))
    c=np.cos(np.deg2rad(angle))
    shape=Geometry(angle,-angle,mu_a=mu,mu_b=mu)
    ideal=target/c
    bound=abs(W*s)*.5
    available=best(shape,W,target)
    actual=None if available is None else max(abs(available[::2]-target))
    need(actual is None or actual>=bound-1.e-10,"gravity projection")
    # Both contacts at the same height, centre of mass in the middle.
    p,q=local(target,.5*W,angle)
    l,r=local(target,.5*W,-angle)
    g,h=local(ideal,.5*W,angle)
    j,k=local(ideal,.5*W,-angle)
    friction=max(abs(h/g),abs(k/j)) if min(g,j)>0. else np.inf
    rotation=np.rad2deg(np.arcsin(min(1.,.5/mass_g)))
    return rounded(dict(mass_g=mass_g,degree=angle,target_N=target,mu=mu,
        optimum_gf=actual/GF if actual is not None else None,
        lower_gf=bound/GF,angle_for_quarter_deg=rotation,
        grip_N=ideal,normal_left_gf=(p-target)/GF,normal_right_gf=(l-target)/GF,
        shear_left_N=q,shear_right_N=r,required_mu=friction,
        feasible=int(actual is not None),meets=int(actual is not None and actual/GF<=.25),
        spare_support_g=0. if not s else max(0.,mass_g-.5/abs(s)),
        guide_gf=mass_g*abs(s/c)),9)


def main(record):
    cases=[parallel(g,a) for g in (10.,30.,70.,230.,360.)
           for a in (0.,.05,.1,.25,.5,1.,2.,5.,10.,15.)]
    angles=[]
    for f in (GF,4.,10.5):
        for ratio in (0.,.25,.55):
            for a in (.01,.05,.1,.5,1.,2.,5.):
                loss=projection_uncertainty(f,f*ratio,a)
                x,y=local(f,f*ratio,a)
                m,n=local(f,f*ratio,-a)
                angles.append(rounded(dict(force_N=f,shear_ratio=ratio,error_deg=a,
                    possible_span_gf=abs(x-m)/GF,edge_gf=loss/GF,
                    worst_friction=max(abs(y/x),abs(n/m)),
                    change_gain=np.cos(np.deg2rad(a))),10))
    save(EVIDENCE/"projection.csv",tab(cases),record)
    save(EVIDENCE/"direction.csv",tab(angles),record)
    for c in cases:
        if c["degree"]==1.: print(c)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
