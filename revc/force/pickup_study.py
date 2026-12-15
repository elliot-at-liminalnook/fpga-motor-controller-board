"""Compare lifting strategies, including dead ends, on a fresh set of contacts."""
import argparse

from ..baseline import save,tab
from . import EVIDENCE,OUT
from .opposed import COORDINATED
from .pickup import TRAIN,CHECK,PILOT,example,trials,tally,flat

# Compare like with like after varying the first part of the lift in the
# 32 development trials. Hold the smooth upward continuation fixed.
LIGHT=PILOT | COORDINATED | dict(reserve=1.15,explore=.002,offset=.004)
FAST=LIGHT | dict(explore=.003,reserve=1.17,predict=.005,offset=.003)
SETTINGS={
    "fixed":(4.,dict(style=0),{}),
    "strong":(7.,dict(style=0),{}),
    "prior":(1.,dict(style=1,prior=.28),{}),
    "average":(1.,{},dict(combined=1.)),
    "patch":(1.,{},{}),
    "plateau":(1.,dict(arm=2.),{}),
    "fast":(1.,FAST,{}),
    "fast_load":(1.,FAST|dict(arm=2.),{}),
}
EVALUATION=128


def package(name):
    n,c,t=SETTINGS[name]
    return dict(stage=LIGHT|c,preload=n,tactile=t,duration=1.25)


def development():
    base=PILOT|COORDINATED
    # Replay the initial designs on the original one-second clock.
    cfgs=[(7.,dict(style=0)),(4.,dict(style=0)),(1.25,dict(style=1,prior=.28)),
          (1.25,{}),(1.,dict(reserve=1.14,explore=.003)),(1.,LIGHT),
          (.85,dict(reserve=1.18,explore=.003,predict=.003)),
          (1.,dict(reserve=1.19,explore=.003,predict=.007)),
          (1.,FAST|dict(arm=2.)),(1.,dict(reserve=1.18,explore=.004,predict=.003))]
    for i,(n,c) in enumerate(cfgs):
        yield dict(variant=i,**tally(list(trials(32,TRAIN,dict(stage=base|c,preload=n)))))


def evaluate():
    for name in SETTINGS:
        data=list(trials(EVALUATION,CHECK,package(name)))
        for r in data: r["method"]=name
        row=dict(method=name,**tally(data))
        print(tab([row]).splitlines()[-1],flush=True)
        yield row,data


def main(record=False):
    OUT.mkdir(exist_ok=True,parents=True)
    conditions=[dict(case=j,**flat(example(j,CHECK))) for j in range(EVALUATION)]
    save(EVIDENCE/"pickup_design.csv",tab(list(development())),record)
    records=[]
    summary=[]
    for row,data in evaluate():
        (OUT/("pickup-"+row["method"]+".csv")).write_text(tab(data))
        summary.append(row)
        records.extend(data)
    (OUT/"pickup-conditions.csv").write_text(tab(conditions))
    (OUT/"pickup.csv").write_text(tab(records))
    compact=[{k:r[k] for k in ("method","case","placed","neat","thrifty","false_departure",
                     "clear_ms","arrive_ms","max_normal_N","minimum_N","multiple",
                     "max_slip_mm","air_mm","final_height_mm","travel_mm","clipped")} for r in records]
    save(EVIDENCE/"pickup_trials.csv",tab(compact),record)
    save(EVIDENCE/"pickup.csv",tab(summary),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(**vars(ap.parse_args()))
