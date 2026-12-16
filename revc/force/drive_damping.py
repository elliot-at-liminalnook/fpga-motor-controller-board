"""Estimate which held grips might benefit from electrical damping."""
import argparse

import numpy as np
from scipy.stats import qmc

from ..baseline import save,tab
from . import EVIDENCE,OUT
from .hold_margin import SEED,variation,sample
from .pressure_modes import plant,dominant
from .reference import rounded
from .steady import BOUNDED

TRAIN=32678691
SOFT=BOUNDED|dict(droop=1.)
MIX=SOFT|dict(rate_share=.28,hold_i=1300.,hold_p=2.,hold_b=80.)


def preslide(w):
    """Slope when all four sliders stick. Dry friction itself has no finite slope."""
    slopes=12.+2.5+.71+.79
    return (1.-w.hard_share)*w.dry/w.pre*slopes*.83/.79 if w.pre else 0.


def test_set(numbers,forces=(4.,10.5),fractions=(0.,.25,1.),slopes=(0.,1.)):
    for f in forces:
        for i in numbers:
            ld,law,ratio,_=sample(i,f,variation()[i])
            for fraction in fractions:
                m=ld if not fraction else plant(vars(ld.w),f,1./ld.w.pad,
                                     restoring=fraction*preslide(ld.w))
                for enc in slopes:
                    yield m,law,ratio,enc,i,fraction


def guesses():
    yield "bounded",-1,BOUNDED
    yield "soft",-1,SOFT
    yield "mix",-1,MIX
    for i,(a,b,c,d,e,f,g,h,j) in enumerate(qmc.Sobol(9,seed=TRAIN).random_base2(8)):
        yield "candidate",i,SOFT|dict(rate_share=.12+.87*a,rate_cutoff=85.*2.8**b,
            hold_i=700.*3.1**c,hold_p=.3+2.15*d,hold_b=50.+90.*e,
            rate_scale=.21+.55*f,rate_stroke=.23+.77*g,current_corner=3.*6.**h,
            rate_limit=.00011+.0002*j)


def train():
    group=list(test_set((2,19,41,43,54),fractions=(0.,.25,1.)))
    for tag,idx,extra in guesses():
        trials=[(*dominant(ld,q|extra,t,e),ld.f,i,h,e) for ld,q,t,e,i,h in group]
        worst,hz,load,i,stuck,enc=max(trials)
        x=np.array(trials)[:,0]
        yield rounded(dict(tag=tag,n=idx,train=TRAIN,seed=SEED,**(dict(droop=0.,current_corner=8.)|extra),
           worst_s=worst,rank_s=.65*worst+.35*np.percentile(x,90.),median_s=np.median(x),growing=sum(x>=0.),
           frequency_Hz=hz,force_N=load,i=i,slide_slope=stuck,encoder_slope=enc),9)
        if idx>=0 and (idx+1)%32==0:
            print(idx+1,flush=True)


def main(record=False):
    rows=list(train())
    print(min(rows,key=lambda r:r["rank_s"]))
    save(EVIDENCE/"drive_damping.csv",tab(rows),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
