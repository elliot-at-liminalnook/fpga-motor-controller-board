"""Read a single loaded contact. Can one identify a positive pulse, a negative pulse or no change?"""
import argparse
import csv
from pathlib import Path
import numpy as np

from . import loaded_step as e,EVIDENCE
from ..held import need,digest,canonical
from ..baseline import tab,save
from .reference import rounded

TIMES={str(n):n*.05 for n in e.SIZES}|{"late":200.}


def categorize(a,h):
    # Resolve the direction without looking at the commanded sign.
    need(np.isfinite(a).all() and h>0.,"ordinary numerical thresholds")
    return np.where(a>h,1,np.where(a<-h,-1,0))


def summary(group):
    keys={(r["index"],r["seed"],r["law"],int(r["refine"]),float(r["command_gf"])):r for r in group}
    need(len(keys)==len(group),"duplicate step")
    for name in e.VARIANTS:
        ref=[(i,seed,law,grid) for i,seed,law,grid,gf in keys if law==name and grid==1 and gf==0.]
        need(len(ref)==24,"comparable lifts")
        for size in e.DELTA:
            arms=[[keys[k+(q,)] for k in ref] for q in (-size,0.,size)]
            changed=arms[0]+arms[2]
            def series(k):return np.array([float(r[k]) for r in changed])
            def both(key):
                return sum(all(int(r[key]) for r in pair) for pair in zip(*arms[::2],strict=True))
            stats={key:both(key) for key in ("visible","observed","causal","step","complete","relative","held",
                    "strict_ripple")}
            cause=series("paired_error_gf")
            result=series("true_error_gf")
            strength=series("command_gf")
            absolute=series("absolute_gf")
            concealed=(series("visible")==1)&(series("observed")==0)
            meta=dict(name=name,step_gf=size,**stats,signed=len(changed),concealed=int(sum(concealed)),
               mean_error_gf=np.median(result),p95_error_gf=np.percentile(result,95),
               median_paired_gf=np.median(cause),worst_paired_gf=max(cause),
               median_absolute_gf=np.median(absolute),median_ripple_gf=np.median(series("ripple_gf")),
               sign=int(sum((np.sign(series("up_l_gf"))==np.sign(strength)) &
                              (np.sign(series("up_r_gf"))==np.sign(strength)))),
               peak_gf=max(series("transient_gf")),
               settle_both=both_clean(changed),median_settled_ms=np.median(series("settled_ms")))
            yield name,size,arms,rounded(meta,9)


def both_clean(items):
    return sum(max(float(r["settled_ms"]),float(r["returned_ms"]))<200. for r in items)


def challenge(groups,size,source,interval):
    values=np.array([[[float(r[f"{source}_{side}_{interval}"]) for side in ("l","r")]
                         for r in group] for group in groups])
    need(values.shape==(3,24,2),"triplets")
    classes=categorize(values,size/2)
    actual=np.arange(-1,2)[:,None,None]
    correct=classes==actual
    trios=correct.all(axis=(0,2))
    ready=correct.all(axis=2)
    false=(classes[1]!=0).any(axis=1)
    backwards=(classes*actual<0).any(axis=2)
    # Allow each window average, including the earlier baseline average,
    # an independent bias in either direction. Half the minimum distance
    # from a classification boundary gives the deterministic allowance.
    margins=np.where(actual==0,size/2-abs(values),values*actual-size/2)
    room=margins.min(axis=(0,2))*.5
    # Scale via a single sum of the two force readings as a diagnostic.
    mean=categorize(values.mean(axis=2),size/2)
    return rounded(dict(source=source,when_ms=TIMES[interval],
        triplets=sum(trios),mean_triplets=sum(np.all(mean==actual[:,:,0],axis=0)),
        positive=sum(ready[2]),negative=sum(ready[0]),false=sum(false),wrong=sum(backwards.flatten()),
        margin_gf=min(room),median_margin_gf=np.median(room),
        independent_10mgf=sum(room>.010),independent_25mgf=sum(room>.025)),9)


def main(record=False):
    table=EVIDENCE/"loaded_step.csv"
    with table.open() as stream:trials=list(csv.DictReader(stream))
    rows=[]
    timing=[]
    for name,size,arms,row in summary(trials):
        print(name,size,*[row[k] for k in ("step","complete","relative","median_ripple_gf")])
        rows.append(row)
        for field in ("delivered","indicated"):
            for ix in TIMES:
                result=challenge(arms,size,field,ix)
                timing.append(dict(name=name,step_gf=size)|result)
    save(EVIDENCE/"loaded_summary.csv",tab(rows),record)
    save(EVIDENCE/"discern.csv",tab(timing),record)
    save(EVIDENCE/"discern.json",canonical(dict(source=digest(Path(__file__)),
         settings=digest(Path(e.__file__)),steps=digest(table),receipt=digest(EVIDENCE/"loaded_step.json"))),record)


if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__)
    a.add_argument("--record",action="store_true")
    main(a.parse_args().record)
