"""Compare support transfer and local grip policies on identical pickups."""
from dataclasses import dataclass,field,replace
from functools import lru_cache

import numpy as np
from scipy.stats import qmc

from ..held import need
from .finger import FS,DT
from .pinch import ROUTINE,path,simulate
from .transfer import command,machine,metrics,first,MASS,MU,G,INITIAL,SEED,IDS,BASE_PAD
from .reference import rounded

TRAIN=319073
CHECK=1743480
PILOT=dict(arm=1.,style=2.,limit=7.5)
DEFAULT=dict(stage=PILOT,preload=1.25)
ROWS=256


@dataclass(frozen=True)
class Example:
    mass: float=MASS
    mus: tuple=(MU,MU)
    pads: tuple=field(default_factory=lambda:(BASE_PAD,BASE_PAD))
    pair: tuple=IDS
    seed: int=SEED
    sensor: dict=field(default_factory=dict)

    def capacity(self):
        # Best possible static contribution from each pad per newton
        # of normal force. Rotation is constrained in this experiment.
        def coeff(p):
            if p.get("kind",0.)!=2.: return 1.
            return 1.+p.get("share",.12)*(p.get("mismatch",1.)-1.)
        return [mu*coeff(p) for mu,p in zip(self.mus,self.pads,strict=True)]

    def minimum(self):
        return self.mass*G/sum(self.capacity())

    def margins(self):
        return [self.mass*G/(2.*x) for x in self.capacity()]

    def replace_pad(self,**fields):
        return replace(self,pads=tuple(p|fields for p in self.pads))


@lru_cache
def samples(seed):
    return qmc.Sobol(32,seed=seed,scramble=True).random_base2(8)


