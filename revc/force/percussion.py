"""A different view of contact from one output torque bridge and one accelerometer.

Record the rigid-link experiment before adding measurement errors. The torque
comes from integrating both output shafts. Compute linear acceleration from
the actual change in Cartesian velocity, without reading contact force.
"""
import argparse
import json

import numpy as np

from ..baseline import save,tab
from ..held import need,digest,data_hash,canonical
from ..variants import unique
from . import EVIDENCE,OUT
from . import policy as p,policy_fault as pf,policy_replay as old
from .reference import rounded


STORE=OUT/"percussion"
DT=50.e-6
G=9.80665
END=.16
BASE=.24
RELEASE=p.arm_trial.RELEASE
# No command or torque reading sees these headers. The signals leave the plant only.
HEAD="main reserve touch direct angle base_x base_y tip_x tip_y dh de observed decision trip motor_adc motor_actual command".split()


def instrument(wd):
    pf.capture(wd)
    path=wd/"plant/flex_arm.hpp"
    s=unique(path.read_text(),"    Pair elbow_cross{};", """    Pair elbow_cross{};
    double main_impulse=0.,backup_impulse=0.,normal=0.,vertical=0.;""")
    s=unique(s,"                pull=pull+jac*force;", """                pull=pull+jac*force;
                vertical+=force*dt;
                normal+=force*cs*dt;""")
    path.write_text(unique(s,"        loss+=a.heat+b.heat+c.heat+d.heat-before;",
       """        main_impulse+=tb*dt;
        backup_impulse+=td*dt;
        loss+=a.heat+b.heat+c.heat+d.heat-before;"""))
    p.arm_bench.patch(wd,"arm_trial.cpp",
        ("            arm.move(effort,eta,{bias,extra},dt,frame<release);",'''
            if(review.kind=="otherTorque" && frame>=2400 && frame<2800)extra+=.48;
            arm.move(effort,eta,{bias,extra},dt,frame<release);'''),
        ("    parallel_check::Verification review;",'''    parallel_check::Verification review;
    std::ofstream force_impulse{"impulse.log"};'''),
        ("            arm.peak_force=arm.peak_penetration=0.;",'''            arm.peak_force=arm.peak_penetration=0.;
            arm.vertical=arm.normal=arm.main_impulse=arm.backup_impulse=0.;'''),
        ("            review.conclude(*this,label,j);",'''            review.conclude(*this,label,j);
            force_impulse<<std::setprecision(17)<<arm.main_impulse<<" "<<arm.backup_impulse
                         <<" "<<arm.normal<<" "<<arm.vertical<<"\\n";'''))


def dimensions(t,nominal=False):
    need(t.backup==p.F.BASE,"unverified backup geometry")
    _,he,I,_,ge,upper,reach=p.arm_trial.geometry(t.body(nominal))
    for j in (1,3):
        J,ratio=t.shaft(j)[:2]
        he-=J/ratio
        I-=J
    first=ge/G
    need(abs(he-I-upper*first)<1.e-12 and abs(upper-BASE)+abs(reach-END)<1.e-12,
         "different inertia model")
    return first,I/first


def acceleration(arm):
    h,e,dh,de=[arm[name] for name in ("H_q","arm_q","H_w","arm_w")]
    angle=h+e
    # Components of the specific force at the elbow and distal end, with
    # the velocity differenced over the sensor's own integration window.
    def diff(v):return np.diff(v,prepend=0.)/DT
    def from_joint(a,w,r):
        return diff(-r*w*np.sin(a)),diff(r*w*np.cos(a))
    x,y=from_joint(h,dh,BASE)
    y+=G
    dx,dy=from_joint(angle,dh+de,END)
    return (.5*(angle+np.roll(angle,1)),x,y,x+dx,y+dy,dh,de)


def sense(a,location,skew=0.):
    """Tangential component at location in metres. Skew is mounting angle."""
    w=location/END
    x=(1.-w)*a["base_x"]+w*a["tip_x"]
    y=(1.-w)*a["base_y"]+w*a["tip_y"]
    angle=a["angle"]+skew
    return -x*np.sin(angle)+y*np.cos(angle)


