"""Look for the smallest change distinguishable from drift during a 360 g lift.

The grip, article, sensors and acquisition clocks match level_study.
Use unaltered motion, positive pulses and negative pulses. Judgments from
one contact history do not see the matched no-command recording.
"""
import argparse
import csv
import json
from dataclasses import replace
from pathlib import Path
import numpy as np

from . import level_study as s,GF,EVIDENCE,OUT
from .reference import rounded
from ..held import data_hash,digest,canonical,need
from ..baseline import save,tab

f=s.f
WIDTH=900
DELTA=(1.,.50,.25,.10,.05,.025)
VARIANTS=("locked","search","live")
SIZES=(100,400,900,2400)


def panels():
    for part,pose,grid,body,labels in s.plans():
        if pose!="same" or body!="centre" or grid!=1:continue
        yield part,grid,VARIANTS,DELTA
    # The smaller integration step revisits original gain selection
    # and less familiar devices. Keep every positive and negative trial.
    for seed,i in f.LIMITS:
        yield f.article(i,seed),4,("locked","search"),(.25,.10,.025)


def source():
    return dict(analysis=digest(Path(__file__)),architecture=s.sources(),
        level_csv=digest(EVIDENCE/"level.csv"),level_json=digest(EVIDENCE/"level.json"),
        variants=list(VARIANTS),magnitudes=list(DELTA),sizes=list(SIZES),width=WIDTH)


def index():
    manifest=json.loads((EVIDENCE/"level.json").read_text())
    items=manifest.pop("items")
    need(manifest==s.sources(),"moving grip has changed")
    with (EVIDENCE/"level.csv").open() as stream:
        matched={ (int(row["seed"]),int(row["index"]),int(row["refine"]),row["law"]):
                (row,record) for row,record in zip(csv.DictReader(stream),items,strict=True)
                 if row["strategy"]=="same" and row["body"]=="centre"}
    return matched


def change(d,gf):
    j,n=f.base.frames(d)
    need(n==4000 and np.isfinite(gf) and abs(gf)<=1.,"step size")
    signals=tuple(a.copy() for a in d.commands)
    for u in signals:
        need(np.all(u[j-WIDTH:j,0]==4.5) and np.allclose(u[j:j+n,0],4.5+GF,atol=1.e-12,rtol=0.)
             and np.all(u[j+n:j+2*n,0]==4.5),"different grip")
        if gf!=1.:u[j:j+n,0]=u[j-1,0]+GF*gf
    moves=[v.copy() for v in d.moves]
    moves[1]["step_gf"]=gf
    return replace(d,commands=signals,moves=moves)


def last(y,width=WIDTH):
    return np.mean(y[:,-width:],axis=1)


