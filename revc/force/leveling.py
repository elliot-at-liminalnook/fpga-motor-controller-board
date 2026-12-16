"""One differential carriage versus fixed fingers on a freely turning lift.

Patch a temporary build of the rotating model. The two normal-drive
controllers, trajectory and force judgments do not change.
"""
from dataclasses import dataclass
from pathlib import Path
from functools import lru_cache
import ctypes as ct
import sys
import numpy as np
from . import HERE,EVIDENCE,turning as t,free_lift as lift,wind_drive as wind
from .finger import FS,DT
from ..held import digest,need

ADDON=sys.modules[__name__]
HEADER=HERE/"leveling.hpp"
SPEC=("enabled start sample lag zero estimate taper support rate "
      "pitch gain_a gain_b head distance stage_scale mass k drag motor R L "
      "current_gain output_gain static_drop pause active_end ride span gain_p gain_d gain_i lead cancel smooth rub turnaround sign freeze fail_at nominal_k nominal_R temperature").split()
PROFILE=["coupling_"+str(k) for k in range(101)]
SPEC+=PROFILE
FIELDS=("travel speed current voltage ref seen ideal index filtered velocity command "
        "field kinetic elastic heat drive reaction trim cut valid reading_a reading_b age reason available amp_read friction stick_J slide_J feed").split()


def identity():
    modules=[wind,wind.check,wind.check.pair,wind.check.scan,wind.q]
    return dict(simulation=digest(HEADER),adapter=digest(Path(__file__)),spec=SPEC,fields=FIELDS,
         magnets={m.__name__:digest(Path(m.__file__)) for m in modules},
         copper=digest(EVIDENCE/"windings.csv"))


@lru_cache(maxsize=96)
def winding(i,seed):
    model=dict(wind.check.ordered())["D63_1500"]
    # This call generates only the force curve and motor characteristics.
    # No wrist scenario, pressure reader or object participates.
    device=wind.f.Supply(wind.f.f.Device(None),None,None)
    variant,data=wind.varied(i,seed,device,model)
    return variant.t.head,variant.t.regulator,variant.curve,data


def install(path):
    (path/HEADER.name).write_bytes(HEADER.read_bytes())
    t.change(path/"object.hpp",
        ('#include "turning.hpp"','#include "turning.hpp"\n#include "leveling.hpp"'),
        ('    Rotating rotor{};', '    Rotating rotor{};\n    Differential slide{};'),
        ('    double side_speed() const { return u; }',
         '    double side_speed() const { return u; }\n    double height_now() const {return y-lift;}'),
        ('        q.arm_J+=up*step;', '''        const double motion=slide.delta/o.refine;
        q.arm_J+=up*step+(up_b-up_a)*motion;'''),
        ('        q.bend_J+=up_a*drop_a+up_b*drop_b;',
         '        q.bend_J+=up_a*(drop_a-motion)+up_b*(drop_b+motion);'))
    t.change(path/"grasp.hpp",
        ('        object.rotation();','''        object.rotation();
        auto& carriage=object.slide;
        carriage.advance(j,object.rotor.angle,object.height_now(),
            sensor_l.reading,sensor_r.reading,p.target,
            recent && (j-recent)*dt<=mode.norm_age);'''),
        (' relative-sensor_l.stroke);',' relative-carriage.mid-sensor_l.stroke);'),
        (' relative-sensor_r.stroke);',' relative+carriage.mid-sensor_r.stroke);'),
        ('(relative-sensor_l.stroke);','(relative-carriage.mid-sensor_l.stroke);'),
        ('(relative-sensor_r.stroke);','(relative+carriage.mid-sensor_r.stroke);'),
        ('l.work+h.work-port,a,b,dx_l,dx_r);',
         '''l.work+h.work-port,
            a+carriage.delta,b-carriage.delta,dx_l,dx_r);
        carriage.save(j,state.shear_a,state.shear_b);'''))


def bind(fn,lib):
    fn.controller=lib.configure_slide
    fn.controller.argtypes=[ct.c_int,t.f.ARRAY,ct.c_int,ct.c_int,t.f.ARRAY]
    fn.controller.restype=ct.c_int
    fn.log=lib.read_slide
    fn.log.argtypes=[ct.c_int,ct.c_int,t.f.ARRAY]
    fn.log.restype=ct.c_int


@dataclass(frozen=True)
class Option:
    observation:str="mark" # marked pose, scan + relative tracking, or perfect angle
    speed:float=24.
    correct:bool=True
    error:float=1.
    period:int=100
    delay:int=80
    bias:float=0.
    origin:float=.38
    end:float=0.         # freeze reference this long before loaded step, 0 keeps control
    stage:float=.5e-6
    cutoff:float=3.
    polarity:int=1
    amplify:float=1.
    drift:float=0.      # each in m/s, opposite signs
    kp:float=5000.
    kd:float=38.
    ki:float=0.
    tau:float=.0008
    smooth:float=0.
    cancel:bool=False
    handmade:bool=False
    dry:float=0.        # N of additional guide friction
    clock:int=0         # complete 50 us frames between sensing and drive
    flipped:bool=False
    stale:float=3.      # relative to the start of commanded lift, s
    power:float=3.
    right_scale:float=1.    # attenuate one surface tracker
    walk:float=0.           # standard deviation of added error, m per delivered interval


