"""Can observed stability tell a loaded grip when to make a small correction?"""
import argparse
import csv
from pathlib import Path
import json
import numpy as np

from ..baseline import save,tab
from ..held import canonical,data_hash,digest,need
from . import quiet_step as q,loaded_motion as m,GF,EVIDENCE,OUT
from .reference import rounded

e=q.e
s=q.s
f=q.f
MOMENTS=(0,100,200,400)
SIZES=(0.,.1,-.1)
THRESHOLD=.025


def ready(history):
    need(history.shape==(2,1800) and np.isfinite(history).all(),"two pressure windows")
    earlier=history[:,:900].mean(axis=1)
    latest=history[:,900:].mean(axis=1)
    return float(np.max(np.abs(latest-earlier)))


def times():
    with (EVIDENCE/"loaded_motion.csv").open() as stream:
        sheet=list(csv.DictReader(stream))
    receipt=json.loads((EVIDENCE/"loaded_motion.json").read_text())
    proof=receipt.pop("items")
    need(receipt==m.source(),"different loaded controls")
    return {(int(r["index"]),float(r["command_gf"])):log["series"]
            for r,log in zip(sheet,proof,strict=True) if float(r["bump_um"])==0.}


def source():
    return dict(dependency=q.source(),motion=m.source(),script=digest(Path(__file__)),
          controls=digest(EVIDENCE/"loaded_motion.json"),lag=list(MOMENTS),size=list(SIZES),band=THRESHOLD)


def run(part,anchors):
    original,valid,_=f.settings(part,"same")
    earlier={}
    selected=None
    for ms in MOMENTS:
        n=ms*20
        d=q.delay(original,n)
        spec=q.slide(part,original,"search",n)
        j,length=f.base.frames(d)
        evidence=[]
        rows=[]
        for x in SIZES:
            scene=e.change(d,x)
            y,r,u=s.stage.run(f.BODIES["centre"],scene,spec)
            signals=(*y,r,u)
            logs=[data_hash(z.tobytes()) for z in signals]
            if ms==0:need(logs==anchors[part.i,x],"unchanged motions")
            before=f.histories(signals,j)
            estimate=np.stack([a[j-1800:j] for a in f.p.readings(d,y)])/GF
            amount=ready(estimate)
            if x==0.:
                for cut,prev in earlier.items():
                    need(prev==f.histories(signals,cut),"wait changed previous motion")
                earlier[j]=before
                reference=y,e.data(y,d)[0]
                drift=amount
                if selected is None and (amount<=THRESHOLD or ms==MOMENTS[-1]):selected=ms
            need(amount==drift and before==earlier[j],"future command changed past decision")
            score=e.score(y,r,u,scene,spec,reference,valid)
            if x==0.:control=score
            decision=e.judges(score,control,x)
            item=dict(seed=part.seed,index=part.i,wait_ms=ms,command_gf=x,
                      drift_gf=drift,quiet=int(drift<=THRESHOLD),chosen=int(selected==ms))
            for key in ("true_error_gf","paired_error_gf","indicated_error_gf","absolute_gf","ripple_gf",
                        "slip_um","valid","legal","held"):
                item[key]=score[key]
            rows.append(rounded(item|decision,10))
            evidence.append(dict(series=logs,prefix=before,observations=data_hash(estimate.tobytes())))
        yield from zip(rows,evidence,strict=True)


def main(record=False,resume=False):
    prior=times()
    spec=source()
    path=OUT/"hold_timing"/data_hash(canonical(spec).encode())[:20]
    path.mkdir(exist_ok=True,parents=True)
    sheet=[]
    records=[]
    for part in f.base.panel(m.SEED):
        saved=path/(str(part.i)+".json")
        if resume and saved.is_file():
            cached=json.loads(saved.read_text())
            items=cached["items"]
            need(data_hash(canonical(items).encode())==cached["hash"],"cache mismatch")
        else:
            items=list(run(part,prior))
            saved.write_text(json.dumps(dict(items=items,hash=data_hash(canonical(items).encode())),allow_nan=False))
        for row,evidence in items:
            need(row["index"]==part.i,"wrong object")
            sheet.append(row)
            records.append(evidence)
        print(part.i,[(q["wait_ms"],round(q["drift_gf"],4),q["chosen"]) for q,_ in items if not q["command_gf"]],flush=True)
    need(len(sheet)==144 and spec==source(),"incomplete study")
    save(EVIDENCE/"hold_timing.csv",tab(sheet),record)
    save(EVIDENCE/"hold_timing.json",canonical(spec|dict(records=records)),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--resume",action="store_true")
    main(**vars(p.parse_args()))