def evaluate(force,seen,reference,target):
    # Each input is two-sided (2 x 8,900), starts 45 ms before
    # the command and ends 200 ms after removal. All values in gf.
    n=4000
    shape=(2,WIDTH+2*n)
    need(all(a.shape==shape and np.isfinite(a).all() for a in (force,seen,reference)) and
         np.array_equal(force[:,:WIDTH],reference[:,:WIDTH]),"unmatched pressure sequence")
    baseline=4.5/GF
    goal=np.full(WIDTH+2*n,baseline)
    goal[WIDTH:WIDTH+n]+=target
    def strip(a):
        return np.stack([a[:,:WIDTH],a[:,n:WIDTH+n],a[:,-WIDTH:]],axis=1)
    def step(three):return three[:,1,None]-three[:,[0,2]]
    def check(a):
        return np.max(np.abs(a-target))
    actual=strip(force)
    means=actual.mean(axis=2)
    indicated=strip(seen).mean(axis=2)
    effect=strip(force-reference).mean(axis=2)
    change=step(means)
    following=step(effect)
    residual=effect[:,2]
    absolute=np.max(np.abs(actual-strip(np.stack([goal,goal]))))
    spread=np.ptp(actual,axis=2)
    difference=force[:,WIDTH:]-reference[:,WIDTH:]
    allowance=.25*abs(target)
    metrics=dict(true_error_gf=check(change),indicated_error_gf=check(step(indicated)),
         paired_error_gf=max(check(following),np.max(np.abs(residual))),absolute_gf=absolute,
         return_gf=max(abs(residual)),up_l_gf=change[0,0],down_l_gf=change[0,1],
         up_r_gf=change[1,0],down_r_gf=change[1,1],
         caused_l_gf=effect[0,1],caused_r_gf=effect[1,1],
         ripple_gf=np.max(spread),hold_sd_gf=np.max(np.std(actual,axis=2)),
         transient_gf=np.max(abs(difference-(goal[WIDTH:]-baseline))),
         peak_N=np.max(force)*GF)
    for key,value in (("delivered",force),("indicated",seen)):
        # The reader knows the scheduled edge and candidate size.
        # It does not know direction, case number or no-step history.
        before=last(value[:,:WIDTH])
        for size in SIZES:
            z=value[:,WIDTH:WIDTH+size].mean(axis=1)-before
            metrics.update({f"{key}_{name}_{size}":y for name,y in zip(("l","r"),z,strict=True)})
        response=step(strip(value).mean(axis=2))[:,0]
        metrics[key+"_l_late"],metrics[key+"_r_late"]=response
    if target==0.:return metrics|dict(settled_ms=None,returned_ms=None,strict_ripple=None)
    def settle(a):
        ix=np.flatnonzero(np.max(np.abs(a),axis=0)>allowance)
        return .05*(ix[-1]+1) if len(ix) else 0.
    return metrics|dict(settled_ms=settle(difference[:,:n]-target),
         returned_ms=settle(difference[:,n:]),strict_ripple=int(np.max(spread)<=2*allowance))


def data(y,d):
    j,n=f.base.frames(d)
    use=slice(j-WIDTH,j+2*n)
    actual=np.stack([a.actual[use] for a in y[:2]])/GF
    indicated=np.stack([v[use] for v in f.p.readings(d,y)])/GF
    return actual,indicated


def score(y,r,u,d,spec,reference,scan):
    j,n=f.base.frames(d)
    b=d.moves[1]
    gf=b["step_gf"]
    model=s.pilot.verify(f.BODIES["centre"],spec,d,y,r,u)
    # Probe the errors of the same lift in both directions, applying
    # the original step, contact, holding and transport criteria.
    other,end=reference
    values=evaluate(*data(y,d),end,gf)
    start=int(d.plan.marks()[1])+1900
    slide=0.
    travel=0.
    valid=bool(scan)
    transport=True
    for result in (y,other):
        block=result.block
        transport=transport and bool(f.p.support(block,b)["lift"]) and not block.denied[-1]
        for v in (block.slip_a,block.slip_b):slide=max(slide,np.max(abs(v[start:]-v[start-1])))
        for side in result[:2]:
            for k in ("x","carrier","finger"):travel=max(travel,np.max(abs(side[k])))
            valid=valid and not np.any(side.over) and not np.any(side.digital) and np.min(side.least[j-WIDTH:])>0.
    held=bool(transport and slide<.0001 and travel<=.008)
    legal=bool(model["ok"] and model["domain"] and model["powered"])
    return values|dict(held=int(held),valid=int(valid),legal=int(legal),slip_um=slide*1.e6,
                    stroke_mm=travel*1000.,reason=model["reason"])


def judges(a,base,amount):
    if amount==0.:
        return dict(visible=None,observed=None,causal=None,step=None,complete=None,relative=None)
    limit=.25*abs(amount)
    observed=a["true_error_gf"]<=limit
    causal=a["paired_error_gf"]<=limit
    seen=a["indicated_error_gf"]<=limit
    steady=a["absolute_gf"]<=.25
    step=observed and causal and a["valid"]
    full=bool(step and steady and a["held"] and a["legal"] and base["legal"])
    return dict(visible=int(seen),observed=int(observed),causal=int(causal),step=int(step),
            complete=int(full),relative=int(full and a["absolute_gf"]<=limit))


