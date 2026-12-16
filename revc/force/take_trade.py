"""Separate a longer motion from explicit permission for a stronger grip."""
import argparse
from dataclasses import replace
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE
from .take_weight import equip,Transfer,DRIFT,FS,OLD,LONG,smooth,plan,result
from .take_cases import conditions,FRESH
from .reference import rounded

CAREFUL=Transfer("cautious",.0025,.64,.52,.70)


def capacity(left,right,mu,force,load,kinetic=.85,share=.12):
    angles=np.array([left,right])
    ny=force*np.sin(angles)
    fy=force*mu*np.cos(angles)
    peak=ny+fy
    slide=ny+fy*kinetic
    # Lose the small early patches. Now either remaining surface
    # might start to slide. The other can still bear static traction.
    ready=ny+fy*(1.-share*(1.-kinetic))
    return dict(static_N=sum(peak)-load,remaining_N=sum(ready)-load,
                slipped_N=sum(slide)-load,one_slip_N=min(ready[0]+slide[1],ready[1]+slide[0])-load)


def permission(s,level):
    # This comparison ends at the loaded test. Do not transmit a
    # modified command or score any later release with this schedule.
    if level==4.:return s
    need(4.<level<=5.,"limited alternative pressure")
    first=s.plan.marks()[1]
    profile=smooth((1.+np.arange(len(s.path))-first)/(.075*FS),5)
    w=replace(s,commands=tuple(u.copy() for u in s.commands))
    for u in w.commands:u[:,0]+=(level-4.)*profile
    return w


def trial(i,k,mu,shape,seed=FRESH,levels=None,q=DRIFT):
    s,m,g=equip(i,k,q,seed,mu,shape)
    fitted=plan(m,q.meter.sigma)
    if levels is None:levels=[(4.,CAREFUL),(4.5,LONG),(4.5,fitted),(5.,fitted)]
    for force,law in levels:
        b=permission(s,force)
        obs=result(b,g,m,law,q,force)
        limits=capacity(s.block["tilt_a"],s.block["tilt_b"],mu,force,9.80665*s.block["mass"])
        p=obs|rounded(dict(level_N=force,**limits),8)
        print(i,force,p["method"],*(p[l] for l in ("carried","extra_ms","clearance_mm","slip_um","one_slip_N")),flush=True)
        yield p


def main(record):
    rows=[]
    for args in conditions():
        if args[2]==.50:
            rows+=list(trial(*args))
    save(EVIDENCE/"take_trade.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
