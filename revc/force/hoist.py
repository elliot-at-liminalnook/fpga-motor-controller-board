"""How often do the same two fingers meet all the pressure and lift tests?"""
import argparse
from dataclasses import replace
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,OUT
from .flight import rows
from .lift import Task,take_up
from .meeting import prepare,TOUCH
from .reference import rounded


SEED=3712246
MASSES=(.01,.03,.07,.23,.36)


def mass(i):
    return MASSES[i%len(MASSES)]


def setup(i,mode="careful",seed=SEED,adjust=None):
    t=Task(asymmetry=None,mass=mass(i),sign_b=-1. if i%2 else 1.)
    speed=3.
    delay=.33
    rule=TOUCH
    if mode in ("stroke","staged","smooth"):
        rule=rule|dict(common_stroke=1.)
    elif mode=="plain":
        rule={}
        speed,delay=6.,0.
    elif mode=="fast":
        speed,delay=6.,0.
    elif mode=="uncorrected":
        t=replace(t,calibrate=False)
    elif mode=="static":
        t=replace(t,reciprocal=1)
    elif mode=="one":
        t=replace(t,balance=False)
    else:
        need(mode=="careful","unknown lift policy")
    s=prepare(i,replace(t,delay=delay),seed,rule,speed)
    if mode=="staged": take_up(s)
    if mode=="smooth": take_up(s,prep=0.,span=.46)
    if adjust: adjust(s)
    s.meta["method"]=mode
    return s


def sets(data):
    seen={x["i"] for x in data}
    need(len(seen)*3==len(data),"one row for each step")
    def require_all(*fields):
        return len(seen-{x["i"] for x in data if not all(x[k] for k in fields)})
    for place in ("before","loaded","after"):
        cases=[x for x in data if x["place"]==place]
        need({x["i"] for x in cases}==seen,"all three moves scored per grasp")
        def col(k): return np.array([x[k] for x in cases if x[k] is not None])
        def q(k,p=95.):
            v=col(k)
            return np.percentile(v,p) if len(v) else None
        def count(*keys): return sum(int(all(x[k] for k in keys)) for x in cases)
        yield rounded(dict(name=cases[0]["method"],place=place,seed=cases[0]["seed"],
            n=len(cases),height=count("lift"),no_tail=count("clear"),space=count("space"),
            grounded=count("grounded"),lift_speed95=q("liftoff_mm_s"),
            slip_mm=q("launch_slide_mm",100.),advance=q("advance_mm_s",100.),
            before_min=q("before_min_gf",0.),seen_min=q("seen_min_gf",0.),
            entry=sum(col("first_gf")<=1.5),early=sum(col("premature")),denied=sum(col("denied")),
            step=count("step"),mean_both=count("both"),each=count("bilateral"),
            each_change=count("side_step"),each_hold=count("side_hold"),
            work=count("feasible"),mean_all=require_all("both","feasible","other_lift","touch_ok"),
            side_all=require_all("bilateral","feasible","other_lift","touch_ok"),
            total=require_all("bilateral","both","feasible","other_lift","touch_ok"),
            first_max_gf=q("first_gf",100.),movement_mm=q("travel_mm",100.),
            peak_max_N=q("peak_N",100.),center95_mm=q("slide_mm"),
            pressure95_gf=q("absolute_gf"),actual_side95_gf=q("worst_side_gf"),
            change95_gf=q("causal_error_gf"),side_change95_gf=q("worst_step_gf"),
            peak_lift_gf=q("hoist_error_gf"),minimum_mm=q("clearance_mm",0.),
            median_ms=q("settled_ms",50.),failed_settle=len(cases)-count("steady"),
            total_motor_J=q("energy_J",50.),tie_max_nJ=q("reciprocal_nJ",100.),
            vertical_max_nJ=q("vertical_nJ",100.),horizontal_max_nJ=q("cross_nJ",100.),
            motor_max_nJ=q("motor_nJ",100.)),8)


def run(mode,n,seed=SEED):
    data=[]
    for i in range(n):
        result=rows(setup(i,mode,seed))
        for r in result:
            r["touch_ok"]=not r["premature"]
            data.append(r)
    return data,list(sets(data))


def main(record):
    data=[]
    totals=[]
    for mode in ("staged","stroke","smooth","careful","fast","plain","one","uncorrected","static"):
        samples,evidence=run(mode,30)
        data+=samples
        totals+=evidence
        loaded=evidence[1]
        print(mode,*(loaded[k] for k in ("height","entry","early","denied","mean_both","each","work","mean_all","side_all","total")),
              *(round(loaded[k],4) for k in ("first_max_gf","actual_side95_gf","side_change95_gf")),flush=True)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"hoist_all.csv").write_text(tab(data))
    save(EVIDENCE/"hoist.csv",tab(totals),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
