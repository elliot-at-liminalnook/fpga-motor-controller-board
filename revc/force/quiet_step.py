"""Can extra settling time or holding the vertical reference help under load?

Vary motion and time separately. Do not change the precision tests.
Both motors, the slide servo and stop checks run throughout the dwell.
"""
from dataclasses import replace
from pathlib import Path
import argparse
import csv
import json
import numpy as np

from . import loaded_step as e, EVIDENCE, OUT
from .weights import exposure
from .reference import rounded
from ..held import need,digest,canonical,data_hash
from ..baseline import save,tab

s=e.s
f=s.f
FS=f.FS
CASES={"freeze":("pause",0),"wait":("search",4000),"both":("pause",4000)}
SIZES=(0.,.25,-.25,.1,-.1)


def delay(d,n):
    """Extend the stationary lifted hold before the loaded command."""
    if n==0:return d
    m,_=f.base.frames(d)
    def extend(q):
        return np.vstack((q[:m],np.repeat(q[m-1:m],n,axis=0),q[m:]))
    moves=[step.copy() for step in d.moves]
    for step in moves[1:]:step["at"]+=n
    signals=tuple(extend(a) for a in d.commands)
    for key,u,w in zip(("left_cell","right_cell"),signals,d.commands,strict=True):
        u[:,list(f.INPUT).index("temperature")],u[:,list(f.INPUT).index("thermometer")]=exposure(len(u),d.meta[key])
        need(np.array_equal(u[:m],w[:m]),"extra dwell changed previous exposure")
    a=replace(d,commands=signals,path=extend(d.path),moves=moves,plan=replace(d.plan,during=d.plan.during+n/FS))
    need(len(a.path)==a.plan.marks()[-1] and f.base.frames(a)[0]==m+n,"wrong dwell length")
    return a


def slide(part,d,name,n):
    """Keep the marked fixture's optical offset independent of run duration."""
    o=s.options()[name]
    need(name in ("pause","search") and o.observation=="mark" and not o.walk
         and not o.drift and o.error==1. and not o.bias,"unrecognized optical law")
    old=s.stage.generate(part,d,o)
    if not n:return old
    rng=np.random.default_rng([part.i,part.seed,19371])
    first=rng.standard_normal(old.noise.shape)*[1.e-6,1.e-6,.1e-6,.00065]
    shift=rng.uniform(-5.,5.,2)*1.e-6
    first[:,:2]+=shift
    need(np.array_equal(first,old.noise),"optical history changed")
    more=rng.standard_normal((n,4))*[1.e-6,1.e-6,.1e-6,.00065]
    more[:,:2]+=shift
    return replace(old,noise=np.vstack((first,more)),spec=old.spec|dict(active_end=old.spec["active_end"]+n))


def source():
    return dict(loaded=e.source(),evidence={k:digest(EVIDENCE/("loaded_step."+k)) for k in ("csv","json")},
                script=digest(Path(__file__)),recipe={k:list(v) for k,v in CASES.items()},sizes=list(SIZES))


def reference():
    with (EVIDENCE/"loaded_step.csv").open() as stream:
        rows=list(csv.DictReader(stream))
    log=json.loads((EVIDENCE/"loaded_step.json").read_text())
    items=log.pop("items")
    need(log==e.source(),"stale step trials")
    return {(int(q["seed"]),int(q["index"])):z["before"] for q,z in zip(rows,items,strict=True)
               if q["refine"]=="1" and q["law"]=="search" and float(q["command_gf"])==0.}


def runs(part,name,d,scan,prior):
    controller,n=CASES[name]
    trial=delay(d,n)
    setting=slide(part,d,controller,n)
    j,_=f.base.frames(trial)
    cut=f.base.frames(d)[0]
    stop=setting.spec["active_end"]
    for x in SIZES:
        scene=e.change(trial,x)
        y,r,u=s.stage.run(f.BODIES["centre"],scene,setting)
        logs=(*y,r,u)
        old=f.histories(logs,cut if stop>=cut else stop)
        at_pulse=f.histories(logs,j)
        before=f.histories(logs,cut-1400)
        need(stop>j or (j-stop==1400 and np.ptp(u.ref[stop-1:])==0.),"reference moved")
        if x==0.:
            zero=y,e.data(y,scene)[0]
            pre=at_pulse
        if stop>=cut:need(prior==old,"delaying response changed the approach")
        need(at_pulse==pre,"motion before command")
        row=e.score(y,r,u,scene,setting,zero,scan)
        if x==0.:raw=row
        row.update(e.judges(row,raw,x))
        windows=np.concatenate([np.arange(k-900,k) for k in (j,j+4000,j+8000)])
        row.update(ref_um=np.ptp(u.ref[windows])*1.e6,
                   swing_um=np.ptp(u.travel[windows])*1.e6,
                   angle_deg=np.rad2deg(np.ptp(r.mid[windows])))
        fields=dict(seed=part.seed,index=part.i,name=name,command_gf=x)
        yield rounded(fields|row,10),dict(approach=before,prior=old,before=pre,
              series=[data_hash(z.tobytes()) for z in logs])


def main(record=False,resume=False,only=None):
    sources=source()
    earlier=reference()
    folder=OUT/"quiet_step"/data_hash(canonical(sources).encode())[:20]
    folder.mkdir(parents=True,exist_ok=True)
    results=[]
    evidence=[]
    for i,(part,grid,_,_) in enumerate(e.panels()):
        if grid!=1 or (only is not None and i!=only):continue
        expected=earlier[part.seed,part.i]
        common=base=None
        for name in CASES:
            path=folder/f"{part.seed}_{part.i}_{name}.json"
            if resume and path.is_file():
                saved=json.loads(path.read_text())
                data=saved["items"]
                need(saved["hash"]==data_hash(json.dumps(data,allow_nan=False).encode()),"cache mismatch")
            else:
                if base is None:base=f.settings(part,"same")[:2]
                data=list(runs(part,name,*base,expected))
                path.write_text(json.dumps(dict(items=data,hash=data_hash(json.dumps(data,allow_nan=False).encode())),allow_nan=False))
            for (row,recording),size in zip(data,SIZES,strict=True):
                need((row["seed"],row["index"],row["name"],row["command_gf"])==(part.seed,part.i,name,size),
                     "wrong case")
                if common is None:common=recording["approach"]
                need(recording["approach"]==common,"different early motion")
                if name!="freeze":need(recording["prior"]==expected,"different previous motion")
                results.append(row)
                evidence.append(recording)
            print(i,name,sum(int(q["complete"] or 0) for q,_ in data),flush=True)
    if only is None:
        need(len(results)==360 and source()==sources,"incomplete sweep")
        save(EVIDENCE/"quiet_step.csv",tab(results),record)
        save(EVIDENCE/"quiet_step.json",canonical(sources|dict(items=evidence)),record)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record",action="store_true")
    parser.add_argument("--resume",action="store_true")
    parser.add_argument("--only",type=int)
    opts=parser.parse_args()
    main(opts.record,opts.resume,opts.only)
