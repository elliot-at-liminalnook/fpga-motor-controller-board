"""Show when a fast coil can and cannot reject an unannounced motion."""
import argparse
from dataclasses import dataclass,replace
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import GF,EVIDENCE
from .finger import FS,run
from .unseen_motion import Motion,configure,RAW,MOVE,evaluate
from .coil_driver import FIRM,LSB,DRIFT,command,FIXED
from .tandem import model
from .offset import inspect
from .reference import rounded


@dataclass(frozen=True)
class Policy:
    name:str
    p:float|None
    cutoff:float=160.
    roll:float=240.


MAIN=Policy("single",None)
IDLE=Policy("connected",0.)
SOFT=Policy("filtered",.8)
RISK=Policy("too fast",.5,460.,0.)
SEED=9531220
SMALL=tuple(Motion(f,3.,active=.24,catch=.08) for f in (50,100,200,500))
HIT=Motion(100,25.,active=.002,kind="bump",smooth=True)
BUMP=replace(HIT,scale=5.,active=.01)


def play(i,m,policy,seed=SEED,refine=1):
    """A constant request. Only the physical contact receives wall motion."""
    a=replace(MOVE,refine=refine)
    rig=configure(i,m,seed=seed,a=a)
    x,w,c,z,meta=rig
    j=meta["first"]
    need(np.all(x[j:,0]==4.),"unplanned pressure command")
    t,p,h=model(i,FIRM,seed)
    p.apply(rig,t)
    if policy.p is not None:
        q=replace(command(t),cap=536*LSB,codes=536,fb=policy.p,corner=policy.cutoff)
        q.apply(w,c,x,j)
        FIXED.apply(rig,t)
        meta["start"]=j
        DRIFT.install(rig,t)
        c["fine_roll"]=policy.roll
    h.apply(rig,t)
    return rig,run(*rig[:4]),a


def check(i,m,p,**kw):
    rig,y,a=play(i,m,p,**kw)
    t=evaluate(rig,y,m,RAW,a)
    d=inspect(y,rig[:4])
    j=rig[-1]["first"]
    start=j+m.start
    fails=np.flatnonzero(y.fine_block[j:])
    k=int(j+fails[0]) if len(fails) else len(y)
    high=(y.peak[j:]-4.)/GF
    low=(y.least[j:]-4.)/GF
    # Include within-frame peak, not only the force of a full frame.
    strong=max(max(high),-min(low))
    pre=max(max(high[:m.start]),-min(low[:m.start]))
    arm=max(y.aux_peak)
    return t|rounded(dict(law=p.name,blocked=int(len(fails)>0),before=int(k<start),
        first_ms=(k-start)*1000./FS if len(fails) else None,
        highest_gf=strong,pre_gf=pre,measured_pre_gf=max(abs(y.corrected[j:start]-4.))/GF,
        sense_peak_gf=max(abs(y.corrected[j:]-4.))/GF,
        tilt_deg=d["tilt_deg"],angular=d["small"],aux_peak_A=arm,max_V=max(abs(y.aux_volts)),
        model_ok=int(t["held"] and arm<=.2 and max(y.aux_stroke)<=.00075 and d["small"] and not len(fails) and not max(y.acc_clip)),
        stopped=int(max(y.digital)),sensor_clip=int(max(y.acc_clip)),limited=int(max(y.fine_full)),
        tilt_mm=d["outer_mm"],pressure_hold=int(min(y.least[j:])>0.),
        stroke_mm=max(y.aux_stroke)*1.e3),8)


def summary(d):
    def v(k):return [r[k] for r in d]
    return rounded({k:d[0][k] for k in ("law","seed","kind","hz","active_ms","amplitude_um","refine")}|
      dict(n=len(d),**{k:sum(v(k)) for k in ("before","blocked","limited","model_ok","sensor_clip",
           "held","settled","stopped","pressure_hold")},median_gf=np.median(v("rms_gf")),
           worst_gf=max(v("rms_gf")),median_peak_gf=np.median(v("highest_gf")),
           worst_peak_gf=max(v("highest_gf")),prior_gf=max(v("pre_gf")),
           worst_after_gf=max(v("after_gf")),prior_pressure_gf=max(v("measured_pre_gf")),
           largest_A=max(v("aux_peak_A")),work_nJ=max(v("balance_nJ")),
           wall_pJ=max(v("work_error_pJ")),stroke_mm=max(v("stroke_mm"))),8)


def main(record):
    rows=[]
    table=[]
    for m in (*SMALL,HIT,BUMP):
        for p in ((MAIN,IDLE,SOFT,RISK) if m==SMALL[0] else (MAIN,IDLE,SOFT)):
            d=[check(i,m,p,refine=2 if m==HIT else 1) for i in range(12)]
            s=summary(d)
            print(m.kind,m.rate,m.active,p.name,*(s[k] for k in
               ("median_gf","worst_peak_gf","prior_gf","before","blocked","model_ok")),flush=True)
            need(s["work_nJ"]<2. and s["wall_pJ"]<20.,"pressure or moving wall work")
            rows+=d
            table.append(s)
    save(EVIDENCE/"interference.csv",tab(table),record)
    save(EVIDENCE/"interference_cases.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
