"""Test how much the surface squeezes and whether it really lets go."""
import argparse
from collections import defaultdict
from dataclasses import replace
from pathlib import Path
import numpy as np
from ..held import digest,canonical,need
from ..baseline import save,tab
from . import wet as w,feather_study as study,GF,OUT,EVIDENCE
from .reference import rounded

a=w.a
SEED=780043
BASE=w.Bridge()
NECK=w.Bridge(4.,.004,50.)
DRY=replace(BASE,method="dry")


def program(model,clear,speed=.035):
    return replace(model,t=replace(model.t,regulator=replace(model.t.regulator,
                         clear=-.001*clear,retract_speed=speed)))


def cases(i,m):
    # Match a dry hold and a wet hold with unchanged motion commands.
    # Compare a second retraction without changing the initial touch.
    hold=study.strategy(m,i,"mirror",.10,SEED)
    yield "dry",hold,DRY,{}
    yield "water",hold,BASE,{}
    yield "estimate",hold,replace(BASE,method="approx"),{}
    yield "film",hold,replace(BASE,viscosity=w.ETA),{}
    yield "wet_large",hold,NECK,{}
    yield "deeper",program(hold,1.35),NECK,{}
    yield "film_deeper",program(hold,1.35),replace(NECK,viscosity=w.ETA),{}
    yield "slow",program(hold,1.35,.008),replace(NECK,viscosity=w.ETA),dict(open_time=.28)
    yield "small",hold,replace(BASE,mm=.4),{}
    if i in (0,1,3,10,17):
        for j in (96,192):
            yield "fine_water",hold,BASE,dict(steps=j)
            yield "fine_film",program(hold,1.35),replace(NECK,viscosity=w.ETA),dict(steps=j)
        for size in (.5,10.):
            yield "rough",program(hold,1.35),replace(NECK,viscosity=w.ETA,rough_um=size),{}


def observe(y):
    # The second declaration uses position as well as apparent load.
    # 1.20 mm is a trial withdrawal from the measured position at hold.
    # Neither the bridge's actual length nor its presence is visible.
    j=np.argmax(y["target"]<0.)
    initial=np.mean(y["position"][j-400:j])
    at_rest=abs(np.mean(y["estimate"][-400:]))/GF<=.020
    withdrawn=initial-max(y["position"][-400:])
    a=at_rest and y["trip"][-1]<0 and not max(y["warning"])
    return rounded(dict(travel_mm=withdrawn*1.e3,low_word=int(a),
                  deep_word=int(a and withdrawn>=.00120),
                  peak_before_gf=max(y["solid_peak"][:j])/GF,
                  close_gf=np.mean(y["force"][j-400:j])/GF,
                  clamped_gf=np.mean(y["solid"][j-400:j])/GF))


def summarize(rows):
    groups=defaultdict(list)
    for x in rows:groups[(x["family"],x["surface"])].append(x)
    for (name,label),v in groups.items():
        stats={k:sum(x[k] for x in v) for k in (
                "full","solid_ok","solid_hold","separation","dry","free","false_open","low_word","deep_word")}
        stats["joint"]=sum(x["full"] and x["solid_ok"] and x["free"] for x in v)
        stats["missed"]=sum(x["low_word"] and not x["free"] for x in v)
        stats["missed_deep"]=sum(x["deep_word"] and not x["free"] for x in v)
        result=dict(family=name,surface=label,n=len(v),**stats)
        for key in ("close_gf","clamped_gf","peak_gf","solid_peak_gf","max_tension_gf","open_tension_gf",
                    "broken_ms","late_net_gf","release_um","travel_mm","open_impulse_uNs","wet_loss_nJ"):
            values=[x[key] for x in v if x[key] is not None]
            for q in (0,50,100):
                result[key+"_"+str(q)]=np.percentile(values,q) if values else None
        yield rounded(result)


def produce(record):
    logs=[]
    rows=[]
    cache=OUT/"wet"
    cache.mkdir(exist_ok=True,parents=True)
    for i in range(36):
        m,meta=a.upright(i,SEED)
        runs=[]
        for name,hold,g,opts in cases(i,m):
            case=len(rows)
            r,y,h=w.run(hold,g,**opts)
            runs.append(dict(case=case,**h))
            rows.append(dict(case=case,device=i,family=name,surface="smooth" if m.t.head.onset else "abrupt",
                    k=m.t.head.wall,speed_mm_s=hold.t.regulator.retract_speed*1.e3,
                    steps=opts.get("steps",48),**observe(y),**r))
            if i in (0,1,2,3,7,17) and not opts.get("steps"):
                np.savez_compressed(cache/(str(case)+".npz"),**y)
        logs.append(dict(device=i,assembly=meta,signals=runs))
        if i%4==0:print("wet",i,len(rows),sum(x["false_open"] for x in rows),flush=True)
    need(max(x["bond"] for x in rows)<.01,"gravity screening")
    label=EVIDENCE/"wet"
    save(label.with_suffix(".csv"),tab(rows),record)
    save(EVIDENCE/"wet_summary.csv",tab(list(summarize(rows))),record)
    inputs=w.files()|dict(procedure=digest(Path(__file__)),family=digest(Path(study.__file__)))
    save(label.with_suffix(".json"),canonical(dict(inputs=inputs,seed=SEED,runs=logs)),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    produce(cli.parse_args().record)
