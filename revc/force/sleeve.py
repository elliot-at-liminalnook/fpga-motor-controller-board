"""Separate lateral guidance, deep vertical travel and gentle landing."""
from dataclasses import dataclass,replace
import argparse
import numpy as np

from ..held import need
from ..baseline import tab,save
from . import GF,EVIDENCE,OUT
from .fold import Fold,BASE
from .elastic_trials import score,totals,LIGHT
from .cushion import BUMP,CUSHION,STANDARD,STEEL,Locked,model
from .unseen_motion import MOVE,RAW,result,evaluate,FS
from .reference import rounded,rms

SEED=9216741


@dataclass(frozen=True)
class Skin(Fold):
    name:str="skin"
    depth:float=.0004    # m
    half:float=.010      # N
    hard:float=4.e-6     # m/N
    scatter:bool=True
    drift:float=0.
    def apply(self,rig,m):
        super().apply(rig,m)
        x,w,c,z,meta=rig
        rng=np.random.default_rng([meta["seed"],meta["i"],26548])
        d,p,h=rng.uniform(-1.,1.,3) if self.scatter else np.zeros(3)
        w.update(skin=self.depth*(1.+.25*d),skin_turn=self.half*2.**p,skin_firm=self.hard*2.**h)
        if self.drift:
            # Apply the same compression-rate loss to the entire
            # contact pair. Model choice only.
            w["dissipation"]=self.drift


PILOT=Skin()
BARE=replace(BASE,name="bare",scatter=True)
DRY=replace(PILOT,name="dry",scatter=False)
DRAG=replace(PILOT,name="lossy",drift=8.)
DOUBLE=replace(PILOT,name="mass",scale=2.)


def depth(f,w):
    return f*(w["pad"]+w.get("skin_firm",0.)+w.get("skin",0.)/(w.get("skin_turn",1.)+f))


def cycles(record,f):
    table=[]
    allrows=[]
    for pad in (BARE,PILOT,DRAG,DOUBLE):
        refine=2 if pad is DRAG and f>5 else 1
        d=[score(i,f,pad,seed=SEED,instrument=replace(LIGHT,refine=refine))|dict(refine=refine)
           for i in range(15)]
        t=totals(d)|dict(refine=refine)
        table.append(t)
        allrows+=d
        print(pad.name,f,*(t[k] for k in ("cycle_ok","step","steady","task","space_task",
                "first_gf","biggest_gf","stroke_mm","balance_nJ")),flush=True)
    tag="skin_strong" if f>5 else "skin_light"
    (OUT/(tag+"_all.csv")).write_text(tab(allrows))
    save(EVIDENCE/(tag+".csv"),tab(table),record)


def tangent(w,f,k):
    if not w.get("common_mass"):return model(w,f,k)
    need(not w["face_span"] and not w["face_ramp"] and w["power"]==1. and
         not w.get("progressive") and not w.get("output_dry") and
         not w.get("gap") and not w.get("guide_k"),"guide approximation")
    a,b=w["face_spring"],w["face_stiff"]
    coil=(f-w["face_knee"]*a)*b/(a+b)
    need(coil>0.,"linearized below engagement")
    P=w.get("skin_turn",1.)
    compliance=w["pad"]+w.get("skin_firm",0.)+w.get("skin",0.)*P/(P+f)**2
    return Locked((w["load_mass"]-w["tip_mass"],w["tip_mass"],w["face_mass"]),
                  (np.hypot(w["series"],np.sqrt(2.*f*w["curve"])),k,a+b,1./compliance),
                  (w["transfer"],w["beam_b"],w["face_dash"]+w["face_visc"]*coil,
                   f*w.get("dissipation",0.)),w["common_mass"])


def measure(i,m=BUMP,pad=PILOT,seed=SEED,a=MOVE):
    rig,y=result(i,m,RAW,seed,a,change=pad.apply)
    out=evaluate(rig,y,m,RAW,a)
    x,w,_,_,meta=rig
    first=meta["first"]
    j,k=first+m.start,first+m.end
    nominal=tangent(w,m.load,y.reaction_k[j])
    path=m.motion(i,seed,len(y)-first)[m.start:m.end+1]
    locked=nominal.response(path)
    base=y.actual[j-60:j].mean()
    delta=y.actual[j:k]-base
    extension=max(y.foot-y.finger)
    clear=None
    if w.get("common_mass"):
        clear=(.0065-.00239*1.05-extension+w["face_knee"])*1.e3
    return out|rounded(dict(cover=pad.name,change_gf=max(abs(delta))/GF,
           analytic_gf=max(abs(locked))/GF,difference_gf=rms(delta-locked)/GF,
           actual_loss=w["dissipation"],clear_mm=clear,
           stroke_mm=max(abs(y.x))*1.e3,compression_mm=extension*1.e3,
           whole_gf=max(max(y.peak[j:k])-base,base-min(y.least[j:k]))/GF,
           max_g=max(y.acc_peak)/9.80665,rail=int(max(y.acc_rail))),9)


def impacts(record):
    table=[]
    cases=[]
    for pad in (STANDARD,CUSHION,PILOT,DOUBLE,DRAG):
        for t in (.0005,.001,.002,.005):
            d=[measure(i,replace(BUMP,active=t),pad) for i in range(9)]
            cases+=d
            keys=("cover","seed","refine","load_N","active_ms","loss","amplitude_um")
            line={k:d[0][k] for k in keys}
            line.update(n=len(d),held=sum(r["held"] for r in d),rail=sum(r["rail"] for r in d))
            for k in ("change_gf","analytic_gf","whole_gf","peak_gf","difference_gf","balance_nJ",
                      "after_gf","stroke_mm","max_g","actual_loss","recover_ms","peak_N","clear_mm"):
                v=[r[k] for r in d if r[k] is not None]
                line[k]=((min if k=="clear_mm" else max)(v)) if v else None
            line["recovered"]=sum(r["settled"] for r in d)
            print(pad.name,t,*(line[k] for k in ("held","rail","peak_gf","analytic_gf","difference_gf",
                                      "after_gf","max_g","balance_nJ")),flush=True)
            table.append(line)
    save(EVIDENCE/"skin_bump.csv",tab(table),record)
    save(EVIDENCE/"skin_impact.csv",tab(cases),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    g=p.add_mutually_exclusive_group()
    g.add_argument("--strong",action="store_true")
    g.add_argument("--impact",action="store_true")
    args=p.parse_args()
    if args.impact:impacts(args.record)
    else:cycles(args.record,10.5 if args.strong else 4.)
