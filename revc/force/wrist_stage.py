"""Try a light floating tool on the full flexible two-joint arm.

The same load, initial inertia inventory, reference and controllers are
retained in the locked and compliant cases. Only the vertical motion of
the tip mass is released from the housing in the compliant case.
"""
import argparse
from dataclasses import dataclass,replace,astuple
from pathlib import Path
import numpy as np

from ..baseline import save,tab
from ..held import need,digest,data_hash,canonical
from . import HERE,OUT,EVIDENCE
from . import policy as p
from .reference import rounded

STAGE=HERE/"wrist"/"contact.hpp"
LOG="j base velocity face speed high low bottom link_peak fastest during internal direct heat collision stop_heat spring added peak mismatch".split()
DT=.00005


@dataclass(frozen=True)
class Guide:
    tag:str
    mass:float=.010
    k:float=1000.
    drag:float=3.
    travel:float=.008
    stop_k:float=400000.
    stop_c:float=60.
    plateau:float=0.
    max_drag:float=0.
    sensing:int=0
    wall_drag:float=18.
    length:float=0.


LOCKED=Guide("locked",mass=0.)
SPRING=Guide("spring")
SOFT=Guide("soft",k=300.,drag=1.,travel=.016)
SHORT=replace(SOFT,tag="short",travel=.004)
YIELD=replace(SPRING,tag="yield",k=1500.,drag=6.,travel=.016,plateau=2.,max_drag=1.)
SLOW=replace(YIELD,tag="viscous",drag=16.,max_drag=7.)
HEAVY=replace(YIELD,tag="heavy",mass=.045)


@dataclass(frozen=True)
class Trial(p.Check):
    guide:Guide=LOCKED

    def line(self):
        g=self.guide
        need(0.<=g.mass<=self.spec.load and g.tag.isidentifier(),"carried mass")
        return super().line().rstrip()+" "+" ".join(map(str,astuple(g)[1:]))+"\n"


def install(wd):
    patch=p.arm_bench.patch
    (wd/"plant/cushion.hpp").write_bytes(STAGE.read_bytes())
    patch(wd,"../plant/flex_arm.hpp",
        ('#include "serial_arm.hpp"','#include "cushion.hpp"'),
        ("struct Arm: limb::Mechanism {","struct Arm: limb::Mechanism {\n    cushion::Guide guide;"),
        ("double s=limb::Mechanism::stored();",
         "double s=limb::Mechanism::stored()+guide.adjustment(*this);"),
        ("        if(contact>0.) {","""        if(guide.mass>0.)guide.move(*this,m,pull,ch,cs,dt);
        else if(contact>0.) {"""),
        ("double viscous=damping*std::max(0.,speed);","double viscous=guide.viscous(depth,speed);"),
        ("                pull=pull+jac*force;","""                pull=pull+jac*force;
                guide.link+=force*dt;
                guide.direct+=force*dt;
                guide.link_high=std::max(guide.link_high,force);
                guide.collision+=viscous*speed*dt;"""))
    patch(wd,"../plant/hand_stop.hpp",
        ("    void update(int j,const limb::Mechanism& arm,","""    template<class Arm>
    void update(int j,const Arm& arm,"""),
        ("std::max(0.,speed)*arm.damping","arm.guide.viscous(depth,speed)"),
        ("        // One 2 kHz position task.","""        if(arm.guide.mass>0.)true_force=arm.guide.indicate(arm);
        // One 2 kHz position task."""))
    patch(wd,"arm_trial.cpp",
        ("struct Run {",'''static std::ofstream wrists("wrist.log");
struct Run {'''),
        ("        review.initialize(std::cin);","""        review.initialize(std::cin);
        arm.guide.load(std::cin);"""),
        ("            arm.peak_force=arm.peak_penetration=0.;",
         "            arm.peak_force=arm.peak_penetration=0.;\n            arm.guide.begin();"),
        ("            review.conclude(*this,label,j);","""            review.conclude(*this,label,j);
            if(!arm.guide.mass) {
                arm.guide.z=arm.body.height(arm.q);
                arm.guide.v=arm.guide.velocity(arm);
            }
            wrists<<std::setprecision(17);
            arm.guide.emit(wrists,arm,j);"""))


