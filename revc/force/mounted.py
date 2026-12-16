"""Run the real emulated shoulder and elbow current programs with the pressure tool."""
from dataclasses import dataclass,replace
from pathlib import Path
import math
import numpy as np

from ..held import need,digest,data_hash
from . import brake_path as b,stylus as s
from .stylus_confirm import method
from .reference import rounded
from . import GF

w=b.w
p=w.p
PLACE=.24*math.sin(.08)+.16*math.sin(.12)


@dataclass(frozen=True)
class Run(p.approach.Run):
    duration:int=2400
    count:int=8000

    @property
    def cruise(self):return self.duration

    @property
    def frames(self):return self.count


@dataclass(frozen=True)
class Fixture(p.Check):
    head:s.Head=s.Head()
    regulator:s.Regulator=s.Regulator()
    rate:float=1.
    segments:tuple=()
    first_fault:int=-1
    fault:int=0
    park:int=0

    def path(self):
        a=[]
        for count,target in self.segments:
            need(isinstance(count,int) and count>=0 and -1<=target<50.,"tool action")
            a+=[target]*count
        need(len(a)==self.frames,"arm interval")
        need(0<=self.park<=self.segments[0][0],"invalid parking interval")
        if self.park:a[:self.park]=[-1.]*self.park
        f=np.where((np.arange(self.frames)>=self.first_fault)&(self.first_fault>=0),self.fault,0)
        return np.array(a),f

    def line(self):
        need(self.wait==1 and 0.<self.head.carrier+self.head.disk<=self.spec.load and
             self.spec.barrier==self.head.wall and abs(self.spec.height_mm*.001-self.head.level)<1.e-14,
             "mass or contact mismatch")
        actions=" ".join(f"{target:.12g} {fault}" for target,fault in zip(*self.path(),strict=True))
        plan=b.Shape(rate_h=self.rate).fields()
        return (super().line().rstrip()+" "+s.line(self.head,self.regulator)+" "+
                str(self.frames)+" "+actions+" "+plan+" "+plan+"\n")


def move(name,h=None,c=None,gap=.3,ms=120,begin=167.,press=96.,
         hold=46.,end=400.,target=GF,change=.25*GF,**changes):
    h=s.Head() if h is None else h
    c=method() if c is None else c
    h=replace(h,level=PLACE+gap*.001)
    raw=p.approach.make(name,"sweep",height=h.level*1000.,barrier=h.wall,
            **(dict(load=.07,retreat_mm=2.,trigger=.5)|changes))
    n=lambda x:round(20*x)
    spec=Run(**vars(raw),count=n(end),duration=n(ms))
    a=n(begin);d=n(press);e=n(hold)
    timeline=((a,0.),(d,target),(e,target+change),(e,target),(spec.count-a-d-e-e,-1.))
    return Fixture(spec=spec,wait=1,head=h,regulator=c,segments=timeline)


def install(wd):
    b.install(wd)
    patch=p.arm_bench.patch
    (wd/"plant/cushion.hpp").write_bytes((s.HD/"holder.hpp").read_bytes())
    (wd/"plant/loadcell.hpp").write_bytes((s.HD.parents[1]/"plant/loadcell.hpp").read_bytes())
    dst=wd/"force/wrist"
    dst.mkdir(parents=True,exist_ok=True)
    for name in s.PARTS:(dst/name).write_bytes((s.HD/name).read_bytes())
    patch(wd,"../plant/flex_arm.hpp",("""                guide.link+=force*dt;
                guide.direct+=force*dt;
                guide.link_high=std::max(guide.link_high,force);
                guide.collision+=viscous*speed*dt;""",""))
    patch(wd,"arm_trial.cpp",
       ("            arm.guide.begin();","            arm.guide.begin(j,arm);"),
       ("""            if(!arm.guide.mass) {
                arm.guide.z=arm.body.height(arm.q);
                arm.guide.v=arm.guide.velocity(arm);
            }
""",""))
    patch(wd,"../plant/hand_stop.hpp",("""        const double depth=arm.body.height(arm.q)-arm.barrier;
        const double speed=arm.body.vertical(std::cos(arm.q.h),std::cos(arm.q.h+arm.q.e)).dot(arm.w);
        true_force=depth>0.?depth*arm.contact+arm.guide.viscous(depth,speed):0.;
        if(arm.guide.mass>0.)true_force=arm.guide.indicate(arm);""",
        "        true_force=arm.guide.indicate(arm);"))


