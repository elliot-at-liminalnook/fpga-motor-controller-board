"""Holdout on contact and motor conditions withheld from the tuner.

This design of experiments spans many adverse inputs but makes no claim
of an identified joint distribution or representative failure rate.
"""
import argparse
import csv
from functools import lru_cache
import math

import numpy as np
from scipy.stats import qmc

from ..baseline import save, tab
from ..held import need
from . import EVIDENCE, GF, OUT
from .cogging import simulation_map
from .detent import Readhead, calibration_turns, learn
from .finger import run, tables, LOOP, WORLD
from .reference import rounded
from .relax import wu, rapid
from .search import OBS, start, measure, FINE, FINE_HEAD

# These angles, seeds, material-state combinations, preloads and horizons
# are separate from the development trials. Preserve even poor fits.
LEVELS = {
    "one": (GF, .25),
    "gentle": (.12, 1.),
    "fine": (.12,.25),
    "support": (.6,1.),
    "pinch": (4.,1.),
}
SIZE = 64
SEED = 574995
PADS = ("wu_a", "wu_b", "delayed", "index", "thin", "hard", "soft", "medium")


def surface(name,u,v):
    if name in ("wu_a","wu_b","delayed","index"):
        p={"wu_a":wu("A"),"wu_b":wu("B"),"delayed":rapid(),
           "index":dict(pad=.00157,power=.4)}[name]
        return p|dict(pad=p["pad"]*(.90+.20*u))
    if name=="thin":
        return dict(pad=.00025+.00025*u,power=.45+.25*v)
    if name=="hard":
        return dict(pad=1./(10000.+20000.*u),power=1.)
    if name=="soft":
        return dict(pad=.0018+.001*u,power=.42+.18*v)
    need(name=="medium","pad key")
    return dict(pad=.0007+.00045*u,power=.64+.27*v)


@lru_cache
def design(seed=SEED):
    # Use an independent scrambled sequence within each material, so that
    # design coordinates cannot be inferred from the substrate label.
    blocks=[qmc.Sobol(21,scramble=True,seed=seed+i).random_base2(3)
            for i in range(len(PADS))]
    return np.stack(blocks, axis=1).reshape(SIZE,-1)


def trial(i, fine, seed=SEED):
    x=design(seed)[i]
    name=PADS[i%len(PADS)]
    w=surface(name,x[0],x[1])
    jitter=dict(theta=2*np.pi*x[2], seed=seed+101*i+37,
                viscous=.35+6.5*x[3], load_mass=.006+.012*x[4],
                inertia=WORLD["inertia"]*(.95+.1*x[5]),
                l=WORLD["l"]*(.9+.2*x[6]),r=WORLD["r"]*(1.+.28*x[7]),
                kt=WORLD["kt"]*(.97+.06*x[8]),magnet=.94+.12*x[9],
                phase=2*np.pi*x[10],ripple=.015*x[11],bus=11.1+1.5*x[12],
                angle_bias=.07*(x[13]-.5),shape_deg=.25+.05*(x[14]-.5),
                dead=x[15]*60.e-9,corner=.015+.035*x[16],lag_us=.3+1.*x[17],
                adc_gain=.999+.002*x[18],offset=.001*(x[19]-.5))
    return w|jitter|(FINE if fine else {})


@lru_cache(maxsize=4)
def spectrum(i, fine, seed=SEED):
    # Learn on the nominal manufactured profile. Test with those same
    # coefficients plus a direction-independent, unseen disturbance.
    plant=simulation_map()
    head=FINE_HEAD if fine else Readhead()
    fit=learn(calibration_turns(plant,head,seed+i*17))
    hidden=np.zeros_like(plant)
    gen=np.random.default_rng(seed+97*i)
    orders=np.array([7,13,29,43,84])
    hidden[orders]=np.exp(2j*np.pi*gen.uniform(size=len(orders)))*np.array([1.,.8,1.,.35,.2])
    weight=.07+.28*design(seed)[i,20]
    hidden*=.001*weight/np.sqrt(.5*np.sum(abs(hidden)**2))
    return tables(plant+hidden,fit)


def select(fine):
    with (EVIDENCE/"tuning.csv").open() as f:
        rows=[a for a in csv.DictReader(f) if a["head"]==("fine" if fine else "wide")]
    need(len(rows)==5 and int(rows[-1]["epoch"])==3,"first tune the two controllers")
    return {k:float(v) for k,v in rows[-1].items() if k in LOOP}


def stimulus(name):
    force,change=LEVELS[name]
    return start(force,change,wait=.31,length=.20)


def record_case(i, fine, level, method, y):
    m=measure(y)
    threshold=.25*LEVELS[level][1]
    valid=m["stopped"]==0 and not m["overload"] and m["travel_mm"]<8.
    return rounded(dict(head="fine" if fine else "wide", tuning=method,
              test=level,index=i,material=PADS[i%len(PADS)],valid=int(valid),
              level_ok=int(valid and m["level_gf"]<=.25),
              hold_ok=int(valid and m["peak_error_gf"]<=.25),
              step_ok=int(valid and m["step_error_gf"]<=threshold),
              **m),7)


def validate():
    data=[]
    trials={k:stimulus(k) for k in LEVELS}
    for fine in (False,True):
        choices={"initial":OBS,"search":select(fine)}
        for i in range(SIZE):
            w=trial(i,fine)
            table=spectrum(i,fine)
            for case,u in trials.items():
                for name,law in choices.items():
                    y=run(u,w,law,table)
                    data.append(record_case(i,fine,case,name,y))
    return data


def summarize(data):
    rows=[]
    for head in ("wide","fine"):
        for method in ("initial","search"):
            for task in LEVELS:
                gather=[d for d in data if (d["head"],d["tuning"],d["test"])==(head,method,task)]
                need(len(gather)==SIZE and len({x["index"] for x in gather})==SIZE,"case coverage")
                def col(k):
                    return np.array([x[k] for x in gather])
                def p(k):
                    return np.percentile(col(k),95)
                held=col("settle_ms")
                ok=col("hold_ok")!=0
                rows.append(rounded(dict(head=head,tuning=method,test=task,trials=SIZE,
                   invalid=int(SIZE-col("valid").sum()),means=int(col("level_ok").sum()),
                   holds=int(ok.sum()),steps=int(col("step_ok").sum()),
                   mean95_gf=p("level_gf"),max_mean_gf=max(col("level_gf")),
                   step95_gf=p("step_error_gf"),max_step_gf=max(col("step_error_gf")),
                   peak95_gf=p("peak_error_gf"),max_peak_gf=max(col("peak_error_gf")),
                   fluctuation95_gf=p("ripple_gf"),overshoot95_gf=p("overshoot_gf"),
                   max_overshoot_gf=max(col("overshoot_gf")),
                   worst_id=int(np.argmax(col("peak_error_gf"))),
                   median_settled_ms=np.median(held[ok]) if any(ok) else None,
                   clipped=int(sum(col("overload")>0)),trips=int(sum(col("stopped")>0))),6))
    return rows


def main(record=False):
    data=validate()
    result=summarize(data)
    print("sensor tuning test invalid hold step peak95 step95")
    for r in result:
        print(*(r[k] for k in ("head","tuning","test","invalid","holds","steps",
                               "peak95_gf","step95_gf")))
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"unseen-all.csv").write_text(tab(data))
    save(EVIDENCE/"unseen.csv",tab(result),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