def example(j,seed=TRAIN):
    x=samples(seed)[j]
    # Independent pad and cable tolerances on a common surface.
    mass=.10+.23*x[0]
    mu=.28+.68*x[1]
    stiffness=2200.*4.**x[2]
    gamma=.78+.22*x[3]
    def pad(i):
        return BASE_PAD|dict(stiffness=stiffness*(.88+.24*x[i]),
             kinetic=min(1.,gamma*(.95+.1*x[i+1])),drag=.5+4.5*x[i+2],
             share=.09+.06*x[i+3],mismatch=.91+.18*x[i+4])
    pads=(pad(4),pad(9))
    pair=(int(64*x[14]),int(64*x[15]))
    a,b=(mu*(.94+.12*q) for q in x[16:18])
    sensor=dict(wait=1+int(x[18]*4),seed=seed+671*j,
            normal_scale=.985+.03*x[19],shear_scale=.985+.03*x[20],
            total_scale=.99+.02*x[21],normal_leak=.01*(2.*x[22]-1.),
            patch_leak=.002*(2.*x[23]-1.),preload=.0015*(2.*x[24]-1.),
            zero=.0015*(2.*x[25]-1.),scale=.97+.06*x[26],
            rate=.00003*(2.*x[27]-1.),zone_std=.0005+.001*x[28],
            whole_std=.002+.004*x[29],sigma=(3.+7.*x[30])*1.e-6)
    return Example(mass,(a,b),pads,pair,seed+293*(j//32),sensor)


@lru_cache(maxsize=384)
def assembly(i,seed):
    return machine(i,seed=seed)


def pickup(item,stage=PILOT,preload=1.25,duration=1.,refine=1,axes=None,
           tactile=None,motion=None,body=None,world=None):
    need(preload>0. and stage.get("arm"),"positive trial preload and controlled motion")
    u=command(duration,preload)
    if axes is None:
        axes=[assembly(index,item.seed)._replace(skin=pad)
              for index,pad in zip(item.pair,item.pads,strict=True)]
    if world:
        axes=[axis._replace(world=axis.world|world) for axis in axes]
    a,b=item.mus
    v=path(duration,**(dict(mu_a=a,mu_b=b)|(motion or {})))
    config=dict(mass=item.mass,translation=1.,refine=refine)|(body or {})
    return simulate(*axes,v,config,(u,u),routine=stage,tactile=item.sensor|(tactile or {}))


def elapsed(k,origin=INITIAL):
    return ((k+1)*DT-origin)*1.e3 if k is not None else None


def grade(item,g,routine=PILOT):
    a,b,q=g
    c=ROUTINE|routine
    basic=metrics(g,c["start"])
    j=first(q.stage>=2.)
    h=first(q.height>=.000005)
    done=first(q.height>=.018)
    settled=first(q.stage==4)
    slip=np.maximum(np.abs(q.slip_a),np.abs(q.slip_b))
    optimum=item.minimum()
    after=(None if h is None else
           max(np.max(abs(z[h:]-z[h])) for z in (q.slip_a,q.slip_b))*1.e3)
    high=max(max(a.peak),max(b.peak))
    command_peak=max(max(a.request),max(b.request))
    index=max(int(round(c["start"]*FS)),1)
    combined=.5*(a.actual[index:]+b.actual[index:])
    carried=(q.stage[-1]==4 and min(q.height[-round(FS*.035):])>=.018)
    # These thresholds compare designs, not object tolerance or safety.
    drive_ok=(not basic["switch_stop"] and not basic["over"] and basic["travel_ok"])
    placed=(carried and drive_ok and high<=8.)
    neat=(placed and max(slip)<=.0001)
    thrifty=neat and high<=1.8*optimum
    need(command_peak<=c["limit"]+1.e-10 and np.all(q.taken<=np.arange(len(q))*DT+1.e-12),
         "controller exceeded permissions or read a future signal")
    return rounded(dict(carried=int(carried),drive_ok=int(drive_ok),placed=int(placed),
             neat=int(neat),thrifty=int(thrifty),no_slide=int(neat and max(slip)<1.e-6),
             end=int(q.stage[-1]),detected_ms=elapsed(j,c["start"]),
             false_departure=int(j is not None and q.height[j]<.000005),
             clear_ms=elapsed(h,c["start"]),arrive_ms=elapsed(done,c["start"]),
             complete_ms=elapsed(settled,c["start"]),minimum_N=optimum,
             unbalanced_N=max(item.margins()),multiple=high/optimum,
             mean_N=np.mean(combined),peak_request=command_peak,air_mm=after,
             lost=int(q.lost[-1]),clipped=int(q.clipped[-1]),missing=int(q.missing[-1]),
             bound_a=q.bound_a[-1],bound_b=q.bound_b[-1],wanted=q.wanted[-1],
             **basic),8)


def flat(item):
    a,b=item.mus
    z=dict(mass_g=item.mass*1000.,mu_a=a,mu_b=b,
           unit_a=item.pair[0],unit_b=item.pair[1],seed=item.seed)
    for side,pad in zip("ab",item.pads,strict=True):
        z.update({side+"_"+k:v for k,v in pad.items()})
    z.update(item.sensor)
    return rounded(z,8)


def tally(rows):
    def values(field):
        return np.array([r[field] for r in rows])
    def count(field):
        return int(sum(values(field)))
    good=[r for r in rows if r["placed"]]
    neat=[r for r in rows if r["neat"]]
    def quant(group,key,p=.5):
        samples=[r[key] for r in group if r[key] is not None]
        return np.quantile(samples,p) if samples else None
    n=len(rows)
    return rounded(dict(n=n,**{k:count(k) for k in ("carried","drive_ok","placed","neat",
            "thrifty","no_slide","false_departure","clipped","missing","lost")},
            over=int(sum(values("max_normal_N")>8.)),
            abort=int(sum(values("end")==-1)),
            slide100=int(sum(values("max_slip_mm")>.1)),
            slide1=int(sum(values("max_slip_mm")>1.)),
            median_slide_mm=quant(rows,"max_slip_mm"),p90_slide_mm=quant(rows,"max_slip_mm",.9),
            worst_slide_mm=max(values("max_slip_mm")),mean_peak_N=np.mean(values("max_normal_N")),
            median_ratio=quant(good,"multiple"),p90_ratio=quant(good,"multiple",.9),
            median_N=quant(good,"max_normal_N"),p90_N=quant(good,"max_normal_N",.9),
            median_arrive_ms=quant(neat,"arrive_ms"),p90_arrive_ms=quant(neat,"arrive_ms",.9),
            median_copper=quant(good,"average_copper_W")),8)


def trials(n=32,seed=TRAIN,config=DEFAULT):
    for j in range(n):
        item=example(j,seed)
        yield dict(case=j,**grade(item,pickup(item,**config),config["stage"]))
