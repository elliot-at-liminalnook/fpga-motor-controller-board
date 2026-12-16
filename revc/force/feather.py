"""Move toward a very small load under continuous, velocity-limited feedback."""
import ctypes as ct
from dataclasses import dataclass,replace,astuple
from functools import lru_cache
from pathlib import Path

import numpy as np
from .. import native
from ..held import digest,need,data_hash
from . import OUT,GF
from . import foil_stage as fs
from .reference import rounded

r,s,h,b=fs.r,fs.s,fs.h,fs.b
c,o,f=r.c,r.o,r.f
G=1000.*GF
READERS=(*r.CASES,"blank")


@dataclass(frozen=True)
class Law:
    response:float=42.
    proportional:float=0.
    lead:float=.80
    reach:float=.00050

    def text(self):
        a=astuple(self)
        need(np.all(np.isfinite(a)),"force control settings")
        return " ".join(map(str,a))


@dataclass(frozen=True)
class Supply:
    t:f.Device
    other:f.Optical
    pad:r.Pad
    reader:str="both"
    sag:float=0.
    cell:float=0.
    law:Law=Law()
    curve:tuple=()   # plant coefficients on a 0.1 mm grid
    template:tuple=()  # independent nominal gain ratios, on a 0.25 mm grid

    def spec(self):
        g,a=self.other,self.pad
        u=astuple(a)
        need(self.reader in READERS and np.all(np.isfinite((*u,self.sag,self.cell))),
             "tip geometry")
        q=" ".join(map(str,(*u[-2:],READERS.index(self.reader),*u[:-2],self.sag,self.cell)))
        need(len(self.curve) in (0,101) and np.all(np.isfinite(self.curve)),"winding curve")
        need(len(self.template) in (0,25) and all(.20<=v<=2. for v in self.template),
             "nominal regulator profile")
        return " ".join((self.t.parameters(),g.actual.fields(),g.calibrate().fields(),
                         q,self.law.text(),str(len(self.template)),*map(str,self.template),
                         str(len(self.curve)),*map(str,self.curve)))


def adapt(wd):
    patch=f.m.p.arm_bench.patch
    dst=wd/"force/wrist"
    (dst/"feather.hpp").write_bytes((s.HD/"feather.hpp").read_bytes())
    patch(wd,"../force/wrist/difference.hpp",
        ("choice<=2","choice<=3"),
        ("far.tick(gauge,distance-right*sine","far.tick(gauge,choice==3?0.:distance-right*sine"),
        ("choice==2 && far.overload","choice>=2 && far.overload"),
        (":near.output;",":(choice==3?near.output-far.output:near.output);"))
    patch(wd,"../force/wrist/stylus.hpp",
        ("struct Tool {",'#include "feather.hpp"\nstruct Tool {'),
        ("    Return servo{};", """    Feather servo{};
    double sag=0.,weight=0.;
    std::array<double,101> calibration{};
    int length=0;"""),
        ("        tilt.read(in);","""        tilt.read(in);
        if(!(in>>sag>>weight) || std::abs(sag)>.0001 || std::abs(weight)>.1)
            throw std::invalid_argument("rest offset");
        servo.load(in);
        if(!(in>>length) || (length!=101 && length!=0))throw std::invalid_argument("field data");
        for(int i=0;i<length;++i)
            if(!(in>>calibration[i]) || std::abs(calibration[i])>15.)
                throw std::invalid_argument("field sample");"""),
        ("    double magnetic(double x) const {","""    double magnetic(double x) const {
        if(length) {
            double u=50.+10000.*x;
            if(!(u>=0. && u<=100.))throw std::logic_error("outside predicted field");
            int i=std::min(int(u),99);
            return calibration[i]+(u-i)*(calibration[i+1]-calibration[i]);
        }"""),
        ("limit.step(distance,","limit.step(distance+sag,"),
        ("pressure.tick(seen,distance,tilt.sine","pressure.tick(seen+weight,distance+sag,tilt.sine"),
        ("double(std::abs(seen)>p.raw_max)","double(std::abs(seen+weight)>p.raw_max)"))


