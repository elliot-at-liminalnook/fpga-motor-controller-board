"""Estimate light contact from an opaque flag and a pair of phototransistors."""
from dataclasses import dataclass,replace
from functools import lru_cache
from pathlib import Path
import ctypes as ct
import numpy as np

from .. import native
from ..held import need,digest
from . import GF,OUT
from . import optical as o
from . import stylus_panel as panel
from .reference import rounded

s,c,a,m=o.s,o.c,o.a,o.m
NOMINAL=60.
LIMIT=1.6
G=GF*1000.


@dataclass(frozen=True)
class Light:
    # Dimensions at the plane through the vane. Intensities in fraction
    # of a calibrated bright-channel reading, displacement in metres.
    spacing:float=.00068
    width:float=.00068
    centre:float=.00013
    slide:float=0.
    gain:tuple=(1.,1.)
    dark:tuple=(0.,0.)
    spread:tuple=(.000055,.000055)
    scatter:tuple=(.02,.02)
    rise:float=9.e-6
    fall:float=16.e-6
    ripple:float=0.
    drift:float=0.
    noise:float=.0008
    bits:int=12
    end:float=.7
    seed:int=76444
    when:float=1.e3
    jump:float=1.

    @property
    def lsb(self):
        need(6<=self.bits<=24,"optical conversion resolution")
        return 1.8/(2**self.bits-1)

    def fields(self):
        groups=list(zip(self.spread,self.gain,self.scatter,self.dark,strict=True))
        v=[self.spacing,self.width,self.centre,self.slide,self.rise,self.fall,self.ripple,
           self.drift,self.noise,self.lsb,self.end,self.when,self.jump,self.seed,
           *(x for group in groups for x in group)]
        need(len(groups)==2 and np.isfinite(v).all(),"two finite detectors")
        return " ".join(map(str,v))

    def steady(self,x):
        # Independent static integration of the assumed optical density
        # over the vane interval using hyperbolic tangents.
        pos=np.atleast_1d(x)[:,None]-self.centre
        off=pos+np.array([1.,-1.])*self.spacing*.5
        coarse=np.array(self.spread)*2.
        blocked=.5*(np.tanh((off+self.width*.5)/coarse)-
                    np.tanh((off-self.width*.5)/coarse))
        return self.dark+self.gain*(1.-(1.-np.array(self.scatter))*blocked)

    def reference(self,x,generator,samples=128):
        v=self.steady(x)
        signal=v[:,None,:]+generator.normal(0.,self.noise,(len(v),samples,2))
        need(np.all((signal>0.)&(signal<1.8)),"unreadable optical reference")
        return (np.rint(signal/self.lsb)*self.lsb).mean(axis=1)


def coordinates(v,dual):
    need(np.all(v>0.) and v.shape[-1]==2,"nonpositive light")
    return np.log(v[:,0]/v[:,1]) if dual else v[:,0]


@dataclass(frozen=True)
class Map:
    dual:bool
    shift:float
    codes:tuple
    loads:tuple

    def fields(self):
        pairs=list(zip(self.codes,self.loads,strict=True))
        need(len(pairs)==9 and np.all(np.diff(self.codes)>0.) and np.all(np.diff(self.loads)>0.)
             and np.isfinite(self.shift),"monotone calibration")
        return " ".join(map(str,[int(self.dual),self.shift,.32,1.8,*(x for q in pairs for x in q)]))

    def decode(self,pair):
        x=coordinates(pair,self.dual)-self.shift
        ref=np.array(self.codes)
        i=np.searchsorted(ref,x)
        hi=np.clip(i,1,len(ref)-1)
        lo=hi-1
        q=np.array(self.loads)
        return q[lo]+(q[hi]-q[lo])*(x-ref[lo])/(ref[hi]-ref[lo])


@dataclass(frozen=True)
class Optical:
    ref:Light=Light()
    actual:Light=Light()
    spring:float=NOMINAL
    warm_ratio:float=1.
    standard_mg:float=0.
    zero_gf:float=0.
    seed:int=85376

    def calibrate(self,dual=True,zero=True):
        # The force table sees the labelled reference loads, never the
        # true errors in the weights, optical gains or spring constant.
        gen=np.random.default_rng(self.seed)
        level=np.linspace(0.,LIMIT,9)*GF
        mass_error=gen.uniform(-self.standard_mg,self.standard_mg,len(level))*GF*.001
        mass_error[0]=0.
        training=self.ref.reference((level+mass_error)/self.spring,gen)
        z=coordinates(training,dual)
        offset=self.zero_gf*GF/(self.spring*self.warm_ratio)
        warm=self.actual.reference(offset,gen)
        delta=coordinates(warm,dual)[0]-z[0] if zero else 0.
        return Map(dual,float(delta),tuple(z),tuple(level))


