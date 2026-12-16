"""Detect inconsistent encoder motion and bridge isolated count errors."""
from dataclasses import dataclass,replace,astuple
from pathlib import Path
from functools import lru_cache
import argparse
import numpy as np
from . import ruler as r,GF,EVIDENCE,OUT
from ..held import digest,canonical,need
from ..baseline import tab,save
from .reference import rounded

a,q,b,k=r.a,r.q,r.b,r.k


@dataclass(frozen=True)
class Check:
    relative:float=1.
    blend:float=5.
    after:float=.020
    bound:float=8.e-6


@dataclass(frozen=True)
class Cross(r.Measured):
    check:Check=Check()

    def spec(self):
        return super().spec()+" "+" ".join(map(str,astuple(self.check)))


def changed(wd):
    name="crossover.hpp"
    (wd/"force/wrist"/name).write_bytes((a.s.HD/name).read_bytes())
    patch=q.p.arm_bench.patch
    patch(wd,"../force/wrist/feather.hpp",
        ("struct Feather : Return {",'#include "crossover.hpp"\nstruct Feather : Return {\n    CrossOver crossover{};'),
        ("        double pos=r.position;","""        double pos=crossover.follow(r.position,estimate,phase==2?j-arrived:-1);"""))
    patch(wd,"../force/wrist/stylus.hpp",
        ("struct Tool {","struct Tool {\n    Transitions transitions{};"),
        ("ruler.read(in);","""ruler.read(in);servo.crossover.configure(in);
        if(!(in>>transitions.span) || !(transitions.span>=0. && transitions.span<=.00005))
            throw std::invalid_argument("position movement");"""),
        ("        if(pressure.overload && guard.denied<0) {","""        if(transitions.check(reading.position,command.target>0.) && guard.denied<0) {
            guard.reason|=262144u;guard.denied=j;
        }
        if(pressure.overload && guard.denied<0) {"""))


def install(wd):
    r.install(wd)
    changed(wd)


@lru_cache(maxsize=1)
def rig():
    return a.compile_kit("crossover",(k.cover,r.add,changed),
                      ("gel.hpp","indent.inc","ruler.hpp","crossover.hpp"))


def sources(wd,info):
    return r.sources(wd,info)|dict(fusion=digest(Path(__file__)))


def coupled(i,setting=Check(),style="equal",**kw):
    t,m,panel,kit=r.coupled(i,style,**kw)
    instrument=Cross(**vars(m),check=setting)
    return replace(t,setup=instrument.spec()),instrument,panel,kit


def run(i,change,setting=Check(),style="equal",at=24600,steps=24,seed=b.SEED,
        duration=1.25,goal=.025,fault=0,**kw):
    raw,panel,kit=b.model(i,8,goal=goal,seed=seed,material="D63_1500",**kw)
    model=k.Contact(**vars(raw),sheet=k.material(i,seed),coefficient=2.)
    eq=r.option(model,i,style,seed,at if change else -1,change)
    m=Cross(**vars(eq),check=setting)
    start=800
    end=start+round(duration/a.s.FRAME)
    command=np.repeat([0.,goal*GF,-1.],[start,end-start,1600])
    bad=np.where(np.arange(len(command))>=at,fault,0)
    y,h=a.use(m,command,steps=steps,library=rig,columns=k.KEYS,fault=bad)
    old,er=k.inspect(m,y)
    row=a.audit(m,old,goal,start,end,1600)
    peak=max(y["compression"])
    s=m.sheet
    width=s.at(peak)[2]
    valid=peak<=.10*s.thickness and width<=.20*s.radius and width+abs(m.pad.start)<.00425
    top=max(max(y["left"][:end]),max(y["right"][:end]))/GF
    ok=int(valid and row["strict"] and top<=panel["range_gf"])
    return row|rounded(dict(device=i,style=style,steps=steps,shift=change,at=at,fault=fault,
           reference_um=r.COARSE*1.e6,weight=setting.relative,filter_Hz=setting.blend,
           limit_um=setting.bound*1.e6,load_jump_gf=max(y["peak"][at:])/GF if at<end else None,
           current_A=max(y["max_i"]),domain=int(valid),top_gf=top,accepted=ok)),y,h
