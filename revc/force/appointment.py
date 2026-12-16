"""Require an observed hold before changing pressure on the moving arm."""
from dataclasses import dataclass,replace
from pathlib import Path
import numpy as np

from ..held import digest,need
from . import counterweight as c
from . import GF
from .reference import rounded

m=c.m
s=m.s
p=m.p


@dataclass(frozen=True)
class Two(m.Run):
    def line(self):
        need(8400<=self.frames<=15990 and self.frames%10==0 and 800<=self.cruise<=7000,
             "two bounded permits")
        parts=super(Two,replace(self,count=8000)).line().split()
        need(parts[17]=="8000" and int(parts[-2])==self.cruise,"simulation header")
        parts[17]=str(self.frames)
        return " ".join(parts)+"\n"


@dataclass(frozen=True)
class Job(c.Return):
    key:int=51163
    delivered:int=51163
    quiet:int=360
    minimum:int=900
    band:float=.10*GF
    still:float=.0018

    def contract(self):
        pack=super().contract()
        need(pack[2]>800 and pack[4]+40<=800 and self.key>0 and self.key!=pack[1] and
             0<=self.delivered<2**32,"stationary grant")
        return (*pack[:2],800,*pack[3:])

    def line(self):
        need(self.regulator.clear<0 and -self.regulator.clear<=self.regulator.max_x and
          self.segments[2][0]==self.segments[3][0] and
          [v for n,v in self.segments]==[0.,GF,1.25*GF,GF,-1.] and
          all(np.isfinite(x) for x in (self.band,self.still)),"pressure path")
        row=super().line()
        a=f" {self.kind} {self.when} {self.wait} "
        b=f" {self.frames//10-800} {self.key} {self.delivered} "
        out=c.control(self)+f" {self.frames} "
        begin=self.segments[0][0]
        latest=begin+self.segments[1][0]
        q=(begin,latest,self.segments[2][0],self.quiet,self.minimum,self.band,self.still)
        need(row.count(a)==1 and row.count(out)==1,"hold metadata")
        return row.replace(a,a+b).replace(out,out+" ".join(map(str,q))+" ")


def stationary(wd):
    patch=p.arm_bench.patch
    extend=(s.HD/"continue.h").read_text()
    patch(wd,"arm_trial.cpp",("frames<=8000","frames<=15990"))
    patch(wd,"policy.c",("} Mandate;","    unsigned hold,continuation;\n} Mandate;"),
         ("ALWAYS unsigned check_sample(","ALWAYS unsigned check_segment("),
         ("ALWAYS int signed_angle(",extend+"\nALWAYS int signed_angle("))
    patch(wd,"local.hpp",
        ("    unsigned why=0;","    unsigned why=0,delivered=0;"),
        (">>kind>>when>>after)",">>kind>>when>>after>>p.hold>>p.continuation>>delivered)"),
        ("        unsigned expiry=std::min(spec.length,(k&~1u)+2u);",
        """        bool holding=k>=spec.length;
        unsigned end=holding?spec.length+spec.hold:spec.length;
        unsigned expiry=std::min(end,(k&~1u)+2u);"""),
        ("snapshot={spec.session,spec.key,k,","snapshot={spec.session,holding?delivered:spec.key,k,"))
    patch(wd,"../plant/cushion.hpp",
        ("#include \"../force/wrist/stylus.hpp\"",
         '#include "../force/wrist/stylus.hpp"\n'+(s.HD/"settle.hpp").read_text().replace("#pragma once","")),
        ("    int n=0;","    int n=0;\n    stylus::Request task{};"),
        ("stylus::Action,8000","stylus::Action,15990"),
        ('n>8000)throw std::invalid_argument("tool frames");',
         'n>15990)throw std::invalid_argument("tool frames");\n        task.load(in,n);'),
        ("a.barrier,path[j],a.cut","a.barrier,task.adjust(j,path[j],tool),a.cut"))


def install(wd):
    c.install(wd)
    stationary(wd)


def prove(t,z):
    # Compute the first allowed step from the previous reported sample,
    # using a sliding window rather than the C++ counter. Compare against
    # the entire target trace emitted by the independent decision path.
    if not t.quiet:
        goal=t
        h=t.segments[0][0]+t.segments[1][0]
    else:
        j=t.segments[0][0]
        limit=j+t.segments[1][0]
        width=t.segments[2][0]
        valid=((z["arrived"]>=j)&(z["mode"]==2)&(z["trip"]<0)&
               (abs(z["estimate"]-GF)<=t.band)&(abs(z["filtered"])<=t.still))
        count=np.r_[0,np.cumsum(valid.astype(int))]
        indices=np.arange(max(t.quiet,j),limit)
        ok=(count[indices]-count[indices-t.quiet]==t.quiet)&(
                indices>z["arrived"][indices-1]+t.minimum)
        h=int(indices[ok][0]) if np.any(ok) else -1
        a=limit if h<0 else h
        if h<0:width=0
        goal=replace(t,segments=((j,0.),(a-j,GF),(width,1.25*GF),(width,GF),
                                 (t.frames-a-2*width,-1.)))
    need(np.max(abs(z["target"]-goal.path()[0]))<1.e-11,"incorrect pressure sequence")
    return h,goal


def settle(gap=.2,ms=200,depth=2.40,unpark=16.,start=116.,duration=700.,
           deadline=512.,width=64.,speed=.004,lam=155.,clear_rate=.05,k=120.,visc=3.5,load=.318,
           example=None,arm=None,settings=None,**test):
    # The controller's guide and damping compensation are nominal. A
    # variation example preserves its own winding, gauge, skin and object.
    kw={} if arm is None else arm.copy()
    h=s.Head() if example is None else example
    h=replace(h,centre=h.centre*k/120.,viscous=h.viscous*visc/1.4)
    calibrate=m.method(speed,lam,clear=-depth*.001,retract_speed=clear_rate,
             suspension=k,d=visc)
    if settings:calibrate=replace(calibrate,**settings)
    trial=c.f.staged(gap=gap,park=ms+unpark,ms=ms,origin=ms+start,end=duration,
                press=deadline-ms-start,hold=width,c=calibrate,h=h,**kw)
    active=c.apply(trial,load-.01605*9.80665,trim=load)
    return replace(Job(**(vars(active)|dict(spec=Two(**vars(active.spec))))),**test)


def answer(t,data,z):
    change,goal=prove(t,z)
    summary=c.standard(goal,data,z)
    monitor=data[-1]
    ready=t.segments[0][0]
    limit=ready+t.segments[1][0]
    eligible=summary["arrived"]>=summary["touch"]>=ready
    active=(z["target"]>0.)&(z["j"]<limit)
    return rounded(summary|dict(raise_frame=change,raise_ms=change*.05 if change>=0 else None,
          adaptive=int(t.quiet>0),qualified=int(change>=0 and eligible),
          wrong_start=int(z["arrived"][-1]>=0 and (summary["touch"]<0 or
                                 summary["arrived"]<summary["touch"])),
          advance=limit,report_word=t.delivered,grant_ms=t.frames*.05,
          wait_ms=(change-summary["arrived"])*.05 if change>=0 and eligible else None,
          live_second=int(not any(monitor["trip"]>=0) and t.delivered==t.key),
          low_frame=int(monitor["denied"][8000]),max_seen_gf=max(z["estimate"][active])/GF,
          open_at_ms=c.s.when((z["j"]>=ready)&(z["target"]<0.))*.05))


def dependencies(wd):
    return dict(continuation=digest(s.HD/"continue.h"),criteria=digest(s.HD/"settle.hpp"),
                renewal=digest(Path(__file__)))
