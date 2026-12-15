"""Reach, settle and back away across a gap unknown to the force law."""
import argparse
from functools import lru_cache

import numpy as np
from scipy.stats import qmc

from ..baseline import tab,save
from ..held import need
from . import EVIDENCE,GF,OUT
from .finger import FS,DT,run,schedule,balance
from .hunt import CENTER,FIRST
from .unseen import PADS,spectrum
from .reserve import fixture
from .reference import rounded

SEED=828337
END=1.45
EXIT=.25
SLIM=dict(face_mass=.00015,face_spring=46.,face_stiff=7000.,
          face_knee=.00038,face_dash=.105)
SKINS=dict(bare={},gentle=SLIM,firm=SLIM|dict(face_spring=180.),
           light=SLIM|dict(face_mass=.00004,face_spring=135.,face_dash=.065),
           heavy=SLIM|dict(face_mass=.0004,face_spring=135.,face_dash=.24))


@lru_cache(maxsize=16)
def variety(seed):
    return qmc.Sobol(9,seed=seed+51947,scramble=True).random_base2(6)


def specimen(i,skin,seed=SEED,style="mechanics",stage=CENTER):
    w=fixture(i,stage,style,seed)
    p=variety(seed)[i]
    gap=(.21+1.49*p[0])*1.e-3
    for j,key in enumerate(("face_mass","face_spring","face_knee","face_stiff","face_dash","face_curve","face_web")):
        if key in skin: w[key]=skin[key]*(.8+.4*p[j+1])
    if "face_span" in skin: w["face_span"]=skin["face_span"]*(.95+.10*p[8])
    for key in ("face_ramp","face_visc","face_grade"):
        if key in skin: w[key]=skin[key]
    return gap,w


def seconds(x):
    return round(FS*x)


def first(mask):
    return int(np.argmax(mask)) if np.any(mask) else None


def settled(mask,minimum):
    # First continuous window at least minimum frames long.
    a=np.flatnonzero(np.diff(np.r_[False,mask,False]))
    if not len(a):
        return None
    k=first(np.diff(a)[::2]>=minimum)
    return int(a[2*k]) if k is not None else None


def approach(target=GF,exit_time=END,extra=EXIT,gap=.001,**kw):
    t=np.arange(seconds(exit_time+extra))/FS
    return schedule(exit_time+extra,surface=gap,target=np.where(t<exit_time,target,0.),**kw)


def scores(r,goal=GF,exit_time=END,gap=.001):
    k=seconds(exit_time)
    need(k>seconds(.050) and len(r)>=k+seconds(.05),"hold and release duration")
    start=first(r.peak[:k]>0.)
    f=r.actual/GF
    error=np.abs(f[:k]-goal/GF)
    tolerance=min(.25,.25*goal/GF)
    lock=settled(error<=tolerance,seconds(.030))
    end=settled(r.peak[k:]<=.01*GF,seconds(.015))
    worst=np.max(error[-seconds(.045):])
    high=max(r.peak[:k])/GF
    motion=max(abs(r.x).max(),abs(r.finger).max(),abs(r.carrier).max())
    upright=(not np.any(r.digital) and not np.any(r.over) and motion<=.008)
    gentle=(high<=goal/GF+max(.5,goal/GF*.10))
    stable=worst<=tolerance
    off=not np.any(r.peak[-seconds(.05):]>0.)
    complete=bool(gentle and upright and stable and off)
    if start is not None:
        i=start
        j=i+seconds(.04)
        peak=np.argmax(r.peak[i:j])+i
        initial=float(r.speed[i-1]) if i else None
    return rounded(dict(goal_N=goal,gap_mm=1e3*gap,
        valid=int(upright),gentle=int(gentle),stable=int(stable),
        clear=int(off),complete=int(complete),miss=int(start is None),
        first_ms=None if start is None else start*1e3*DT,
        first_speed=None if start is None or not initial else 1e3*initial,
        first40_gf=None if start is None else r.peak[peak]/GF,
        at_peak_gf=None if start is None else r.estimated[peak]/GF,
        peak_time_ms=None if start is None else (peak-start)*1e3*DT,
        worst_gf=high,late_gf=worst,mean_gf=np.mean(f[k-seconds(.045):k]),
        settle_ms=None if lock is None else lock*1e3*DT,
        zero_ms=None if end is None else end*1e3*DT,
        last_gf=np.max(f[-seconds(.05):]),
        after50_gf=f[k+seconds(.05)-1],
        separation_mm=(gap-r.finger[-1])*1e3,
        layer_mm=np.max(r.carrier-r.finger)*1.e3,
        max_travel_mm=1e3*motion,worst_phase_A=np.max(r.max_amp),
        numeric_nJ=np.max(abs(balance(r)))*1.e9,
        stopped=int(np.any(r.digital)),overload=int(np.any(r.over))),8)


def summary(rows):
    def q(k,v=.5):
        a=[r[k] for r in rows if r[k] is not None]
        return np.quantile(a,v) if a else None
    def count(key):
        return sum(r[key] for r in rows)
    return rounded(dict(n=len(rows),**{k:count(k) for k in
        ("miss","valid","gentle","stable","clear","complete")},
        contact_ms=q("first_ms"),speed_mm_s=q("first_speed"),
        lock_ms=q("settle_ms"),lock95_ms=q("settle_ms",.95),
        lock_missing=sum(r["settle_ms"] is None for r in rows),
        touch95_gf=q("first40_gf",.95),touch_max_gf=q("first40_gf",1),
        peak_gf=q("worst_gf",1.),late_gf=q("late_gf",1.),
        release_ms=q("zero_ms"),last_gf=q("last_gf",1.),
        travel_mm=q("max_travel_mm",1.),layer_mm=q("layer_mm",1.),
        phase_A=q("worst_phase_A",1.),numeric_nJ=q("numeric_nJ",1.)),8)


def groups(rows,names):
    for keys in dict.fromkeys(tuple(r[k] for k in names) for r in rows):
        data=[r for r in rows if tuple(r[k] for k in names)==keys]
        yield dict(**dict(zip(names,keys,strict=True)),**summary(data))


def study(n=64):
    for i in range(n):
        m=spectrum(i,True,SEED)
        for name,cover in SKINS.items():
            gap,w=specimen(i,cover)
            for load,target,end in (("one",GF,END),("gentle",.12,.45),("pinch",4.,.45)):
                r=run(approach(target,end,gap=gap),w,FIRST,m)
                yield dict(i=i,pad=PADS[i%8],cover=name,load=load,**scores(r,target,end,gap))
        if i%8==7: print("gap",i+1,flush=True)


def main(record=False):
    OUT.mkdir(exist_ok=True,parents=True)
    rows=list(study())
    summary=list(groups(rows,("cover","load")))
    (OUT/"encounter.csv").write_text(tab(rows))
    save(EVIDENCE/"encounter.csv",tab(summary),record)
    save(EVIDENCE/"contact_one.csv",tab([r for r in rows if r["load"]=="one"]),record)
    print(tab(summary))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
