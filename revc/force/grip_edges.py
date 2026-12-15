"""Read back worst grip traces against explicit phase voltage switching."""
import argparse
import csv

import numpy as np

from ..baseline import tab,save
from ..held import need
from . import EVIDENCE,GF
from .finger import FS
from .grip_panel import selected,physical
from .transition import PANEL,cycle
from .reference import rounded


def chosen():
    with (EVIDENCE/"grip_examples.csv").open() as f:
        rows=list(csv.DictReader(f))
    need(len(rows)==64 and all(int(r["seed"])==PANEL and r["experiment"]=="search"
             for r in rows),"current examples")
    for k in ("up_error_gf","down_error_gf","first_gf","high_error_gf",
              "travel_mm","return_error_gf"):
        yield max(rows,key=lambda r:float(r[k]))
    # Include the closest cases on both sides of the 8 mm decision.
    for side in (1,-1):
        eligible=[r for r in rows if side*(float(r["travel_mm"])-8.)>0.]
        yield min(eligible,key=lambda r:abs(float(r["travel_mm"])-8.))


def readback(y):
    # Express plateau observations directly in milliseconds. Reconstruct
    # the commanded load without the schedule or the statistics code.
    need(FS==20000 and len(y)==34800,"unexpected clock or cycle")
    ms=np.arange(len(y))/20.
    x=np.clip(np.minimum((ms-440.)/150.,(940.-ms)/150.),0.,1.)
    w=x*x*(3.-2.*x)
    f=(GF**.45+w*(4.**.45-GF**.45))**(1./.45)
    f[ms>=1340.]=0.
    need(max(abs(y.request-f))<1.e-12,"changed force path")
    err=abs(f-y.actual)/GF
    values=[max(err[(ms>=b-45.)&(ms<b)]) for b in (440.,790.,1340.)]
    reach=1.e3*max(np.max(abs(y[k])) for k in ("x","finger","carrier"))
    peak=max(y.peak[ms<440.])/GF
    valid=(reach<=8. and max(values)<=.25 and not y.over.any() and not y.digital.any()
          and peak<=1.5 and max(y.peak)<=4.4 and np.all(y.least[(ms>=440.)&(ms<1340.)]>0.)
          and np.all(y.peak[ms>=1690.]==0.))
    return dict(up_error_gf=max(err[(ms>=440.)&(ms<590.)]),
                down_error_gf=max(err[(ms>=790.)&(ms<940.)]),
                first_gf=peak,low_error_gf=values[0],high_error_gf=values[1],
                return_error_gf=values[2],travel_mm=reach,max_N=max(y.peak),
                completed=int(valid))


def compare(r,label,options):
    i=int(r["i"])
    q=physical(selected(),**options)
    y=cycle(i,seed=PANEL,**q)
    stats=readback(y)
    if label=="average":
        for k,value in stats.items():
            need(abs(value-float(r[k]))<1.e-6,"stale grip trace or units "+k)
    v=dict(n=int(len(y)),max_pp_A=max(y.current_pp),amp_A=max(y.max_amp),
           heat_J=y.heat[-1],overload=max(y.over),trip=max(y.digital),
           near_sample_pct=100.*np.mean(y.close_samples)/6.,
           sample_margin_ns=min(y.edge_margin_ns) if options.get("switched") else None)
    return rounded(dict(case=i,model=label,**stats,**v),8)


def trials():
    keys=set()
    for r in chosen():
        if r["i"] in keys: continue
        keys.add(r["i"])
        yield compare(r,"average",{})
        yield compare(r,"half",dict(refine=2.))
        yield compare(r,"fine",dict(refine=4.))
        for label,phase in (("pulses",0.),("poor",.5)):
            yield compare(r,label,dict(switched=1.,sample_phase=phase,pole_nf=.8,refine=2.))
        print("verified",r["i"],flush=True)


def main(record=False):
    rows=list(trials())
    save(EVIDENCE/"grip_edges.csv",tab(rows),record)
    print("switching cases",len(rows)//5)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
