"""Separate speed, mass, cushioning, angular damping and uncertainty at first touch."""
from dataclasses import replace
import argparse
import numpy as np

from ..held import need
from ..baseline import save,tab
from . import GF,EVIDENCE
from .offset import LARGE,CAP,CAP_CENTER,CAP_LOW,CAP_GUIDE,inspect,approach,SEED
from .reference import rounded
from .finger import FS

NEXT=2944612


def screen(i,pad,seed=NEXT,refine=1):
    y,parts=approach(i,pad,seed,refine=refine)
    u,w,c,z=parts
    valid=inspect(y,parts)
    first=np.nonzero(y.actual>0.)[0]
    need(len(first)>0 and first[0]>0,"initial collision")
    j=first[0]
    k=np.argmax(y.peak)
    v=y.speed[j-1]-pad.arm*y.tilt_rate[j-1]
    m=1./(1./w["face_mass"]+pad.arm**2/w["rim_inertia"])
    initial=max(y.peak[j:j+FS//1000])
    later=max(y.peak[j+FS//1000:])
    stable=max(abs(y.actual[-900:]-GF))/GF
    touched=min(y.least[-1000:])>0.
    peak=max(y.peak)/GF
    good=peak<=1.5 and touched and not max(y.digital) and not max(y.over) and stable<=.25
    return rounded(dict(seed=seed,i=i,name=pad.name,refine=refine,pass_touch=int(good),
        bounded=int(good and valid["small"]),angle=valid["tilt_deg"],small=valid["small"],
        max_mm=valid["outer_mm"],arm=pad.arm*1.e3,load_N_mm=1.e-3/w["pad"],
        E_MPa=pad.elastic*1.e-6,dash=w["face_dash"],cover_rate=pad.top,kg=w["face_mass"],
        pitch=pad.size.radius*1.e3,pre_velocity_mm_s=v*1.e3,
        effective_mg=m*1.e6,initial_ms=j*1000./FS,peak_ms=(k-j)*1000./FS,
        fast_gf=initial/GF,late_gf=later/GF,peak_gf=peak,solid_gf=v*np.sqrt(m/w["pad"])/GF,
        quarter_ms=np.pi*.5*np.sqrt(m*w["pad"])*1000.,
        steady_gf=stable,continuous=int(touched),first_hit=int(initial>1.5*GF),
        late_hit=int(later>1.5*GF),post_gf=y.post_peak[k]/GF,
        work_nJ=valid["pressure_nJ"]),9)


def options(case):
    d=replace(CAP,name="base",top=0.,damping=1.,approach=.006)
    if case==0:
        return (LARGE,d,replace(d,name="speed",approach=CAP.approach),
             replace(d,name="damp",damping=CAP.damping),replace(d,name="top",top=CAP.top),
             replace(CAP,name="fast",approach=.006),CAP)
    return (CAP,CAP_CENTER,CAP_LOW,CAP_GUIDE,
            replace(CAP,name="rigid top",top=CAP.top*3.),
            replace(CAP,name="low loss",damping=1.6),
            replace(CAP,name="seat error",slope=-.00012,second=-.00004),
            replace(CAP,name="mixed"))


def mixture(pad,i,seed):
    if pad.name!="mixed":return pad
    edge,t,k,h,s,d=np.random.default_rng([450385,seed,i]).uniform(-1.,1.,6)
    return replace(pad,elastic=pad.elastic*(1. if t>0. else .4/1.5),
                   top=pad.top*2.**k,damping=pad.damping*2.**h,
                   scale=1.+.30*d,arm=edge*.003,slope=.00010*s)


def report(record,test):
    cases=[]
    table=[]
    seed=NEXT if test else SEED
    for pad in options(test):
        data=[screen(i,mixture(pad,i,seed),seed) for i in range(36 if test else 15)]
        row=dict(name=pad.name,seed=seed,n=len(data))
        for k in ("pass_touch","bounded","first_hit","late_hit","continuous","small"):
            row[k]=sum(r[k] for r in data)
        for k in ("fast_gf","late_gf","peak_gf","steady_gf","angle","initial_ms","work_nJ"):
            row[k]=max(r[k] for r in data)
        print(*(row[k] for k in ("name","pass_touch","bounded","first_hit","late_hit",
                              "fast_gf","late_gf","peak_gf","steady_gf","angle")),flush=True)
        cases+=data
        table.append(row)
    tag="ring_new" if test else "ring_changes"
    save(EVIDENCE/(tag+".csv"),tab(table),record)
    save(EVIDENCE/(tag+"_cases.csv"),tab(cases),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--new",action="store_true")
    args=p.parse_args()
    report(args.record,args.new)