def build(wd,info):
    return dict(build=info,source=digest(Path(__file__)),
                fixture={name:digest(wd/name) for name in
                    ("plant/flex_arm.hpp","plant/hand_stop.hpp","plant/cushion.hpp",
                     "m4/arm_trial.cpp","m4/local.hpp","function.text")})


def reading(wd,frames):
    a=np.loadtxt(wd/"wrist.log")
    need(a.shape==(frames,len(LOG)) and np.all(np.isfinite(a))
         and np.array_equal(a[:,0],np.arange(frames)),"floating face trace")
    return dict(zip(LOG,a.T,strict=True)),data_hash(a.tobytes())


def packet(wd,tool,t):
    (data,),receipt=p.packet(wd,tool,[t])
    z,h=reading(wd,t.frames)
    return data,z,receipt|dict(wrist=h)


def check(t,data,z):
    y,_,_,_,touch,shaft,review=data
    g=t.guide
    w=t.spec
    location=w.height_mm*.001
    _,h=p.arm_trial.fingertip(y["H_q"],y["arm_q"],w.body())
    hh,ee=y["H_q"],y["arm_q"]
    a=w.body()
    v=a.upper*np.cos(hh)*y["H_w"]+(a.reach-a.upper)*np.cos(hh+ee)*(y["H_w"]+y["arm_w"])
    need(max(abs(h-z["base"]))<2.e-10 and max(abs(v-z["velocity"]))<2.e-9,"wrist geometry")
    # Reconstruct the energy independently of the stage routine. Start with
    # all bodies and both shafts locked to their original coordinate system.
    x=h-z["face"]
    r=abs(x)
    yielding=(r if not g.plateau else np.minimum(r,g.plateau/g.k))
    linear=.5*g.k*yielding**2+g.plateau*(r-yielding)
    stop=.5*g.stop_k*np.maximum(0.,r-g.travel)**2
    add=(.5*g.mass*(z["speed"]**2-v**2)+linear+stop+
         .5*w.barrier*(np.maximum(z["face"]-location,0.)**2-np.maximum(h-location,0.)**2))
    witness=y.copy()
    witness["stored"]=y["stored"]-add
    trip=int(review["trip"][-1])
    end=trip+1+t.wait
    actual=replace(w,cut=end) if trip>=0 and t.wait>=0 else w
    energy=p.F.verify_energy(actual,witness,shaft)[0]
    loss=z["heat"]+z["collision"]+z["stop_heat"]
    need(max(abs(loss-y["contact_loss"]))<2.e-8 and min(np.diff(loss))>=-1.e-11,"lost energy")
    need(max(abs(z["peak"]-y["force"]))<1.e-7 and max(abs(z["mismatch"]-y["mismatch"]))<1.e-8,
         "peak or balance")
    momentum=np.cumsum(z["internal"]-z["direct"])-g.mass*z["speed"]
    need(max(abs(momentum))<1.e-8,"moving mass impulse")
    return dict(inventory_nJ=None if energy is None else energy*1.e9,
                impulse_nNs=max(abs(momentum))*1.e9,balance_uJ=max(abs(z["mismatch"]))*1.e6,
                spring_error_nJ=max(abs(z["spring"]-linear-stop))*1.e9)


