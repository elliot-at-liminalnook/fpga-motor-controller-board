"""Challenge the proposed hold tuning between the training loads.

Sweep paired plants, a range of contact stiffnesses and both ordinary
and temporarily stagnant angle readings. These are small-signal screens,
not a probability distribution. Preserve the cases with local growth.
"""
import argparse

import numpy as np
from scipy.stats import qmc

from ..baseline import save,tab
from . import EVIDENCE,OUT
from .adaptive import LOCAL,WIRE
from .damp import choices
from .pressure_modes import fixture,plant,guess,dominant
from .reference import rounded
from .steady import BOUNDED

SEED=2256135


def variation():
    return qmc.Sobol(4,seed=SEED).random_base2(6)


def sample(i,force,point,route=None):
    stiffness,offset,position,port=point
    k=10**(2.7+2.3*stiffness)
    route=route or (WIRE if port>.5 else LOCAL)
    q,w,g=fixture(i,4.,route,SEED)
    w["pad"]=1./k
    # Treat sensor location as a design tolerance, not a sensor signal.
    w["tip_mass"]*=(.75+.5*position)
    ld=plant(w,force,k)
    ratio=np.clip(guess(ld,q["law"])*(.77+.46*offset),.36,1.95)
    return ld,q["law"],float(ratio),route


def details():
    for force in (.12,1.,2.,2.5,3.,4.,7.,10.5,15.):
        for i,x in enumerate(variation()):
            ld,law,scale,route=sample(i,force,x)
            for slope in (0.,1.):
                for name,extra in (("angle",{}),("fast",choices()["fast"]),
                                    ("slow",choices()["slow"]),("bounded",BOUNDED)):
                    growth,hz=dominant(ld,law|extra,scale,slope)
                    yield rounded(dict(force_N=force,i=i,seed=SEED,method=name,fixture_N_m=1./ld.w.pad,
                        spring=ld.spring,backing_N_m=ld.face,tip_g=ld.w.tip_mass*1.e3,local=int(route==LOCAL),
                        scale=scale,slope=slope,growth_s=growth,tone_Hz=hz,growing=int(growth>=0.)),8)
        print("force",force,flush=True)


def reduce(rows):
    for f,slope,method in dict.fromkeys((r["force_N"],r["slope"],r["method"]) for r in rows):
        group=[r for r in rows if (r["force_N"],r["slope"],r["method"])==(f,slope,method)]
        worst=max(group,key=lambda r:r["growth_s"])
        g=[r["growth_s"] for r in group]
        yield rounded(dict(method=method,force_N=f,seed=SEED,slope=slope,n=len(group),
            growing=sum(r["growing"] for r in group),median_s=np.median(g),
            worst_s=max(g),tone_Hz=worst["tone_Hz"],fixture_N_m=worst["fixture_N_m"],
            scale=worst["scale"],local=worst["local"],i=worst["i"]),8)


def main(record=False):
    OUT.mkdir(parents=True,exist_ok=True)
    rows=list(details())
    (OUT/"hold_margin.csv").write_text(tab(rows))
    save(EVIDENCE/"hold_margin.csv",tab(list(reduce(rows))),record)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    main(**vars(parser.parse_args()))