def cases():
    for study,c,ref,_ in old.challenges():
        yield c,study,ref
    for t in pf.conditions():
        if t.wait==1 and t.kind in ("ok","shared_fake","both_blind","fake","blind","retreat") and t.spec.label in ("air","wall"):
            yield t,"fault",None
    for name,wall,d in (("heavy",58,dict(load=.75,model_load=0.)),
                       ("flex",58,dict(primary=12000.)),("light",58,dict(fingers=1,model_fingers=4)),
                       ("fine",24,dict(steps=2)),("soft",24,dict(barrier=2500.)),
                       ("rigid",24,dict(barrier=1.e5)),
                       ("other",58,dict())):
        t=p.approach.make("extras_"+name,"slow",wall,**d)
        yield p.Check(t,"otherTorque" if name=="other" else "ok"),"challenge",None


def record_case(c,signals,impulses):
    y,_,_,_,contact,_,m=signals
    vals=(*impulses.T/DT,*acceleration(y),contact["seen"],m["retreat"],m["trip"],
          y["arm_seen"],y["arm_mean"],y["arm_request_uA"]*1.e-6)
    data=np.asarray(vals)
    need(data.shape==(len(HEAD),c.frames) and np.isfinite(data).all(),"percussion record")
    # At reset the initial velocity and angle are zero.
    data[HEAD.index("angle"),0]=.5*(y["H_q"][0]+y["arm_q"][0])
    return data


def sensor_test(c,array):
    a=dict(zip(HEAD,array,strict=True))
    f,r=dimensions(c.spec)
    nominal,nr=dimensions(c.spec,True)
    at=slice(RELEASE,None)
    accel=sense(a,r)
    tau=a["main"]+a["reserve"]
    computed=(tau-f*accel)/END
    expected=a["touch"].copy()
    if c.kind=="otherTorque":
        expected[2400:2800]+=.48/END
    error=(computed-expected)[at]
    def maximum(v):return np.max(abs(v[at]))
    stop=int(a["trip"][-1])
    return rounded(dict(case=c.label,length=c.frames,stop=stop,
        segment_kg_m=f,point_mm=r*1000.,plan_kg_m=nominal,plan_mm=nr*1000.,
        true_N=np.max(a["direct"]),tangent_N=np.max(a["touch"]),
        alpha_g=maximum(accel)/G,primary_Nm=maximum(a["main"]),total_Nm=maximum(tau),
        reserve_Nm=maximum(a["reserve"]),estimate_N=np.max(computed[at]),
        rms_N=np.mean(error**2)**.5,peak_error_N=max(abs(error))),10)


def load(label,meta=None):
    if meta is None:meta=json.loads((EVIDENCE/"percussion.json").read_text())
    mat=np.load(STORE/(label+".npy"),allow_pickle=False)
    need(data_hash(mat.tobytes())==meta["cases"][label]["array"],"stale instrumentation")
    return dict(zip(meta["columns"],mat,strict=True))


def main(record):
    STORE.mkdir(exist_ok=True,parents=True)
    rows=[]
    with p.fixture(instrument) as (wd,tool,info):
        meta=dict(build=info,mechanism=digest(wd/"plant/flex_arm.hpp"),
                  hand=digest(wd/"plant/hand_stop.hpp"),trial=digest(wd/"m4/arm_trial.cpp"),
                  columns=HEAD,archived=0,cases={})
        for c,study,ref in cases():
            need(c.label not in meta["cases"],"double label")
            (data,),entry=p.packet(wd,tool,[c])
            if ref is not None:
                meta["archived"]+=old.compare(study,c,data,ref)
            raw=wd/"impulse.log"
            impulses=np.loadtxt(raw)
            array=record_case(c,data,impulses)
            row=sensor_test(c,array)
            rows.append(row)
            entry.update(study=study,impulses=digest(raw),array=data_hash(array.tobytes()))
            meta["cases"][c.label]=entry
            np.save(STORE/(c.label+".npy"),array,allow_pickle=False)
            print(c.label,*(row[k] for k in ("peak_error_N","rms_N","alpha_g","total_Nm",
                                  "reserve_Nm","true_N")),flush=True)
    save(EVIDENCE/"percussion.csv",tab(rows),record)
    save(EVIDENCE/"percussion.json",canonical(meta),record)


if __name__=="__main__":
    opt=argparse.ArgumentParser(description=__doc__)
    opt.add_argument("--record",action="store_true")
    main(opt.parse_args().record)