def compile_kit(label,ops=(),extra=()):
    wd=OUT/(label+"_kit")
    dst=wd/"force/wrist"
    dst.mkdir(parents=True,exist_ok=True)
    (wd/"m4").mkdir(exist_ok=True)
    (wd/"plant").mkdir(exist_ok=True)
    cell=wd/"plant/loadcell.hpp"
    cell.write_bytes((s.HD.parents[1]/"plant/loadcell.hpp").read_bytes())
    for name in (*s.PARTS,"stand.cpp"):(dst/name).write_bytes((s.HD/name).read_bytes())
    for op in (c.adapt,o.adapt,f.adapt,r.adapt,adapt,*ops):op(wd)
    headers=(*s.PARTS,"return.hpp","interrupter.hpp","shadow.hpp","sight.hpp",
                       "pitch.hpp","difference.hpp","feather.hpp",*extra)
    path,meta=native.compile_native(label,dst/"stand.cpp",[*(dst/m for m in headers),cell],
                                    ("-fPIC","-shared"))
    lib=ct.CDLL(str(path)).stand
    lib.argtypes=s.stand()[0].argtypes
    lib.restype=ct.c_int
    return lib,meta


@lru_cache(maxsize=1)
def rig():
    return compile_kit("feather")


def use(model,command,steps=48,wall=None,fault=0,library=rig,columns=r.READ):
    a=s.frames(model.t.head,command,wall=wall,fault=fault)
    n=len(command)
    need(0<n<=200000 and 4<=steps<=10000,"trial size")
    y=np.empty((n,len(columns)))
    msg=ct.create_string_buffer(256)
    spec=model.spec().encode()
    rc=library()[0](spec,n,steps,a,len(a),len(columns),y,msg,len(msg))
    need(not rc and np.all(np.isfinite(y)),"light contact "+msg.value.decode())
    values=dict(zip(columns,y.T,strict=True))
    need(np.array_equal(values["j"],np.arange(n)) and np.array_equal(command,values["target"]),
              "tool alignment")
    hashes=dict(setting=data_hash(spec),commands=data_hash(a.tobytes()),response=data_hash(y.tobytes()))
    return values,hashes


def sources():
    return dict(build=rig()[1],controller=digest(s.HD/"feather.hpp"),
                scoring=digest(Path(__file__)),guide=digest(Path(b.__file__)),
                assembly=fs.source(),sampling=digest(Path(h.__file__)),
                tilt=digest(Path(r.__file__)),**f.sources(None))


def upright(i,seed,thickness=2.,travel=.00016,dwell=True):
    frame=fs.design(i,seed)
    frame=replace(frame,gage=frame.gage*thickness)
    t,g,p,meta=fs.prepare(i,seed,rig=frame)
    # Re-identify the guide and weight with the new mass via fs.prepare.
    # Transfer the old random gap to the current preparation interval.
    u=(t.head.level-.00015)/.001
    need(0.<=u<=1.,"initial gap")
    x=travel*(.25+.75*u)
    if dwell:p=replace(p,finish=p.start)
    t=replace(t,head=replace(t.head,level=x))
    return Supply(t,g,p),meta


def select(model,name,i,seed):
    if name in ("edge","blank"):
        return replace(model,pad=fs.centre(model.pad,i,seed),reader=name)
    return replace(model,reader=name)


def reference_pair(model,contrast,shared):
    # Keep the same thermal path while giving each package a residual.
    # A second package read across the pad can be mirrored mechanically.
    # A fixed blank instead has the same sign as the measuring package.
    need(0.<=shared<=1. and contrast in (-1,1),"optical drift")
    k=model.other
    a=k.actual
    d=contrast*shared*model.t.model.slide+(1.-shared)*a.slide
    return replace(model,other=replace(k,actual=replace(a,slide=d)))


