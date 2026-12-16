"""Allow the light contact surface to pitch and the load to move across it."""
from dataclasses import dataclass,replace,astuple
import ctypes as ct
from functools import lru_cache
import numpy as np
from pathlib import Path
from ..held import digest,need
from .. import native
from . import GF,OUT
from . import shadow as f,shadow_table as h,balance_guide as b
from .reference import rounded

c,o,s=f.c,f.o,f.s
EXT=("pitch","turn","angle_impulse","lever","shift_work","nose","left","right","coarse","rim")
READ=(*s.READ,*EXT)
CASES=("bridge","edge","both")


@dataclass(frozen=True)
class Pad:
    inertia:float=2.55e-10
    guide:float=.00066
    viscous:float=.00000018
    radius:float=.003
    start:float=.002
    finish:float=-.002
    begin:float=.54
    width:float=.05
    left:float=.003
    right:float=.003

    def reach(self,seconds):
        phase=np.clip((seconds-self.begin)/self.width,0.,1.)
        return self.start+(self.finish-self.start)*(3.*phase**2-2.*phase**3)


def adapt(wd):
    dst=wd/"force/wrist"
    for name in ("pitch.hpp","difference.hpp"):
        (dst/name).write_bytes((s.HD/name).read_bytes())
    with (dst/"readout.def").open("a") as stream:
        stream.write("\n"+"".join("Y("+key+")\n" for key in EXT))
    f.m.p.arm_bench.patch(wd,"../force/wrist/stylus.hpp",
        ("struct Tool {",'''#include "pitch.hpp"
#include "difference.hpp"
struct Tool {'''),
        ("    Sight pressure{};","    Pair pressure{};\n    Tilt tilt{};"),
        ("        pressure.prepare(p,in);","        pressure.prepare(p,in);\n        tilt.read(in);"),
        ("z-endpoint","z-endpoint-tilt.retreat(time)"),
        ("preload()+cushion(y-z);",'''preload()+tilt.angular_energy()+
               .5*(cushion(y-z+tilt.edge())+cushion(y-z-tilt.edge()));'''),
        ("""        double fine=normal(distance,dv);
        double visc=p.loss*dv+(distance>p.support?p.catch_b*std::max(0.,dv):0.);
        double damping=0.,contact=ground(wall,wall_speed,damping);""",
        """        double fine=tilt.support(*this,distance,dv,time);
        double plane=wall_speed+tilt.rate*tilt.sine;
        double off=tilt.lever*tilt.sine;
        double moving=plane+tilt.lever*tilt.cosine*tilt.omega;
        double damping=0.,contact=ground(wall+off,moving,damping);"""),
        ("speed_loss*u+visc*dv","speed_loss*u+tilt.losses"),
        ("dt*damping*(w-wall_speed)","dt*damping*(w-moving)"),
        ("object_work-=dt*contact*wall_speed;","object_work-=dt*contact*plane;"),
        ("std::max(0.,distance-p.support)","std::max(0.,std::max(tilt.x[0],tilt.x[1])-p.support)"),
        ("        pressure.tick(seen,distance,time,dt,p);",
        """        pressure.tick(seen,distance,tilt.sine,time,dt,p);
        tilt.advance(contact,dt);
        out.angle_impulse+=dt*tilt.moment;
        out.rim=std::max(out.rim,std::max(tilt.x[0],tilt.x[1]));"""),
        ("        pressure.sample();",
         """        pressure.sample();
        out.pitch=tilt.q;out.turn=tilt.omega;out.shift_work=tilt.roll;
        out.lever=tilt.lever;
        out.nose=z-tilt.retreat(time);
        out.left=pressure.near.output;out.right=pressure.far.output;
        out.coarse=pressure.near.coarse.output;"""))


