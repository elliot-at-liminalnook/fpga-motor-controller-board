"""What can an off-the-shelf arm infer about force from its motor telemetry?

New causal baselines on the Neural Actuation Dataset. This neither loads
the authors' code nor reproduces their neural architecture. All regressors
consume a Signals object, never scene identity, label availability, motion
name, timestamp, file information, test-only force gauge or future data.
"""
from __future__ import annotations
import argparse
from dataclasses import dataclass
import json
import re

import numpy as np

from . import public,EVIDENCE
from .learn import check,train,ridge,Head
from ..reference import rounded
from ...baseline import save,tab


@dataclass(frozen=True)
class Signals:
    goal: np.ndarray
    angle: np.ndarray
    speed: np.ndarray
    current: np.ndarray
    effort: np.ndarray
    temperatures: np.ndarray


@dataclass(frozen=True)
class Label:
    source: str
    platform: str
    job: str
    grams: int
    control: bool
    split: str
    t: np.ndarray
    y: np.ndarray
    counted: np.ndarray


def read(r):
    path=r.local
    r.acquire()
    d=r.path.split("/")
    group=d[1]
    platform="SO" if group=="so101" else "OMX"
    k=6 if platform=="SO" else 5
    split=d[-2]
    with path.open() as h:
        header=h.readline().strip().split(",")
        a=np.loadtxt(h,delimiter=",")
    check(a.shape==(len(a),len(header)) and np.isfinite(a).all() and
          np.all(np.diff(a[:,0])>0.),"invalid readings")
    def axis(name):
        return a[:,[header.index(f"{name}{i}") for i in range(1,k+1)]]
    def col(name):return a[:,header.index(name)]
    signals=Signals(axis("goal_pos"),axis("pos"),axis("vel"),
                    axis("current"),axis("load" if platform=="SO" else "current"),axis("temp"))
    grams=0
    if group=="force_sensor":
        platform="gauge"
        job=d[2].removeprefix("force_").removesuffix("_ref")
        control=d[2].endswith("_ref")
        y=np.stack([col("force_"+i) for i in "xyz"],axis=1)
        check(np.all(y==-999.) if control else np.all(abs(y)<30.),"wrong force source")
        if control:
            y=np.zeros_like(y) # named open-air experiment, no transducer label
        counted=np.ones(len(y),bool)
    else:
        check(group in ("weight","so101"),"unexpected subset")
        job="lift" if d[2].startswith("go_up") else "place"
        match=re.findall(r"(\d+)g",r.path)
        control=not match
        y=-col("force_z")[:,None]
        if control:
            check(np.all(y==999.) and ("empty" in r.path or "no_force" in r.path),
                  "unknown empty run")
            # Known absence of a payload is valid for payload weight only.
            y=np.zeros_like(y)
            counted=np.ones(len(y),bool)
        else:
            grams=int(match[0])
            counted=y[:,0]!=999.
            check(counted.any() and np.allclose(y[counted],.0098*grams,rtol=0,atol=1.e-6),"mass label")
    return signals,Label(r.path,platform,job,grams,control,split,a[:,0],y,counted)


def average(x,n):
    i=np.arange(len(x))
    c=np.vstack([np.zeros(x.shape[1]),np.cumsum(x,axis=0)])
    return (c[i+1]-c[np.maximum(0,i+1-n)])/np.minimum(i+1,n)[:,None]


def features(r,kind):
    if kind=="zero":
        return np.zeros((len(r.goal),1))
    if kind=="command":
        return np.column_stack([r.goal,r.goal-average(r.goal,9)])
    if kind=="thermometer":
        return average(r.temperatures,9)
    if kind=="current":
        return np.column_stack((r.current,average(r.current,9)))
    if kind=="effort":
        return np.column_stack((r.effort,average(r.effort,9)))
    # The last joint is the gripper. Remove its opening in the no-jaw variant
    # to test recognition by object size. SO's two wrist servos are retained.
    keep=slice(None,-1) if kind=="arm" else slice(None)
    pos=r.angle[:,keep]
    tracking=r.goal[:,keep]-pos
    speed=r.speed[:,keep]
    z=r.effort[:,keep]
    return np.column_stack((pos,tracking,average(tracking,9),z,average(z,3),
                            average(z,9),average(speed,3),average(speed,9)))


def protocol(y,platform,study):
    if y.platform!=platform:
        return ""
    # Keep the supplied validation data independent too. Use those only
    # for separate checks, not the comparisons in this study.
    if y.split=="validation":
        return ""
    fit=y.split=="train"
    check(fit or y.split=="test","split")
    include=False
    if study=="repeat":
        include=True
    elif study in ("to_lift","to_place"):
        include=(y.job==study[3:])!=fit
    elif study in ("300","500"):
        include=(y.grams!=int(study))==fit
    elif study=="transfer":
        include=(y.job=="lift" and y.grams not in (300,500)) if fit else (
                y.job=="place" and y.grams==300)
    elif study in ("x","y","z"):
        include=y.job.startswith(study)!=fit
    else:
        raise ValueError(study)
    return ("fit" if fit else "test") if include else ""


def datasets():
    data=[]
    for r in public.records():
        if r.source=="nad" and r.path.split("/")[1] in ("force_sensor","weight","so101"):
            data.append(read(r))
    check(len(data)==310,"unexpected trajectory count")
    return data


