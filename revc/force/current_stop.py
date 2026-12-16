"""Check a fast independent stop and a slow check for small voltage errors."""
from dataclasses import dataclass,replace
from pathlib import Path
import argparse
from ..held import digest,need
from . import wrongway as w
from .reference import rounded

m=w.m


@dataclass(frozen=True)
class Fast(w.Drive):
    point:float=.760
    delay_s:float=4.e-6
    average:int=1

    def line(self):
        a=super().line()
        seq=self.observation.data()
        need(a.count(seq)==1,"independent trip input")
        return a.replace(seq,f"{seq} {self.average} {self.point} {self.delay_s}")


def install(wd):
    w.install(wd)
    name="crowbar.hpp"
    (wd/("force/wrist/"+name)).write_bytes((m.f.s.HD/name).read_bytes())
    patch=m.f.m.p.arm_bench.patch
    patch(wd,"../force/wrist/stylus.hpp",
        ("struct Tool {",'#include "crowbar.hpp"\nstruct Tool {\n    Crowbar crow{};'),
        ("        monitor.read(in);","        monitor.read(in);\n        crow.prepare(in);"),
        ("        if(reason && guard.denied<0) {","""        // Relay the latch to both joints on the next frame.
        if(crow.when>=0.)reason|=65536;
        if(reason && guard.denied<0) {"""),
        ("        double K=magnetic(x);","        crow.tick(time,amps,applied);\n        double K=magnetic(x);"))
    patch(wd,"../force/wrist/guardian.hpp",
       ("    int n=0,bad=0,previous=0;","""    int n=0,bad=0,previous=0,average=0,cursor=0;
    double errors[32]={},scales[32]={};"""),
       ("""            throw std::invalid_argument("guide observer");""","""            throw std::invalid_argument("guide observer");
        if(!(in>>average) || !(average==0 || average==1))
            throw std::invalid_argument("averaging option");"""),
       ("        old=desired;","""        errors[cursor%32]=volts-old;
        scales[cursor%32]=std::abs(old);
        ++cursor;
        if(average && cursor>=32 && (options&8)) {
            double bias=0.,bound=32.*.009;
            for(int k=0;k<32;++k) {
                bias+=errors[k];
                bound+=.032*scales[k];
            }
            if(std::abs(bias)>bound)code|=131072;
        }
        old=desired;"""))


def cases():
    inputs=[x for _,x in w.tests()]
    for i in (21,23):
        x=Fast(**vars(inputs[i]))
        yield "base",replace(x,point=0.,average=0)
        for point,delay in ((.74,4.),(.76,4.),(.78,4.),(.78,20.),(.78,80.)):
            yield "overload",replace(x,point=point,delay_s=delay*1.e-6)
        yield "fine",replace(x,point=.78,spec=replace(x.spec,steps=2))
    for i in (12,16,17,24):
        yield "smaller",Fast(**vars(inputs[i]))
    for i in (25,26,27,28,29,30):
        yield "undamaged",Fast(**vars(inputs[i]))


def score(t,data,z):
    r=m.score(t,data,z)
    # Terminal voltage is saved at frame end. The output can be inhibited
    # earlier in the frame, including before the sampled observer denies.
    k=int(z["trip"][-1])
    seen=-1
    if k>=0:
        seen=t.frames
        while seen>0 and z["voltage"][seen-1]==0.:seen-=1
        if seen==t.frames:seen=-1
    when=t.first_fault
    return rounded(r|dict(limit_A=t.point,latency_us=t.delay_s*1.e6,average=t.average,
            error_V=t.stop.terminal if t.fault==8 else None,
            first_static_zero=seen,
            zero_by_us=50.*(seen+1-when) if seen>=when>=0 and max(abs(z["voltage"][seen:]))==0. else None,
            trip_after_us=50.*(k-when) if k>=when>=0 else None,
            over_A=max(0.,max(z["max_i"])-t.regulator.max_current)))


def inputs(wd):
    return w.inputs(wd)|dict(trip_case=digest(Path(__file__)),
                             fast=digest(m.f.s.HD/"crowbar.hpp"))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    m.c.evaluate(cases(),"current_stop",cli.parse_args().record,install,score,inputs)
