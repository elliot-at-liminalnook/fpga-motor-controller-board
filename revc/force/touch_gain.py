"""Slow the build-up of stored force after first contact and keep the approach speed."""
import argparse
from dataclasses import replace

from ..baseline import save,tab
from . import EVIDENCE
from .offset import CAP,CAP_GUIDE,SEED,test
from .ring_test import NEXT,options,mixture,screen

FRESH=6824952
RULE=replace(CAP,integral_gain=4.)
LOADED=replace(CAP_GUIDE,integral_gain=4.)


def panel(record):
    # The old samples isolated the mechanism. Draw a new set only
    # after picking the lower gain. Keep hardware and request paired.
    cases=[]
    out=[]
    for seed,indices in ((NEXT,(5,6,7)),(FRESH,(0,2,5,6,7))):
        for which in indices:
            pad=options(True)[which]
            for value in (None,4.):
                choices=[replace(mixture(pad,i,seed),integral_gain=value)
                         for i in range(36 if seed==NEXT else 48)]
                d=[screen(i,p,seed) for i,p in enumerate(choices)]
                gain=7.569446773 if value is None else value
                cases.extend(r|dict(gain=gain) for r in d)
                line=dict(seed=seed,name=pad.name,gain=gain,n=len(d))
                for k in ("pass_touch","bounded","first_hit","late_hit","continuous","small"):
                    line[k]=sum(r[k] for r in d)
                for k in ("fast_gf","late_gf","peak_gf","steady_gf","angle","initial_ms","work_nJ"):
                    line[k]=max(r[k] for r in d)
                print(seed,which,gain,*(line[k] for k in ("bounded","first_hit","late_hit",
                        "fast_gf","late_gf","peak_gf","steady_gf","angle")),flush=True)
                out.append(line)
    save(EVIDENCE/"touch_gain.csv",tab(out),record)
    save(EVIDENCE/"touch_gain_cases.csv",tab(cases),record)


def cycle(record):
    cases=[]
    out=[]
    for seed in (SEED,FRESH):
        for f in (4.,10.5):
            for pad in (RULE,LOADED):
                d=[test(i,f,pad,seed=seed) for i in range(12)]
                row=dict(name=pad.name,seed=seed,load_N=f,gain=pad.integral_gain,n=len(d))
                for k in ("cycle_ok","steady","step","task","space","in_angle","in_fit",
                          "bounded_task","together"):
                    row[k]=sum(r[k] for r in d)
                for k in ("first_gf","max_gf","response_gf","outer_mm","tilt_deg","travel_mm",
                          "high_90_ms","pressure_nJ"):
                    row[k]=max((r[k] for r in d if r[k] is not None),default=None)
                print(seed,f,pad.name,*(row[k] for k in ("task","bounded_task","together","first_gf",
                        "max_gf","response_gf","outer_mm","tilt_deg","travel_mm")),flush=True)
                out.append(row)
                cases.extend(r|dict(gain=pad.integral_gain) for r in d)
    save(EVIDENCE/"touch_replay.csv",tab(out),record)
    save(EVIDENCE/"touch_replay_cases.csv",tab(cases),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--cycle",action="store_true")
    args=p.parse_args()
    if args.cycle:cycle(args.record)
    else:panel(args.record)
