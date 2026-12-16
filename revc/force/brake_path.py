"""Shape the active arm stop without reducing approach current or changing the veto.

Only negative (braking) commands after the contact latch are bounded.
Whether gentler application is worth the extra tool travel depends on the
incoming speed, leg of the profile, residual shaft twist and spare stroke.
"""
import argparse
from dataclasses import dataclass,asdict,replace
from pathlib import Path
import numpy as np

from . import wrist_stage as w
from .wrist_grid import select
from ..held import need,digest,canonical,data_hash
from ..baseline import tab,save
from . import OUT,EVIDENCE


@dataclass(frozen=True)
class Shape:
    shoulder:float=40.
    elbow:float=30.
    rate_h:float=60.
    rate_e:float=30.

    def fields(self):
        row=asdict(self)
        need(all(np.isfinite(v) and v>0. and v<=60. for v in row.values()) and
             self.elbow<=30. and self.rate_e<=30.,"brake plan")
        return " ".join(map(str,row.values()))


@dataclass(frozen=True)
class Trial(w.Trial):
    brake:Shape=Shape()
    allowed:Shape|None=None

    def line(self):
        return super().line().rstrip()+" "+self.brake.fields()+" "+(self.allowed or self.brake).fields()+"\n"


def choose(brake=Shape(),**changes):
    return Trial(**vars(select("stock",**changes)),brake=brake)


def install(wd):
    w.install(wd)
    patch=w.p.arm_bench.patch
    patch(wd,"arm_trial.cpp",
        ("struct Run {", """struct Run {
    struct Slow {
        double cap=0.,rate=0.,last=0.;
        void apply(Axis& drive,bool latched) {
            auto& value=drive.request;
            if(latched) {
                double floor=std::max(-cap,std::min(last,0.)-rate);
                if(value<floor) {
                    value=floor;
                    drive.saturated=true;
                }
            }
            last=value;
        }
    } high,low;"""),
        ("        arm.guide.load(std::cin);","""        arm.guide.load(std::cin);
        auto& order=review.spec;
        require(bool(std::cin>>high.cap>>low.cap>>high.rate>>low.rate
            >>order.h_cap>>order.e_cap>>order.h_slew>>order.e_slew)
            && parallel_check::valid_mandate(&order),"braking plan");"""),
        ("        e.set(band,coupled==2?m.b*h.correction():0.,ramp);",
         """        e.set(band,coupled==2?m.b*h.correction():0.,ramp);
        high.apply(h,touch.at>=0);
        low.apply(e,touch.at>=0);"""))
    patch(wd,"local.hpp",
       ("        require(valid_mandate(&p)","""        p.h_cap=p.h_slew=60.f;
        p.e_cap=p.e_slew=30.f;
        require(valid_mandate(&p)"""))
    # The host monitor gets a separate plan and tracks its own projected
    # command history. It never reads Slow, the current report or drive state.
    patch(wd,"policy.c",
       ("} Mandate;","    float h_cap,e_cap,h_slew,e_slew;\n} Mandate;"),
       ("} PolicyState;","    float prior_h,prior_e;\n} PolicyState;"),
       ("p->g0<100.f;", """p->g0<100.f &&
        p->h_cap>0.f && p->h_cap<=60.f && p->h_slew>0.f && p->h_slew<=60.f &&
        p->e_cap>0.f && p->e_cap<=30.f && p->e_slew>0.f && p->e_slew<=30.f;"""),
       ("    y->retreat=m->captured;", """    if(m->captured) {
        float hi=m->prior_h-p->h_slew;
        float lo=m->prior_e-p->e_slew;
        if(H<hi)H=hi;
        if(E<lo)E=lo;
        if(H< -p->h_cap)H=-p->h_cap;
        if(E< -p->e_cap)E=-p->e_cap;
    }
    m->prior_h=H>=0.f?0.f:H;
    m->prior_e=E>=0.f?0.f:E;
    y->retreat=m->captured;"""))


def observations(t,data,z):
    row=w.score(t,data,z)
    y,_,_,_,touch,shaft,r=data
    valid=np.arange(t.frames)<= (row["trip"] if row["trip"]>=0 else t.frames-1)
    fault=(r["bad_h"]==64)|(r["bad_e"]==64)
    latch=int(row["retreat"])
    if latch>=0:
        at=slice(latch,None,10)
        for name,cap,rate in (("H",t.brake.shoulder,t.brake.rate_h),
                              ("arm",t.brake.elbow,t.brake.rate_e)):
            full=y[name+"_request_uA"]*1.e-6
            check=full[at]
            recent=np.minimum(0.,full[np.maximum(np.arange(latch,t.frames,10)-10,0)])
            need(np.all(check>=np.maximum(-cap,recent-rate)-1.1e-6),"unshaped withdrawal")
    x=z["base"]-z["face"]
    free=max(0,latch)
    stop=np.where((np.arange(t.frames)>=free)&(z["velocity"]<=0.))[0]
    return dict(**row,**asdict(t.brake),permit=(t.allowed or t.brake).fields(),
         rejected=int(sum(fault&valid)),first_bad=w.p.arm_trial.first(fault&valid),
         reversed_ms=round((stop[0]-free)*.05,6) if len(stop) and latch>=0 else None,
         penalty_mm=round(1000.*max(z["base"]-t.spec.height_mm*.001),7),
         finish_motion_mm=round(1000.*x[-1],7))


def evaluate(cases,title,record):
    rows=[]
    folder=OUT/title
    folder.mkdir(parents=True,exist_ok=True)
    with w.p.fixture(install) as (wd,tool,info):
        log=[]
        meta=w.build(wd,info)|dict(algorithm=digest(Path(__file__)),
                rule=digest(wd/"m4/policy.c"),runs=log)
        for i,(group,t) in enumerate(cases):
            y,z,receipt=w.packet(wd,tool,t)
            r=dict(case=i,group=group,**observations(t,y,z))
            rows.append(r)
            waves=w.capture(t,y,z)
            np.savez_compressed(folder/f"{i}.npz",**waves)
            log.append(dict(case=i,plan=data_hash(t.line().encode()),raw=receipt,
                    signals={k:data_hash(v.tobytes()) for k,v in waves.items()}))
            print(i,group,t.label,*(r[k] for k in
                 ("shoulder","elbow","rate_h","rate_e","H_error","E_error","trip",
                  "rejected","hit","peak_N","peak_motion_mm","clear_mm","reversed_ms")),flush=True)
    save(EVIDENCE/(title+".csv"),tab(rows),record)
    save(EVIDENCE/(title+".json"),canonical(meta),record)


def experiments():
    for amp in (40.,32.,26.,20.,14.):
        for e in (30.,18.,10.):
            yield "limit",choose(Shape(amp,e))
    for ramp in (16.,10.,6.,4.,3.,2.,1.):
        for rate in (30.,ramp,ramp/2.):
            yield "ramp",choose(Shape(rate_h=ramp,rate_e=rate))
    for a in (32.,25.,20.,16.):
        for h,e in ((8.,30.),(5.,4.),(4.,3.),(3.,2.)):
            yield "mixed",choose(Shape(a,30.,h,e))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    evaluate(experiments(),"brake_path",p.parse_args().record)
