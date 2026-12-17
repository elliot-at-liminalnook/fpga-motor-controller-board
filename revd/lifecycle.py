"""One build, a single guided correction and same-serial service, in simulation."""
from __future__ import annotations
from dataclasses import dataclass,replace
from functools import lru_cache
import numpy as np
from . import assembly as A,coach,diagnosis as D,study as T,coupled as C,profile as M

# Retain defective parts across reassembly unless replaced during the original
# inferred correction. A pad remains the same casting, the bracket gets refit.
FIXED=('wrong','weak','shorted','bridge','pad','stuck_side')
CONDITIONS=('initial','guided','service','worn','stale','clean')


@dataclass(frozen=True)
class Recipe:
    label:str
    layout:A.Layout
    control:C.Control=C.Control()
    state:str='guided'
    procedure:str='physics'
    world:A.World=A.World()
    series:float=.49


@dataclass
class Stage:
    b:A.shop.Batch
    z:dict
    m:dict
    f:dict
    w:A.World
    flags:dict
    scale:np.ndarray
    action:np.ndarray
    retest:np.ndarray
    seconds:np.ndarray


def service(base,s,procedure,w):
    b=replace(base.b,episode=base.b.episode+2)
    fresh=A.variables(b,w)
    z=base.z.copy()
    for k in A.FRESH: z[k]=fresh[k]
    # Retain latent part defects and the existing shop and station. Only
    # reroll mistakes that installing the assembly can plausibly change.
    f=A.issues(fresh,s,w)
    for k in FIXED: f[k]=base.f[k]
    m,f=A.realize(z,s,w,f)
    d,x=coach.evaluate(b,z,m,f,s,w,procedure)
    return Stage(b,z,m,f,w,x,d.scale,d.action,d.action,d.seconds)


@lru_cache(maxsize=8)
def stages(seed,s,procedure='physics',w=A.World(),robots=10,width=24,first=0):
    T.require(procedure in ('physics','check','prior','same','reroute','depth'),'unknown recipe')
    b=A.shop.Batch(seed,robots,width,start=first)
    r,old,new=coach.run(b,s,w,procedure)
    # Retest duration is reported separately in the station study. For
    # initial timing recompute the original decision without changing draws.
    initial=coach.evaluate(b,*old,s,w,procedure)[0]
    first=Stage(b,*old,w,r['initial'],r['first_scale'],r['action'],r['action'],initial.seconds)
    final=Stage(b,*new,w,r['final'],r['scale'],r['action'],r['retest'],r['seconds'])
    after=service(final,s,procedure,w)
    worn=service(final,s,procedure,replace(w,wear=1.))
    m,f=A.construct(old[0],s,w,force=())
    clean,flags=coach.evaluate(b,old[0],m,f,s,w,procedure)
    perfect=Stage(b,old[0],m,f,w,flags,clean.scale,clean.action,clean.action,clean.seconds)
    return dict(initial=first,guided=final,service=after,worn=worn,stale=worn,clean=perfect)


def describe(stage,i):
    return dict(ready=int(stage.flags['ready'][i]),good=int(stage.flags['good'][i]),
                unsafe=int(stage.flags['unsafe'][i]),miss=int(stage.flags['miss'][i]),
                usable=int(stage.flags['usable'][i]),action=int(stage.action[i]),
                after=int(stage.retest[i]),station_s=round(float(stage.seconds[i]),3),
                faults=[k for k,v in stage.f.items() if v[i]],
                checks=[k for k in A.CHECKS if not stage.m[k][i]])


def installed(seed,i,recipe):
    cfg=recipe
    s,c=cfg.layout,cfg.control
    sequence=stages(seed,s,cfg.procedure,cfg.world)
    stage=sequence[cfg.state]
    info=describe(stage,i)
    # Independent truth decides scoring eligibility. Simulate no normal
    # powered motion on an unusable assembly, even on a false positive.
    if not info['good']: return None,info|dict(refusal='station')
    case=M.J.sample(seed,i)
    def axis(t):
        device=C.instrument(case,s,t.w,t.z,t.m,i,c)
        return device.modify(world=dict(feed=cfg.series))
    q=axis(stage)
    base=sequence['guided'] if cfg.state=='stale' else stage
    if not base.flags['good'][i]: return None,info|dict(refusal='no_original_fit')
    p,r=C.calibrate(q if base is stage else axis(base),s,c,scale=float(base.scale[i]))
    info.update(scale=round(float(r.scale),7),tuning_s=r.seconds,tune_trip=int(r.trip),
                fallback=r.fallback,tune_mm=round(r.travel_mm,5),tune_N=round(r.peak_N,5))
    if r.trip or r.travel_mm>8. or r.peak_N>7.5:
        return None,info|dict(refusal='veto')
    if base is not stage:
        # Counterfactual. Even with a new independent acceptance screen,
        # transfer the stale servo constants onto the new worn mechanism.
        p=M.B.wrap(q.modify(law=p.law))
    return p,info


def hardware(seed,i,recipe):
    # Historical controls use exactly the archived implementations.
    if isinstance(recipe,Recipe): return installed(seed,i,recipe)
    case=M.J.sample(seed,i)
    if recipe=='reference':return M.B.wrap(M.I.lab.reference(case)),{}
    T.require(recipe=='C','comparison')
    try:
        p,x=M.S.own(case)
    except (RuntimeError,ValueError) as e:
        if str(e)!='commissioning trip':raise
        return None,dict(refusal='historical_veto',tune_trip=1)
    return p.modify(law=dict(hold_delay=.8)),dict(scale=x['gain'],fallback=x['bk_fallback'])
