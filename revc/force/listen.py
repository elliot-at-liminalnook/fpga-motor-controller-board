"""Use a second load path, pressure continuity and a terminal-voltage measurement."""
import argparse
from dataclasses import dataclass,replace,astuple
from pathlib import Path
import numpy as np
from ..held import digest,need
from . import GF
from . import shadow_arm as arm
from .reference import rounded

f,c,o,a=arm.f,arm.c,arm.o,arm.a


@dataclass(frozen=True)
class Checks:
    flags:int=15
    fault:int=0
    when:int=-1
    gain:float=1.
    offset:float=0.
    sigma:float=.002
    difference:float=.022
    ratio:float=.030
    band:float=.65*GF
    seed:int=131313

    def data(self):
        values=astuple(self)
        need(all(np.isfinite(values)),"monitor inputs")
        return " ".join(map(str,values))


@dataclass(frozen=True)
class Guarded(f.Device):
    observation:Checks=Checks()

    def line(self):
        line=super().line()
        text=self.spline.fields()+" "+str(self.frames)
        need(line.count(text)==1,"pressure calibration and voltage monitoring")
        return line.replace(text,self.spline.fields()+" "+self.observation.data()+" "+str(self.frames))


def extra(t,checks=Checks()):return Guarded(**vars(t),observation=checks)


def adapt(wd):
    f.coupled(wd)
    (wd/"force/wrist/guardian.hpp").write_bytes((f.s.HD/"guardian.hpp").read_bytes())
    f.m.p.arm_bench.patch(wd,"../force/wrist/stylus.hpp",
        ("struct Tool {",'#include "guardian.hpp"\nstruct Tool {\n    Lookout monitor{};'),
        ("        pressure.prepare(p,in);","        pressure.prepare(p,in);\n        monitor.read(in);"),
        ("        applied=guard.denied>=0?0.:pending;","""        unsigned reason=monitor.observe(j,reading,requested,command.target,
                                      pressure.coarse,applied);
        if(reason && guard.denied<0) {
            guard.reason|=reason;guard.denied=j;
        }
        applied=guard.denied>=0?0.:pending;"""))


def challenge():
    q=list(arm.protection())
    for k in (0,2,3,4,8,15,19,23):
        yield "baseline"+str(k),extra(q[k][1],Checks(flags=0))
    for k in range(9):
        yield "individual",extra(q[k][1])
    for k in (15,19,23):
        # A pre-existing stuck bright limit and a second fault.
        yield "hidden_limit",extra(q[k][1])
        yield "compare",extra(q[k][1],Checks(flags=4))
    for k in (15,19,23):
        for at in (6290,8100,10150):
            original=q[k][1]
            yield "other_phase",extra(replace(original,first_fault=at,
                                              beam=replace(original.beam,when=at-30)))
    for k in (1,2,3,4):
        yield "monitor",extra(q[8 if k==1 else 0][1],Checks(fault=k,when=9170))
    for k in (15,19):
        yield "both_zero",extra(q[k][1],Checks(flags=4,fault=2,when=9200))
    for seed,gain,offset in ((14,.992,-.006),(173,1.008,.006)):
        for k in (0,8):
            yield "drift",extra(q[k][1],Checks(seed=seed,gain=gain,offset=offset))


def normal():
    for i in arm.SAMPLE:
        u=np.random.default_rng([i,7722]).uniform
        check=Checks(gain=u(.992,1.008),offset=u(-.006,.006),seed=i+19927)
        yield "test"+str(i),extra(arm.calibration(i,True),check)
    cases=list(arm.protection())
    for n in (27,30,32,33,34,35):
        yield "variant"+str(n),extra(cases[n][1])


def score(t,data,z):
    pre=t.first_fault if t.first_fault>=0 else t.observation.when
    end=int(z["trip"][-1])
    late=z["voltage"][end:] if end>=0 else np.array([])
    # An injection may precede the pressure command. Report the
    # qualification test as unevaluated without an entire 18 ms window.
    at=pre if pre>=0 else 9200
    need(0<at<len(z["j"]),"observation within recording")
    ready=t.segments[0][0]
    valid=None
    if at>=ready+360:
        valid=int(max(abs(z["force"][at-360:at]/GF-1.))<=.25 and
                  z["arrived"][at-1]>=ready and z["trip"][at-1]<0)
    item=a.answer(t,data,z)|o.evaluate(t,z)
    return rounded(item|dict(mask=t.observation.flags,monitor_fault=t.observation.fault,
           beam_when=t.beam.when,monitor_when=t.observation.when,
           arm_when=t.first_fault,valid_before=valid,reference=at,
           flash=t.model.jump,warning=int(max(z["warning"])),stiffness=t.head.skin,
           worst_late_gf=max(z["peak"][at:])/GF,after_final_A=z["current"][-1],
           gain_adc=t.observation.gain,offset_adc=t.observation.offset,
           after_V=max(abs(late),default=None),tail_V=float(z["voltage"][-1]),
           detect_ms=(end-pre)*.05 if end>=0 and pre>=0 else None,
           after_current_A=max(abs(z["current"][end:]),default=0.) if end>=0 else None))


def inputs(wd):
    return arm.extra(wd)|dict(guard=digest(f.s.HD/"guardian.hpp"),
                          interventions=digest(Path(__file__)))


def tests():
    return dict(listen_fault=challenge(),listen_press=normal())


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    parser.add_argument("--only",choices=list(tests()))
    q=parser.parse_args()
    for name,suite in tests().items():
        if q.only and name!=q.only:continue
        print(name,flush=True)
        c.evaluate(suite,name,q.record,adapt,score,inputs)
