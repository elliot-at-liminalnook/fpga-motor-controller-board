"""Quantization, unequal edge spacing and missed travel in the position loop."""
import argparse
from dataclasses import dataclass,replace,astuple
from functools import lru_cache
from pathlib import Path
import numpy as np
from . import probe_arm as q,GF,EVIDENCE,OUT
from .reference import rounded
from ..baseline import tab,save
from ..held import digest,need,canonical

k,b,a=q.k,q.b,q.a
COARSE=.0254/2000./4.


@dataclass(frozen=True)
class Scale:
    skew:float=0.
    curve:float=0.
    phase:float=0.
    stride:int=1
    delay:int=0
    frame:int=-1
    missed:int=0

    def line(self):
        return " "+" ".join(map(str,astuple(self)))


@dataclass(frozen=True)
class Measured(k.Contact):
    ruler:Scale=Scale()

    def spec(self):
        return super().spec()+self.ruler.line()


def add(wd):
    name="ruler.hpp"
    (wd/"force/wrist"/name).write_bytes((a.s.HD/name).read_bytes())
    q.p.arm_bench.patch(wd,"../force/wrist/stylus.hpp",
       ("struct Tool {",'#include "ruler.hpp"\nstruct Tool {\n    Ruler ruler{};'),
       ("        gel.prepare(in);","        gel.prepare(in);ruler.read(in);"),
       ("quantize(y-base+p.pos_bias+p.pos_noise*position_noise.random(),p.pitch)",
        "ruler.observe(j,y-base+p.pos_bias,p.pos_noise*position_noise.random(),p.pitch)"))


def install(wd):
    q.install(wd)
    add(wd)


@lru_cache(maxsize=1)
def rig():
    return a.compile_kit("ruler",(k.cover,add),("gel.hpp","indent.inc","ruler.hpp"))


def option(model,i,style,seed=b.SEED,shift=-1,missed=0):
    h=model.t.head
    new=h
    scale=Scale(frame=shift,missed=missed)
    if style=="serial":
        # A sample is available every second frame, two frames later.
        # Assume unwrapped position within a 2 mm magnetic period.
        # The 5.6 um sinusoid is an example periodic nonlinearity.
        phase=np.random.default_rng([i,seed,972561]).uniform(-np.pi,np.pi)
        scale=replace(scale,stride=2,delay=2,curve=5.6e-6,phase=phase)
        new=replace(h,pitch=.002/4096.,pos_noise=.6e-6)
    elif style!="original":
        settings={"fine":(.5e-6,0.),"equal":(COARSE,0.),"late":(COARSE,.5),
              "early":(COARSE,-.5),"half":(2.*COARSE,0.),"quarter":(4.*COARSE,0.),
              "eighth":(8.*COARSE,0.)}
        pitch,skew=settings[style]
        scale=replace(scale,skew=skew)
        new=replace(h,pitch=pitch)
    return Measured(**vars(replace(model,t=replace(model.t,head=new))),ruler=scale)


def coupled(device,style,shift=-1,missed=0,**kw):
    t,x,panel,kit=q.setup(device,**kw)
    m=option(x,device,style,kw.get("seed",b.SEED),shift,missed)
    new=replace(t,head=m.t.head,setup=m.spec())
    return new,m,panel,kit


def bench(i,style,goal=.025,steps=24,seed=b.SEED,**kw):
    model,panel,kit=b.model(i,8,goal=goal,material="D63_1500",seed=seed)
    raw=k.Contact(**vars(model),sheet=k.material(i,seed),coefficient=2.)
    m=option(raw,i,style,seed,**kw)
    start=800
    end=start+25000
    command=np.repeat([0.,goal*GF,-1.],[start,end-start,1600])
    y,h=a.use(m,command,steps=steps,library=rig,columns=k.KEYS)
    old,er=k.inspect(m,y)
    row=a.audit(m,old,goal,start,end,1600)
    peak=max(y["compression"])
    s=m.sheet
    width=s.at(peak)[2]
    valid=peak<=.10*s.thickness and width<=.20*s.radius and width+abs(m.pad.start)<.00425
    top=max(max(y["left"][:end]),max(y["right"][:end]))/GF
    window=slice(end-1600,end)
    ready=valid and row["strict"] and top<=panel["range_gf"]
    position=m.t.head
    return row|rounded(dict(device=i,scale=style,pitch_um=position.pitch*1.e6,
           phase_deg=90.*(1.+m.ruler.skew),steps=steps,
           count_jump=m.ruler.missed,start_fault=m.ruler.frame,
           direct_um=np.ptp(y["relative"][window])*1.e6,
           seen_um=np.ptp(y["position"][window])*1.e6,
           swing_mA=1000.*np.ptp(y["current"][window]),
           error_nJ=er*1.e9,domain=int(valid),top_gf=top,accepted=int(ready))),y,h


def sources(wd,info):
    return q.sources(wd,info)|dict(readout=digest(Path(__file__)))


def rows():
    for style in ("original","fine","equal","early","late","half","quarter","eighth","serial"):
        for i in range(48):
            yield i,style,{}
    for jump in (-16,-4,-1,1,4,16):
        for i in range(8):
            yield i,"equal",dict(shift=24600,missed=jump)
    for i in range(4):
        for style in ("original","late","serial"):
            yield i,style,dict(steps=48)


def main(record):
    storage=OUT/"ruler"
    storage.mkdir(exist_ok=True,parents=True)
    results=[]
    hashes=[]
    for n,(i,style,kw) in enumerate(rows()):
        row,y,h=bench(i,style,**kw)
        results.append(dict(case=n,**row))
        hashes.append(h)
        if not n%48:print(n,style,flush=True)
        if i==1 or (kw.get("missed") and not i):
            np.savez_compressed(storage/f"{n}.npz",**y)
    receipt=dict(source=digest(Path(__file__)),model=b.sources(),build=rig()[1],
                 rulercode=digest(a.s.HD/"ruler.hpp"),runs=hashes)
    save(EVIDENCE/"ruler.csv",tab(results),record)
    save(EVIDENCE/"ruler.json",canonical(receipt),record)


if __name__=="__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--record",action="store_true")
    main(arg.parse_args().record)
