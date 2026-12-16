"""Move the bearing film outward and test whether it can replace four guide springs."""
import argparse
from dataclasses import dataclass,replace
from functools import lru_cache
import numpy as np
from ..held import need
from ..baseline import save,tab
from . import GF,EVIDENCE,OUT
from .annulus import Sheet,fit
from .vent import air
from .pretension import stiffness
from .skirt import Spring,ACTIVE,LOOSE,setup,describe,collect,PRIOR,FEATHER,TRAIN,RULE
from .reference import rounded


@lru_cache(maxsize=24)
def fitted(rad,span):
    # Shape is independent of nominal modulus and gauge for the
    # tension-only fit. Use the clamped result for the initial slope.
    sample=Sheet(inside=rad,outside=rad+span)
    a=fit(sample)
    return a[0]["cubic"],a[0]["span_mm"]*.001,max(abs(r["error_pct"]) for r in a)


@dataclass(frozen=True)
class Collar:
    name:str="outer"
    radius:float=.0095
    width:float=.0025
    gauge:float=.00010
    land:float=.00070
    thick:float=.00020
    loss:float=1.
    slope:float=113.
    coat:float=6.e-6
    elastic:float|None=None
    scatter:bool=True
    seat:float=0.
    bonded:float=1.
    posts:float=1.
    @property
    def sheet(self):
        return Sheet(inside=self.radius,outside=self.radius+self.width,film=self.gauge,
                     E=self.elastic or 1.5e6)
    @property
    def aluminium(self):
        return np.pi*self.land*(2.*self.radius-self.land)*self.thick*2700.

    def apply(self,rig,t):
        x,w,c,z,m=rig
        need(0.<self.radius<w["rim"] and not w.get("under_mass"),"film inside posts")
        r=np.random.default_rng([m["seed"],m["i"],2734])
        free,k,p,wt,seat,drag=r.uniform(-1.,1.,6) if self.scatter else np.zeros(6)
        v=r.uniform(-1.,1.) if self.scatter else 0.
        nominal=self.sheet
        young=nominal.E
        a=replace(nominal,film=self.gauge*(1.+.08*v),E=young*(1.+free*.23),p=nominal.p*(1.+p*.5))
        B,l,err=fitted(self.radius,self.width)
        # Use eight vent holes of diameter 3 mm for the air calculation.
        # This area requires openings in the supporting structure.
        fluid=air(gap=w["face_knee"],count=8,diameter=.003)
        scale=nominal.volume_area/air()["area_mm2"]*1.e6
        mass=fluid["inertial_mg"]*scale**2*1.e-6
        damping=fluid["viscous_Ns_m"]*scale**2
        old=air(gap=w["face_knee"])
        h=w["face_mass"]-old["inertial_mg"]*1.e-6
        total=(self.aluminium+self.coat)*(1.+.25*wt)
        film=a.weight/3.
        added=total+film+mass-old["inertial_mg"]*1.e-6
        w["face_mass"]+=added
        w["tip_mass"]+=2.*film
        w["load_mass"]+=2.*film
        w["rim_inertia"]+=.5*((self.radius-.5*self.land)**2*total+self.radius**2*film)
        q=a.outside/a.inside
        first=(np.log(q)*(q*q+1.)/(q*q-1.) if self.bonded<0. else
               2.*stiffness(a,True,self.bonded)/a.clamped())
        # `posts` changes the material tangent, leaving dimensions and mass fixed.
        w["face_stiff"]*=self.posts
        c["plan_support"]*=self.posts
        c["plan_stop"]+=self.seat
        w.update(rim_inner=self.radius,rim_first=first,
            face_web=B*a.film/.00005*a.E/1.5e6,face_spring=a.clamped(),face_span=l,
            face_dash=w["face_dash"]*self.loss+damping-old["viscous_Ns_m"],
            face_knee=w["face_knee"]+self.seat)
        c["attached"]+=self.aluminium+self.coat+nominal.weight+mass-old["inertial_mg"]*1.e-6
        c.update(plan_linear=self.slope,plan_web=B*self.gauge/.00005)
        need(h>0. and err<4.,"film shape fit")


OUTER=Collar()
INNER=Collar("middle",radius=.007,gauge=.000125)
EIGHT=replace(ACTIVE,name="eight",n=8,plan=42.)
FAIL=replace(EIGHT,name="seven",loose=0)


