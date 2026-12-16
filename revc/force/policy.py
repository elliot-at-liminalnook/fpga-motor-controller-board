"""Check a two-axis arm's local commands against independently recomputed intent."""
import argparse
from dataclasses import dataclass,replace
from pathlib import Path
import numpy as np

from .. import arm_bench,arm_trial,approach,progress,routed_arm,flex_arm
from ..baseline import save,tab
from ..held import HERE as REV,need,digest,canonical,data_hash
from ..variants import unique
from . import HERE,EVIDENCE,OUT
from .reference import rounded


WATCH=HERE/"watch"
DRIVE=("m4/share_request.h","m0/receive_pulse.h","m0/request_stage.c")
ADDITIONS=("local.hpp","policy.c","report.hpp")
HEAD="frame h e sample joint_id hand_id target_h target_e amps_h amps_e code_h code_e retreat actual_h actual_e bad_h bad_e denied through live trip reason".split()
F=flex_arm


def install(wd):
    progress.patch(wd)
    a=wd/"m4"
    for n in ADDITIONS:
        (a/n).write_bytes((WATCH/n).read_bytes())
    for n in DRIVE:
        (a/Path(n).name).write_bytes((REV/n).read_bytes())
    # Same fields as the independent command-fit fixture.
    arm_bench.patch(wd,"receive_pulse.h",
        ("    unsigned session;","    unsigned session;\n    unsigned short upper[256];"),
        ("} PulsePacket;","    int authorized;\n} PulsePacket;"))
    arm_bench.patch(wd,"arm_trial.cpp",
        ("struct Run {",'#include "local.hpp"\nstruct Run {\n    parallel_check::Verification review;'),
        ("        e.rate=h.rate;", "        review.initialize(std::cin);\n        e.rate=h.rate;"),
        ("            if(j%10==0)task(j);",'''            if(j%10==0) {
                task(j);
                review.judge(unsigned(j),h.observer.load,e.observer.load,
                        h.observer.start,e.observer.start,touch.seen);
                review.modify(*this,j);
            }'''),
        ("            h.finish(x);e.finish(y);",
         "            h.finish(x);e.finish(y);\n            review.conclude(*this,label,j);"))


def fixture(adapt=None,extra=()):
    def modify(wd):
        install(wd)
        if adapt:adapt(wd)
    return F.w.fixture(modify,(*F.EXTRA,approach.HEADER,progress.HEADER,*extra))


@dataclass(frozen=True)
class Check:
    spec:object
    kind:str="ok"
    when:int=1300
    wait:int=-1
    rename:bool=False

    @property
    def label(self):
        if not self.rename:return self.spec.label
        return self.spec.label+"_"+self.kind+"_"+str(self.when)+"_"+str(self.wait)

    @property
    def frames(self):return self.spec.frames

    def contract(self):
        t=self.spec
        cruise=getattr(t,"cruise",0)
        need(t.band==.001 and t.rate==0. and t.law==2 and t.frames%10==0 and
             t.travel%10==0 and cruise%10==0 and self.when%10==0 and self.wait>=-1 and
             t.trigger*20.==round(t.trigger*20.),"unrepresented mandate")
        # Calibration and requested path only. No current requests, positions,
        # forces, hidden stiffness, actual payload or contact location.
        mass=arm_trial.lb.model(t.body(True),t.backup)
        constants=[mass[k] for k in ("HH","HE","EE","shoulder_Nm","elbow_Nm")]
        motion=t.percent if getattr(t,"check_motion",False) else 0
        return (6190021,1837,t.frames//10,t.travel//10,cruise//10,t.strategy,motion,
            int(t.trigger*20),.08*t.scale,t.retreat_mm*.001,t.band_hz,t.limit,*constants)

    def line(self):
        t=replace(self.spec,label=self.label)
        line=t.line().split()
        if not isinstance(t,approach.Run):line+=["0","0"]
        if not isinstance(t,progress.Run):line+=["0","25"]
        return " ".join([*line,*map(str,self.contract()),self.kind,str(self.when),str(self.wait)])+"\n"


def packet(wd,tool,batch):
    results,entry=F.packet(wd,tool,batch)
    text=(wd/"review.log").read_text()
    entry["watch"]=data_hash(text.encode())
    lines=iter(text.splitlines())
    observations=[]
    for check,sig in zip(batch,results,strict=True):
        x=np.empty((check.frames,len(HEAD)))
        for j in range(check.frames):
            items=next(lines).split()
            need(items[0]==check.label and len(items)==len(HEAD)+1,"monitor log shape")
            x[j]=items[1:]
        need(np.all(np.isfinite(x)) and np.array_equal(x[:,0],np.arange(len(x))),"monitor frames")
        d=dict(zip(HEAD,x.T,strict=True))
        observations.append((*sig,d))
    need(next(lines,None) is None,"trailing monitor records")
    return observations,entry


def pilot():
    yield Check(routed_arm.Run("region_normal"))
    yield Check(routed_arm.Run("region_touch",**routed_arm.MODES["touch"]))
    yield Check(approach.make("sweep_24","sweep"))
    yield Check(progress.make("blind","slow",multiplier=0.))


def brief(t,d):
    y,*_,monitor=d
    k=int(monitor["trip"][-1])
    n=k if k>=0 else t.frames
    h=abs(monitor["actual_h"]-monitor["code_h"])
    e=abs(monitor["actual_e"]-monitor["code_e"])
    return dict(case=t.label,bad_at=k,why=int(monitor["reason"][-1]),live=n,
        hmax=int(max(h[:n],default=0)),emax=int(max(e[:n],default=0)),
        diff_h=h[k] if k>=0 else "",diff_e=e[k] if k>=0 else "",
        trigger=int(monitor["retreat"][-1]),peak_N=max(y["force"]))


def demo():
    with fixture() as (wd,tool,info):
        for item in pilot():
            (d,),entry=packet(wd,tool,[item])
            print(brief(item,d),flush=True)
            (OUT/(item.label+".log")).write_bytes((wd/"review.log").read_bytes())


if __name__=="__main__":
    demo()
