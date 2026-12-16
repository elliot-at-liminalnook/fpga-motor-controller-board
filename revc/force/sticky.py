"""How much of a precise net force can hide compression and tension?"""
from pathlib import Path
from dataclasses import dataclass,replace
from functools import lru_cache
import numpy as np
from ..held import need,digest
from . import adhesion as j,facearea as f,GF
from .reference import rounded

a,k=f.a,f.k
KEYS=(*k.KEYS,"push","crush","patch","extent","join","tear","lost")


@dataclass(frozen=True)
class Probe(a.Supply):
    branch:str=""

    def spec(self):return super().spec()+" "+self.branch


def glue(wd):
    k.cover(wd)
    dst=wd/"force/wrist"
    (dst/"bond.hpp").write_bytes((a.s.HD/"bond.hpp").read_bytes())
    with (dst/"readout.def").open("a") as stream:
        stream.write("\n"+"".join("Y("+v+")\n" for v in KEYS[len(k.KEYS):]))
    a.f.m.p.arm_bench.patch(wd,"../force/wrist/stylus.hpp",
        ('#include "gel.hpp"','#include "bond.hpp"'),("Gel gel{};","Bond gel{};"),
        ("        double moving=plane+tilt.lever*tilt.cosine*tilt.omega;",""),
        ("gel.press(z-wall-off,w-moving,dt,p)","gel.press(z-wall-off,dt,p,out)"),
        ("if(contact>0.) {","if(gel.linked) {"))


@lru_cache
def rig():
    return a.compile_kit("sticky",(glue,),("bond.hpp",))


def sources():
    return dict(library=rig()[1],fixture=f.sources(),source=digest(Path(__file__)),
           equilibrium=digest(Path(j.__file__)))


def simulate(m,p,steps=48,nodes=1024,target=.025,wait=.75):
    table,formation,residual=j.curve(p,nodes)
    spec=f"{len(table)} {formation} "+" ".join(map(str,table.ravel()))
    sensor=Probe(**vars(m),branch=spec)
    end=800+round(wait/a.s.FRAME)
    command=np.repeat([0.,target*GF,-1.],[800,end-800,1600])
    y,h=a.use(sensor,command,steps=steps,library=rig,columns=KEYS)
    physical=m.t.head
    x=y["nose"]-y["level"]
    # Independent reconstruction of the local potential relative to
    # the separate, undeformed surfaces. It can be negative.
    still=y["join"]-y["tear"]
    need(np.all((still==0.)|(still==1.)) and min(np.diff(y["lost"]))>=0.,"history")
    dx=np.maximum(x-y["recess"],table[0,0])
    i=np.maximum(0,np.searchsorted(table[:,0],dx)-1)
    near=.5*(np.interp(dx,table[:,0],table[:,1])+table[i,1])
    piece=table[i,3]+near*(dx-table[i,0])
    u=piece*still+.5*physical.wall*y["recess"]**2
    error=max(abs(u-y["surface"]))
    need(error<1.e-13,"adhesive potential")
    surrogate=y["mechanical"]-y["surface"]+.5*physical.wall*np.maximum(0.,x)**2
    row=a.audit(sensor,y|dict(mechanical=surrogate),target,800,end,1600)
    held=slice(end-1600,end)
    push=y["push"]/(GF*a.s.FRAME)
    over=max(y["crush"])/GF
    tension=max(0.,-min(y["light"]))/GF
    need(min(push-y["force"]/GF)>-1.e-9 and min(y["crush"]/GF-push)>-1.e-9,
             "positive traction")
    upper=max(y["extent"])/p.h
    patch=max(y["patch"])/p.radius
    valid=upper<=.10 and patch<=.2
    hold=max(abs(push[held]-target))<=.25*target
    free=not max(still[-600:]) and not max(abs(y["light"][-600:])) and not max(y["peak"][-600:])
    stable=not max(still[:800]) and min(still[held])==1
    qualified=row["strict"] and free and stable and valid
    limited=qualified and hold and over<=1.5*target and tension<=.25*target
    extra=rounded(dict(w_mJ_m2=p.adhesion*1.e3,radius_mm=p.radius*1.e3,E_kPa=p.young/1.e3,
        h_um=p.h*1.e6,grid=nodes,steps=steps,ratio=patch,strain=upper,valid=int(valid),
        hold_plus=int(hold),net=int(qualified),limited=int(limited),free=int(free),
        joins=int(y["join"][-1]),separations=int(y["tear"][-1]),
        tension_gf=tension,open_pull_gf=max(0.,-min(y["light"][end:]))/GF,
        mean_push_gf=np.mean(push[held]),pull_end_gf=np.mean(push[held])-row["delivered_gf"],
        peak_push_gf=over,footprint_um=max(y["patch"])*1.e6,
        table_error_pJ=residual*1.e12,energy_error_pJ=error*1.e12,adhesion_nJ=y["lost"][-1]*1.e9))
    return row|extra,y,h


def trial(i,mm,young,work,steps=48,nodes=1024,seed=f.b.SEED):
    m,layer=f.fixture(i,seed)
    p=j.Joint(mm*.001,layer.thickness,young*1.e3,work*.001)
    return simulate(m,p,steps,nodes)
