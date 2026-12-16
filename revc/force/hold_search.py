"""Screen pressure and motion gains against movement at both test loads."""
import argparse

import numpy as np
from scipy.stats import qmc

from ..baseline import save,tab
from . import EVIDENCE
from .damp import choices
from .pressure_modes import fixture,plant,guess,dominant
from .reference import rounded

TRAIN=104877


def panel():
    # Low incremental encoder gain covers a reversal while the reading
    # is stationary. Unit gain represents the local linear angle response.
    for f in (4.,10.5):
        for i in (0,1,5,9,12,19,20,22):
            q,w,_=fixture(i,f)
            law=q["law"]
            ld=plant(w,f,1./w["pad"])
            for offset,enc in ((.84,0.),(1.17,1.)):
                ratio=float(np.clip(offset*guess(ld,law),.36,1.95))
                yield ld,law,ratio,enc,i


def modal(share=.94,cutoff=135.,scale=.57,stroke=.89,i=465.,p=.86,d=116.):
    return dict(rate_share=share,rate_cutoff=cutoff,rate_scale=scale,rate_stroke=stroke,
                hold_i=i,hold_p=p,hold_b=d)


def candidates():
    for i,(a,b,c,d,e,f,g) in enumerate(qmc.Sobol(7,seed=TRAIN).random_base2(8)):
        yield "candidate",i,modal(.54+.46*a,120.*6**d,.24+.8*c,.25+.75*b,
                            300.*6**e,.4+2.*f,70.+65.*g)
    for choice in ("angle","fast","slow"):
        yield choice,-1,choices()[choice]
    yield "rounded",-1,modal()


def score(data,name,number,law):
    rows=[]
    for ld,base,scale,enc,i in data:
        growth,hz=dominant(ld,base|law,scale,enc)
        rows.append((growth,hz,ld.f,i,scale,enc))
    x=np.array(rows)
    rates=x[:,0]
    worst,f,load,i,ratio,enc=max(rows)
    rank=.65*worst+.35*np.percentile(rates,90.)
    return rounded(dict(test=name,n=number,seed=TRAIN,
        **(dict.fromkeys(modal(),None)|law),
        rank_s=rank,worst_s=worst,average_s=np.mean(rates),growing=sum(rates>=0.),
        worst_Hz=f,worst_load_N=load,worst_i=i,worst_scale=ratio,encoder=enc),10)


def main(record=False):
    records=[]
    data=list(panel())
    for name,i,opts in candidates():
        records.append(score(data,name,i,opts))
        if (i+1)%64==0 and i>=0: print(i+1,flush=True)
    save(EVIDENCE/"hold_search.csv",tab(records),record)
    print(min(records,key=lambda x:x["rank_s"]))


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    main(**vars(parser.parse_args()))
