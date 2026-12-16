"""One-plane bound for a folded leaf guide with parallel compression springs."""
from dataclasses import dataclass,replace
import argparse
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE
from .guide import Leaf
from .reference import rounded


@dataclass(frozen=True)
class Fold:
    name:str="fold"
    # A bank on each side of a 10 mm spacing, repeated in series.
    bank:Leaf=Leaf(t=.00014,width=.0035,length=.015,count=2)
    pitch:float=.010
    link:float=5.
    tip_mg:float=85.        # additional distal carrier, shoes and cover
    return_mg:float=70.     # effective turn at half speed, actual mass
    coil_mg:float=80.       # both complete springs, analytical estimate
    gap:float=.00040
    rate:float=3810.
    drag:float=.025
    damper:float=.20
    scatter:bool=False
    scale:float=1.

    def travel(self,F):
        t=self.bank.k
        return min(F/t,(F+self.gap*self.rate)/(t+self.rate))

    def clearance(self,F):
        return .0065-1.05*.00239-max(0.,self.travel(F)-self.gap)

    def constraint(self,f=10.5,x=.003,q=.5,z=.0006,force=False):
        # Treat the extreme side of the pair as if it carries all of
        # the coupled side load plus the moment from an offset touch.
        l=self.bank
        thrust=f*(x/self.pitch+q*(1.+z/self.pitch))
        axis=l.count*l.width*l.t*l.E/l.length
        travel=self.travel(f)
        value=dict(guide=self.name,load_N=f,t_um=l.t*1.e6,bank_mm=l.count*l.width*1.e3,
            length_mm=l.length*1.e3,pitch_mm=self.pitch*1.e3,guide_N_mm=l.k*.001,
            stroke_mm=travel*1.e3,coil_N=max(0.,travel-self.gap)*self.rate,
            remaining_mm=1.e3*self.clearance(f),moving_mg=self.moving*1.e6,both_g=l.kg*4000.,
            limit_N=l.axial,thrust_N=thrust,margin=l.axial/thrust,
            straight_axial_N_mm=axis*.001,straight_angular_Nm=axis*self.pitch**2/4.,
            bending_MPa=1.e-6*1.5*l.E*l.t*travel/l.length**2)
        if force:
            need(thrust<l.axial,"unstable leaves")
            # Nonlinear per-bank checks with fixed end slopes.
            for tag,load in (("in",thrust),("flat",0.),("out",-thrust)):
                a,b,c=l.bend(travel*.5,load)
                value[tag+"_N"]=a
                value[tag+"_um"]=b*1.e6
                value[tag+"_MPa"]=c*1.e-6
        return rounded(value,8)

    @property
    def moving(self):
        # Effective mass for a constrained path. Each stage changes speed
        # from 0 to half and from half to full. Use clamped cubic shapes.
        # Integral of (3u^2-2u^3)^2 is 13/35.
        return (48./35.)*self.bank.kg+(self.tip_mg+.25*self.return_mg+self.coil_mg/3.)*1.e-6

    @property
    def total(self):
        return self.bank.kg*4.+1.e-6*(self.tip_mg+self.return_mg+self.coil_mg)

    @property
    def shared(self):
        return 22./35.*self.bank.kg+(self.return_mg*.25+self.coil_mg/6.)*1.e-6

    @property
    def base(self):
        return self.moving-self.tip_mg*1.e-6

    def apply(self,rig,m):
        x,w,c,z,meta=rig
        rng=np.random.default_rng([meta["seed"],meta["i"],11652])
        k,gap,rate,damp,mass=(rng.uniform(-1.,1.,5) if self.scatter else np.zeros(5))
        actual=self.scale*(1.+mass*.20)
        increase=actual*self.moving
        w["common_mass"]=actual*self.shared
        w["tip_mass"]+=actual*self.base
        w["load_mass"]+=actual*self.base
        w.update(face_stiff=self.rate*(1.+rate*.10),face_ramp=0.,face_grade=0.,
            face_web=0.,face_span=0.,face_spring=self.bank.k*(1.+k*.15),
            face_visc=self.drag,face_dash=self.damper*(1.+damp*.30),face_knee=self.gap+gap*.00007)
        w["face_mass"]+=increase
        w["series"]*=self.link
        w["curve"]*=self.link
        c["attached"]+=self.total
        # Existing proxy has a smooth transition to the firmer support.
        # Tiny positive cubic keeps its inversion defined down to zero.
        c.update(plan_linear=self.bank.k,plan_web=1000.,plan_support=self.rate,
                 plan_stop=self.gap-.000075,plan_ramp=.0001)


BASE=Fold()
THICK=replace(BASE,name="thick",bank=replace(BASE.bank,t=.00016))
SLIM=replace(BASE,name="slim",bank=replace(BASE.bank,t=.00012))
LONG=replace(BASE,name="long",bank=replace(BASE.bank,length=.021,t=.00018))
STIFF=replace(BASE,name="stiff",bank=replace(BASE.bank,t=.00019))


def readback(record):
    data=[]
    broad=[]
    for variant in (BASE,THICK,SLIM,LONG,STIFF):
        for f in (4.,10.5):
            row=variant.constraint(f)
            broad.append(row)
            if row["margin"]>1.:
                data.append(variant.constraint(f,force=True))
                print(variant.name,f,*(data[-1][k] for k in ("guide_N_mm","stroke_mm","moving_mg",
                                            "margin","flat_MPa","out_MPa")))
    save(EVIDENCE/"fold.csv",tab(broad),record)
    save(EVIDENCE/"fold_leaf.csv",tab(data),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    readback(p.parse_args().record)
