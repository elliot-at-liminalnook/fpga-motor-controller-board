"""Try a bounded correction from an independently sampled wrist accelerometer."""
from dataclasses import dataclass,replace,astuple
from functools import lru_cache
from pathlib import Path
import numpy as np
from . import ruler as r,OUT,EVIDENCE,GF
from ..held import digest,data_hash,canonical,need
from ..baseline import save,tab
from .reference import rounded

q,k,a,b=r.q,r.k,r.a,r.b
FIELDS=(*k.KEYS,"accel","trimmed")


@dataclass(frozen=True)
class Sensor:
    gain:float=1.
    bias:float=0.
    density:float=65.e-6
    delay:int=1
    seed:int=123456
    start:int=-1
    failure:int=0


@dataclass(frozen=True)
class Filter:
    gain:float=.085
    cutoff:float=46.
    maximum:float=.010
    smooth:float=0.


@dataclass(frozen=True)
class Compensated(r.Measured):
    sensor:Sensor=Sensor()
    filter:Filter=Filter()

    def spec(self):
        return super().spec()+" "+" ".join(map(str,(*astuple(self.sensor),*astuple(self.filter))))


def equip(wd,test=False):
    dst=wd/"force/wrist"
    name="inertial.hpp"
    (dst/name).write_bytes((a.s.HD/name).read_bytes())
    patch=q.p.arm_bench.patch
    # Carry the correction through the same current ceiling, voltage
    # quantizer, direction check, command monitor and independent stops.
    # Optional acceleration limit when moving FROM the rear stop.
    # Never delay a withdrawal. Start and end with zero reference speed.
    patch(wd,"../force/wrist/direction.hpp",
         ("struct Servo {","struct Servo {\n    double smooth=0.,pace_up=0.;"),
         ("if(mode!=phase)goal=pos;","if(mode!=phase){goal=pos;pace_up=0.;}"),
         ("            goal+=step;","""            if(mode==0 && smooth>0.) {
                double a=c.retract_speed/smooth;
                pace_up=std::min({c.retract_speed,pace_up+frame*a,
                            std::sqrt(2.*a*std::abs(end-goal))});
                step=cap(end-goal,pace_up*frame);
            }
            goal+=step;"""))
    patch(wd,"../force/wrist/feather.hpp",
        ("struct Feather : Return {","struct Feather : Return {\n    double offset_N=0.;"),
        (" +c.d_position*(velocity*step/frame-speed);",
         " +c.d_position*(velocity*step/frame-speed)+ramp*offset_N;"))
    patch(wd,"../force/wrist/stylus.hpp",
        ("struct Tool {",'#include "inertial.hpp"\nstruct Tool {\n    Acceleration imu{};Attenuate vib{};'),
        ("ruler.read(in);","""ruler.read(in);imu.configure(in);vib.read(in);
        if(!(in>>servo.smooth) || servo.smooth<0. || servo.smooth>.04)
            throw std::invalid_argument("departure");"""),
        ("requested=servo.compute(reading,command.target,j);", """servo.offset_N=vib.command(imu.delivered,command.target>0.,j);
        requested=servo.compute(reading,command.target,j);"""),
        ("        pressure.sample();","        pressure.sample();\n        imu.capture(int(out.j),rate);"))
    if test:
        with (dst/"readout.def").open("a") as stream:
            stream.write("\nY(accel)\nY(trimmed)\n")
        patch(wd,"../force/wrist/stylus.hpp",
              ("        imu.capture(int(out.j),rate);","""        out.accel=imu.delivered;
        out.trimmed=vib.use;
        imu.capture(int(out.j),rate);"""))


def install(wd):
    r.install(wd)
    equip(wd)


def sources(wd,info):
    return r.sources(wd,info)|dict(acceleration=digest(Path(__file__)))


@lru_cache(maxsize=1)
def rig():
    code=("gel.hpp","indent.inc","ruler.hpp","inertial.hpp")
    return a.compile_kit("attenuate",(k.cover,r.add,lambda wd:equip(wd,True)),code)


def setup(device,style="original",gain=.085,cutoff=46.,maximum=.010,
          delay=1,noise=65.e-6,error=0,when=-1,shift=-1,missed=0,smooth=0.,**kw):
    t,m,panel,kit=r.coupled(device,style,shift=shift,missed=missed,**kw)
    rng=np.random.default_rng([kw.get("seed",b.SEED),7041,device])
    imu=Sensor(rng.uniform(.995,1.005),rng.uniform(-.02,.02),noise,delay,
                       int(rng.integers(1,2**32)),when,error)
    fixture=Compensated(**vars(m),sensor=imu,filter=Filter(gain,cutoff,maximum,smooth))
    return replace(t,setup=fixture.spec()),fixture,panel,kit


def replay(device,motion,steps=12,**kw):
    import ctypes as ct
    t,m,panel,kit=setup(device,**kw)
    j=t.frames
    command,fault=t.path()
    stim=a.s.frames(t.head,command,housing=motion,fault=fault)
    y=np.empty((j,len(FIELDS)))
    msg=ct.create_string_buffer(256)
    spec=m.spec().encode()
    rc=rig()[0](spec,j,steps,stim,j+1,len(FIELDS),y,msg,len(msg))
    need(not rc and np.all(np.isfinite(y)),"isolated replay "+msg.value.decode())
    h=dict(setting=data_hash(spec),motion=data_hash(stim.tobytes()),response=data_hash(y.tobytes()))
    z=dict(zip(FIELDS,y.T,strict=True))
    x,er=k.inspect(m,z)
    begin=t.segments[0][0]
    end=t.frames-1600
    row=a.audit(m,x,t.segments[1][1]/GF,begin,end,1600)
    w=slice(end-1600,end)
    return row|rounded(dict(device=device,steps=steps,
          trim_mN=max(abs(z["trimmed"]))*1.e3,spread_mN=np.std(z["trimmed"][w])*1.e3,
          error_nJ=er*1.e9,stdev_mgf=np.std(z["force"][w])*1.e3/GF)),z,h


@lru_cache(maxsize=16)
def support(case):
    with np.load(OUT/"probe_arm"/f"{case}.npz") as d:
        return np.r_[0.,d["base"]],np.r_[0.,d["base_w"]]
