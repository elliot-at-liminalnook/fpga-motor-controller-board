"""Test a rate-independent memory of previous deformation on real magnetic pads.

The model tracks excursion instead of elapsed samples. A duplicate input must
leave the state exactly unchanged. This cannot infer time-dependent creep.
"""
import argparse
import json
import numpy as np

from . import EVIDENCE
from . import skin as s, pattern as p
from .learn import Head, train, check
from ..reference import rounded
from ...baseline import tab,save

# Different assumptions on what the controller may remember between deliveries.
NAMES=("static","history","peak","spring","small")
SPANS=(.003,.012,.045,.11)


def play(x,reset,bands=SPANS):
    """Lengths of a bank of friction springs. Each tip sticks, then slides.

    At every step project its previous position into the interval about
    the measured compression. Returning the displacement from the stuck
    point gives a bounded memory on either side of a reversal.
    """
    check(len(x)==len(reset) and reset[0],"reset first")
    state=np.empty((len(x),len(bands)))
    bands=np.asarray(bands)
    tip=np.zeros_like(bands)
    for i,value in enumerate(x):
        if reset[i]:
            tip[:]=value
        else:
            tip=np.minimum(np.maximum(tip,value-bands),value+bands)
        state[i]=tip
    return x[:,None]-state


def extrema(x,reset):
    peak=np.empty_like(x)
    starts=np.flatnonzero(reset)
    for i,j in zip(starts,np.r_[starts[1:],len(x)]):
        np.maximum.accumulate(x[i:j],out=peak[i:j])
    return peak


def features(raw,version,zero="new"):
    check(version in NAMES,"unknown model")
    if version in ("static","history"):
        return s.features(raw,version,zero)
    f=s.features(raw,"static",zero)
    x=f[:,0]
    peak=extrema(x,raw.reset)
    diff=peak-x
    # Include the fraction of the previous excursion recovered. A small
    # denominator is regularized so air noise cannot dominate.
    prior=np.column_stack([peak,diff,diff/(.02+np.maximum(0.,peak))])
    if version=="peak":
        return np.column_stack([f,prior])
    bank=play(x,raw.reset)
    if version=="small":
        return np.column_stack([f[:,:7],prior,bank])
    return np.column_stack([f,prior,bank])


def fitall(data):
    x,y={},[]
    for c in data:
        check(c.name in s.FIT,"training leakage")
        ix=np.random.default_rng(991+ord(c.name)).choice(np.flatnonzero(c.wanted()),6500)
        for kind in NAMES:
            x.setdefault(kind,[]).append(features(c.sensor,kind)[ix])
        y.append(c.load[ix])
    y=np.concatenate(y)
    models={}
    for kind in NAMES:
        models[kind]=train(np.vstack(x[kind]),y,hidden=(8,) if kind=="small" else (24,12),
                      cycles=32,seed=3230,step=.006,batch=512,delta=1.5)
    return models


def changed(sensor,version):
    if version in ("double","thin"):
        return p.new_time(sensor,2 if version=="double" else .5)
    return sensor,np.arange(len(sensor.reset))


def inference(record,kind,model,version):
    raw,index=changed(record.sensor,version)
    obs=features(raw,kind,"old" if version=="old" else "new")
    prior=np.maximum(0.,model(obs)[:,0])
    allow=np.ones(len(record.id),bool)
    if version=="thin":
        allow[:]=False
        allow[index]=True
        index=np.searchsorted(index,np.arange(len(record.id)),side="right")-1
    return prior[index],allow


def fitgains(c,prior):
    out={"none":1.}
    for name,ids in p.schedule(c).items():
        known=c.wanted()&np.isin(c.id,ids)
        out[name]=s.adapt(prior,None,c.load[known],known,"scalar")[0]
    return out


def evaluate(c,models,scales):
    later=c.name in ("g2","g3")
    subset=np.ones(len(c.id),bool) if later else c.id>c.reset_ids()[47]
    for kind,model in models.items():
        nominal,_=inference(c,kind,model,"same")
        if not later:
            scales[kind]=fitgains(c,nominal)
        for change in ("same","old","double","thin"):
            pred,received=inference(c,kind,model,change)
            if change=="double" and kind!="history":
                check(np.max(np.abs(pred-nominal))<1.e-8, "changed on repeat")
            for name,gain in scales[kind].items():
                if name not in ("cross","mixed") and change!="same":
                    continue
                y=np.clip(pred*gain,0.,350.)
                for row in s.score(c,y,subset):
                    yield rounded(dict(copy=c.name,name=kind,order=name,change=change,
                                       gain=gain,**row))
                if change=="thin":
                    for row in s.score(c,y,subset&received):
                        yield rounded(dict(copy=c.name,name=kind,order=name,change="delivered",
                                           gain=gain,**row))


def run(stage,record):
    s.skin_files.verify()
    weight_path=EVIDENCE/"elastic_memory.json"
    if stage=="develop":
        models=fitall([s.capture(name) for name in s.FIT])
        text=json.dumps({k:model.pack() for k,model in models.items()},sort_keys=True,
                        separators=(",",":"),allow_nan=False)+"\n"
        save(weight_path,text,record)
        prev=json.loads((EVIDENCE/"skin_models.json").read_text())
        check(models["history"].pack()==prev["history_broad"],"changed standard comparator")
    else:
        models={k:Head.load(v) for k,v in json.loads(weight_path.read_text()).items()}
    results=[]
    scales={}
    for name in s.DEVELOP if stage=="develop" else s.TEST:
        c=s.capture(name)
        results.extend(evaluate(c,models,scales))
        print(name,len(results),flush=True)
    save(EVIDENCE/f"elastic_{stage}.csv",tab(results),record)


if __name__=="__main__":
    p_arg=argparse.ArgumentParser(description=__doc__)
    p_arg.add_argument("stage",choices=("develop","test"))
    p_arg.add_argument("--record",action="store_true")
    args=p_arg.parse_args()
    run(args.stage,args.record)
