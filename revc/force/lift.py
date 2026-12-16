"""Lift an object with two complete actuators and adjust squeeze in flight."""
from dataclasses import dataclass,replace
import numpy as np

from ..held import need
from . import GF
from .finger import FS,INPUT,balance
from .opposed import COORDINATED
from .pinch import Finger,path,simulate,MOTION
from .reciprocal import along
from .transfer import BASE_PAD,smooth
from .traverse import Pull,article
from .weights import exposure

NEW=400398


@dataclass(frozen=True)
class Task:
    mass: float=.23
    goal: float=4.
    lift: float=.02
    time: float=.24
    friction: float=.55
    opening: float|None=None   # override half clearance in mm
    asymmetry: float|None=0.   # centre error in mm, None uses independent gaps
    stiffness: float|None=None # override contact stiffness in N/m
    arm: float=2.6
    reciprocal: int=2
    turn: float=0.
    limit: float=8.
    balance: bool=True
    calibrate: bool=True
    fixed: bool=False
    sign_b: float=1.
    refine: int=1
    delay: float=0.            # extra time for initial approach


def allocate(i,spec,seed,second):
    p=Pull(ratio=0.,corner=spec.arm,tilt=spec.turn,active=spec.calibrate)
    row,legs,(u,w,c,z)=article(i,spec.goal,p,seed=seed+int(second)*817342,
                              refine=spec.refine)
    moves,plan=legs
    k=list(INPUT).index
    m=moves[1]["at"]
    e=m+2*moves[1]["count"]
    up=round((spec.time+.08)*FS)
    down=round((spec.time+.18)*FS)
    def repeat(index,n):
        return np.repeat(u[index:index+1],n,axis=0)
    delay=round(spec.delay*FS)
    v=np.vstack((repeat(0,delay),u[:m],repeat(m-1,up),u[m:e],repeat(e-1,down),u[e:]))
    newplan=replace(plan,before=plan.before+delay/FS,during=plan.during+(up+down)/FS)
    for step in moves: step["at"]+=delay
    moves[1]["at"]+=up
    moves[2]["at"]+=up+down
    v[:,k("temperature")],v[:,k("thermometer")]=exposure(len(v),row["device"])
    v[:,k("side_read")]=0.
    need(len(v)==newplan.marks()[-1],"lift duration")
    w.update({"along"+str(j):v for j,v in enumerate(along(row["shape"]))})
    if spec.stiffness is not None:
        w["pad"]=1./spec.stiffness
    return Finger(w,c,BASE_PAD.copy(),z),v,moves,newplan,row


def lift_path(plan,moves,spec):
    # End of each interval. Reach height 285 ms before the step.
    # Allow 125 ms from return to the floor until the grip decreases.
    t=(np.arange(plan.marks()[-1])+1)/FS
    m=moves[1]
    start=plan.marks()[1]/FS+.095
    end=(m["at"]+2*m["count"])/FS+.055
    def blend(t):
        x=np.clip(t/spec.time,0.,1.)
        return x**3*(10.+x*(-15.+6.*x))
    return spec.lift*(blend(t-start)-blend(t-end))


@dataclass
class Scene:
    devices: tuple
    commands: tuple
    path: np.ndarray
    block: dict
    rule: dict
    sensors: dict
    plan: object
    moves: list
    meta: dict

    def run(self,end=None,omit=None):
        commands=self.commands
        if omit is not None:
            a,n=omit["at"],omit["count"]
            end=a+2*n
            commands=tuple(u[:end].copy() for u in commands)
            for u in commands:
                u[a:a+n,0]=u[a-1,0]
        return simulate(*self.devices,self.path[:end],self.block,
            tuple(u[:end] for u in commands),self.rule,self.sensors)