def series(part,grid,law,sizes,d,scan,prior,anchor):
    j,n=f.base.frames(d)
    original,receipt=anchor
    spec=s.stage.generate(part,d,s.options()[law],prior)
    control=None
    head=None
    for x in [0.]+[x*sign for x in sizes for sign in (1,-1)]:
        step=change(d,x)
        y,r,u=s.stage.run(f.BODIES["centre"],step,spec)
        logs=(*y,r,u)
        prefix=f.histories(logs,j)
        hashes=[data_hash(a.tobytes()) for a in logs]
        key=dict(seed=part.seed,index=part.i,law=law,refine=grid,command_gf=x)
        if x==0.:
            head=prefix
            control=y,data(y,d)[0]
            need(hashes==receipt["signals"][1::2],"zero pulse not identical")
        need(prefix==head,"unexpected activity before the command")
        row=score(y,r,u,step,spec,control,scan)
        if x==0.:zero=row
        row.update(judges(row,zero,x))
        if x==1.:
            need(hashes==receipt["signals"][::2],"original step not identical")
            for k in ("held","step","complete"):
                need(int(original[k])==row[k],"decision differs from 1 gf comparison")
            need(abs(float(original["individual_gf"])-row["absolute_gf"])<1.e-7 and
                 abs(float(original["left_gf"])-row["caused_l_gf"])<1.e-7,"score differs")
        yield rounded(key|row,10),dict(series=hashes,before=prefix)


def main(record=False,resume=False,only=None):
    matched=index()
    sources=source()
    previous=f.anchor()
    cache=OUT/"loaded_step"/data_hash(canonical(sources).encode())[:20]
    cache.mkdir(parents=True,exist_ok=True)
    table=[]
    logs=[]
    jobs=list(panels())
    need(only is None or 0<=only<len(jobs),"panel index")
    for ix,(part,grid,laws,sizes) in enumerate(jobs):
        if only is not None and ix!=only:continue
        prior=s.pilot.prior(previous[part.seed,part.i,"same"][0])
        entry=None
        for name in laws:
            key=part.seed,part.i,grid,name
            path=cache/("_".join(map(str,key))+".json")
            if resume and path.is_file():
                note=json.loads(path.read_text())
                items=note["rows"]
                need(note["hash"]==data_hash(json.dumps(items,allow_nan=False).encode()),"history mismatch")
            else:
                if entry is None:entry=f.settings(part,"same",grid)
                d,scan,_=entry
                items=list(series(part,grid,name,sizes,d,scan,prior,matched[key]))
                path.write_text(json.dumps(dict(rows=items,hash=data_hash(json.dumps(items,allow_nan=False).encode())),allow_nan=False))
            source_row=matched[key][1]
            for (row,log),x in zip(items,[0.]+[v*sign for v in sizes for sign in (1,-1)],strict=True):
                need((row["seed"],row["index"],row["refine"],row["law"])==key and
                     row["command_gf"]==x and log["before"]==items[0][1]["before"],"wrong paired trial")
                if x==0.:need(log["series"]==source_row["signals"][1::2],"prior baseline changed")
                if x==1.:need(log["series"]==source_row["signals"][::2],"prior pulse changed")
                table.append(row)
                logs.append(log)
            print(ix,*key,"complete",sum(int(row["complete"] or 0) for row,_ in items),len(items)-1,flush=True)
    need(sources==source(),"changed during replay")
    if only is None:
        save(EVIDENCE/"loaded_step.csv",tab(table),record)
        save(EVIDENCE/"loaded_step.json",canonical(sources|dict(items=logs)),record)


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    cli.add_argument("--resume",action="store_true")
    cli.add_argument("--only",type=int)
    opt=cli.parse_args()
    main(opt.record,opt.resume,opt.only)