def score(t,data,z):
    result=check(t,data,z)
    y,_,_,_,touch,shaft,review=data
    first=p.arm_trial.first
    hit=first(z["peak"]>0.)
    effect=first(touch["seen"]>=t.spec.trigger)
    k=int(np.argmax(z["peak"]))
    bound=first(z["bottom"]>0.)
    g=t.guide
    start=max(0,hit-1)
    return rounded(dict(label=t.label,profile=t.spec.profile,height_mm=t.spec.height_mm,
       wall_N_m=t.spec.barrier,tool=t.spec.load,moving_g=1000.*g.mass,guide=g.tag,stiffness=g.k,
       damping=g.drag,stroke_mm=g.travel*1000.,plateau_N=g.plateau,drag_N=g.max_drag,
       sensor=g.sensing,steps=t.spec.steps,threshold_N=t.spec.trigger,wall_drag=g.wall_drag,
       wall_rise_mm=g.length*1000.,primary=t.spec.primary,damping_fraction=t.spec.damping,
       H_limit=t.spec.limit,bandwidth=t.spec.band_hz,angle_limit=t.spec.tolerance,
       H_first=data[3]["H_first_residual"],E_first=data[3]["arm_first_residual"],
       H_error=data[3]["H_max_residual"],E_error=data[3]["arm_max_residual"],
       hit=hit,seen=effect,retreat=int(touch["latch"][-1]),stop=bound,
       incoming_m_s=z["speed"][start] if hit>=0 else None,
       wrist_m_s=z["velocity"][start] if hit>=0 else None,
       lag_ms=None if min(hit,effect)<0 else (effect-hit)*DT*1.e3,
       peak_N=max(z["peak"]),peak_at_ms=(k-hit)*DT*1.e3 if hit>=0 else None,
       pre_N=max(z["peak"][:effect],default=0.) if effect>=0 else max(z["peak"]),
       peak_motion_mm=max(z["high"])*1.e3,rebound_mm=-min(z["low"])*1.e3,
       bottom_mm=max(z["bottom"])*1.e3,bottom_ms=sum(z["during"])*1.e3,
       spring_N=max(z["link_peak"]),contact_Ns=sum(z["direct"]),
       measured_N=max(touch["seen"]),final_N=z["peak"][-1],
       clear_mm=t.spec.height_mm-1000.*z["face"][-1],
       link_mJ=1000.*z["heat"][-1],wall_mJ=1000.*z["collision"][-1],
       end_mJ=1000.*z["stop_heat"][-1],H_peak_A=max(y["H_peak"]),E_peak_A=max(y["arm_peak"]),
       trip=int(review["trip"][-1]),reason=int(review["reason"][-1]),
       H_code=int(np.bitwise_or.reduce(y["H_stop"].astype(int))),
       E_code=int(np.bitwise_or.reduce(y["arm_stop"].astype(int))),
       H_clip=int(sum(y["H_clipped"]!=0.)),E_clip=int(sum(y["arm_clipped"]!=0.)),
       withdrawal=t.spec.retreat_mm,delay=t.spec.delay,
       active=int(y["H_active"][-1] and y["arm_active"][-1]),**result),9)


def make(profile,guide=SPRING,height=24.,load=.05,**kw):
    label=str(profile)+"_"+str(int(height))+"_"+guide.tag
    spec=p.approach.make(label,profile,height,load=load,**kw)
    return Trial(spec,guide=guide,wait=1)

def effective(spec):
    # A vertical impulse first changes the link speeds and carries the
    # elbow rotor housings. The shafts themselves are not kinematically
    # locked to the links. Subtract each free rotor's rank-one inertia.
    a,b,d,_,_,u,v=map(float,spec.line().split()[1:8])
    m=np.array([[a,b],[b,d]])
    normal=np.array([u+v,v])
    closed=1./(normal@np.linalg.solve(m,normal))
    for i in range(4):
        j,g=spec.shaft(i)[:2]
        direction=np.array([1./g,1.]) if i&1 else np.array([1.,0.])
        m-=j*np.outer(direction,direction)
    return closed,1./(normal@np.linalg.solve(m,normal))


