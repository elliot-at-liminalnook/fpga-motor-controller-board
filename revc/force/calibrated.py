"""Replace the clean contact measurement with the installed weighing model."""
import argparse
from dataclasses import dataclass

import numpy as np

from . import GF
from .adaptive import LOCAL
from .observer import conditions,design
from .delicate import sequence,totals
from .motion import apply,plateaus
from .carry_test import config,pairs,report
from .mirror import DRIVE
from .finger import run,INPUT
from .stand import BUDGET,Spec
from .weights import fits,installed,exposure,tare,WARM,Environment
from .unseen import spectrum


SCREEN=2071841


@dataclass(frozen=True)
class Readout:
    cell: str|Spec="lever"
    law: str="history"
    zero: bool=True
    environment: Environment=WARM
    hidden: float=0.


def device_id(seed,i):
    return seed+6000003+37*i


def fit(u,w,id,s):
    spec=s.cell if isinstance(s.cell,Spec) else BUDGET[s.cell]
    if s.law=="nominal":
        w.update(spec.nominal)
        return {}
    w.update(installed(spec,id,s.environment)|dict(seed=w["seed"]))
    t,x=exposure(len(u),id,s.environment)
    u[:,list(INPUT).index("temperature")]=t
    u[:,list(INPUT).index("thermometer")]=x
    law=fits(spec,id)[s.law]
    if s.zero: law=tare(w,law,t[0],x[0],s.hidden)
    return law


def configure(i,f,s=None,seed=SCREEN,group="fixtures",moving=False,base=DRIVE,
              tweak=None,steps=(.25,1.,.25),hold=.2):
    q=design(f,"motion")
    gap,w,label=conditions(i,group,seed,q)
    LOCAL.physical(w)
    u,moves,plan=sequence(q,gap,steps=steps,hold=hold)
    law=q["law"].copy()
    meta=dict(i=i,seed=seed,load_N=f,material=label,task="quick" if moving else "still",
              device=device_id(seed,i))
    if s: law.update(fit(u,w,meta["device"],s))
    if moving:
        a=config(i,seed,base)
        w.update(a.pop("changes"))
        law.update(a.pop("opts"))
        correction,added,clipped=apply(w,u,i,**a)
        meta.update(added_g=added*1000.,clipped=int(clipped))
        law.update(correction)
    else: meta.update(added_g=0.,clipped=0)
    if tweak: tweak(w,law,u,moves,plan)
    z=spectrum(i,True,seed)
    return meta,(moves,plan),(u,w,law,z)


def diagnosis(y,moves):
    beats=plateaus(moves)
    def mean(key): return np.mean(y[key][beats],axis=2)/GF
    contact=mean("actual")
    fit=mean("corrected")
    command=mean("request")
    error=fit-contact
    servo=contact-command
    return dict(bridge_bias_gf=np.max(abs(error)),initial_bias_gf=error[0,0],
        grip_bias_gf=error[1,0],late_bias_gf=error[2,0],servo_mean_gf=np.max(abs(servo)),
        max_instrument_gf=np.max(abs(y.bridge))/GF,
        max_history_gf=np.max(abs(y.memory_N+y.creep_N))/GF,
        max_thermal_gf=np.max(abs(y.thermal_N))/GF,
        servo_rms_gf=np.mean(servo**2)**.5,
        bias_rms_gf=np.mean(error**2)**.5)


def recheck(name,i,f,s,**options):
    meta,legs,model=configure(i,f,s,**options)
    y=run(*model)
    row=meta|diagnosis(y,legs[0])|dict(name=name)
    return y,list(pairs(y,row,legs,model))


def compare(load):
    baseline=Readout()
    yield "clean",None
    if load<6.: yield "small",Readout("small")
    yield "attenuate",Readout("lever","nominal")
    yield "untared",Readout("lever","span",False)
    yield "span",Readout("lever","span")
    yield "thermal",Readout("lever","thermal")
    yield "memory",baseline
    yield "economy",Readout("large")
    yield "reference",Readout("long")
    yield "precision",Readout("mini")
    yield "compact",Readout("tiny")


def screen(n=24,seed=SCREEN):
    for f in (4.,10.5):
        for name,s in compare(f):
            tag=name+str(int(f))
            data=[row for i in range(n) for row in recheck(tag,i,f,s,seed=seed)[1]]
            summary=list(totals(data))
            print(tag,*(r["both"] for r in summary),summary[0]["adjustments"],
                summary[0]["all_force"],summary[0]["complete"],
                round(float(np.percentile([r["bridge_bias_gf"] for r in data[::3]],95)),3),
                flush=True)
            yield data,summary


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    report("trim_installed",screen(),p.parse_args().record)
