"""Challenge the quieter encoder with direction, noise colour and nearby fields.

The data sheet gives the largest difference between opposite rotations.
It does not specify the shape of minor loops. Exercise two alternatives.
The field sweep is a coupling sensitivity only, not a motor field map.
"""
import argparse
import math

import numpy as np

from ..baseline import save,tab
from . import EVIDENCE,OUT,GF
from .adaptive import LOCAL,WIRE
from .delicate import sequence
from .finger import run
from .observer import conditions,design
from .reference import rounded
from .unseen import spectrum

LEAD=2.e-7/.010/.030
TEST=572679


def disturbances():
    yield "nominal",{}
    for width,name in ((.01,"typ"),(.06,"high")):
        yield name,dict(hyst_deg=width)
        yield name+"_soft",dict(hyst_deg=width,hyst_span=.10)
    for rho,label in ((.7,"moderate"),(.95,"red")):
        yield label,dict(angle_rho=rho)
    for scale in (1.,10.):
        yield "field"+str(int(scale)),dict(stray_per_A=scale*LEAD)
    yield "combined",dict(hyst_deg=.01,hyst_span=.10,angle_rho=.7,stray_per_A=LEAD)
    yield "harsh",dict(hyst_deg=.06,angle_rho=.95,stray_per_A=10.*LEAD)


def challenge(i,p,seed=TEST):
    # A direction chosen independently of the motor's initial angle.
    return p|dict(stray_direction=math.tau*((i*.618033988749895+seed*.131)%1.))


def trial(q,i,route,label,physical,seed=TEST):
    gap,w,material=conditions(i,"fixtures",seed,q)
    u,moves,plan=sequence(q,gap)
    route.physical(w)
    w.update(challenge(i,physical,seed))
    a,b,c,d,e,n=plan.marks()
    k=moves[1]["at"]
    y=run(u[:c],w,q["law"],spectrum(i,True,seed))
    high=(y.actual-y.request)/GF
    windows=[slice(j-900,j) for j in (k,k+4000,c)]
    errors=np.array([np.mean(high[t]) for t in windows])
    above=max(abs(high[t]).max() for t in windows)
    change=errors[1]-errors[[0,2]]
    tripped=np.any(y.over) or np.any(y.digital)
    return rounded(dict(test=label,seed=seed,i=i,material=material,
             local=int(route==LOCAL),sigma_deg=w["sigma_deg"],bits=w["bits"],
             width_deg=w.get("hyst_deg",0.),span_deg=w.get("hyst_span",0.),
             rho=w.get("angle_rho",0.),interference=w.get("stray_per_A",0.),
             orientation=w["stray_direction"],force_N=plan.high,
             shift_deg=np.degrees(max(abs(y.angle_shift))),
             tripped=int(tripped),worst_gf=above,change_gf=max(abs(change)),
             up_gf=1.+change[0],down_gf=1.+change[1],
             first_gf=max(y.peak[:moves[0]["at"]])/GF,
             swing_gf=max(np.ptp(high[t]) for t in windows),
             extra_mm=1.e3*max(abs(y.x)),rise_error_gf=max(abs(high[a:b])),
             screen=int(not tripped and above<=.25 and max(abs(change))<=.25)),8)


def totals(rows):
    def v(k): return np.array([r[k] for r in rows])
    return rounded(dict(test=rows[0]["test"],seed=rows[0]["seed"],local=rows[0]["local"],n=len(rows),
                 tripped=sum(v("tripped")),screen=sum(v("screen")),
                 worst_shift_deg=max(v("shift_deg")),rise95_gf=np.percentile(v("rise_error_gf"),95.),
                 peak50_gf=np.median(v("worst_gf")),peak95_gf=np.percentile(v("worst_gf"),95.),
                 worst_gf=max(v("worst_gf")),change95_gf=np.percentile(v("change_gf"),95.),
                 worst_change_gf=max(v("change_gf")),worst_i=v("i")[np.argmax(v("worst_gf"))],
                 first_gf=max(v("first_gf"))),8)


def main(record=False):
    q=design(10.5,"motion")
    rows=[]
    stats=[]
    for route in (LOCAL,WIRE):
        for label,physical in disturbances():
            group=[trial(q,i,route,label,physical) for i in range(24)]
            rows+=group
            r=totals(group)
            stats.append(r)
            print(label,r["local"],r["screen"],r["worst_gf"],flush=True)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"reversal.csv").write_text(tab(rows))
    save(EVIDENCE/"reversal.csv",tab(stats),record)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    main(**vars(parser.parse_args()))