def cases():
    # Reproduce the unmodified arm's moving contact before comparing
    # physical changes. Shadow cases retain the original single stop.
    for motion in ("fast","sweep","slow"):
        yield "baseline",replace(make(motion,LOCKED,load=0.),wait=-1)
    for motion in ("fast","sweep","slow"):
        for guide in (LOCKED,SPRING,SHORT,SOFT,YIELD,SLOW,HEAVY):
            yield "stock",make(motion,guide)
    for motion in ("fast","sweep","slow"):
        for guide,d in ((LOCKED,.5),(YIELD,3.),(YIELD,.5),(YIELD,0.),(SPRING,.5)):
            yield "withdraw",make(motion,guide,retreat_mm=d,trigger=.5)
    for name,d in (("cap34",dict(limit=34)),("cap28",dict(limit=28)),
         ("cap22",dict(limit=22)),("cap18",dict(limit=18)),
         ("stiff36",dict(primary=36000)),("stiff50",dict(primary=50000)),
         ("stiff80",dict(primary=80000)),("drag",dict(damping=.35)),
         ("close",dict(clearance=.01)),("both",dict(primary=34000,damping=.25)),
         ("band8",dict(band_hz=8)),("band6",dict(band_hz=6)),
         ("both25",dict(limit=25,primary=34000,damping=.25))):
        yield name,make("fast",YIELD,retreat_mm=.5,trigger=.5,**d)


def unchanged(t,data,z):
    from . import percussion
    prior=percussion.load(f"{t.spec.profile}_24")
    y,_,_,_,s,_,m=data
    same={"direct":z["direct"]/DT,"observed":s["seen"],"decision":m["retreat"],
         "trip":m["trip"],"motor_adc":y["arm_seen"],"motor_actual":y["arm_mean"],
         "command":y["arm_request_uA"]*1.e-6}
    for name,x in same.items():
        need(np.array_equal(x,prior[name]),"historical case changed "+name)
    return t.frames


def capture(t,data,z):
    y,_,_,_,touch,shaft,m=data
    return z|dict(estimate=touch["seen"],true_sample=touch["force"],decision=touch["latch"],
        trip=m["trip"],request_h=y["H_request_uA"]*1.e-6,request_e=y["arm_request_uA"]*1.e-6,
        current_h=y["H_mean"],current_e=y["arm_mean"],
        angle_h=y["H_q"],angle_e=y["arm_q"],speed_h=y["H_w"],speed_e=y["arm_w"],
        twist_h=shaft["mainH_q"]-y["H_q"],twist_e=shaft["mainE_q"]-y["arm_q"])


def evaluate(tests,title,record,keep=True):
    store=OUT/title
    store.mkdir(exist_ok=True,parents=True)
    rows=[]
    history=[]
    with p.fixture(install) as (wd,tool,info):
        meta=build(wd,info)|dict(runs=history)
        for index,(group,t) in enumerate(tests):
            data,z,receipt=packet(wd,tool,t)
            original=unchanged(t,data,z) if group=="baseline" else 0
            a=score(t,data,z)
            closed,free=effective(t.spec)
            r=dict(case=index,group=group,repeated=original,**a,
                   locked_kg=round(closed,9),free_kg=round(free,9))
            rows.append(r)
            h=dict(case=index,group=group,line=data_hash(t.line().encode()),raw=receipt)
            if keep:
                waves=capture(t,data,z)
                np.savez_compressed(store/f"{index}.npz",**waves)
                h["signals"]={k:data_hash(v.tobytes()) for k,v in waves.items()}
            history.append(h)
            print(index,group,t.label,*(a[k] for k in
               ("hit","seen","peak_N","peak_motion_mm","bottom_mm","clear_mm","trip",
                "H_error","H_code","balance_uJ")),flush=True)
    save(EVIDENCE/(title+".csv"),tab(rows),record)
    save(EVIDENCE/(title+".json"),canonical(meta),record)
    return rows


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    evaluate(cases(),"wrist_stage",parser.parse_args().record)
