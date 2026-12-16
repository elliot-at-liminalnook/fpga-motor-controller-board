"""Veto excess carriage travel before the optical channels reach their target."""
import argparse
from pathlib import Path
import json
import numpy as np
from . import surface_watch as s,residual as r,EVIDENCE,HERE,GF
from ..held import need,digest,canonical
from ..baseline import tab,save
from .reference import rounded

HEADER=HERE/"extension.hpp"
CODE=1<<25
K_MIN=6.25
F0=.006
SPARE_UM=6.35
FRESH=(24,25,26,27,28,29)


def install(wd):
    s.install(wd)
    (wd/"force/wrist"/HEADER.name).write_bytes(HEADER.read_bytes())
    patch=s.g.q.p.arm_bench.patch
    patch(wd,"../plant/cushion.hpp",("c.fault<=14","c.fault<=17"))
    patch(wd,"../force/wrist/stylus.hpp",
         ("struct Tool {",'#include "extension.hpp"\nstruct Tool {\n    Extension extent{};'),
         ("if(action.fault>=9 && action.fault<=14)","if(action.fault>=9 && action.fault<=17)"),
         ("            pressure.near.output*=factor;", """            if(action.fault==15)factor=.75;
            if(action.fault==16) {
                // Hide a shared change of gain by removing whole
                // counts from the travel word. No real pose is read.
                factor=1.-.5*std::min(1.,double(++fade)/400.);
                sensed-=quantize((1.-factor)*pressure.output/7.5,p.pitch);
            }
            if(action.fault==17)factor=1.5;
            pressure.near.output*=factor;"""),
         ("reason|=protector.inspect(reading.position,reading.force,command.target);",
           """reason|=protector.inspect(reading.position,reading.force,command.target);
        reason|=extent.inspect(reading.position,reading.force,command.target);"""))


def cases():
    for i in (0,1,16,19):
        for name,change in (("normal",{}),("high",dict(goal=.05)),
               ("already_half",dict(at=8200,fault=10)),("fading",dict(fault=13)),
               ("paired",dict(fault=16)),("partial",dict(at=8200,fault=15))):
            yield name,i,s.g.job(i,interval=i>=16,**change)
    for i in FRESH:
        for name,change in (("new",{}),("new_half",dict(at=8200,fault=10)),
                 ("new_fading",dict(fault=13))):
            yield name,i,s.g.job(i,interval=True,**change)
    for name,change in (("new_high",dict(goal=.05)),("new_half_high",dict(goal=.05,at=8200,fault=10)),
                ("new_more",dict(at=8200,fault=17)),("new_paired",dict(fault=16)),
                ("new_shift",dict(at=13060,shift=1)),("new_loss",dict(at=13060,shift=-1))):
        yield name,24,s.g.job(24,interval=True,**change)
    for i in (0,24):
        for name,change in (("normal_fine",{}),("half_fine",dict(at=8200,fault=10)),
                         ("fading_fine",dict(fault=13))):
            yield name,i,s.g.job(i,steps=2,interval=i>=16,**change)


def readback(target,position,force):
    active=np.flatnonzero(target>0)
    n=20
    need(len(active)>=n and np.all(np.diff(active)==1),"one continuous request")
    def moving(q):
        u=np.convolve(q,np.ones(n,dtype=np.int64),"valid")
        return u.astype(float)/n
    # SI unit reconstruction from rounded digital words.
    p=moving(s.nearest(position[active]*1.e9))*1.e-9
    f=moving(s.nearest(force[active]*(1.e6/GF)))*1.e-6
    at=active[n-1:]
    crossed=np.flatnonzero(f>=F0)
    result=dict(at=-1,first=-1,excess_um=None,start_only=-1)
    if len(crossed):
        i=crossed[0]
        initial=(p[i:]-p[i]-np.maximum(0.,f[i:]-f[i])*GF/K_MIN)*1.e6
        rebuilt=p[i:]-f[i:]*GF/K_MIN
        exceed=(rebuilt-np.minimum.accumulate(rebuilt))*1.e6
        check=np.flatnonzero(initial>SPARE_UM+1.e-10)
        if len(check):result["start_only"]=int(at[i+check[0]])
        tripped=np.flatnonzero(exceed>SPARE_UM+1.e-10)
        result.update(at=int(at[i]),first=int(at[i+tripped[0]]) if len(tripped) else -1,
            excess_um=round(float(max(exceed)),8))
    return result


def score(t,d,z,row):
    out=s.score(t,d,z,row)
    limit=readback(z["target"],z["position"],z["indicated"])
    first=limit["first"]
    prior=row["trip"]
    expected=first>=0 and (prior<0 or first<=prior)
    need(expected==bool(row["mask"]&CODE) and (not expected or first==prior),
         "extension check at wrong time")
    y=z["target"]>0
    peak=t.segments[1][1]/GF*1.5
    timing=np.flatnonzero(z["peak"]/GF>peak)
    return out|{"extension_"+k:v for k,v in limit.items()}|rounded(dict(
        before_limit=int(len(timing)==0),above_ms=.05*int(np.sum(z["peak"]/GF>peak)),
        late_frames=int(np.sum((z["peak"]>peak*GF)&(np.arange(t.frames)>prior))) if prior>=0 else None,
        position_error_count=max(abs(z["position"][y]/t.head.pitch-np.rint(z["position"][y]/t.head.pitch))),
        reaction_ms=(first-row["touch"])*.05 if expected and row["touch"]>=0 else None))


def extra(wd):
    return s.extra(wd)|dict(progress=digest(Path(__file__)),guard_early=digest(HEADER))


def review(record):
    rows=[]
    meta=dict(method=digest(Path(__file__)))
    for name in ("mounted_count","glide","surface_watch","timed_hold"):
        path=EVIDENCE/(name+".json")
        meta[name]=[digest(path),digest(path.with_suffix(".csv"))]
        cases=json.loads(path.read_text())["cases"]
        for q,run in zip(r.read(name),cases,strict=True):
            z=r.evidence(name,run)
            result=readback(z["target"],z["position"],z["indicated"])
            old=int(q["trip"])
            n=result["first"]
            rows.append(dict(suite=name,case=q["case"],group=q["group"],device=q["device"],
                        accepted=q["accepted"],old=old,earlier=int(n>=0 and (old<0 or n<old)),**result))
        print(name,len(cases),flush=True)
    save(EVIDENCE/"extension_review.csv",tab(rows),record)
    save(EVIDENCE/"extension_review.json",canonical(meta),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    ap.add_argument("--review",action="store_true")
    ap.add_argument("--resume",action="store_true")
    args=ap.parse_args()
    if args.review:review(args.record)
    else:s.g.f.run("extension",cases,install,args.record,extra,score,args.resume)
