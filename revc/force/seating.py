"""Test discrete spring support, lateral motion and tilt on the same contact plate."""
import argparse
from dataclasses import dataclass,replace
import numpy as np
from scipy.optimize import brentq,root

from ..baseline import save,tab
from ..held import need
from . import GF,EVIDENCE
from .plate import Support,balance
from .spokes import Web
from .reference import rounded


@dataclass(frozen=True)
class Seat:
    name:str="coils"
    along:bool=True
    reach:float=2.
    spacing:float=0.
    radial:float=.00178
    rate:float=1905.
    delta:float=0.              # opposing fractional differences in spring rate
    gap:float=.0004
    seating:float=0.            # opposing shifts of free height
    guide:float=0.              # N per metre of side motion
    twist:float=0.              # N m per radian
    axial:float=0.

    @property
    def support(self):
        return Support(web=Web(length=.0033*self.reach),gap=self.gap,
              spacing=self.spacing,stiffness=0.,count=8)

    def loads(self,state,force,lever,shear):
        s=self.support
        report=balance(state,s,force,lever,shear,1,2,True)
        u,z,d=state
        q=d/s.web.radius
        b,c=np.sin(q),np.cos(q)
        h=s.spacing*.5
        dirs=np.array([-1.,1.])
        side=dirs*self.radial
        distance=side*self.along-u
        drop=z+b/c*distance+h*(1./c-1.)
        squash=np.maximum(0.,drop-self.gap-self.seating*dirs)
        F=self.rate*(1.+self.delta*dirs)*squash
        total=F.sum()
        torque=F@(distance+b*h)/(c*c)+self.twist*q
        offset=np.array([-total*b/c+self.guide*u,total+self.axial*z,torque/s.web.radius])
        arm=np.hypot(distance/c,side*(not self.along))
        attached=F>1.e-10
        report["potential"]+=.5*(F@squash+self.guide*u*u+self.axial*z*z+self.twist*q*q)
        report["residual"]+=offset
        report.update(per=F,stroke=squash,inside=not np.any(attached & (arm+.00154>s.web.radius)))
        return report


PAIR=Seat()
SECOND=replace(PAIR,name="twin",spacing=.004)
ALIGNED=replace(PAIR,name="guided",guide=6.e4,twist=1.)   # favorable limit, no vertical spring
UNEVEN=replace(PAIR,name="mismatch",delta=.10,seating=.00006)


def initial(s,f):
    def eq(z):return s.loads([0.,z,0.],f,0.,0.)["residual"][1]
    return np.array([0.,brentq(eq,0.,.015,xtol=1.e-15),0.])


def solve(s,f,lever=0.,shear=0.,n=10):
    start=initial(s,f)
    valid=True
    j=0
    for j in range(n+1):
        def eq(v):
            return s.loads(v,f,lever*j/n,shear*j/n)["residual"]
        def tangent(v):
            # A relative finite difference can be much smaller than
            # roundoff on the initially centred and unrotated plate.
            h=2.e-9
            return np.column_stack([(eq(v+h*e)-eq(v-h*e))/(2.*h) for e in np.eye(3)])
        ans=root(eq,start,jac=tangent,tol=1.e-10)
        if not (np.max(abs(ans.fun))<2.e-8 and abs(ans.x[2])<s.support.web.radius):
            valid=False
            break
        start=ans.x
    model=s.loads(start,f,lever,shear)
    # Report only converged points as measurements of the requested case.
    if not valid:return None,None,None
    J=tangent(start)
    eig=np.linalg.eigvalsh(.5*(J+J.T))
    return start,model,eig[0]


def describe(s,f,lever=0.,ratio=0.):
    x,r,k=solve(s,f,lever,ratio*f)
    row=dict(support=s.name,along=int(s.along),load_N=f,offset_mm=lever*1000.,ratio=ratio)
    empty=("tilt_deg","shift_mm","travel_mm","outer_mm","axial_pct","stable_N_m","seat",
           "min_N","max_N","coil_mm","margin_mm","resid_nN")
    if r is None:
        return row|dict(converged=0,within=0)|dict.fromkeys(empty)
    v=r["per"]
    span=max(r["stroke"])
    margin=6.50-2.39*1.05-span*1000.
    status=k>0. and r["inside"] and margin>=0.
    return rounded(row|dict(converged=1,within=int(status),
        tilt_deg=np.rad2deg(r["tilt"]),shift_mm=x[0]*1000.,travel_mm=x[1]*1000.,
        outer_mm=r["deflect"]*1000.,axial_pct=r["worst"]*100.,stable_N_m=k,seat=int(r["inside"]),
        min_N=min(v),max_N=max(v),coil_mm=span*1.e3,margin_mm=margin,
        resid_nN=np.max(abs(r["residual"]))*1.e9),8)


def cases():
    for s in (PAIR,SECOND,ALIGNED,UNEVEN):
        for f in (GF,4.,10.5):
            for along in (True,False):
                for lever,ratio in ((0.,0.),(1.,0.),(3.,0.),(0.,.5),(3.,.5),(-3.,.5)):
                    yield describe(replace(s,along=along),f,lever*.001,ratio)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    out=list(cases())
    for s in (PAIR,SECOND,ALIGNED,UNEVEN):
        pick=[r for r in out if r["support"]==s.name]
        print(s.name,len(pick),sum(r["converged"] for r in pick),sum(r["within"] for r in pick),
              max(abs(r["tilt_deg"]) for r in pick if r["within"]))
    save(EVIDENCE/"seating.csv",tab(out),p.parse_args().record)
