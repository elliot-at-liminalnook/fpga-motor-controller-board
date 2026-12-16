"""Give a moving arm a hidden load, a separate vertical pull, or both.

A cable can act on the wrist behind the hand transducer. Read the normal
through the elbow. The cable is a mechanical boundary condition and the
simulation adds its torque to both equations of motion.
"""
import argparse
from dataclasses import dataclass
import numpy as np

from ..held import data_hash,digest,need,canonical
from ..baseline import save,tab
from . import percussion as a
from . import EVIDENCE
from .reference import rounded

P=a.p
STIMULUS="hidden_payload"
HEAD=[*a.HEAD,"cable","equivalent"]


@dataclass(frozen=True)
class Load(P.Check):
    mass:float=0.
    start:float=0.
    late:float=0.
    stiffness:float=0.
    change:int=20000
    velocity:float=0.

    def line(self):
        return (super().line().rstrip()+
                f" {self.start} {self.late} {self.stiffness} {self.change} {self.velocity}\n")


def make(label,mass=0.,pull=0.,late=0.,change=20000,k=0.,drag=0.,**kw):
    t=P.routed_arm.Run("cargo_"+label,**(dict(height_mm=58.,strategy=2,rest=1200,
        scale=.67,travel=3000,load=mass,model_load=0.)|kw))
    return Load(t,mass=mass,start=pull,late=late,change=change,stiffness=k,velocity=drag)


def cases():
    for m in (0,.02,.05,.1,.25,.5,.75,1.,1.5):
        yield make(str(int(m*1000)),m)
    for m in (.02,.1,.25,.5,.75):
        yield make("pull"+str(int(m*1000)),pull=m*a.G)
    for j,x in enumerate((1.,2.5,-1.25)):
        yield make("both"+str(j),.25,x)
    for j,k in enumerate((500.,5000.,25000.)):
        yield make("spring"+str(j),0.,2.5,k=k)
    for j,c in enumerate((10.,50.,150.)):
        yield make("damper"+str(j),.25,drag=c)
    for j in (270,340,380,400,500,650):
        yield make("change"+str(j),.25,0.,2.,j)
    for name,d in (("wide",dict(clearance=.15)),("soft",dict(primary=12000.)),
                   ("slack",dict(reserve_gap=.35)),("refined",dict(steps=2))):
        yield make(name,.25,**d)
    yield make("known",.25,model_load=.25)
    yield make("wrong",0.,model_load=.25)


def install(wd):
    a.instrument(wd)
    P.arm_bench.patch(wd,"arm_trial.cpp",
        ("    parallel_check::Verification review;",'''    parallel_check::Verification review;
    double before=0.,after=0.,slope=0.,friction=0.,cable=0.,equivalent=0.;
    int change=0;'''),
        ("        review.initialize(std::cin);",'''        review.initialize(std::cin);
        require(bool(std::cin>>before>>after>>slope>>change>>friction),"external conditions");'''),
        ("            arm.move(effort,eta,{bias,extra},dt,frame<release);",'''
            double proj=std::cos(arm.q.h+arm.q.e);
            auto dir=arm.body.vertical(std::cos(arm.q.h),proj);
            double z=arm.body.height(arm.q),vz=dir.dot(arm.w);
            double pull=(frame<change?before:after)+slope*z+friction*vz;
            cable+=pull*dt;
            equivalent+=proj*pull*dt;
            arm.move(effort,eta,dir*pull+Pair{bias,extra},dt,frame<release);'''),
        ("            arm.vertical=arm.normal=arm.main_impulse=arm.backup_impulse=0.;",
         "            arm.vertical=arm.normal=arm.main_impulse=arm.backup_impulse=cable=equivalent=0.;"),
        ('<<" "<<arm.normal<<" "<<arm.vertical', '<<" "<<arm.normal<<" "<<arm.vertical<<" "<<cable<<" "<<equivalent'))


def main(record):
    a.STORE.mkdir(exist_ok=True,parents=True)
    rows=[]
    with P.fixture(install) as (wd,tool,info):
        meta=dict(build=info,mechanism=digest(wd/"plant/flex_arm.hpp"),
                  hand=digest(wd/"plant/hand_stop.hpp"),trial=digest(wd/"m4/arm_trial.cpp"),
                  columns=HEAD,cases={})
        for c in cases():
            (data,),entry=P.packet(wd,tool,[c])
            path=wd/"impulse.log"
            z=np.loadtxt(path)
            arr=a.record_case(c,data,z[:,:4])
            arr=np.vstack([arr,z[:,4:].T/a.DT])
            q=dict(zip(HEAD,arr,strict=True))
            f,r=a.dimensions(c.spec)
            signed=(q["main"]+q["reserve"]-f*a.sense(q,r))/a.END
            residual=max(abs((signed-q["equivalent"])[a.RELEASE:]))
            need(residual<1.e-3 and not np.any(q["touch"]),"cable force balance")
            entry.update(impulses=digest(path),array=data_hash(arr.tobytes()))
            meta["cases"][c.label]=entry
            np.save(a.STORE/(c.label+".npy"),arr,allow_pickle=False)
            rows.append(rounded(dict(case=c.label,length=c.frames,stop=int(q["trip"][-1]),
                kg=c.mass,first_N=c.start,last_N=c.late,transition_ms=c.change*.05,
                N_m=c.stiffness,Ns_m=c.velocity,calibration_kg=c.spec.model_load,
                first_kg_m=f,center_mm=r*1.e3,max_cable_N=max(abs(q["cable"])),peak_error_N=residual),9))
            print(c.label,rows[-1]["stop"],residual,flush=True)
    save(EVIDENCE/"cargo.csv",tab(rows),record)
    save(EVIDENCE/"cargo.json",canonical(meta),record)


if __name__=="__main__":
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument("--record",action="store_true")
    main(q.parse_args().record)
