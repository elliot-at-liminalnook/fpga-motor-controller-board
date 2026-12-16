"""Evaluate a differential moving coil on the same free lifts as the locked fingers.

The linear screen chooses the initial feedback gains. The comparison
uses the full drives and sensors. It retains the unstable trial.
"""
from dataclasses import asdict,replace
from pathlib import Path
import argparse
import csv
import json
import numpy as np

from . import level_trial as pilot,leveling as stage,free_lift as f,grip_modes as m,OUT,EVIDENCE
from .reference import rounded
from ..held import need,data_hash,digest,canonical,Mismatch
from ..baseline import tab,save


def frames():
    receipt=json.loads((EVIDENCE/"turning.json").read_text())
    logs=receipt.pop("signals")
    need(receipt==f.fingerprint(),"free lift reference has changed")
    with (EVIDENCE/"turning.csv").open() as file:
        pairs={(*f.index_of(row),int(row["refine"]),row["body"]):(row,h)
                for row,h in zip(csv.DictReader(file),logs,strict=True)}
    need(len(pairs)==324,"wrong number of free lifts")
    return pairs


def options():
    first=pilot.plan()
    law=first["search"]
    live=first["live"]
    return {n:first[n] for n in ("locked","original","stationary","cancel","integral",
                "damp","zero","mark","filtered","filtered_fast","filtered_slow","filtered_soft",
                "search","search_flow","search_fine","search_prior","late","tick","guide","rough",
                "latched","backwards","blackout","live","blind_flow","copper","wound")}|dict(
        angle=replace(law,correct=False),coarse=replace(law,stage=3.175e-6),
        confused=replace(law,polarity=-1),missed=replace(law,bias=100.e-6),
        delayed=replace(law,period=800,delay=700),
        lost=replace(law,cutoff=.485),dim=replace(law,error=4.),
        distorted=replace(first["search_flow"],drift=30.e-6),
        pause=replace(law,end=.070),
        dim2=replace(live,right_scale=.98),dim10=replace(live,right_scale=.90),
        sum_error=replace(live,walk=2.e-6),dim_both=replace(live,amplify=.9))


def plans():
    for seed in (f.p.FRESH,f.base.FRESH):
        for part in f.base.panel(seed):
            if part.level!=4.5:continue
            special=(seed,part.i) in f.LIMITS
            items=["locked","search","angle","search_flow","search_prior","search_fine","coarse","live","dim2","dim10","sum_error","copper","wound"]
            if special:
                items+=["original","stationary","cancel","integral","damp","zero","mark",
                        "filtered","filtered_slow","filtered_fast","filtered_soft",
                        "missed","confused","lost","delayed","dim","distorted","pause","tick","late","guide","rough",
                        "latched","backwards","blackout","blind_flow","dim_both"]
            yield part,"same",1,"centre",items
            for end in ("left","right"):
                yield part,"same",1,end,["locked","search","angle"]
            if special:
                yield part,"tracked",1,"centre",["locked","search","search_flow"]
                for name in ("top","bottom","light","broad","early"):
                    yield part,"tracked",1,name,["locked","search"]
    for seed,ix in f.LIMITS:
        part=f.article(ix,seed)
        for name in ("centre","right"):
            yield part,"same",4,name,["locked","search","angle","live","copper"]


def sources():
    return dict(locked=f.fingerprint(),mechanism=stage.identity(),
        method=digest(Path(__file__)),pilot=digest(Path(pilot.__file__)),
        dynamics=digest(Path(m.__file__)),inputs={n:digest(EVIDENCE/n) for n in
              ("turning.json","turning.csv","repeat_pose.csv","grip_modes.csv","grip_modes.json")},
        laws={k:asdict(v) for k,v in options().items()})


def case_key(part,pose,grid,location):
    return part.seed,part.i,pose,grid,location