def incline(model,sine,estimated,carrier_scale=1.,disk_scale=1.):
    # The arm stays in its new orientation throughout each trial.
    # sine = change of axial gravity component in units of standard g.
    # Distances now use the new unloaded equilibrium. Optical signals,
    # limiter and strain zeroes still refer to the old calibration.
    need(-2.<=sine<=0. and -2.1<=estimated<=.1 and
         model.sag==0. and model.cell==0.,"stationary pose change")
    t=model.t
    head=t.head
    total=head.carrier+head.disk
    sag=sine*G*head.disk/head.skin
    change=total*G*sine
    new=replace(head,level=head.level+sag,bias=head.bias+change,support=head.support-sag)
    cell=(head.outboard+head.disk)*G*sine
    # Only the estimated masses and pose are passed to the regulator.
    tr=t.trim+carrier_scale*total*G*estimated
    z=disk_scale*head.disk*G*estimated
    command=replace(t.regulator,zeroed=t.regulator.zeroed+z)
    return replace(model,t=replace(t,head=new,regulator=command,trim=tr),sag=sag,cell=cell)


def plan(model,push=.0004,arrival=.030,control=Law(),follow=.0001,stiffness=620.,damping=5.4,
         sensing=180.,limit=4,**settings):
    reg=replace(model.t.regulator,poke=push,arrival=arrival*GF,count=limit,follow=follow,
                                k_position=stiffness,d_position=damping,sensor_hz=sensing,**settings)
    return replace(model,law=control,t=replace(model.t,regulator=reg))


def absolute(model,target=.10,wait=.58,begin=.04,open_time=.08,steps=48,fault=0,
             window=.08,wall=None,**test):
    offset,span,clear,nw=[round(d/s.FRAME) for d in (begin,wait,open_time,window)]
    end=offset+span
    need(target>0. and span>nw and nw>=200 and clear>=600,"low force windows")
    values=np.repeat([0.,target*GF,-1.],[offset,span,clear])
    y,log=use(model,values,steps,wall=wall,fault=fault,**test)
    score=audit(model,y,target,offset,end,nw)
    return score,y,log


def audit(model,y,target,begin,end,n):
    # Never use reported force to judge pressure at the object.
    phys=model.t.head
    checks,_=r.inventory(phys,model.pad,y)
    hit=int(y["touch"][-1])
    seen=int(y["arrived"][-1])
    lo,hi=y["light"]/GF,y["peak"]/GF
    f=y["force"]/GF
    estimate=y["estimate"]/GF
    active=slice(end-n,end)
    pulse=max(hi)
    duration=.020
    goal=target*.25
    limit=1.5*target
    error=abs(f-target)
    # Last departure, followed by at least one unbroken interval.
    j=begin+1+max(np.flatnonzero(error[begin:end]>goal),default=-1)
    settle=j if j<=end-round(duration/s.FRAME) else -1
    clear=y["level"][-1]-y["nose"][-1]
    live=(begin<=hit<=seen<end-n and not np.max(hi[:begin]) and
          not np.max(hi[-600:]) and clear>0. and y["trip"][-1]<0 and
          not max(y["warning"]) and not max(y["clip"]) and not max(y["limit"]) and
          not max(y["heavy"]) and min(lo[active])>0.)
    within=max(error[active])<=goal
    stable=max(hi[active])<=target+goal and min(lo[active])>=target-goal
    return rounded(dict(touch=hit,declared=seen,live=int(live),peak_gf=pulse,
          early=int(seen>=0 and (seen<hit or hit<0)),initial_um=phys.level*1.e6,
          target_gf=target,raw_min_gf=min(lo[active]),raw_max_gf=max(hi[active]),
          delivered_gf=np.mean(f[active]),seen_gf=np.mean(estimate[active]),
          indication_ok=int(max(abs(estimate[active]-target))<=goal),
          max_error_gf=max(error[active]),error_mean_gf=np.mean(f[active])-target,
          ripple_gf=np.ptp(f[active]),latency_ms=.05*(seen-hit) if min(seen,hit)>=0 else None,
          settle_ms=.05*(settle-begin) if settle>=0 else None,
          press_ms=.05*(settle-hit) if settle>=0 and hit>=0 else None,
          hold=int(within),strict_hold=int(stable),hit_ok=int(pulse<=limit),
          full=int(live and pulse<=limit and within),
          strict=int(live and pulse<=limit and stable),
          release_um=clear*1.e6,trip=int(y["trip"][-1]),mask=int(y["reason"][-1]),
          warning=int(max(y["warning"])),clip=int(max(y["clip"])),
          travel_um=max(y["travel"])*1.e6,active_mW=1000.*(
              y["copper"][end-1]-y["copper"][end-n-1])/(n*s.FRAME),**checks))