@lru_cache(maxsize=1)
def rig():
    wd=OUT/"rolling_kit"
    dst=wd/"force/wrist"
    dst.mkdir(parents=True,exist_ok=True)
    (wd/"m4").mkdir(exist_ok=True)
    (wd/"plant").mkdir(exist_ok=True)
    cell=wd/"plant/loadcell.hpp"
    cell.write_bytes((s.HD.parents[1]/"plant/loadcell.hpp").read_bytes())
    for name in (*s.PARTS,"stand.cpp"):(dst/name).write_bytes((s.HD/name).read_bytes())
    c.adapt(wd)
    o.adapt(wd)
    f.adapt(wd)
    adapt(wd)
    files=[*s.PARTS,"return.hpp","interrupter.hpp","shadow.hpp","sight.hpp","pitch.hpp","difference.hpp"]
    source,info=native.compile_native("rolling",dst/"stand.cpp",[*(dst/name for name in files),cell],
                                       ("-shared","-fPIC"))
    lib=ct.CDLL(str(source)).stand
    lib.argtypes=s.stand()[0].argtypes
    lib.restype=ct.c_int
    return lib,info


def signature(t,k,pad,read):
    r=astuple(pad)
    need(read in CASES and np.isfinite(r).all(),"surface readout")
    return (t.parameters()+" "+k.actual.fields()+" "+k.calibrate().fields()+
            " "+" ".join(map(str,(*r[-2:],CASES.index(read),*r[:-2]))))


def use(inputs,parameters,steps):
    lib=rig()[0]
    n=len(inputs)-1
    y=np.empty((n,len(READ)))
    msg=ct.create_string_buffer(256)
    rc=lib(parameters.encode(),n,steps,inputs,len(inputs),len(READ),y,msg,len(msg))
    need(not rc and np.isfinite(y).all(),"mobile surface "+msg.value.decode())
    return dict(zip(READ,y.T,strict=True))


def inventory(p,j,y):
    # Reconstruct the energy associated with both edges and the actual
    # object penetration. Then reuse the original three linear balances.
    q=y["pitch"]
    x=y["head"]-y["face"]
    d=np.sin(q)*j.radius
    moment=np.cumsum(y["angle_impulse"])-j.inertia*y["turn"]
    time=(1.+y["j"])*s.FRAME
    nose=y["face"]-np.sin(q)*j.reach(time)
    need(max(abs(nose-y["nose"]))<1.e-11 and max(abs(moment))<1.e-11,"pad torque or geometry")
    rot=.5*(j.inertia*y["turn"]**2+j.guide*q*q)
    elastic=.5*p.skin*d*d
    back=lambda a:.5*p.back*np.maximum(0.,a-p.support)**2
    elastic+=.5*(back(x+d)+back(x-d))-back(x)
    wall=lambda a:.5*p.wall*np.maximum(0.,a-y["level"])**2
    delta=rot+elastic+wall(nose)-wall(y["face"])
    z=y|dict(mechanical=y["mechanical"]-delta)
    return s.inspect(p,z)|dict(moment_residual_pNs_m=max(abs(moment))*1.e12),z


def score(t,pad,y,read):
    audit,z=inventory(t.head,pad,y)
    result=b.q.observe(t,read,z)
    r=y["pitch"]
    high=s.when(y["target"]>GF)
    select=slice(high+1000,high+1600)
    contact=y["peak"]>0.
    left,right=y["left"]/GF,y["right"]/GF
    # Extrapolation is not a calibrated observation. Count off-grid
    # readings during contact even when their average appears in range.
    extrapolated=left>f.LIMIT if read=="edge" else np.maximum(left,right)>f.LIMIT
    outside=int(read!="bridge" and np.any(contact&extrapolated))
    gap=(y["level"][-1]-y["nose"][-1])*1.e3
    return rounded(result|audit|dict(all_tests=int(result["all_tests"] and gap>0.),
        gap_mm=gap,peak_deg=np.rad2deg(max(abs(r))),edge_um=max(y["rim"])*1.e6,
        near_gf=np.mean(left[select]),far_gf=np.mean(right[select]),
        report_gf=np.mean(y["estimate"][select])/GF,delivered_gf=np.mean(y["force"][select])/GF,
        rolling_uJ=y["shift_work"][-1]*1.e6,extrapolated=outside,
        calibrated_pass=int(result["all_tests"] and gap>0. and not outside)))