@dataclass(frozen=True)
class Bond:
    name:str="same film bonded"
    E:float=1.5e6

    def apply(self,rig,t):
        _,w,_,_,m=rig
        rng=np.random.default_rng([m["seed"],m["i"],2734])
        free,k,p,wt,seat,drag=rng.uniform(-1.,1.,6)
        a=Sheet(film=.000185*(1.+.08*rng.uniform(-1.,1.)),
                p=.012*(1.+p*.5),E=self.E*(1.+.23*free))
        need(abs(w["face_spring"]/a.clamped()-1.)<1.e-8,"matched film")
        w["rim_first"]=2.*stiffness(a)/w["face_spring"]


def test(i,t=FEATHER,law=PRIOR,model=OUTER,pad=RULE,extra=None,**kw):
    s=model if isinstance(model,Spring) else None
    if isinstance(model,Bond):model=replace(model,E=pad.elastic)
    if isinstance(model,Collar):
        model=replace(model,elastic=model.elastic or pad.elastic,scatter=pad.scatter)
    def change(rig,task):
        if model and not s:model.apply(rig,task)
        if extra:extra(rig,task)
    rig,y=setup(i,t,law,s,change,pad=pad,**kw)
    row=describe(rig,y,t,law,s)
    w=rig[1]
    return row|rounded(dict(shape=model.name if model else "bare",k=w["face_spring"],
            r_mm=w["rim_inner"]*1000.,arm_mm=w["rim_lever"]*1000.,
            full_mg=w["face_mass"]*1.e6,loss_factor=w["face_dash"]),8)


TALL=replace(INNER,name="tall",seat=.00024,posts=1.60,slope=220.)
WIDE=replace(OUTER,name="wide",seat=.00024,posts=1.60,slope=225.)


def panel(t=FEATHER):
    # Absolute peak and tracking for a fixed, difficult 3 mm load offset.
    for model in (None,Bond(),ACTIVE,LOOSE,EIGHT,FAIL,OUTER,INNER,TALL,WIDE):
        for k in (1.5e6,.4e6):yield model,replace(RULE,elastic=k)


def proof(record):
    rows=[]
    for r,h in ((.0035,.000185),(.007,.000125),(.0095,.000100)):
        for p in (.006,.012,.018):
            a=Sheet(inside=r,outside=r+.0025,film=h,p=p)
            z=stiffness(a,False)
            t=stiffness(a,True)
            s=stiffness(a,True,0.)
            q=a.outside/a.inside
            b,l,err=fitted(r,.0025)
            rows.append(rounded(dict(r_mm=r*1.e3,film_um=h*1.e6,pre_pct=p*100.,
                mass_mg=a.weight*1.e6,K_N_m=z,free_N_m=a.small,slope_N_m=a.clamped(),
                zero_rad_mNm=.5*z*r*r*1000.,bond_rad_mNm=t*r*r*1000.,flat_rad_mNm=s*r*r*1000.,
                tension_ratio=np.log(q)*(q*q+1.)/(q*q-1.),bond_ratio=2.*t/z,
                flat_ratio=2.*s/z,axial_error=abs(z/a.clamped()-1.),
                tilt_error=abs(t/stiffness(a,order=32)-1.),span_mm=l*1.e3,
                cubic_N_m3=b*h/.00005,nominal_fit_pct=err),10))
    need(max(max(i["axial_error"],i["tilt_error"]) for i in rows)<1.e-8,"rim mode convergence")
    save(EVIDENCE/"pretension.csv",tab(rows),record)


def main(record):
    proof(record)
    rows=[]
    groups=[]
    for p,h in panel():
        r=[test(i,model=p,pad=h) for i in range(9)]
        a=collect(r)|dict(E_MPa=h.elastic/1.e6,mean_mg=round(np.mean([i["full_mg"] for i in r]),5))
        print(a["shape"],a["E_MPa"],*(a[k] for k in ("usable","post_count","motion_pass",
            "actual_gf","worst_gf","peak_gf")),flush=True)
        rows.extend([line|dict(E_MPa=a["E_MPa"]) for line in r])
        groups.append(a)
    save(EVIDENCE/"flange.csv",tab(groups),record)
    save(EVIDENCE/"flange_cases.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
