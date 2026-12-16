"""Simulate an extra optical limit on compression, separate from the force path."""
from dataclasses import dataclass,astuple,replace
from functools import lru_cache
from pathlib import Path
import ctypes as ct

import numpy as np

from ..held import digest,need
from .. import native
from . import GF,OUT
from . import appointment as a

s,m,p,c=a.s,a.m,a.p,a.c


@dataclass(frozen=True)
class Beam:
    threshold:float=.000285
    scale:float=.000055
    rise:float=9.e-6
    fall:float=16.e-6
    gain:float=1.
    leak:float=0.
    beta:float=0.
    rc:float=.00075
    enabled:int=1
    when:int=-1
    broken:int=0
    delay:int=0

    def fields(self):
        need(all(np.isfinite(x) for x in astuple(self)),"invalid sensor")
        return " ".join(map(str,astuple(self)))


def add(t,base):
    x=c.control(t)+f" {t.frames} "
    need(base.count(x)==1,"beam fixture")
    return base.replace(x,c.control(t)+" "+t.beam.fields()+f" {t.frames} ")


@dataclass(frozen=True)
class Optical(a.Job):
    beam:Beam=Beam()

    def line(self):return add(self,super().line())


@dataclass(frozen=True)
class Brief(c.Return):
    beam:Beam=Beam()

    def line(self):return add(self,super().line())


def with_beam(t,beam):
    return (Optical if isinstance(t,a.Job) else Brief)(**(vars(t)|dict(beam=beam)))


def adapt(wd):
    src=(s.HD/"interrupter.hpp")
    (wd/"force/wrist/interrupter.hpp").write_bytes(src.read_bytes())
    p.arm_bench.patch(wd,"../force/wrist/stylus.hpp",
       ('#include "return.hpp"','#include "return.hpp"\n#include "interrupter.hpp"'),
       ("    Return servo{};","    Return servo{};\n    Sensor limit{};"),
       ("        servo.prepare(in);","        servo.prepare(in);\n        limit.read(in);"),
       ("        applied=guard.denied>=0?0.:pending;", """        if(limit.veto(j) && guard.denied<0) {
            guard.reason|=256u;guard.denied=j;
        }
        applied=guard.denied>=0?0.:pending;"""),
       ("        double fine=normal(distance,dv);","""        limit.step(distance,int(out.j),dt);
        double fine=normal(distance,dv);"""))


def short(wd):
    c.install(wd)
    adapt(wd)


def long(wd):
    a.install(wd)
    adapt(wd)


@lru_cache(maxsize=1)
def fixed():
    wd=OUT/"beam_kit"
    dst=wd/"force/wrist"
    dst.mkdir(parents=True,exist_ok=True)
    (wd/"m4").mkdir(exist_ok=True)
    (wd/"plant").mkdir(exist_ok=True)
    cell=wd/"plant/loadcell.hpp"
    cell.write_bytes((s.HD.parents[1]/"plant/loadcell.hpp").read_bytes())
    for name in (*s.PARTS,"stand.cpp"):(dst/name).write_bytes((s.HD/name).read_bytes())
    c.adapt(wd)
    adapt(wd)
    inputs=[dst/x for x in (*s.PARTS,"return.hpp","interrupter.hpp")]+[cell]
    source,info=native.compile_native("optical",dst/"stand.cpp",inputs,("-shared","-fPIC"))
    op=ct.CDLL(str(source)).stand
    reference=s.stand()[0]
    op.argtypes=reference.argtypes
    op.restype=reference.restype
    return op,info


def command(t):
    return s.line(t.head,t.regulator)+c.control(t)+" "+t.beam.fields()


def single(t,inputs,steps=48):
    # Fixed or prescribed housing. No information returns to the arm.
    op=fixed()[0]
    args=command(t)
    n=len(inputs)-1
    out=np.empty((n,len(s.READ)))
    why=ct.create_string_buffer(192)
    result=op(args.encode(),n,steps,inputs,len(inputs),len(s.READ),out,why,len(why))
    need(not result and np.isfinite(out).all(),"interrupter stand "+why.value.decode())
    return dict(zip(s.READ,out.T,strict=True))


def evaluate(t,z):
    r=t.beam
    k=int(z["trip"][-1])
    w=z["j"]
    h=z["head"]-z["face"]
    first=int(t.first_fault if t.fault else r.when)
    above=s.when(h>=r.threshold)
    prior=slice(None,k if k>0 else 1)
    after=slice(k if k>0 else None,None)
    return dict(threshold_um=r.threshold*1.e6,gain=r.gain,leak=r.leak,fall_us=1.e6*r.fall,
            enabled=r.enabled,beta=r.beta,lag=r.delay,malfunction=r.broken,altered=t.fault,
            first=first,veto=int(z["reason"][-1])==256,
            crossing=above,crest_um=1.e6*max(h),crest_before_um=1.e6*max(h[prior]),
            after_gf=max(z["peak"][after])/GF,at_off_um=1.e6*h[k-1] if k>0 else None,
            at_off_mm_s=1.e3*(z["head_w"][k-1]-z["face_w"][k-1]) if k>0 else None,
            veto_ms=(k-first)*.05 if k>=0 and first>=0 else None,
            impulse_mNs=1.e3*sum(z["direct"][w>=max(0,first)]))


def hashes(wd):
    return dict(ruler=digest(Path(__file__)),sensor=digest(s.HD/"interrupter.hpp"))
