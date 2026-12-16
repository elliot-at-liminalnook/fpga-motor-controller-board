"""Train for a timely event on Pollen Robotics' recordings, not just frame labels.

An experimental second look at the same folds. Do not treat the model selected
here as independently validated. Timing is relative to hand labels only.
"""
import argparse
import json
import numpy as np

from . import EVIDENCE, slip as s
from .learn import train
from ..reference import rounded
from ...baseline import save,tab

MODES={"first":(0,),"two":(0,4),"array":tuple(range(5))}


def features(t,b,idx):
    """Use change perpendicular to the previous magnetic vector.

    A pure gain change should produce a small transverse signal. Slip can
    rotate that vector. Resetting a contact can change both.
    """
    z=b[:,idx,:]
    y=s.mean_past(t,z,.025)
    mag=s.norm(y)
    out=[mag,s.norm(z-y)]
    for dt in (.025,.075,.175,.35,.7):
        x=y[s.before(t,dt)]
        a=s.norm(x)
        d=y-x
        dot=(d*x).mean(axis=(1,2))
        along=dot/(a*a+1.e-9)
        perp=s.norm(d-along[:,None,None]*x)
        delay=s.mean_past(t,mag,dt)
        out.extend([a,delay,perp,perp/(a+10),
                    np.maximum(0.,mag-a),np.maximum(0.,a-mag)])
    return np.log1p(np.stack(out,axis=1))


def onset_target(c):
    # Training only. Exclude the first truncated onset. Do not extend an
    # event beyond its manual interval. No future input enters the learner.
    out=np.zeros(len(c.time),bool)
    for i,j in s.runs(c.labels):
        if i:
            out[i:j]=c.time[i:j]-c.time[i]<=.25
    return out


def estimate(rows,cut,scores):
    results=[s.measure(r,score,cut)[0] for r,score in zip(rows,scores)]
    return s.totals(results)


def select(captures,valid,probabilities):
    scores=[probabilities[k] for k in valid]
    vals=np.unique(np.r_[np.quantile(np.concatenate(scores),np.linspace(.75,1.,100)),1.1])
    results=[estimate([captures[k] for k in valid],cut,scores) for cut in vals]
    def optimum(ceiling):
        legal=[i for i,m in enumerate(results) if m["false_per_minute"]<=ceiling]
        idx=max(legal,key=lambda i:(results[i]["by_250"],results[i]["by_100"],
                -results[i]["false_starts"],vals[i]))
        return float(vals[idx])
    return dict(tight=optimum(2.),loose=optimum(10.))


def train_one(captures,subset,features_by_name,fold):
    fit,valid,test=s.sets(fold)
    x=np.concatenate([features_by_name[k][::3] for k in fit])
    y=np.concatenate([onset_target(captures[k])[::3] for k in fit])
    mdl=train(x,y,hidden=(16,),binary=True,seed=7601+fold,cycles=26,batch=256,
              step=.006,weight=np.where(y,8.,1.))
    scores={k:s.process(captures[k].time,mdl(features_by_name[k])[:,0])
            for k in valid+test+(s.STATIC,)}
    thresholds=select(captures,valid,scores)
    spec=dict(sensors=subset,fold=fold,weights=mdl.pack(),**thresholds)
    return spec,scores


def run(record=False):
    captures=s.load()
    rows=[]
    chosen={}
    metrics=[]
    for name,subset in MODES.items():
        feats={k:features(c.time,c.signals,subset) for k,c in captures.items()}
        for fold in range(4):
            spec,scores=train_one(captures,subset,feats,fold)
            chosen[name+str(fold)]=spec
            for obj in s.sets(fold)[2]+(s.STATIC,):
                for op in ("tight","loose"):
                    res=s.measure(captures[obj],scores[obj],spec[op])[0]
                    rows.append(rounded(dict(sensors=name,mode=op,object=obj,fold=fold,**res)))
        for op in ("tight","loose"):
            group=[q for q in rows if q["sensors"]==name and q["mode"]==op]
            quiet=[q["false_starts"] for q in group if q["object"]==s.STATIC]
            result=s.totals([q for q in group if q["object"]!=s.STATIC])
            metrics.append(rounded(dict(sensors=name,mode=op,quiet_min=min(quiet),quiet_max=max(quiet),**result)))
    print(tab(metrics))
    save(EVIDENCE/"onset.csv",tab(rows),record)
    save(EVIDENCE/"onset_summary.csv",tab(metrics),record)
    save(EVIDENCE/"onset_models.json",json.dumps(chosen,separators=(",",":"),sort_keys=True,allow_nan=False)+"\n",record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    run(p.parse_args().record)
