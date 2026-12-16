"""Separate what a moving sensor measures from what touches the object."""
import argparse
from dataclasses import dataclass
from functools import lru_cache

import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,GF,OUT
from .adaptive import LOCAL
from .delicate import sequence,complete
from .finger import WORLD,run
from .inertial import pose,reference,weigh
from .observer import design,conditions
from .reference import rounded
from .unseen import spectrum

DEVELOP=6683418


@dataclass(frozen=True)
class Strategy:
    source: str="near"
    weigh: bool=True
    feed: bool=True
    sag: float=1.
    arm: float=0.
    balance: float=1.
    align: float=1.
    split: bool=False
    rear: bool=False
    scatter: float=.01
    delta_x: float=0.
    delta_y: float=0.
    placement: float=0.


def calibrate(w,device,s):
    """Infer two masses separately. Optional counterweight moves oppositely.

    A counterweight of mass m moving through -r*x adds m*r² inertia.
    Base acceleration contributes -m*r times the acceleration to the
    generalized load. Report what mass the design would have to add.
    """
    need(s.arm>=0. and 0.<s.balance<=1. and abs(s.align)<=2.,"strategy")
    rng=np.random.default_rng(device+37354)
    need(0.<=s.scatter<.2,"mass uncertainty")
    if s.rear: w["tip_mass"]=w["load_mass"]
    original=w["load_mass"]+w["face_mass"]
    pad=w["tip_mass"]+w["face_mass"]
    added=0.
    if s.arm:
        m=s.balance*original/s.arm
        r=s.arm*(1.+rng.uniform(-s.scatter,s.scatter))
        added=m*(1.+rng.uniform(-s.scatter,s.scatter))
        w["load_mass"]+=added*r*r
        w["opposed"]=added*r*(1.+r)
        w.update(counter_arm=r,counter_dx=s.delta_x,counter_dy=s.delta_y)
        if s.split:
            # Put part of the return mass on the sensing side.
            fraction=pad/original
            w["tip_mass"]+=fraction*added*r*r
            w["opposed_tip"]=w["opposed"]*fraction
            pad=w["tip_mass"]+w["face_mass"]-w["opposed_tip"]
    net=w["load_mass"]+w["face_mass"]-w.get("opposed",0.)
    if not s.source:
        return {},added
    # Load supported by the transmission is estimated by separately
    # weighing parts. Include an absolute residual on light balance.
    carried=net*(1.+rng.uniform(-.03,.03))+rng.uniform(-.0001,.0001)
    trimmed=weigh(device,pad,w["signal_uV"],w["range_N"],w.get("noise_uV",WORLD["noise_uV"]))[0]
    if s.source=="ideal": carried,trimmed=net,pad
    if not s.weigh: trimmed=0.
    if not s.feed: carried=0.
    return dict(trim_mass=trimmed*s.align,carry_mass=carried,
                sag=s.sag if carried else 0.),added


@lru_cache(maxsize=4)
def signal(n,task,device,selection,temperature,factor,offset,placement=0.):
    motion=pose(n,task,offset=offset,factor=factor)
    a,clip=reference(motion,device,selection or "near",temp=temperature,placement=placement)
    return motion,a,clip


def apply(w,u,i,seed,task,policy,temperature=4.,factor=1.,offset=0.,fault=None):
    device=seed+17*i+650921
    c,added=calibrate(w,device,policy)
    motion,x,clip=signal(len(u),task,device,policy.source,temperature,factor,offset,policy.placement)
    if fault:
        x=fault(x.copy())
    motion.apply(u,x if policy.source else np.zeros(len(u)))
    return c,added,clip if policy.source else False


def experiment(i,task,policy,seed=DEVELOP,load=4.,group="fixtures",
               opts=None,changes=None,factor=1.,offset=0.,temperature=4.,fault=None):
    q=design(load,"motion")
    gap,w,label=conditions(i,group,seed,q)
    LOCAL.physical(w)
    if changes: w.update(changes)
    u,moves,plan=sequence(q,gap)
    c,added,clip=apply(w,u,i,seed,task,policy,temperature,factor,offset,fault)
    law=q["law"]|c|(opts or {})
    z=spectrum(i,True,seed)
    y=run(u,w,law,z)
    meta=dict(i=i,task=task,seed=seed,load_N=load,material=label,
            distal_g=1000.*(w["tip_mass"]+w["face_mass"]),
            reflected_g=1000.*(w["load_mass"]+w["face_mass"]),added_g=1000.*added,
            supported_g=1000.*(w["load_mass"]+w["face_mass"]-w.get("opposed",0.)),
            trim_g=1000.*law.get("trim_mass",0.),carry_g=1000.*law.get("carry_mass",0.),
            clipped=int(clip))
    return y,meta,(moves,plan),(u,w,law,z)


