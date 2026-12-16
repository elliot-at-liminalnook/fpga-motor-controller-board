"""Can an independent check on travel and sample continuity veto shared faults?"""
import argparse
import json
from pathlib import Path
import numpy as np

from . import glide as g,residual as r,HERE,EVIDENCE,GF
from ..held import digest,need,canonical
from ..baseline import save,tab

HEADER=HERE/"surface_watch.hpp"
TAG=2097152
N=20


def install(wd):
    g.install(wd)
    (wd/"force/wrist"/HEADER.name).write_bytes(HEADER.read_bytes())
    patch=g.q.p.arm_bench.patch
    patch(wd,"../plant/cushion.hpp",("c.fault<=12","c.fault<=14"))
    patch(wd,"../force/wrist/stylus.hpp",
        ("struct Tool {",'#include "surface_watch.hpp"\nstruct Tool {\n    SurfaceWatch protector{};int fade=0;'),
        ("if(action.fault>=9 && action.fault<=12)","if(action.fault>=9 && action.fault<=14)"),
        ("            pressure.near.output*=factor;", """            if(action.fault==13 || action.fault==14) {
                // 20 ms to half sensitivity. Fault 14 also simulates
                // a motion-reading error that hides the extra travel.
                factor=1.-.5*std::min(1.,double(++fade)/400.);
                if(action.fault==14)sensed-=(1.-factor)*pressure.output/7.5;
            }
            pressure.near.output*=factor;"""),
        ("reason|=witness.inspect(reading,pressure,command.target);",
         """reason|=witness.inspect(reading,pressure,command.target);
        reason|=protector.inspect(reading.position,reading.force,command.target);"""))


def cases():
    for i in (0,1,16,19):
        for name,params in (("normal",{}),("high",dict(goal=.05)),
            ("zero",dict(fault=9)),("scale",dict(fault=10)),("one",dict(fault=12)),
            ("early",dict(fault=9,at=8200)),("already_half",dict(fault=10,at=8200)),
            ("fading",dict(fault=13)),("joint",dict(fault=14))):
            yield name,i,g.job(i,interval=i>=16,**params)
    for name,props in (("normal_fine",{}),("fading_fine",dict(fault=13)),
                       ("scale_fine",dict(fault=10))):
        yield name,0,g.job(0,steps=2,**props)


def first(test):
    pos=np.flatnonzero(test)
    return int(pos[0]) if len(pos) else -1


def nearest(x):
    return np.copysign(np.floor(np.abs(x)+.5),x).astype(np.int64)


def reconstruct(target,position,reading):
    # Vectorized readback from recorded sensor outputs. This must not
    # read contact truth or a flag internal to the controller.
    on=np.flatnonzero(target>0.)
    need(len(on)>N and np.all(np.diff(on)==1) and np.all(target[on]==target[on[0]]),"single probe pass")
    goal=int(nearest(target[on[0]]*1.e6/GF))
    need(goal in (25000,50000),"probe range")
    x=nearest(reading[on]*(1.e6/GF))
    slope=abs(np.diff(x))
    jump=first(np.r_[False,slope>7500])
    identical=np.convolve((slope==0).astype(int),np.ones(39,dtype=int),"valid")==39
    hold=first(np.r_[np.zeros(39),identical])
    engage=first(x*5>=3*goal)
    distance=nearest(position[on]*1.e9)-nearest(x*(9.80665/7.5))
    drift=-1
    if engage>=0 and engage+400<len(on):
        total=np.cumsum(np.r_[0,distance])
        diff=total[N:]-total[:-N]
        k=engage+400-(N-1)
        drift=first(np.r_[np.zeros(engage+400),abs(diff[k:]-diff[k])>N*10000])
    alerts=[jump,hold,drift]
    ix=min([j for j in alerts if j>=0],default=-1)
    mask=sum((TAG<<n) for n,j in enumerate(alerts) if ix>=0 and ix==j)
    return dict(first=ix+int(on[0]) if ix>=0 else -1,code=mask,
        step_ugf=int(max(slope)),datum=engage+400+int(on[0]) if
        engage>=0 and engage+400<len(on) else -1)


def score(t,d,z,row):
    extra=g.compare(t,d,z,row)
    outcome=reconstruct(z["target"],z["position"],z["indicated"])
    if outcome["first"]>=0 and (row["trip"]<0 or row["trip"]>=outcome["first"]):
        need(row["trip"]==outcome["first"] and row["mask"]&outcome["code"]==outcome["code"],
             "online and independent protection disagree")
    if row["mask"]&(TAG*7):
        need(row["trip"]==outcome["first"] and row["mask"]&(TAG*7)==outcome["code"],
             "no independent confirmation of online veto")
    return extra|{"monitor_"+k:v for k,v in outcome.items()}


def extra(wd):
    return g.extra(wd)|dict(secondary=digest(Path(__file__)),inspector=digest(HEADER))


def review(record):
    # A saved replay checks only whether this monitor *would ask* to
    # stop. It says nothing about the impact after a real power cut.
    rows=[]
    for suite in ("mounted_count","glide"):
        meta=json.loads((EVIDENCE/(suite+".json")).read_text())
        for x,run in zip(r.read(suite),meta["cases"],strict=True):
            z=r.evidence(suite,run)
            result=reconstruct(z["target"],z["position"],z["indicated"])
            trip=int(x["trip"])
            candidate=result["first"]
            hit=candidate>=0 and (trip<0 or candidate<=trip)
            rows.append(dict(suite=suite,case=run["case"],device=run["device"],group=x["group"],
                passed=x["accepted"],old=trip,earlier_or_same=int(hit),**result))
    save(EVIDENCE/"surface_review.csv",tab(rows),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--resume",action="store_true")
    ap.add_argument("--review",action="store_true")
    args=ap.parse_args()
    if args.review:review(args.record)
    else:g.f.run("surface_watch",cases,install,args.record,extra,score,args.resume)
