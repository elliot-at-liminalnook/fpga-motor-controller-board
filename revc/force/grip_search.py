"""Improve the 8:1 controller on one fixed force history.

This exploratory search can reject a good design early. A fixed small
set includes known bad grips. The search never sees the later panel,
and a good score does not grant credit on any hold or stroke test.
"""
import argparse
import csv

import numpy as np
from scipy.stats import qmc

from ..baseline import tab,save
from ..held import need,Mismatch
from . import EVIDENCE,OUT,GF
from .grip_drive import gear,MATCH
from .transition import DEVELOP,cycle,measure
from .reference import rounded


INITIAL=dict(plan_light=1.2,plan_pause=.004,plan_drag=1.,plan_hz=220.)
LIMITS=dict(plan_light=(.6,1.7),plan=(.92,1.05),plan_hz=(100.,410.),
        plan_drag=(.72,1.),plan_fit=(9.,68.),plan_span=(26.,93.),
        plan_surface=(.00085,.0017),plan_lag=(.0002,.00096),plan_release=(.66,1.1),
        damping=(58.,108.),anchor=(12000.,25500.),integrate=(1550.,3450.),
        push=(.4,1.7),boost=(4.8,10.),boost_error=(.002,.005),
        follow_hz=(6.,20.),follow_speed=(.0007,.0021),
        bandwidth=(146.,261.),portion=(.07,.96))
BOUNDS=np.array(list(LIMITS.values()))
SET=(0,53,45,6,2,13,17,4,43,1,8,7,10,26,24,9)
DIMS=len(LIMITS)
RECORD=EVIDENCE/"grip_search.csv"


def encode(law):
    return (np.array([law[k] for k in LIMITS])-BOUNDS[:,0])/np.ptp(BOUNDS,axis=1)


def decode(x):
    q=gear(8)
    values=rounded(dict(zip(LIMITS,BOUNDS[:,0]+np.ptp(BOUNDS,axis=1)*x,strict=True)),10)
    return q|dict(law=q["law"]|INITIAL|values)


def candidate():
    with RECORD.open() as f:
        row=list(csv.DictReader(f))[-1]
    need(int(row["stage"])==3 and int(row["tested"])==len(SET),"repeat grip search")
    return {k:float(row[k]) for k in LIMITS}|dict(plan_pause=INITIAL["plan_pause"])


def grade(y):
    m=measure(y,MATCH)
    a,b,c,d,e,n=MATCH.marks()
    # A useful result has to combine contact, a smooth ramp, a genuine
    # hold and the return to small force. Travel remains an independent
    # screen because this search uses fixed mechanics.
    if (m["trip"] or m["overload"] or m["travel_mm"]>10. or
         not m["contact"] or not m["clear"] or not m["entry_ok"]):
        return 1.e4
    worst=max(m["up_error_gf"],m["down_error_gf"])
    smooth=m["up_rms_gf"]+m["down_rms_gf"]
    load=m["high_error_gf"]
    late=m["return_error_gf"]
    near=max(abs(y.actual[d+1200:e]-MATCH.low))/GF
    strong=max(abs(y.actual[b+800:c]-MATCH.high))/GF
    return (worst/5.+smooth/4.+load/.25+3.*max(load/.25-1.,0.)
            +late/.25+near/.6+min(3.,strong/.5)+m["return_lock_ms"]/150.
            +max(0.,.6-m["bottom_gf"])*8.+max(0.,m["max_N"]-4.03)*60.)


def evaluate(x,indices):
    q=decode(x)
    values=[]
    for i in indices:
        try: a=grade(cycle(i,seed=DEVELOP,**q))
        except Mismatch as err:
            if "shorter integration" not in str(err): raise
            a=1.e5
        values.append(a)
        if a>=50.: break
    return .6*max(values)+.4*np.mean(values),len(values)


def train():
    first=encode(gear(8)["law"]|INITIAL)
    initial=qmc.Sobol(DIMS,scramble=True,seed=405002).random_base2(7)
    rng=np.random.default_rng(986178)
    trials=[first,*initial]
    total=0
    history=[]
    for stage,(count,sigma) in enumerate(((6,.13),(8,.065),(12,.035),(16,0.))):
        ratings=[]
        for index,x in enumerate(trials):
            loss,n=evaluate(x,SET[:count])
            total+=n
            ratings.append((loss,index,x))
            history.append(dict(stage=stage,id=index,tested=n,loss=float(loss),
                       **{k:decode(x)["law"][k] for k in LIMITS}))
            if index%32==31:
                print("stage",stage,"candidate",index+1,"runs",total,flush=True)
        ratings.sort(key=lambda row:row[:2])
        best=ratings[0][2]
        need(ratings[0][0]<25.,"no viable grip law")
        summary=dict(stage=stage,count=len(trials),tested=count,
                     stopped_early=sum(r["tested"]<count for r in history if r["stage"]==stage),
                     runs_to_date=total,winner=ratings[0][1],loss=round(float(ratings[0][0]),7),
                     **{k:decode(best)["law"][k] for k in LIMITS})
        print(summary,flush=True)
        yield summary
        if not sigma: break
        centres=[row[2] for row in ratings[:6]]
        trials=[*centres,*(np.clip(x+rng.normal(0.,sigma,DIMS),0.,1.)
                           for x in centres for _ in range(5 if stage==0 else 3))]
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"grip_search_all.csv").write_text(tab(history))


def main(record=False):
    rows=list(train())
    save(RECORD,tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
