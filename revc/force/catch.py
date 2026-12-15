"""Transfer the load while the table can catch it, then challenge the grip.

All force signals on which the controller acts come through simulated
instrumentation. Independent truth is used after the run for scoring.
"""
import argparse

import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,OUT
from .challenges import scenario
from .pickup import example,tally
from .pickup_study import LIGHT
from .reference import rounded
from .transfer import FS,DT,G,first

PROBE=LIGHT|dict(arm=4.,style=0.,test=1.,freeze=.005,reserve=1.22,slack=.012)
BASIC=PROBE|dict(rescue=1.)
REFLEX=BASIC|dict(catch_rise=1600.,min_time=.001,catch_gain=1.18,
                 learn=.024,refit=.005,sprint=.22,sprint_time=.032)
SHOCK=.8
SEED=496531
COUNT=128


def ratios(item,factor,ceiling):
    # Optimistic bound with no rotation, both pads at the maximum
    # allowed actual load and both rubbing downward. If even the static
    # bound fails, grip cannot sustain the weight in the trial.
    mass=item.mass
    coefficients=item.capacity()
    kinetic=sum(x*p["kinetic"] for x,p in zip(coefficients,item.pads,strict=True))
    return dict(need_static_N=mass*G/(factor*sum(coefficients)),
                need_sliding_N=mass*G/(factor*kinetic),
                max_rest=ceiling*factor*sum(coefficients)/(mass*G),
                max_sliding=ceiling*factor*kinetic/(mass*G))


def score(item,policy,test="matched",at=SHOCK,**kwargs):
    g,m=scenario(item,test,policy,at=at,**kwargs)
    a,b,o=g
    k=round(at*FS)
    need(len(o)>k+700,"short observation")
    i=first(o.alarm)
    perturb=(test=="slick")
    fraction=.55 if perturb else 1.
    bound=ratios(item,fraction,8.)
    # Preserve failures to take off and early false alarms. Conditional
    # recovery statistics use only trials that reached a 15 mm carry.
    loaded=o.height[k-1]>=.015 and o.stage[k-1]==4
    moved=(o.height[k-1]-min(o.height[k:]))*1.e3
    caught=loaded and min(o.height[k:])>.001
    valid=(caught and m["drive_ok"] and m["max_normal_N"]<=8.)
    early=(i is not None and i<k)
    tail=np.ptp(o.height[-round(.05*FS):])*1.e3
    change=max(a.request[-1],b.request[-1])-max(a.request[k-1],b.request[k-1])
    p=first(o.stage==3)
    first_rise=first(o.active_speed>0.)
    slides=max(np.max(abs(x[k:]-x[k-1])) for x in (o.slip_a,o.slip_b))
    row=rounded(dict(test=test,**m,
            supported=int(loaded),caught=int(caught),valid_catch=int(valid),
            recovered=int(valid and o.height[-1]>=.018 and tail<.1),
            final_range_mm=tail,still=int(caught and tail<.1),
            kg=item.mass,**bound,
            test_count=int(o.trial_count[-1]),diagnosis=int(o.duplicate[-1]),
            prior_alarm=int(early),any_alarm=int(i is not None),actions=int(o.corrections[-1]),
            action_after_ms=(i-k)*DT*1.e3 if perturb and i is not None and i>=k else None,
            earlier_rise=int(first_rise is not None and first_rise<k),
            extra_budget_ms=np.count_nonzero(o.active_speed)*DT*1.e3,
            weighted_N=o.weighed[k-1],
            before_N=max(a.request[k-1],b.request[k-1]),
            add_N=change,fall_mm=moved if loaded else None,after_slide_mm=slides*1.e3,
            settled_height_mm=np.mean(o.height[-round(.02*FS):])*1.e3,
            pressure_over=int(m["max_normal_N"]>8.),
            shift_time_ms=(p*DT-.18)*1.e3 if p else None,
            worst_phase_A=max(max(a.max_amp),max(b.max_amp)),
            closing_mm_s=max(max(a.v),max(b.v))*1.e3),8)
    return row


def report(name,records):
    s=tally(records)
    def n(field):
        return sum(r[field] for r in records)
    def q(k,quantile=.5):
        xs=[r[k] for r in records if r[k] is not None]
        return np.quantile(xs,quantile) if xs else None
    more=dict(in_hand=n("supported"),caught=n("caught"),valid=n("valid_catch"),
            early=n("prior_alarm"),triggered=n("any_alarm"),duplicates=n("diagnosis"),
            impossible=sum(r["max_rest"]<1. for r in records),
            sliding_limit=sum(r["max_sliding"]<1. for r in records),
            fall=q("fall_mm"),fall90=q("fall_mm",.9),slide=q("after_slide_mm"),
            delay=q("action_after_ms"),latency90=q("action_after_ms",.9),
            max_peak=max(r["max_normal_N"] for r in records),
            max_A=max(r["max_phase_A"] for r in records))
    return rounded(dict(method=name,test=records[0]["test"],**more,**s),8)


def population(label,policy,condition="matched",seed=SEED,size=COUNT,**kwargs):
    rows=[]
    for i in range(size):
        data=score(example(i,seed),policy,condition,**kwargs)
        rows.append(dict(method=label,case=i,**data))
    result=report(label,rows)
    print(label,condition,*(result[k] for k in ("carried","neat","thrifty","false_departure",
           "in_hand","caught","valid","early","over","impossible","fall","fall90")),flush=True)
    return result,rows


def settings():
    yield "patch",LIGHT,"matched"
    yield "proof",REFLEX,"matched"
    yield "patch",LIGHT,"slick"
    yield "none",PROBE,"slick"
    yield "first",BASIC,"slick"
    yield "limited",REFLEX|dict(sprint=0.),"slick"
    yield "catch",REFLEX,"slick"


def main(record=False):
    OUT.mkdir(exist_ok=True,parents=True)
    rows=[]
    details=[]
    for name,rule,test in settings():
        stat,trials=population(name,rule,test)
        rows.append(stat)
        details.extend(trials)
        (OUT/("reaction-"+name+"-"+test+".csv")).write_text(tab(trials))
    (OUT/"reaction.csv").write_text(tab(details))
    save(EVIDENCE/"reaction.csv",tab(rows),record)
    compact=[{k:r[k] for k in ("method","case","test","kg","supported","caught","placed",
             "prior_alarm","false_departure","action_after_ms","need_static_N",
             "need_sliding_N","before_N","add_N","max_normal_N","fall_mm","after_slide_mm",
             "final_height_mm","travel_mm")} for r in details if r["test"]=="slick" and
             r["method"] in ("none","catch")]
    save(EVIDENCE/"reaction_trials.csv",tab(compact),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(**vars(ap.parse_args()))
