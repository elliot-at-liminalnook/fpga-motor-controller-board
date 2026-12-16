"""Compare coordinated approaches on both live arm drives and a moving tool."""
import argparse
from dataclasses import replace
from pathlib import Path
import numpy as np

from ..held import digest,data_hash,canonical,need
from ..baseline import save,tab
from . import mounted as m
from . import EVIDENCE,OUT,GF
from .stylus_panel import sample,FRESH
from .reference import rounded


def staged(gap=.20,park=132.,origin=173.,hold=36.,press=118.,c=None,**changes):
    if c is None:c=m.method(.006,180.,clear=-.00075,retract_speed=.035)
    return replace(m.move("coupled",c=c,gap=gap,begin=origin,hold=hold,press=press,**changes),
                   park=round(park*20))


def accepted(t,x,z):
    begin=t.segments[0][0]
    detected=begin<=x["touch"]<=x["arrived"]<begin+t.segments[1][0]
    return int(x["complete"] and detected and x["before_gf"]==0. and
         x["initial_gf"]<=1.50 and x["peak_gf"]<=1.75 and
         x["arm_off"]<0 and x["latch"]<0 and not max(z["warning"]))


def evaluate(tests,label,record):
    directory=OUT/label
    directory.mkdir(parents=True,exist_ok=True)
    rows=[]
    log=[]
    with m.p.fixture(m.install) as (wd,tool,info):
        meta=m.build(wd,info)|dict(suite=digest(Path(__file__)),cases=log)
        for i,(group,t) in enumerate(tests):
            data,z,receipt=m.packet(wd,tool,t)
            v=m.score(t,data,z)
            x=m.capture(data,z)
            a=t.segments[0][0]
            idx=max(0,v["touch"]-1)
            held=(z["target"]>0.)
            active_time=np.sum(held)*m.s.FRAME
            need(0.<active_time<=1.,"declared duration")
            row=rounded(dict(case=i,group=group,**v,
                    fault=t.fault,tool_limit=t.spec.trigger,
                    wall=t.head.wall,mass_mg=1000000*t.head.disk,
                    support_mg=1000000*t.head.outboard,arm_g=1000*t.spec.load,
                    max_i_pre=max(z["max_i"][:a]),
                    closest_mm=1000.*min(t.head.level-z["face"][:a]),
                    first_mm_s=1000.*z["face_w"][idx] if v["touch"]>=0 else None,
                    max_position_gf=max(abs(z["cell"][:a]))/GF,
                    peak_indicated_gf=max(z["indicated"])/GF,
                    attempted_gf=max(abs(z["target"][held]))/GF,
                    guard_issue=int(any(z["warning"])),accepted=accepted(t,v,z)))
            rows.append(row)
            log.append(dict(case=i,group=group,stimulus=data_hash(t.line().encode()),
                        result=receipt,signals={k:data_hash(x[k].tobytes()) for k in x}))
            np.savez_compressed(directory/f"{i}.npz",**x)
            print(i,group,*[row[k] for k in ("contact_mm","closest_mm","touch","arrived","peak_gf",
                "up_gf","down_gf","windows_gf","at_release_gf","arm_off","trip","latch","accepted")],flush=True)
    save(EVIDENCE/(label+".csv"),tab(rows),record)
    save(EVIDENCE/(label+".json"),canonical(meta),record)


def cases():
    for name,kw in (("plain",{}),("near",dict(gap=.1)),("far",dict(gap=2.)),
                    ("late",dict(ms=150))):
        yield name,m.move(name,**kw)
    for g in (.06,.1,.15,.2,.25,.30,.35):
        for n in (0.,132.):
            yield "tucked" if n else "extended",staged(g,n)
    for name,args in (
        ("outside",dict(gap=-.10)),
        ("narrow",dict(trigger=.05)),
        ("larger",dict(load=.1,model_load=.07)),
        ("known",dict(load=.1)),
        ("payload",dict(load=.2,model_load=.07)),
        ("clearance",dict(clearance=.12)),
        ("sag",dict(supply=22.)),
        ("strict",dict(steps=2)),
        ("stiff",dict(h=m.s.Head(wall=100000.,onset=0.))),
        ("hard",dict(h=m.s.Head(wall=100000.))),
        ("light",dict(h=m.s.Head(outboard=.00025))),
        ("heavy",dict(h=m.s.Head(outboard=.00175)))):
        yield name,staged(**args)
    for i in (1,2,7,13,19,31):
        yield "tool"+str(i),staged(h=sample(i,FRESH))
    for k in (1,2,3,4,5,6,7,8):
        yield "fault"+str(k),replace(staged(),first_fault=5710,fault=k)
    for name,k in (("expired","expired"),("weak","plus_one")):
        yield name,replace(staged(),kind=k,when=5710)


if __name__=="__main__":
    driver=argparse.ArgumentParser(description=__doc__)
    driver.add_argument("--record",action="store_true")
    evaluate(cases(),"mount_flight",driver.parse_args().record)
