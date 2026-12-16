"""Hold out an additional set of fingers until the startup design is fixed."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import numpy as np

from . import duration as d,OUT,EVIDENCE,GF
from .reference import rounded
from ..held import need,data_hash,digest,canonical
from ..baseline import save,tab

p=d.p
r=p.r
m=p.m
SEED=87126121
NOISE=618703
CASES=tuple((i,1) for i in range(12))+((0,4),(1,4))


def source():
    return dict(algorithm=d.source(),prior=digest(EVIDENCE/"duration.json"),
            study=digest(Path(__file__)),seed=SEED,noise=NOISE,fixtures=[list(v) for v in CASES])


def unchanged(mean):
    # Separate unmodified executable. No preview input or table.
    anchors={}
    with r.build.active("arm") as (_,info):
        for i,grid in CASES:
            fixture=r.fixture(i,SEED,grid)
            for factor in ((1.,) if grid!=1 else (1.,.8,1.25)):
                for sign in (1,-1):
                    y,_,_=r.execute(fixture,factor,sign,sign*mean,2,seed=NOISE)
                    anchors[i,sign,grid,factor]=(None,dict(history=data_hash(y.tobytes())))
            print("matched reference",i,grid,flush=True)
    return anchors,info


def main(record=False):
    before=source()
    _,learned=m.originals()
    mean=learned["arm"]
    anchors,earlier=unchanged(mean)
    rows=[]
    receipts=[]
    with TemporaryDirectory(dir=OUT) as tmp:
        header=Path(tmp)/"opening.hpp"
        header.write_text(m.LAYERS.read_text().replace("1600",str(d.SPAN)))
        old=r.execute
        scores={}
        def measure(*args,**kwargs):
            y,n,event=old(*args,**kwargs)
            x=(y.actual[n:]-y.request[n:])/GF
            error=np.linalg.norm(x.reshape(37,400),axis=1)/20.
            scores[data_hash(y.tobytes())]=error
            return y,n,event
        with patch.object(m,"SEED",SEED),patch.object(m,"REPLAY",NOISE),\
             patch.object(m,"SPAN",d.SPAN),patch.object(m,"LAYERS",header),\
             patch.object(m,"revise",d.update),patch.object(r,"execute",measure),p.active() as (enter,build):
            for i,grid in CASES:
                scores.clear()
                trial=p.series(i,grid,enter,mean,anchors)
                for data,signals in trial["items"]:
                    if data["round"] not in (-1,m.ROUNDS):continue
                    periods=scores[signals["series"]]
                    need(data["entire"]==int(data["reached"] and max(periods)<=.25),"wrong full-wave verdict")
                    rows.append(rounded(data|dict(worst_gf=max(periods),period=int(np.argmax(periods))+1,
                            missed=int(np.sum(periods>.25))),10))
                receipts.append(trial)
                print("held",i,grid,sum(a["entire"] for a,b in trial["items"] if a["round"]==6 and a["scale"]==1),flush=True)
    need(source()==before and len(rows)==152,"incomplete holdout")
    save(EVIDENCE/"new_fingers.csv",tab(rows),record)
    save(EVIDENCE/"new_fingers.json",canonical(before|dict(reference=earlier,build=build,episodes=receipts)),record)


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--record",action="store_true")
    main(cmd.parse_args().record)
