"""Execute the long spring, compensated winding and sensing paths on the coupled arm."""
from dataclasses import dataclass,replace,astuple
from pathlib import Path
import numpy as np
from . import lever_range as b,current_stop as c,GF,OUT,EVIDENCE
from ..baseline import tab,save
from ..held import canonical
from .reference import rounded
from ..held import digest,need,data_hash

k,a=b.k,b.a
arm=a.f.a
m,p=arm.m,arm.p
GAP=.00016


@dataclass(frozen=True)
class Visit(arm.Job):
    # The local target is fixed throughout this low-force mode.
    # Permission to advance an arm joint still expires on the prior schedule.
    setup:str=""
    monitor:str=""

    def line(self):
        need(self.wait==1 and 0.<self.head.carrier+self.head.disk<=self.spec.load and
             self.spec.barrier==self.head.wall and abs(self.spec.height_mm*.001-self.head.level)<1.e-14,
             "probe mass or contact mismatch")
        prefix=p.Check.line(self)
        a=f" {self.kind} {self.when} {self.wait}"
        need(prefix.count(a)==1 and self.quiet==0 and self.delivered>=0,"fixed probe command")
        code=prefix.rstrip()+f" {self.frames//10-800} {self.key} {self.delivered}"
        q=(self.segments[0][0],self.segments[0][0]+self.segments[1][0],
           360,0,self.minimum,self.band,self.still)
        actions=" ".join(f"{target:.12g} {fault}" for target,fault in zip(*self.path(),strict=True))
        data=m.b.Shape(rate_h=self.rate).fields()
        return " ".join((code,self.setup,self.monitor,str(self.frames),
                            *map(str,q),actions,data,data))+"\n"


def install(wd):
    # Preserve independent power interruption and observed terminal check.
    c.install(wd)
    a.r.adapt(wd)
    a.adapt(wd)
    k.cover(wd)
    patch=p.arm_bench.patch
    patch(wd,"../force/wrist/stylus.hpp",("pressure.coarse,applied","pressure.near.coarse,applied"))
    patch(wd,"../plant/cushion.hpp",("tool.pressure.coarse.output","tool.pressure.near.coarse.output"))


def example(i,gap=GAP,goal=.025,seed=b.SEED,steps=1,begin=316.,fault=0,at=10000,
            material="D63_1500",ratio=8,park=.00075,visc=1.4,terminal=.08,
            limit=.78,delay=4.,setting=None,speed=.0016,detection=.30,start_park=216.,
            hold=790.,expired=False):
    # Arm motor and trajectory constants are inherited. Reproduce the same
    # calibrated upright tool and put its object at a fixed world height.
    raw,panel,meta=b.model(i,ratio,goal,seed=seed,material=material,speed=speed)
    lev=m.PLACE+gap
    base=raw.t
    physical=replace(base.head,level=lev,viscous=base.head.viscous*visc/1.4)
    setup=replace(base.regulator,arrival=goal*detection*GF,clear=-park)
    start=int(round(20*begin))
    count=int(round(20*hold))
    duty=((start,0.),(count-start-1600,goal*GF),(1600,-1.))
    spec=replace(base.spec,height_mm=lev*1000.,count=count,steps=steps)
    u=replace(base,head=physical,regulator=setup,spec=spec,quiet=0,
         park=int(round(start_park*20)),segments=duty,fault=fault,first_fault=at if fault else -1,
         delivered=base.key if not expired else 1837)
    if setting:u=setting(u)
    tools=k.Contact(**(vars(raw)|dict(t=u)),sheet=k.material(i,seed),coefficient=2.)
    h=np.random.default_rng([seed,i,92130]).uniform
    checks=c.m.Checks(seed=i+93271,gain=h(.992,1.008),offset=h(-.006,.006))
    monitor=" ".join((checks.data(),"1",str(limit),str(delay*1.e-6),
                        *map(str,astuple(c.w.Stop(terminal=terminal)))))
    # Optical, field and coating data go only to the virtual hardware
    # and local tool. No contact geometry is passed to the command monitor.
    params=vars(u).copy()
    for key in ("model","spline","beam"):del params[key]
    job=Visit(**params,setup=tools.spec(),monitor=monitor)
    return job,tools,panel,meta


def packet(wd,tool,t):
    (data,),receipt=p.packet(wd,tool,[t])
    log=np.loadtxt(wd/"wrist.log")
    need(log.shape==(t.frames,len(k.KEYS)) and np.all(np.isfinite(log)) and
         np.array_equal(log[:,0],np.arange(t.frames)),"coupled instrument frame")
    return data,dict(zip(k.KEYS,log.T,strict=True)),receipt|dict(stylus=data_hash(log.tobytes()))


