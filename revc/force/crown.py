"""A vented membrane over a compliant seat. Compare one or two vertical stages."""
from dataclasses import dataclass,replace
import argparse
import numpy as np

from ..baseline import save,tab
from . import EVIDENCE
from .annulus import SHEET
from .elastic_trials import LIGHT,score,totals
from .sleeve import BARE
from .reference import rounded

SEED=960574


@dataclass(frozen=True)
class Crown:
    name:str="disk"
    back:bool=False
    rate:float=8200.
    gap:float=.00044
    weight:float=.000080
    scatter:bool=True
    factor:float=1.
    loss:float=.035
    linked:float=5.
    def apply(self,rig,m):
        x,w,c,z,meta=rig
        rng=np.random.default_rng([meta["seed"],meta["i"],2734])
        free,k,p,wt,seat,drag=rng.uniform(-1.,1.,6) if self.scatter else np.zeros(6)
        if self.back:
            replace(BARE,scatter=self.scatter,link=self.linked).apply(rig,m)
            for key in ("mass","spring","dash","stiff","knee","visc"):
                w["under_"+key]=w["face_"+key]
        else:
            w["series"]*=self.linked
            w["curve"]*=self.linked
            c["attached"]-=w["face_mass"]
        pre=replace(SHEET,p=SHEET.p*(1.+.5*p))
        scale=self.factor*(1.+.23*free)
        w.update(face_mass=self.weight*(1.+.25*wt),
                 face_spring=pre.small*scale,face_dash=.035*(1.+.35*drag),
                 face_knee=self.gap+seat*.000065,face_stiff=self.rate*(1.+.15*k),
                 face_web=8.8842e7*scale,face_span=.00164456,
                 face_ramp=0.,face_grade=0.,face_visc=self.loss*2.**drag)
        c["attached"]+=self.weight
        if not self.back:
            c.update(plan_linear=SHEET.small,plan_web=8.8842e7,plan_stop=self.gap-.000075,
                     plan_support=self.rate,plan_ramp=.00010)


DISK=Crown()
PAIR=replace(DISK,name="dual",back=True)
STICKY=replace(DISK,name="loss",loss=.4)
THIN=replace(DISK,name="soft film",factor=.4/1.5)
THICK=replace(DISK,name="thick",factor=4.)
LIGHTER=replace(PAIR,name="light",weight=.00005)


def hold(i,f,pad,seed=SEED,refine=1):
    aux={}
    def change(rig,t):
        w=rig[1]
        aux.update(k0_N_m=w["face_spring"],gap_mm=w["face_knee"]*1000.,
                   mg=w["face_mass"]*1.e6)
    r=score(i,f,pad,seed=seed,instrument=replace(LIGHT,refine=refine),change=change)
    return r|rounded(aux,8)|dict(strain_pct=None,in_fit=int(r["deflect_mm"]<=1.6))


def holds(record,f):
    rows=[]
    cases=[]
    for pad in (DISK,PAIR,THIN,THICK,STICKY):
        refine=(4 if f>5 else 2) if pad is STICKY else 1
        d=[hold(i,f,pad,refine=refine) for i in range(15)]
        line=totals(d)|dict(refine=refine,fit=sum(r["in_fit"] for r in d),
                            outer_mm=max(r["deflect_mm"] for r in d))
        print(f,pad.name,*(line[k] for k in ("cycle_ok","step","steady","task","space_task",
                     "first_gf","biggest_gf","stroke_mm","balance_nJ")),flush=True)
        rows.append(line)
        cases+=d
    name="crown_strong" if f>5. else "crown_light"
    save(EVIDENCE/(name+".csv"),tab(rows),record)
    save(EVIDENCE/(name+"_cases.csv"),tab(cases),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--strong",action="store_true")
    args=p.parse_args()
    holds(args.record,10.5 if args.strong else 4.)
