"""Find out why pressure oscillates in a stationary, heavily loaded grip.

Reproduce the development set separately from any subsequent evaluation.
"""
import argparse

import numpy as np

from ..baseline import save,tab
from . import EVIDENCE
from .grip_panel import physical,change
from .power_check import stationary
from .reference import rounded
from .strength import SEED,aggregate,describe,designs,world,replay

TASKS=("strong4","strong10","strong20","large31")
ATTEMPTS=dict(
    calm=dict(follow_hz=0.,integrate=1000.,anchor=22000.,damping=110.),
    follow=dict(integrate=1000.,anchor=22000.,damping=110.),
    medium=dict(integrate=1400.,anchor=18000.,damping=94.),
    faster=dict(follow_hz=1.,integrate=1650.,anchor=24000.,damping=105.,push=1.7),
    stiff=dict(follow_hz=0.,integrate=2100.,anchor=30000.,damping=117.,push=1.8),
    pressure=dict(follow_hz=0.,integrate=2000.,anchor=17000.,damping=103.,push=2.35),
    slower=dict(follow_hz=4.,integrate=900.,anchor=18500.,damping=112.,push=1.9))
DEVICES=(23,8,5,10,16,4,6,3)


def changes(q,w):
    yield "original",q
    yield "no_dry",physical(q,per_load=0.,dry=0.,pre=0.,hard_share=0.)
    yield "no_drop",physical(q,sliding=1.,pre=0.,hard_share=0.)
    yield "less",physical(q,per_load=w["per_load"]*.5,dry=w["dry"]*.5)
    yield "no_map",change(q,cog=0.)
    yield "no_follower",change(q,follow_hz=0.)
    yield "low_integral",change(q,integrate=1100.)
    yield "high_integral",change(q,integrate=7300.)
    yield "damp",change(q,damping=140.)
    yield "low_anchor",change(q,anchor=5000.)
    yield "high_anchor",change(q,anchor=48000.)
    yield "high_proportional",change(q,push=3.)
    yield "low_proportional",change(q,push=0.)
    yield "quiet",physical(q,sigma_deg=0.,bits=20,noise_uV=0.)
    for name in ("calm","stiff","pressure"):
        yield name,change(q,**ATTEMPTS[name])


def oscillations():
    i=23
    for t in (t for t in designs() if t.name in ("strong10","large31")):
        q=t.design()
        for name,variant in changes(q,world(i,q,SEED)[1]):
            y,w=replay(i,variant)
            m=describe(i,y,w,variant)
            s=stationary(y,w,variant)
            limit=w["dry"]+w["per_load"]*t.force
            slope=-np.sqrt(2./np.e)*limit*(1.-w["sliding"])/w["stribeck"]
            yield rounded(dict(name=t.name,i=i,change=name,static_N=limit,
               slip_loss_N=limit*(1.-w["sliding"]),minimum_slope_Ns_m=slope,
               minimum_speed_mm_s=w["stribeck"]*1000./np.sqrt(2.),
               **{k:m[k] for k in ("high_error_gf","high_ripple_gf","high_lock_ms",
                  "up_error_gf","down_error_gf","return_error_gf","max_N","completed",
                  "trip","overload","accepted_force")},**s),8)


def screen():
    for name,gains in ATTEMPTS.items():
        for t in (t for t in designs() if t.name in TASKS):
            q=change(t.design(),**gains)
            data=[]
            for i in DEVICES:
                y,w=replay(i,q)
                data.append(dict(name=t.name,**describe(i,y,w,q)))
            yield dict(variant=name,**aggregate(data))
        print(name,flush=True)


def main(record=False):
    save(EVIDENCE/"strong_friction.csv",tab(list(oscillations())),record)
    save(EVIDENCE/"strong_gains.csv",tab(list(screen())),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
