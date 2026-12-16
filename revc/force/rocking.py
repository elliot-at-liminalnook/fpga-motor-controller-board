"""Distinguish the object's first hit from a later impact inside the fingertip."""
import argparse
import numpy as np

from ..baseline import save,tab
from . import GF,EVIDENCE
from .reference import rounded
from .offset import approach,inspect,FS
from .ring_test import options,mixture,NEXT


def strike(i=23,panel=6,seed=NEXT,boost=7.569446773,refine=1):
    shape=mixture(options(True)[panel],i,seed)
    y,parts=approach(i,shape,seed,boost=boost,refine=refine)
    x,w,c,z=parts
    stats=inspect(y,parts)
    hit=np.flatnonzero(y.actual>0.)[0]
    start=np.flatnonzero(y.post_peak>0.)
    first=np.argmax(y.peak[:hit+FS//1000])
    peak=np.argmax(y.peak)
    post=start[0] if len(start) else None
    # The first seat to touch is the one with the smallest relative
    # clearance. Find its location from the previous closing motion.
    velocity=None
    if post is not None:
        s=post-1
        xpost=w["rim"]*np.cos(np.arange(8)*np.pi/4.+w["rim_phase"])
        h=xpost/w["rim"]
        gap=w["face_knee"]+w["rim_slope"]*h+w["rim_pair"]*(2*h*h-1.)
        motion=y.under[s]-y.finger[s]+xpost*y.tilt[s]-gap
        speed=y.under_speed[s]-y.speed[s]+xpost*y.tilt_rate[s]
        where=np.argmax(np.where(speed>0.,motion/np.maximum(speed,1.e-20),-np.inf))
        velocity=speed[where]*1000.
    time=lambda j:(j-hit)*1000./FS if j is not None else None
    errors=np.flatnonzero(abs(y.actual-GF)>.25*GF)
    sweep=np.count_nonzero(y.least[hit+1:]<=0.)
    report=rounded(dict(seed=seed,i=i,panel=shape.name,refine=refine,gain=boost,
        hit_ms=hit*1000./FS,fast_gf=y.peak[first]/GF,reach_ms=time(first),
        post_ms=time(post),post_speed=velocity,max_post_gf=max(y.post_peak)/GF,
        peak_gf=y.peak[peak]/GF,mean_gf=y.actual[peak]/GF,read_gf=y.estimated[peak]/GF,
        peak_ms=time(peak),raw_gf=y.corrected[peak]/GF,angle_deg=np.rad2deg(y.tilt[peak]),
        settle_ms=time(errors[-1]+1),reopen_ms=sweep*1000./FS,
        late_gf=max(abs(y.actual[-900:]-GF))/GF,work_nJ=stats["pressure_nJ"]),10)
    return report,y


def study(record):
    cases=((29,5),(8,6),(17,6),(23,6),(14,7),(32,7))
    rows=[]
    for i,p in cases:
        for gain in (7.569446773,4.):
            for n in (1,2,4):
                row,y=strike(i,p,boost=gain,refine=n)
                rows.append(row)
                if n==4:print(p,i,gain,*(row[k] for k in ("post_ms","post_speed","peak_ms",
                   "peak_gf","read_gf","settle_ms")),flush=True)
    save(EVIDENCE/"rocking.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    study(p.parse_args().record)
