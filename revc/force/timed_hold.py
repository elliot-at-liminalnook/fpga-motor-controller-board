"""Separate acceleration, request timing and hold duration under the same two grants."""
import argparse
import json
from pathlib import Path

import numpy as np
from . import EVIDENCE,glide as g,residual as r
from ..held import digest,need
from ..baseline import save,tab
from .reference import rounded

REFINE=(7,8,11,14,18,21)
SLICES={
    # Match a 246 ms available touch time at both speeds, including release.
    "short":dict(hold=730.),
    "short_interval":dict(hold=730.,interval=True),
    "long_interval":dict(travel=350.,interval=True),
    # Keep the 790 ms outer deadline AND a 306 ms touch, so the arm
    # has 60 ms less time to settle between the reach and first approach.
    "overlap":dict(travel=350.,begin=404.),
    "overlap_interval":dict(travel=350.,begin=404.,interval=True),
}


def cases():
    for label,props in SLICES.items():
        for i in range(16):yield label,i,g.job(i,**props)
    for i in REFINE:yield "critical",i,g.job(i,steps=2,interval=True)


def extra(wd):
    return g.extra(wd)|dict(timing=digest(Path(__file__)),earlier=digest(EVIDENCE/"glide.json"))


def load(source):
    meta=json.loads((EVIDENCE/(source+".json")).read_text())
    return {(row["group"],int(row["device"])):(row,receipt) for row,receipt in
            zip(r.read(source),meta["cases"],strict=True)}


def check(record):
    history=load("glide")
    details=[]
    current=load("timed_hold")
    for (label,i),(row,receipt) in current.items():
        y=r.evidence("timed_hold",receipt)
        audit=r.calculate(row,y)
        touch=round(float(row["time_ms"])*20)
        release=round(float(row["close_ms"])*20)
        old="same_time" if label=="short" else "interval"
        if label.startswith("overlap"):old="same_speed" if label=="overlap" else "long_interval"
        if label=="critical" and i>=16:old="fresh_interval"
        if label=="long_interval":old="same_speed"
        source="timed_hold" if old=="long_interval" else "glide"
        entries=current if source=="timed_hold" else history
        reference,before=entries[(old,i)]
        z=r.evidence(source,before)
        frames=0
        if label.startswith("short"):frames=release
        if label.startswith("overlap"):frames=touch
        if frames:
            need(y.keys()==z.keys(),"channels changed")
            for name in y:
                need(np.array_equal(y[name][:frames],z[name][:frames]),"earlier signal changed "+name)
        shortest=release-touch
        need(shortest in (4920,6120) and len(y["j"])==release+1600,"misaligned hold")
        final=release-1600
        slack=(final-int(row["touch"]))*0.05 if int(row["touch"])>=0 else None
        same=abs(float(reference["time_ms"])-float(row["time_ms"]))<.0001
        details.append(rounded(dict(group=label,device=i,matched=old,accepted=int(row["accepted"]),
            reference=int(reference["accepted"]),duration_ms=shortest*.05,
            same_onset=int(same),prefix=frames,channels=len(y),before_score_ms=slack,
            change_peak_gf=float(row["peak_gf"])-float(reference["peak_gf"]),
            change_hold_gf=float(row["delivered_gf"])-float(reference["delivered_gf"]),
            changed=int(reference["accepted"]!=row["accepted"]),
            missing=audit["lost_frames"],reaction_error_mgf=audit["reconstruction_mgf"]),9))
    save(EVIDENCE/"timed_comparison.csv",tab(details),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--resume",action="store_true")
    p.add_argument("--readback",action="store_true")
    args=p.parse_args()
    if not args.readback:
        g.f.run("timed_hold",cases,g.install,args.record,extra,g.compare,args.resume)
    check(args.record)
