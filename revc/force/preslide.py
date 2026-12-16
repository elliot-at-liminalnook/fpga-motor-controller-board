"""Retain the normal-force vibration counterexamples and test predicted growth."""
import argparse

from ..baseline import save,tab
from . import EVIDENCE
from .drive_damping import preslide,SOFT
from .hold_dynamics import METHODS,CALC,LESS,setup,evaluate
from .pressure_modes import plant,dominant

EXTRA=METHODS|{
    "slow_current":(SOFT,1.),"modal":(CALC,1.),
    "modal_without_motor":(CALC|dict(droop=0.),1.),
    "less_without_motor":(LESS|dict(droop=0.),1.)}
TRIALS=((43,4.,0.),(41,10.5,0.),(35,10.5,.06),(2,10.5,.06),
        (19,10.5,0.),(54,4.,.06))


def local():
    for i,f,h in TRIALS:
        for method,pair in EXTRA.items():
            row=evaluate(i,f,h,pair)
            row["method"]=method
            _,w,law,*_=setup(i,f,h,pair)
            plain=plant(w,f,1./w["pad"])
            k=preslide(plain.w)
            for fraction in (0.,.25,1.):
                ld=plant(w,f,1./w["pad"],restoring=k*fraction)
                for enc in (0.,1.):
                    growth,hz=dominant(ld,law,row["estimated_scale"],enc)
                    yield row|dict(preslip_N_m=k,stiffness_fraction=fraction,
                        encoder_slope=enc,growth_s=growth,predicted_Hz=hz)
        print(i,flush=True)


def edges():
    for i,f,h in TRIALS[:4]:
        for method in METHODS:
            for opts in (dict(refine=3.),
                         dict(refine=2.,switched=1.,sample_phase=0.,pole_nf=.8),
                         dict(refine=2.,switched=1.,sample_phase=.5,pole_nf=.8)):
                yield evaluate(i,f,h,method,opts)
        print("edges",i,flush=True)


def main(record=False):
    from .reference import rounded
    for name,rows in (("preslide",local()),("preslide_edges",edges())):
        save(EVIDENCE/(name+".csv"),tab([rounded(row,8) for row in rows]),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
