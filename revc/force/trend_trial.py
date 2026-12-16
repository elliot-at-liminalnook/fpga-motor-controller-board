"""Close the loop with voltage drift. Test rapid and slow count losses."""
import argparse
from dataclasses import replace
from pathlib import Path
import numpy as np
from . import coil_drift as d,HERE
from ..held import digest,need

m=d.m
ex=m.ex
HEADER=HERE/"motion_trend.hpp"


def install(wd):
    m.install(wd)
    (wd/"force/wrist"/HEADER.name).write_bytes(HEADER.read_bytes())
    patch=ex.s.g.q.p.arm_bench.patch
    patch(wd,"../force/wrist/coil_motion.hpp",
        ("struct CoilMotion {",'''#include "motion_trend.hpp"
struct CoilMotion {
    MotionTrend trend{};
    double drift=0.;
    int compensate=1;'''),
        ("history=256","history=1280"),
        ("static double terminal","double terminal"),
        ("v*1.007+.003+noise","v*1.007+.003+noise+drift*j*seconds"),
        ("        box+=x.offset;",'''        auto discrepancy=[&](int n){
            auto& h=at(n);
            return 1.e6*(gain[0]*h.v+gain[1]*h.i+gain[2]*h.amps+gain[3]*h.time-h.position);
        };
        if(compensate)x.offset-=trend.correction(j-lag,discrepancy);
        box+=x.offset;'''))
    patch(wd,"../force/wrist/stylus.hpp",
         ("    CoilMotion faraday{};","    CoilMotion faraday{}; double ramp_frames=400.;"),
         ('throw std::invalid_argument("position movement");','''throw std::invalid_argument("position movement");
        if(!(in>>faraday.drift>>ramp_frames>>faraday.compensate) || std::abs(faraday.drift)>.01 ||
              !(faraday.compensate==0 || faraday.compensate==1) ||
              !(ramp_frames>=400. && ramp_frames<=6000.))throw std::invalid_argument("trial voltage");'''),
         ("double(++fade)/400.);\n                sensed-=quantize","double(++fade)/ramp_frames);\n                sensed-=quantize"))


def cases():
    plan=(("up",.002,0,400,13060),("down",-.002,0,400,13060),
          ("up_bad",.002,16,400,13060),("down_bad",-.002,16,400,13060),
          ("slow",0.,16,1800,12100),("subtle",0.,16,2600,12000))
    for i in (0,24,33):
        for name,rate,fault,length,at in plan:
            t,u,p,k=ex.s.g.job(i,interval=i>=16,at=at,fault=fault)
            yield name,i,(replace(t,setup=t.setup+f" {rate} {length} 1"),u,p,k)
    for name,rate in (("larger_up",.005),("larger_down",-.005)):
        t,u,p,k=ex.s.g.job(0,fault=16)
        yield name,0,(replace(t,setup=t.setup+f" {rate} 400 1"),u,p,k)

    for name,rate,fault,length,at in plan:
        t,u,p,k=ex.s.g.job(0,at=at,fault=fault)
        yield "fixed_"+name,0,(replace(t,setup=t.setup+f" {rate} {length} 0"),u,p,k)


def extra(wd):
    return m.extra(wd)|dict(drift=digest(Path(d.__file__)),trend=digest(HEADER),
                  trial=digest(Path(__file__)))


def score(t,raw,z,row):
    base=ex.score(t,raw,z,row)
    rate,length,compensate=map(float,t.setup.split()[-3:])
    lag=m.estimate(z,drift=rate)["lag"]
    need(lag in (0,1,2,3),"uncalibrated trial")
    prior,now,peak,corrected=d.read(z,lag,rate)
    trip=row["trip"]
    vote=now if compensate else prior
    need((vote<0 or 0<=trip<=vote) and bool(row["mask"]&m.CODE)==(0<=trip==vote),
         "trend veto time")
    return base|d.rounded(dict(drift_mV_s=rate*1.e3,fade_ms=length*.05,lag=lag,
             active_vote=vote,compensated=int(compensate),fixed_vote=prior,corrected_vote=now,fixed_um=peak,corrected_um=corrected,
             after_ms=(trip-t.first_fault)*.05 if trip>=0 and t.first_fault>=0 else None),10)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    cli.add_argument("--resume",action="store_true")
    args=cli.parse_args()
    ex.s.g.f.run("trend",cases,install,args.record,extra,score,args.resume)