def sample_fit(pairs,mode):
    x,y=[],[]
    for signal,label in pairs:
        ids=np.flatnonzero(label.counted)
        chosen=ids[np.linspace(0,len(ids)-1,min(220,len(ids)),dtype=int)]
        x.append(features(signal,mode)[chosen])
        y.append(label.y[chosen])
    return np.vstack(x),np.vstack(y)


def build(pairs,mode):
    if mode=="zero":
        return None
    x,y=sample_fit(pairs,mode)
    if mode in ("current","effort","linear"):
        return ridge(x,y,.002)
    return train(x,y,hidden=(24,12),cycles=24,step=.008,batch=512,seed=13845,delta=2.)


def predict(signal,model,mode,nout):
    if model is None:
        return np.zeros((len(signal.goal),nout))
    return model(features(signal,mode))


def error(y,p):
    delta=p-y
    return dict(mae_N=np.abs(delta).mean(),rms_N=np.sqrt((delta**2).mean()),
                p95_N=np.quantile(np.abs(delta),.95),worst_N=np.abs(delta).max(),
                within_10gf=np.mean(np.max(np.abs(delta),axis=1)<=.0980665),
                within_1gf=np.mean(np.max(np.abs(delta),axis=1)<=.00980665),
                magnitude_N=np.linalg.norm(y,axis=1).mean(),
                predict_N=np.linalg.norm(p,axis=1).mean(),
                over_1N=np.mean(np.linalg.norm(p,axis=1)>1.))


def measures(traces,study,platform,mode,score):
    head=dict(platform=platform,study=study,mode=mode)
    for i,(signals,label) in enumerate(traces):
        keep=label.counted
        p=score[i][keep]
        y=label.y[keep]
        yield rounded(dict(**head,job=label.job,grams=label.grams,empty=int(label.control),
                    frames=len(y),tested=label.source,**error(y,p)))


def average_row(key,platform,study,mode,training,chosen,scores):
    ix=[i for i,(_,y) in enumerate(chosen) if y.control==(key=="empty")]
    if not ix:
        return None
    data=np.vstack([chosen[i][1].y[chosen[i][1].counted] for i in ix])
    guesses=np.vstack([scores[i][chosen[i][1].counted] for i in ix])
    return rounded(dict(platform=platform,study=study,mode=mode,series=key,fit_records=len(training),
                        test_records=len(ix),frames=len(data),**error(data,guesses)))


def compare(platform,data):
    all_rows=[]
    detail=[]
    weights={}
    studies=("repeat","x","y","z") if platform=="gauge" else (
        "repeat","to_lift","to_place","300","500","transfer")
    methods=["zero","command","thermometer","current","linear","arm","neural"]
    if platform=="SO":
        methods.insert(4,"effort")
    for study in studies:
        trainset=[(s,y) for s,y in data if protocol(y,platform,study)=="fit"]
        testset=[(s,y) for s,y in data if protocol(y,platform,study)=="test"]
        check(len(trainset)>0 and len(testset)>0 and
              not {x.source for _,x in trainset}&{x.source for _,x in testset},"record overlap")
        print(platform,study,len(trainset),len(testset),flush=True)
        for mode in methods:
            m=build(trainset,mode)
            nout=3 if platform=="gauge" else 1
            scores=[predict(x,m,mode,nout) for x,_ in testset]
            if m:
                weights[study+"/"+mode]=m.pack()
                copy=Head.load(weights[study+"/"+mode])
                check(np.array_equal(predict(testset[0][0],copy,mode,nout),scores[0]),"model replay")
            detail.extend(measures(testset,study,platform,mode,scores))
            for key in ("loaded","empty"):
                row=average_row(key,platform,study,mode,trainset,testset,scores)
                if row:
                    all_rows.append(row)
    return all_rows,detail,weights


def paired(data):
    # The same command sequence can have two different force labels.
    gauge={label.source:(signals,label) for signals,label in data if label.platform=="gauge"}
    differences=[]
    for path,(signals,y) in gauge.items():
        if y.control:
            continue
        prefix,part=path.split(y.job+"/")
        other,z=gauge[prefix+y.job+"_ref/"+part]
        matched=len(signals.goal)==len(other.goal)
        gap=np.max(np.abs(other.goal-signals.goal)) if matched else ""
        same=matched and np.array_equal(signals.goal.astype("f"),other.goal.astype("f"))
        # Equal weight per member of a synchronized pair. The triangle
        # inequality puts a lower bound on any common point estimate.
        bound=np.mean(abs(y.y-z.y))/2 if same else ""
        differences.append(rounded(dict(job=y.job,split=y.split,file=part,samples=len(y.t),
                   ref_samples=len(z.t),paired=int(same),max_command_gap=gap,mae_floor_N=bound)))
    return differences


def run(record=False):
    source=datasets()
    save(EVIDENCE/"command_pairs.csv",tab(paired(source)),record)
    all_rows=[]
    detail=[]
    for name in ("SO","OMX","gauge"):
        a,b,w=compare(name,source)
        all_rows.extend(a)
        detail.extend(b)
        save(EVIDENCE/("nad_"+name+".json"),json.dumps(w,separators=(",",":"),
                             sort_keys=True,allow_nan=False)+"\n",record)
    save(EVIDENCE/"telemetry.csv",tab(all_rows),record)
    save(EVIDENCE/"telemetry_detail.csv",tab(detail),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    run(p.parse_args().record)