def score(job,model,raw,y):
    audit=m.verify(job,raw,y)
    x,er=k.inspect(model,y)
    begin=job.segments[0][0]
    end=begin+job.segments[1][0]
    target=job.segments[1][1]/GF
    row=a.audit(model,x,target,begin,end,1600)
    w=slice(end-1600,end)
    series=raw[-1]
    level=job.head.level
    onset=int(y["touch"][-1])
    latch=int(raw[4]["latch"][-1])
    denied=int(series["trip"][-1])
    maximum=max(max(y["left"][:end]),max(y["right"][:end]))/GF
    plate=model.sheet
    h=max(y["compression"])
    r=plate.at(h)[2]
    valid=h<=.10*plate.thickness and r<=.2*plate.radius and abs(model.pad.start)+r<.00425
    ok=valid and denied<0 and latch<0 and row["strict"] and maximum<=model.t.spline.loads[-1]/GF
    extra=rounded(dict(time_ms=begin*.05,close_ms=end*.05,static_gap_um=1.e6*(level-m.PLACE),
            gap_um=1.e6*(level-y["nose"][begin-1]),prior_gap_um=1.e6*(level-max(y["nose"][:begin])),
            angle_change_urad=1.e6*np.ptp(y["pitch"][w]),
            base_range_um=1.e6*np.ptp(y["base"][w]),
            base_min_um=1.e6*(min(y["base"][w])-m.PLACE),
            base_max_um=1.e6*(max(y["base"][w])-m.PLACE),
            face_um=1.e6*np.ptp(y["nose"][w]),housing_speed_mm_s=1000.*max(abs(y["base_w"][w])),
            shift_um=max(y["rim"])*1.e6,top_gf=maximum,full_scale=model.t.spline.loads[-1]/GF,
            prior_gf=max(y["peak"][:begin])/GF,
            contact_ms=.05*(onset-begin) if onset>=0 else None,
            speed_mm_s=1000.*y["face_w"][onset-1] if onset>0 else None,
            independent_trip=denied,cause=int(series["reason"][-1]),retreat=latch,
            before_request=int(0<=onset<begin),coil_A=max(y["max_i"]),
            outside=int(not valid),accepted=int(ok),depth_ratio=h/plate.thickness,
            profile_nJ=1.e9*er,steps=job.spec.steps,
            check_gain=job.regulator.arrival/GF/target,
            open_peak_gf=max(y["peak"][end:])/GF,**audit))
    # Resolve the energy path during the final hold. A viscous force
    # does not appear on a static displacement calibration.
    h=job.head
    def deviation(x):
        return np.std(x[w])*1000./GF
    flex=h.skin*(y["head"]-y["face"])
    drag=h.loss*(y["head_w"]-y["face_w"])
    acceleration=h.disk*np.diff(y["face_w"],prepend=0.)/.00005
    rel=y["nose"]-level
    return row|extra|rounded(dict(
         estimate_sd_mgf=deviation(y["estimate"]),true_sd_mgf=deviation(y["force"]),
         flex_sd_mgf=deviation(flex),drag_sd_mgf=deviation(drag),
         inertia_sd_mgf=deviation(acceleration),
         stiffness=h.skin,face_damping=h.loss,mass_mg=h.disk*1.e6,
         head_range_um=np.ptp(y["head"][w])*1.e6,
         worst_free_um=-1.e6*max(rel[:begin]),previous_speed=job.regulator.retract_speed,
         arm_ms=job.spec.duration*.05,park_ms=job.park*.05,speed_goal_mm_s=job.regulator.poke*1000.,
         gain_Hz=job.spec.band_hz,shaft_Nm_rad=job.spec.primary,
         damping=job.spec.damping,play_deg=job.spec.clearance,
         shoulder_A=max(raw[0]["H_peak"]),elbow_A=max(raw[0]["arm_peak"]),
         fault=job.fault,injection=job.first_fault,renewed=int(job.key==job.delivered)))


def sources(wd,info):
    return m.build(wd,info)|c.inputs(wd)|dict(adapter=digest(Path(__file__)),
           generation=b.sources(),kit={i.name:digest(i) for i in sorted((wd/"force/wrist").iterdir())
                                       if i.is_file()})


def setup(i,shaft=22000.,damp=.10,hz=12.,travel=290.,angle=.05,**kw):
    def setting(t):
        spec=replace(t.spec,duration=int(round(20*travel)),primary=shaft,damping=damp,
                     band_hz=hz,clearance=angle)
        return replace(t,spec=spec,regulator=replace(t.regulator,retract_speed=.015))
    props=dict(begin=404.,start_park=travel+35.,gap=.000093,setting=setting)
    return example(i,**(props|kw))


def study():
    devices=(1,0,6,5)
    for i in devices:
        yield "initial",i,example(i)
    # Factorial. Include separate changes to the joint position loop
    # and check the earlier trajectory with the smaller static gap.
    for tag,params in (("soft",{}),("stiff",dict(shaft=34000.)),("damped",dict(damp=.25)),
                       ("both",dict(shaft=34000.,damp=.25)),("gentle",dict(hz=7.)),
                       ("quick",dict(hz=17.)),("rapid",dict(travel=200.)),
                       ("precise",dict(angle=.01)),("short",dict(ratio=1))):
        for i in devices:
            yield tag,i,setup(i,**params)


def record_suite(tests,title,record,design=install,source=sources):
    store=OUT/title
    store.mkdir(parents=True,exist_ok=True)
    rows=[]
    runs=[]
    with p.fixture(design) as (wd,tool,info):
        meta=source(wd,info)|dict(cases=runs)
        for n,(group,i,experiment) in enumerate(tests):
            t,probe,panel,kit=experiment
            d,y,receipt=packet(wd,tool,t)
            result=score(t,probe,d,y)
            signals=m.capture(d,y)
            np.savez_compressed(store/f"{n}.npz",**signals)
            runs.append(dict(case=n,group=group,device=i,stimulus=data_hash(t.line().encode()),
                        result=receipt,signals={j:data_hash(v.tobytes()) for j,v in signals.items()}))
            rows.append(dict(case=n,group=group,device=i,scale_mm=panel["length_mm"],**result))
            print(n,group,i,*[result[k] for k in ("trip","mask","independent_trip",
              "peak_gf","delivered_gf","max_error_gf","base_range_um","accepted")],flush=True)
    save(EVIDENCE/(title+".csv"),tab(rows),record)
    save(EVIDENCE/(title+".json"),canonical(meta),record)
    return rows


if __name__=="__main__":
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    args=cli.parse_args()
    record_suite(study(),"probe_arm",args.record)