def batch(part,pose,grid,location,labels,reference,old):
    laws=options()
    d,scan,remaining=f.settings(part,pose,grid)
    body=f.BODIES[location]
    prior=pilot.prior(old)
    before,signals=reference
    prefix=None
    need(labels[0]=="locked" and len(labels)==len(set(labels)),"missing control")
    for name in labels:
        spec=stage.generate(part,d,laws[name],prior)
        params=dict(values={k:(v.item() if isinstance(v,np.generic) else v)
                            for k,v in spec.spec.items()},noise=data_hash(spec.noise.tobytes()))
        try:
            row,past,log=pilot.read_pair(part,pose,remaining,scan,body,d,spec,
                                       signals if name=="locked" else None)
        except Mismatch as exc:
            if str(exc)!="angle outside study" or name=="locked":raise
            # The plane model refuses rotations past 0.27 rad. No outcome
            # telemetry for this pair survives the failed integration.
            lost=dict(law=name,body=location,refine=grid,prior_deg=prior,seed=part.seed,
                      index=part.i,strategy=pose,remaining_deg=remaining,scan=int(scan),
                      complete=0,domain=0)
            yield rounded(lost,10),dict(parameters=params,failure=str(exc))
            continue
        if name=="locked":
            prefix=past
            for k in ("complete","held","step","full_mean","individual_gf","worst","average_gf",
                      "swing_deg","minimum_mm","release","slip_um"):
                need(float(row[k])==float(before[k]),"control mismatch "+k)
        need(prefix==past,"feedback changed a signal before unlock")
        need(abs(abs(row["half_gf"])+abs(row["common_gf"])-row["individual_gf"])<1.e-6,
               "force accounting")
        key=dict(law=name,body=location,refine=grid,prior_deg=prior)
        yield rounded(key,10)|row,dict(parameters=params,prefix=past,signals=log)


def main(record=False,resume=False,only=None):
    expected=frames()
    old=f.anchor()
    identity=sources()
    directory=OUT/"level"/data_hash(canonical(identity).encode())[:20]
    directory.mkdir(parents=True,exist_ok=True)
    names=list(plans())
    need(only is None or 0<=only<len(names),"comparison index out of bounds")
    table=[]
    manifest=[]
    for j,(part,pose,grid,place,choices) in enumerate(names):
        if only is not None and only!=j:continue
        key=case_key(part,pose,grid,place)
        path=directory/("_".join(map(str,key))+".json")
        if resume and path.is_file():
            data=json.loads(path.read_text())
            need(data["hash"]==data_hash(json.dumps(data["rows"],allow_nan=False).encode()),"incomplete item")
            items=data["rows"]
        else:
            items=list(batch(part,pose,grid,place,choices,expected[key],old[key[:3]][0]))
            path.write_text(json.dumps(dict(rows=items,hash=data_hash(json.dumps(items,allow_nan=False).encode())),allow_nan=False))
        for (row,log),name in zip(items,choices,strict=True):
            need((*f.index_of(row),row["refine"],row["body"])==key and row["law"]==name,
                    "saved item for another condition")
            if name=="locked":
                need(log["signals"][:8]==expected[key][1],"reference has changed")
                prefix=log["prefix"]
            failure=log.get("failure","")
            if failure:
                need(failure=="angle outside study" and not row["complete"] and not row["domain"]
                     and set(log)=={"parameters","failure"},"unexpected missing pair")
            else:need(prefix==log["prefix"],"unmatched article")
            print(j,*key,name,*[row.get(k) for k in ("complete","held","step","domain","ok","reason",
                   "individual_gf","half_gf","slide_mm","slip_um","peak_A","delay_uJ")],failure,flush=True)
            table.append(row|dict(failure=failure))
            manifest.append(log)
    need(sources()==identity,"source changed during comparison")
    if only is None:
        save(EVIDENCE/"level.csv",tab(table),record)
        save(EVIDENCE/"level.json",canonical(identity|dict(items=manifest)),record)


if __name__=="__main__":
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument("--record",action="store_true")
    args.add_argument("--resume",action="store_true")
    args.add_argument("--only",type=int)
    kw=args.parse_args()
    main(kw.record,kw.resume,kw.only)
