"""Try to recover the missed slips while respecting the force and travel limits."""
import argparse
import numpy as np

from ..baseline import save,tab
from . import EVIDENCE,OUT
from .catch import PROBE,REFLEX,SEED,score,population
from .pickup import example
from .challenges import CONDITIONS,results,SEED as CHALLENGES

INTEGRAL=REFLEX|dict(impulse=.0025,cap_rate=.002,lock_time=.060)
RESERVE=509078
MISSED=(10,26,58,114,23,43,63,83,95,111,113,119,123)
EXPERIMENTS=(
    ("reference",REFLEX),("optical",REFLEX|dict(rescue=3.)),
    ("integral",REFLEX|dict(impulse=.0025)),
    ("slow",REFLEX|dict(impulse=.006)),
    ("taper",REFLEX|dict(impulse=.0035,cap_rate=.002)),
    ("coordinated",INTEGRAL))


def defects():
    for name,policy in EXPERIMENTS:
        for j in MISSED:
            r=score(example(j,SEED),policy,"slick")
            yield dict(method=name,case=j,**{k:r[k] for k in ("caught","recovered","before_N",
              "need_sliding_N","action_after_ms","add_N","pressure_over","max_normal_N",
              "fall_mm","after_slide_mm","final_height_mm","travel_mm","final_range_mm")})


def screen():
    # Optional wrist motion. Reproduce the preliminary design with
    # the faster shift setting throughout the pickup on both axes.
    from .pickup import assembly
    for v,delay,acc,brake in ((0.,.002,.008,.038),(.03,.002,.008,.038),
                (.02,.002,.010,.075),(.04,.002,.010,.050),(.055,.002,.012,.065),
                (.03,.010,.008,.038),(.03,.002,.018,.038)):
        settings=REFLEX|dict(sprint=0.,yield_speed=v,yield_delay=delay,
                             yield_accel=acc,yield_brake=brake)
        data=[]
        for i in range(16):
            e=example(i,CHALLENGES)
            axes=[]
            for idx,skin in zip(e.pair,e.pads,strict=True):
                axis=assembly(idx,e.seed)
                axes.append(axis._replace(law=axis.law|dict(velocity_limit=.22),skin=skin))
            data.append(score(e,settings,"slick",axes=axes))
        a=lambda key:np.array([z[key] for z in data if z["supported"]])
        yield dict(speed_mm_s=v*1.e3,delay_ms=delay*1.e3,down_ms=acc*1.e3,brake_ms=brake*1.e3,
              excursion_mm=.5*(acc+brake)*v*1.e3,accel=1.5*v/acc,
              n=len(data),in_hand=int(sum(a("supported"))),caught=int(sum(a("caught"))),
              recovered=int(sum(a("recovered"))),fall_mm=np.median(a("fall_mm")),
              slide_mm=np.median(a("after_slide_mm")),over=sum(z["pressure_over"] for z in data))


def evaluate():
    # Run at the original shock time on the previously examined set.
    yield population("second",INTEGRAL,"slick")
    # New seed and later shock. Measure preexisting failures separately.
    for name,rule,test in (("quiet",INTEGRAL,"matched"),("none",PROBE,"slick"),
               ("direct",REFLEX,"slick"),("integral",INTEGRAL,"slick"),
               ("fusion",INTEGRAL|dict(rescue=3.),"slick")):
        yield population(name,rule,test,RESERVE,128,at=1.,duration=1.45)


def main(record=False):
    OUT.mkdir(exist_ok=True,parents=True)
    save(EVIDENCE/"recovery_debug.csv",tab(list(defects())),record)
    save(EVIDENCE/"wrist_dip.csv",tab(list(screen())),record)
    summaries=[]
    detail=[]
    for data,rows in evaluate():
        for key in ("recovered","still"): data[key]=sum(r[key] for r in rows)
        summaries.append(data)
        detail.extend(rows)
        (OUT/("final-"+data["method"]+".csv")).write_text(tab(rows))
    (OUT/"recovery.csv").write_text(tab(detail))
    save(EVIDENCE/"recovery.csv",tab(summaries),record)
    failures=[r for r in detail if r["method"]=="integral" and not r["recovered"]]
    save(EVIDENCE/"recovery_misses.csv",tab(failures),record)
    stress=[row for row,_ in results("proof",INTEGRAL,conditions=CONDITIONS)]
    save(EVIDENCE/"probe_stress.csv",tab(stress),record)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(**vars(ap.parse_args()))