def create(i,spec=Task(),seed=NEW,adjust=None):
    a,l,moves,plan,A=allocate(i,spec,seed,False)
    b,r,other,alt,B=allocate(i,spec,seed,True)
    need(moves==other and alt==plan,"paired schedule")
    k=list(INPUT).index("surface")
    if spec.opening is not None: l[:,k]=r[:,k]=spec.opening*.001
    if spec.asymmetry is not None:
        average=.5*(l[0,k]+r[0,k])
        off=spec.asymmetry*.001
        l[:,k]=average+off
        r[:,k]=average-off
    need(min(l[0,k],r[0,k])>=0.,"initial overlap")
    lift=lift_path(plan,moves,spec)
    motion=path(len(l)/FS,lift=lift,mu_a=spec.friction,mu_b=spec.friction)
    rng=np.random.default_rng(seed+98*i+76509)
    reading=dict(seed=A["device"]+B["device"],bind=spec.reciprocal,orient_b=spec.sign_b,
                 total_scale=rng.uniform(.99,1.01))
    ctrl=(COORDINATED if spec.balance else {})|dict(limit=spec.limit)
    meta=dict(i=i,seed=seed,load_N=spec.goal,left_gap_mm=l[0,k]*1000.,
             right_gap_mm=r[0,k]*1000.,material=1./a.world["pad"],
             left_cell=A["device"],right_cell=B["device"],
             moving=int(not spec.fixed),mass=spec.mass,
             base_mu=spec.friction,refine=spec.refine,mode=spec.reciprocal,
             feed=int(spec.calibrate),coordinate=int(spec.balance))
    scene=Scene((a,b),(l,r),motion,dict(mass=spec.mass,translation=float(not spec.fixed),
        refine=spec.refine),ctrl,reading,plan,moves,meta)
    if adjust: adjust(scene)
    return scene


def take_up(scene,prep=.14,span=.32,step=.00072,down=.32):
    """Change only the commanded hand trajectory. Start times stay fixed."""
    phase=scene.moves[1]
    a=scene.plan.marks()[1]/FS+.095
    b=(phase["at"]+2*phase["count"])/FS+.055
    need(0.<=prep and span>0. and 0.<down and 0.<step<.02
         and a+prep+span<=phase["at"]/FS-.045+1.e-10
         and b+down<=scene.plan.marks()[2]/FS,"motion exceeds window")
    t=(1.+np.arange(len(scene.path)))/FS
    up=(step*smooth((t-a)/prep,5)+(.02-step)*smooth((t-a-prep)/span,5)
        if prep else .02*smooth((t-a)/span,5))
    scene.path[:,list(MOTION).index("lift")]=up-.02*smooth((t-b)/down,5)


def quick(g,d):
    a,b,z=g
    m=d.moves[1]
    k=m["at"]
    u=slice(k-900,k)
    n=m["count"]
    top=d.plan.marks()[1]
    high=d.plan.marks()[2]
    pre=slice(None,d.moves[0]["at"])
    force=.5*(a.actual+b.actual)
    end=d.plan.marks()[4]
    def maxabs(x): return np.max(abs(x))
    def mean(x): return np.mean(x[u])
    return dict(entry=max(max(a.peak[pre]),max(b.peak[pre]))/GF,
        release=max(max(a.peak[-1000:]),max(b.peak[-1000:]))/GF,
        sweep=max(maxabs(a.x),maxabs(b.x))*1000.,
        error=(mean(force)-d.plan.high)/GF,
        step=(np.mean(force[k+n-900:k+n])-mean(force))/GF,
        peak_error=maxabs(force[u]-d.plan.high)/GF,
        a=maxabs(a.actual[u]-d.plan.high)/GF,b=maxabs(b.actual[u]-d.plan.high)/GF,
        last=(np.mean(force[end-900:end])-GF)/GF,
        peak=max(max(a.peak),max(b.peak)),height=mean(z.height)*1000.,
        drop=(mean(z.lift)-mean(z.height))*1000.,shear=mean(z.shear_a),
        drift=maxabs(z.center[:end])*1000.,side=maxabs(z.split_N)/GF,
        bend=maxabs(z.bend_a)*1.e6,
        extra=maxabs(z.orthogonal_J)*1.e6,
        work=maxabs(z.bend_J)*1.e6,
        balance=maxabs(z.balance_J)*1.e9,tie=maxabs(z.reciprocity_J)*1.e9,
        horizontal=maxabs(z.cross_J)*1.e9,
        motor=max(maxabs(balance(a)),maxabs(balance(b)))*1.e9)
