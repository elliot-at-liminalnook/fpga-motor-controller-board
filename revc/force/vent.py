"""Keep the first support clear throughout the light touch and vent the cavity."""
from dataclasses import dataclass,replace
import argparse
import numpy as np

from ..held import need
from ..baseline import save,tab
from . import EVIDENCE,OUT,GF
from .crown import Crown,DISK
from .elastic_trials import score,totals,LIGHT
from .annulus import SHEET
from .reference import rounded

SEED=1633983


def air(gap=.00060,count=4,diameter=.001,length=.001,stroke=.006):
    # Treat the full space under the membrane as one uniform chamber.
    # Recessed pressure relief grooves and port entrance losses not modeled.
    s=SHEET
    swept=s.volume_area
    volume=np.pi*s.outside**2*gap
    stiffness=101325.*swept**2/volume
    area=np.pi*.25*diameter**2*count
    speed=stroke*swept/area
    drag=128.*1.8e-5*length*swept**2/(np.pi*diameter**4*count)
    mass=1.2*length*swept**2/area
    return dict(gap_mm=gap*1.e3,count=count,diameter_mm=diameter*1000.,length_mm=length*1000.,
        flow_mm_s=stroke*1000.,area_mm2=swept*1.e6,volume_mm3=volume*1.e9,
        sealed_N_m=stiffness,velocity_m_s=speed,reynolds=1.2*speed*diameter/1.8e-5,
        viscous_Ns_m=drag,force_gf=drag*stroke/GF,inertial_mg=mass*1.e6,
        corner_us=drag/stiffness*1.e6)


@dataclass(frozen=True)
class Vent(Crown):
    name:str="vent"
    gap:float=.00060
    rate:float=14200.
    gauge:float=.000185
    E:float=1.5e6
    holes:int=4
    bend:float=1.
    loss:float=.10
    weight:float=.000080
    def apply(self,rig,m):
        super().apply(rig,m)
        x,w,c,z,meta=rig
        # Reuse the random pre-stretch and modulus draws. Give thickness
        # an independent variation. Unit mass stays uncertain separately.
        r=np.random.default_rng([meta["seed"],meta["i"],2734])
        free,k,p,wt,seat,drag=r.uniform(-1.,1.,6) if self.scatter else np.zeros(6)
        thickness=self.gauge*(1.+.08*r.uniform(-1.,1.)) if self.scatter else self.gauge
        sheet=replace(SHEET,film=thickness,E=self.E*(1.+free*.23),p=SHEET.p*(1.+p*.5))
        w["face_spring"]=sheet.small+self.bend*(sheet.clamped()-sheet.small)
        w["face_web"]=8.8842e7*(sheet.shear*thickness)/(SHEET.shear*SHEET.film)
        if self.holes:
            fluid=air(gap=w["face_knee"],count=self.holes)
            w["face_dash"]+=fluid["viscous_Ns_m"]
            w["face_mass"]+=fluid["inertial_mg"]*1.e-6
        else:
            # Isothermal tangent of a closed chamber. Treat as local
            # around first touch only. No deep-grip inference.
            w["face_spring"]+=air(gap=w["face_knee"])["sealed_N_m"]
        if not self.back:
            # A single nominal planner for both uncertain film moduli.
            c.update(plan_linear=77.,plan_web=2.5e8)


VENT=Vent()
LOW=replace(VENT,name="low",E=.4e6)
SOFT=replace(LOW,name="free slope",bend=0.)
GUIDED=replace(VENT,name="guide",back=True)
SEALED=replace(VENT,name="blocked",holes=0)


def touch(w):
    z,l=w["face_knee"],w["face_span"]
    k=w["face_spring"]
    load=z*(k+2.*w["face_web"]*l*l*(1.-l/np.hypot(z,l)))
    return dict(spring_N_m=k,gap_mm=z*1.e3,seat_gf=load/GF,
          outside_mg=w["face_mass"]*1.e6,back_N_mm=w["face_stiff"]*1.e-3)


def trial(i,f,pad,seed=SEED,refine=1):
    aux={}
    def install(rig,t):
        aux.update(touch(rig[1]))
    y=score(i,f,pad,seed=seed,instrument=replace(LIGHT,refine=refine),change=install)
    return y|rounded(aux,8)|dict(strain_pct=None,in_fit=int(y["deflect_mm"]<=1.6))


def cycles(record,big=False):
    f=10.5 if big else 4.
    rows=[]
    cases=[]
    for pad in (DISK,VENT,LOW,SOFT,GUIDED):
        group=[trial(i,f,pad) for i in range(18)]
        t=totals(group)
        cases+=group
        get=lambda k:[v[k] for v in group]
        line=t|dict(least_gf=min(get("seat_gf")),most_gf=max(get("seat_gf")),
            soft_N_m=min(get("spring_N_m")),firm_N_m=max(get("spring_N_m")),
            fit=sum(get("in_fit")),outer_mm=max(get("deflect_mm")))
        rows.append(line)
        print(f,pad.name,*(line[k] for k in ("cycle_ok","step","steady","task","space_task",
                "fit","first_gf","biggest_gf","stroke_mm","least_gf","firm_N_m")),flush=True)
    name="vent_strong" if big else "vent_light"
    save(EVIDENCE/(name+".csv"),tab(rows),record)
    save(EVIDENCE/(name+"_cases.csv"),tab(cases),record)


def seals(record):
    from .finger import balance,run
    from .traverse import article
    from .agitation import EXTRA
    from .harmony import Tone
    from .finger import INPUT
    out=[]
    for pad in (VENT,SEALED):
        for i in range(9):
            meta,leg,parts=article(i,4.,seed=SEED)
            x,w,c,z=parts
            x[:,list(INPUT).index("tangent")]=0.
            x[:,list(INPUT).index("side_read")]=0.
            k=leg[0][0]["at"]
            t=Tone(load=4.)
            LIGHT.apply(i,SEED,t)(x,w,c,z,leg[0][1]["at"])
            EXTRA.apply((*parts,meta),t)
            pad.apply((*parts,meta),t)
            y=run(x[:k],w,c,z)
            out.append(rounded(dict(cover=pad.name,seed=SEED,i=i,peak_gf=max(y.peak)/GF,
                         hold_gf=y.actual[-900:].mean()/GF,pp_gf=np.ptp(y.actual[-900:])/GF,
                         outer_um=max(abs(y.finger-y.foot))*1.e6,hit=int(max(y.peak)<=1.5*GF),
                         balance_nJ=max(abs(balance(y)))*1.e9),9))
    for p in (VENT,SEALED):
        group=[v for v in out if v["cover"]==p.name]
        print(p.name,sum(v["hit"] for v in group),max(v["peak_gf"] for v in group),
              max(v["outer_um"] for v in group))
    save(EVIDENCE/"seals.csv",tab(out),record)
    save(EVIDENCE/"ports.csv",tab([rounded(air(count=n,diameter=d*.001),9)
         for n,d in ((4,1.),(2,.5),(1,.3),(1,.2),(1,.1))]),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    g=p.add_mutually_exclusive_group()
    g.add_argument("--strong",action="store_true")
    g.add_argument("--sealed",action="store_true")
    args=p.parse_args()
    if args.sealed:seals(args.record)
    else:cycles(args.record,args.strong)