def plateaus(moves):
    # All nine windows are identical to the separate adjustment checks.
    return np.array([[np.arange(k-900,k) for k in
            [m["at"]+j*m["count"] for j in range(3)]] for m in moves])


def result(i,task,name,s,**kwargs):
    y,row,(moves,plan),_=experiment(i,task,s,**kwargs)
    info=complete(y,plan,moves)
    z=plateaus(moves)
    actual=y.actual[z]/GF
    target=y.request[z]/GF
    averages=np.mean(actual,axis=2)
    request=np.mean(target,axis=2)
    metric=averages-request
    residual=np.abs(metric[:,1,None]-metric[:,[0,2]])
    tolerance=.25*(request[:,1]-request[:,0])
    steps=np.all(residual<=tolerance[:,None])
    typical=np.max(abs(actual-target),axis=(1,2))
    absolute=np.max(typical)
    sense=(y.estimated[z]-y.actual[z])/GF
    compensation=(y.dead_load[z]-.001*row["trim_g"]*y.acceleration[z])/GF
    read=np.max(abs(sense))
    ok=steps and absolute<=.25 and info["cycle_ok"] and not row["clipped"]
    return rounded(dict(name=name,**row,**info,first_err_gf=typical[0],strong_err_gf=typical[1],
       last_err_gf=typical[2],worst_gf=absolute,
       indicated_gf=np.max(abs(y.estimated[z]-y.request[z]))/GF,
       read_error_gf=read,base_error_gf=np.max(abs(compensation)),offset_mm=np.max(abs(y.sag_m))*1.e3,
       max_g=np.max(abs(y.apparent_accel))/(1.e3*GF),
       before_change_gf=np.max(residual[0]),strong_change_gf=np.max(residual[1]),
       after_change_gf=np.max(residual[2]),steps=int(steps),held=int(absolute<=.25),
       observed=int(ok),within=int(ok and info["space"])),8)


def summarize(rows):
    for name,task,load in dict.fromkeys((r["name"],r["task"],r["load_N"]) for r in rows):
        g=[r for r in rows if (r["name"],r["task"],r["load_N"])==(name,task,load)]
        pick=lambda k:np.array([r[k] for r in g])
        yield rounded(dict(name=name,task=task,seed=g[0]["seed"],load_N=load,n=len(g),
            **{k:sum(pick(k)) for k in ("contact","clear","cycle_ok","clipped","steps","held","observed","within")},
            mean_extra_g=np.mean(pick("added_g")),mean_tip_g=np.mean(pick("distal_g")),
            worst_j=int(g[np.argmax(pick("worst_gf"))]["i"]),
            **{k:fn(pick(key)) for key,k,fn in (
                ("first_gf","max_touch_gf",max),("worst_gf","median_gf",np.median),
                ("worst_gf","max_gf",max),("strong_err_gf","median_strong_gf",np.median),
                ("read_error_gf","median_read_gf",np.median),("base_error_gf","median_base_gf",np.median),
                ("base_error_gf","max_base_gf",max),("offset_mm","max_trim_mm",max))}),8)


LOCALIZED=Strategy()
REFERENCE=Strategy(feed=False)
POLICIES={"unchanged":Strategy(source=""),"reading":REFERENCE,"both":LOCALIZED,
          "ideal":Strategy(source="ideal"),"balanced":Strategy(arm=.5,balance=.95)}


def trials():
    for task in ("toward","away","turn","quick","shake"):
        for name,p in POLICIES.items():
            for i in range(12):
                yield result(i,task,name,p)
        print(task,flush=True)


def report(rows,title,record=False):
    rows=list(rows)
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/(title+".csv")).write_text(tab(rows))
    save(EVIDENCE/(title+".csv"),tab(list(summarize(rows))),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    report(trials(),"motion",p.parse_args().record)