def packet(wd,tool,t):
    (data,),receipt=p.packet(wd,tool,[t])
    a=np.loadtxt(wd/"wrist.log")
    need(a.shape==(t.frames,len(s.READ)) and np.all(np.isfinite(a)) and
             np.array_equal(a[:,0],np.arange(t.frames)),"coupled tool frame")
    return data,dict(zip(s.READ,a.T,strict=True)),receipt|dict(stylus=data_hash(a.tobytes()))


def verify(t,data,z):
    y,_,_,_,touch,shaft,watch=data
    state=t.spec
    h=t.head
    o=state.body()
    _,height=p.arm_trial.fingertip(y["H_q"],y["arm_q"],o)
    speed=o.upper*np.cos(y["H_q"])*y["H_w"]+(o.reach-o.upper)*np.cos(
           y["H_q"]+y["arm_q"])*(y["H_w"]+y["arm_w"])
    need(max(abs(z["base"]-height))<1.e-9 and max(abs(z["base_w"]-speed))<1.e-8,
         "tool housing trajectory")
    need(max(abs(z["peak"]-y["force"]))<1.e-6 and
         max(abs(z["target"]-t.path()[0]))<1.e-10,"mounted contact")
    # The independently recomputed arm inventory includes a fixed tool and
    # contact at its housing. Replace those terms with the moving tool.
    delta=z["mechanical"]+z["winding"]-.5*((h.carrier+h.disk)*speed**2
               +h.wall*np.maximum(0.,height-h.level)**2)
    checked=y|dict(stored=y["stored"]-delta)
    denied=int(z["trip"][-1])
    veto=int(watch["trip"][-1])
    cut=min([i+2 for i in (denied,veto) if i>=0]+[t.frames+1])
    actual=replace(state,cut=cut) if cut<t.frames else state
    er=p.F.verify_energy(actual,checked,shaft)[0]
    down=z["friction"]+z["losses"]+z["collision"]+z["copper"]
    need(max(abs(down-y["contact_loss"]))<2.e-8,"tool losses")
    return dict(inventory_nJ=er*1.e9,system_uJ=max(abs(y["mismatch"]))*1.e6)


def capture(data,z):
    y,_,_,_,touch,shaft,m=data
    return z|dict(current_h=y["H_mean"],current_e=y["arm_mean"],
           request_h=y["H_request_uA"]*.000001,request_e=y["arm_request_uA"]*.000001,
           angle_h=y["H_q"],angle_e=y["arm_q"],speed_h=y["H_w"],speed_e=y["arm_w"],
           twist_h=shaft["mainH_q"]-y["H_q"],twist_e=shaft["mainE_q"]-y["arm_q"],
           observer=touch["seen"],retreat=touch["latch"],decision=m["trip"])


def score(t,data,z):
    y,_,_,obs,touch,_,m=data
    audit=verify(t,data,z)
    start=t.segments[0][0]
    n=t.segments[1][0]
    end=start+n+t.segments[2][0]*2
    settings=t.head
    targets=np.where(np.arange(t.frames)<start,0.,z["target"])
    r=s.score(settings,z|dict(target=targets),.018)
    f=z["force"]/GF
    when=s.when(f>0.)
    fired=s.when(m["trip"]>=0)
    shift=1000.*(z["base"]-PLACE)
    return rounded(dict(label=t.label,tool_g=t.spec.load*1000.,reach_ms=t.spec.duration*.05,
                begin_ms=start*.05,contact_mm=(settings.level-PLACE)*1000.,
                controller_mm_s=t.regulator.poke*1000.,early=int(0<=when<start),
                park_ms=t.park*.05,clear_offset_mm=t.regulator.clear*1000.,
                before_gf=np.max(z["peak"][:start])/GF,high_mm=np.max(shift),
                approach_mm=shift[start-1],reach_mm=shift[-1],
                relative_mm=1000.*z["relative"][start-1],early_gap_mm=1000.*(settings.level-z["face"][start-1]),
                base_range_um=np.ptp(shift[start:end])*1000.,latch=int(touch["latch"][-1]),
                H_error=obs["H_max_residual"],E_error=obs["arm_max_residual"],
                H_peak_A=max(y["H_peak"]),E_peak_A=max(y["arm_peak"]),
                arm_off=fired,arm_reason=int(m["reason"][-1]),**r,**audit),10)


def build(wd,info):
    return w.build(wd,info)|dict(wrapper=digest(Path(__file__)),inputs={
        name:digest(wd/name) for name in ("plant/loadcell.hpp","m4/policy.c",
                         *("force/wrist/"+n for n in s.PARTS))})
