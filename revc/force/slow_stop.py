"""Expire a plan during approach and follow the unpowered tool through 400 ms."""
from dataclasses import replace
from pathlib import Path
import argparse
from ..held import digest,need
from . import counterweight as c


def stop(ms,offset,**kw):
    # The arm cruises until 20 ms before its target. Vary expiry
    # relative to the *beginning* of that braking interval.
    t=c.variant(ms=ms,origin=ms+55,press=30,hold=20,park=kw.pop("park_at",2.),**kw)
    t=replace(t,park=(ms+12)*20)
    need(ms<=240 and ms+offset<ms+55 and round(offset*20)%10==0,"loss interval")
    return replace(t,kind="expired",when=round((ms+offset)*20))


def cases():
    for ms in (160,200,240):
        yield "deep",stop(ms,0,park_at=2.55)
    for dt in (0,2,4,6,8,10,12,-2,-4,-8,-12,14,16,18,20):
        for ms in (160,200,240):
            yield "timing",stop(ms,dt)
    for dt in (-1,1,3,5,7,9,11,13):
        yield "closer",stop(200,dt,gap=.06)
    for d in (1.4,2.8,4.2):
        for dt in (-2,2,6,10):
            yield "drag",stop(200,dt,gap=.06,d=d)
    for dt in (-2,2,6,10):
        for angle in (.08,.10,.12):
            yield "travel",stop(200,dt,gap=.06,clearance=angle)
    for ms in (160,200,240):
        yield "refine",stop(ms,2,steps=2)


def assess(t,data,z):
    r=c.standard(t,data,z)
    # Local travel or current can independently veto before the plan expires.
    deny=r["arm_off"]
    local=r["trip"]
    need(0<=deny<=t.when and 0<=local and abs(deny-local)<=2,
         f"missing denial propagation {deny} {local} at {t.when}")
    return r|dict(relative_ms=t.when/20.-t.spec.duration/20.,
                    completed=int(r["arm_off"]==t.when),
                    open_no_hit=int(r["max_gf"]==r["over_um"]==0.))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    c.evaluate(cases(),"slow_stop",parser.parse_args().record,score=assess,
               extra=lambda wd:dict(sequence=digest(Path(__file__))))