@dataclass
class Input:
    options:Option
    spec:dict
    noise:np.ndarray

    def load(self):
        fn=t.binary(ADDON)[0]
        v=np.array([self.spec[k] for k in SPEC],dtype=float)
        need(v.shape==(len(SPEC),) and set(self.spec)==set(SPEC) and np.isfinite(v).all() and
             self.noise.shape[1]==4 and np.isfinite(self.noise).all(),"slide stimulus")
        need(fn.controller(len(v),v,len(self.noise),4,self.noise)==0,"slide input schema")

    def acquire(self,n):
        dest=np.full((n,len(FIELDS)),np.nan)
        need(t.binary(ADDON)[0].log(n,len(FIELDS),dest)==0 and np.isfinite(dest).all(),"slide log")
        return np.rec.fromarrays(dest.T,names=FIELDS)


def generate(article,d,option,prior=0.):
    o=option
    need(o.observation in ("mark","prior","relative","perfect","blind","flow","locked") and
         0<=o.delay<o.period and 0<=o.error<=20. and o.polarity in (1,-1),
          "unsupported observation")
    m,n=lift.base.frames(d)
    start=int(d.plan.marks()[1])+1900
    count=m+2*n
    j=start+round(FS*o.origin)
    item=np.random.default_rng([article.i,article.seed,68197])
    mix=lambda v,w:v*(1.+item.uniform(-w,w))
    # All strategies for an article have the same actual actuator.
    p=dict(gain_p=o.kp,gain_d=o.kd,gain_i=o.ki,lead=o.tau,cancel=float(o.cancel),smooth=o.smooth,
           rub=o.dry,turnaround=o.clock,sign=-1. if o.flipped else 1.,
           freeze=start+round(o.stale*FS),fail_at=start+round(o.power*FS),
           mass=mix(.060,.15),k=mix(300.,.15),drag=mix(2.5,.20),motor=mix(2.22,.05),
           R=mix(4.6,.15),L=mix(.0005,.20),stage_scale=mix(1.,.005),
           current_gain=mix(1.,.012),output_gain=mix(1.,.012),
           static_drop=item.uniform(-.002,.002))
    # Keep the bias, stiffness and drag of this same mechanical article.
    # On replacing the motor reduce only the mass difference of the coil.
    if o.handmade:
        coil,control,curve,data=winding(article.i,article.seed)
        p.update(motor=coil.BL,R=coil.ohm,L=coil.inductance,mass=p["mass"]+coil.carrier-.016,
                 nominal_k=control.force_constant,nominal_R=control.resistance,temperature=data["degC"])
    else:
        p.update(nominal_k=2.22,nominal_R=4.6,temperature=-1.)
        curve=[p["motor"]]*len(PROFILE)
    p.update(zip(PROFILE,curve,strict=True))
    h=.5*(d.block["tilt_a"]-d.block["tilt_b"])
    f=0. if o.observation=="perfect" else o.error
    zero=h if o.observation in ("mark","perfect") else 0.
    # In prior mode the tape measures the CHANGE since the last placement.
    # A missing datum leaves tilt unobservable. Blind mode commands its null position.
    moving=o.observation=="flow"
    span=.060 if moving else .050
    sensor=dict(ride=float(moving),span=span,enabled=float(o.observation!="locked"),start=j,sample=o.period,lag=o.delay,
               zero=zero,estimate=np.deg2rad(prior) if o.observation=="prior" or moving else 0.,
               taper=.5*(d.rule.get("guess_a",0.)+d.rule.get("guess_b",0.)),
               support=float(o.correct),rate=o.speed if o.observation!="blind" else 0.,
               pitch=(8.e-6 if moving else 3.175e-6) if f else 1.e-10,gain_a=mix(o.amplify,.002*f),
               gain_b=mix(o.amplify,.002*f),head=o.stage,distance=mix(span,(.020 if moving else .002)*f),
               pause=start+round(o.cutoff*FS),active_end=m-round(o.end*FS) if o.end else count)
    sensor["gain_b"]*=o.right_scale
    rig=np.random.default_rng([article.i,article.seed,19371])
    w=rig.standard_normal((count,4))*[f*1.e-6,f*1.e-6,.1e-6,.00065]
    w[:,:2]+=rig.uniform(-5.,5.,2)*1.e-6*f
    w[:,1]+=o.bias
    if o.walk:
        indices=np.arange(0,count,o.period)
        # A displacement tracker accumulates error over time. Start
        # counting at lift command, after an assumed registration.
        walk=rig.normal(0.,o.walk,(len(indices),2))
        walk[indices<start]=0.
        w[indices,:2]+=np.cumsum(walk,axis=0)
    drift=o.drift*DT*np.maximum(0,np.arange(count)-start)
    w[:,1]+=drift
    w[:,0]-=drift
    if o.polarity==-1:
        sensor["gain_a"]*=-1.
        sensor["gain_b"]*=-1.
    return Input(o,p|sensor,np.ascontiguousarray(w))


def run(body,d,trial,omit=False):
    trial.load()
    m,n=lift.base.frames(d)
    y,r=t.run(body,d,m+2*n,omit=d.moves[1] if omit else None,addon=ADDON)
    slide=trial.acquire(len(r))
    return y,r,slide
