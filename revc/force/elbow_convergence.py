"""Resolve a 0.118 mN discrepancy during a high-speed, post-trip trajectory.

Keep the motor solution and impulse integrals intact. Split only the
finite-difference observation into smaller pieces before taking the mean.
"""
import argparse
import numpy as np

from ..held import need,digest,canonical
from ..baseline import save,tab
from . import EVIDENCE
from .reference import rounded,rms
from . import percussion as a

p=a.p
SUB=20
CHECK=("local_fast","region_touch","fast_blind","slow_24")


def install(wd):
    a.instrument(wd)
    p.arm_bench.patch(wd,"arm_trial.cpp",
        ('    std::ofstream force_impulse{"impulse.log"};',
         '''    std::ofstream force_impulse{"impulse.log"};
    std::ofstream pieces{"pieces.log"};'''),
        ("                evolve(at,t,j,x,y);",'''                evolve(at,t,j,x,y);
                if(k%(n/20)==0) {
                    require(n%20==0,"sampling ratio");
                    pieces<<std::setprecision(17)<<arm.q.h<<" "<<arm.q.e
                          <<" "<<arm.w.h<<" "<<arm.w.e<<"\\n";
                }'''))


def observe(pos,n,r):
    h,e,dh,de=pos[(SUB//n)-1::SUB//n,:].T
    # Direct Cartesian velocity at the instrument. Take a centred
    # tangential projection over each subinterval. Gravity acts downward.
    angle=h+e
    speed=(dh+de)*r
    vx=-a.BASE*np.sin(h)*dh-np.sin(angle)*speed
    vy=a.BASE*np.cos(h)*dh+np.cos(angle)*speed
    phase=.5*(angle+np.r_[0.,angle[:-1]])
    ax=np.diff(vx,prepend=0.)*(n/a.DT)
    ay=np.diff(vy,prepend=0.)*(n/a.DT)+a.G
    return (ay*np.cos(phase)-ax*np.sin(phase)).reshape(-1,n).mean(axis=1)


def evaluate(c,signals,raw,pieces):
    z=a.record_case(c,signals,raw)
    d=dict(zip(a.HEAD,z,strict=True))
    record=a.load(c.label)
    need(all(np.array_equal(d[k],record[k]) for k in a.HEAD),"motion changed")
    first,r=a.dimensions(c.spec)
    stop=int(d["trip"][-1])
    end=c.frames if stop<0 else stop
    for n in (1,2,4,5,10,SUB):
        calc=(d["main"]+d["reserve"]-first*observe(pieces,n,r))/a.END
        resid=calc-d["touch"]
        resid[:a.RELEASE]=0.
        j=np.argmax(abs(resid))
        yield rounded(dict(case=c.label,n=n,us=1.e6*a.DT/n,trip=stop,worst_frame=int(j),
              peak_N=abs(resid[j]),before_N=max(abs(resid[:end])),
              rms_N=rms(resid[a.RELEASE:]),after=int(j>=end)),10)


def main(record):
    cases={x.label:x for x,_,_ in a.cases()}
    rows=[]
    with p.fixture(install) as (wd,tool,info):
        log=dict(build=info,source=digest(wd/"m4/arm_trial.cpp"),
                 original=digest(EVIDENCE/"percussion.json"),runs=[])
        for name in CHECK:
            t=cases[name]
            (data,),info=p.packet(wd,tool,[t])
            raw=np.loadtxt(wd/"impulse.log")
            path=wd/"pieces.log"
            u=np.loadtxt(path)
            info["cartesian"]=digest(path)
            log["runs"].append(info)
            need(u.shape==(t.frames*SUB,4),"subinterval count")
            table=list(evaluate(t,data,raw,u))
            print(name,[q["peak_N"] for q in table],flush=True)
            rows.extend(table)
    save(EVIDENCE/"elbow_convergence.csv",tab(rows),record)
    save(EVIDENCE/"elbow_convergence.json",canonical(log),record)


if __name__=="__main__":
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument("--record",action="store_true")
    main(q.parse_args().record)