def specimen(i,seed=616347,registration=1.,gradient=1.,alloy=1.,window=1.,bits=12):
    u=np.random.default_rng([seed,i,1])
    r=u.uniform
    pitch=.00068+r(-.000035,.000035)
    spread=r(.000045,.000070)
    p=Light(spacing=pitch,width=r(.00066,.00070),centre=r(.00011,.00015),
        spread=(spread*r(.92,1.08),spread*r(.92,1.08)),scatter=tuple(r(.005,.04,2)),
        gain=tuple(r(.85,1.15,2)),dark=tuple(r(.0001,.002,2)),
        rise=r(9.e-6,150.e-6),fall=r(16.e-6,150.e-6),noise=r(.00045,.0018),
        bits=bits,seed=int(u.integers(1,2**31-1)))
    # Reuse the optical coefficients when comparing temperature and ageing.
    common=1.+gradient*r(-.20,.20)
    trim=1.+gradient*r(-.022,.022,2)
    scale=r(-.000020,.000020)*registration
    creep=r(-.000005,.000005)*window
    lit=replace(p,gain=tuple(np.array(p.gain)*trim*common),
              centre=p.centre+scale,slide=creep,ripple=gradient*r(0.,.025),
              drift=gradient*r(-.035,.035),dark=tuple(np.array(p.dark)+gradient*r(0.,.003,2)))
    return Optical(p,lit,r(54.,66.),1.+r(-.04,.04)*alloy,r(1.,5.),0.,int(u.integers(1,2**31-1)))


def adapt(wd):
    for name in ("sight.hpp","shadow.hpp"):
        (wd/("force/wrist/"+name)).write_bytes((s.HD/name).read_bytes())
    p=m.p.arm_bench.patch
    p(wd,"../force/wrist/stylus.hpp",
      ('#include "interrupter.hpp"','#include "interrupter.hpp"\n#include "shadow.hpp"'),
      ("struct Tool {",'#include "sight.hpp"\nstruct Tool {'),
      ("    ADC pressure{};","    Sight pressure{};"),
      ("        pressure.prepare(p);","        pressure.prepare(p,in);"),
      ("        pressure.tick(seen,time,dt,p);","        pressure.tick(seen,distance,time,dt,p);"),
      ("        out.mode=c.phase;","        pressure.sample();\n        out.mode=c.phase;"),
      ("        if(limit.veto(j) && guard.denied<0) {","""        if(pressure.overload && guard.denied<0) {
            guard.reason|=512u;guard.denied=j;
        }
        if(limit.veto(j) && guard.denied<0) {"""))


def coupled(wd):
    o.long(wd)
    adapt(wd)
    m.p.arm_bench.patch(wd,"../plant/cushion.hpp",
        ("return tool.pressure.output;","return tool.pressure.coarse.output;"))


@dataclass(frozen=True)
class Device(o.Optical):
    model:Light=Light()
    spline:Map|None=None

    def line(self):
        line=super().line()
        end=self.beam.fields()+" "+str(self.frames)
        need(line.count(end)==1 and self.spline is not None,"pressure sensor fields")
        return line.replace(end,self.beam.fields()+" "+self.model.fields()+" "+self.spline.fields()+
                          " "+str(self.frames))

    def parameters(self):
        return o.command(self)+" "+self.model.fields()+" "+self.spline.fields()


def convert(t,system,dual=True,zero=True,beam=None):
    h=replace(t.head,skin=system.spring*system.warm_ratio)
    need(h.support*h.skin>LIMIT*GF,"calibration would reach the stop")
    return Device(**vars(replace(t,head=h)),beam=beam if beam else o.Beam(enabled=0),
                 model=system.actual,spline=system.calibrate(dual,zero))


@lru_cache(maxsize=1)
def rig():
    wd=OUT/"shadow_kit"
    dst=wd/"force/wrist"
    dst.mkdir(parents=True,exist_ok=True)
    (wd/"m4").mkdir(exist_ok=True)
    (wd/"plant").mkdir(exist_ok=True)
    cell=wd/"plant/loadcell.hpp"
    cell.write_bytes((s.HD.parents[1]/"plant/loadcell.hpp").read_bytes())
    for f in (*s.PARTS,"stand.cpp"):(dst/f).write_bytes((s.HD/f).read_bytes())
    c.adapt(wd)
    o.adapt(wd)
    adapt(wd)
    files=[*s.PARTS,"return.hpp","interrupter.hpp","shadow.hpp","sight.hpp"]
    source,info=native.compile_native("shadow",dst/"stand.cpp",[*(dst/f for f in files),cell],
                                       ("-shared","-fPIC"))
    lib=ct.CDLL(str(source)).stand
    lib.argtypes=s.stand()[0].argtypes
    lib.restype=ct.c_int
    return lib,info


def use(t,inputs,steps=48):
    lib=rig()[0]
    n=len(inputs)-1
    out=np.empty((n,len(s.READ)))
    why=ct.create_string_buffer(192)
    args=t.parameters()
    rc=lib(args.encode(),n,steps,inputs,len(inputs),len(s.READ),out,why,len(why))
    need(not rc and np.all(np.isfinite(out)),"optical head "+why.value.decode())
    return dict(zip(s.READ,out.T,strict=True))


def sources(wd):
    return o.hashes(wd)|a.dependencies(wd)|dict(optical=digest(Path(__file__)),
                      conversion=[digest(s.HD/f) for f in ("shadow.hpp","sight.hpp")])
