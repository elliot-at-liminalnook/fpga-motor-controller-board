"""Does pooling on four nominally identical drives rescue calibration?

Freeze the method and use the authors' validation records as new trials.
The prior exploration used their test split. The training split stays fixed.
"""
import argparse
import json
import numpy as np
from . import push,EVIDENCE
from .learn import Head,check
from .effort import datasets,protocol,average_row,measures,predict
from ...baseline import save,tab


def pooled(samples,policy):
    torque=samples[:,:4]
    signal=samples[:,4:8]
    gain=np.sqrt(np.sum(signal**2)/np.sum(torque**2))
    offset=(signal-torque*gain).mean(axis=0)
    return push.Map(gain*np.eye(4),np.eye(4)/75.**2,offset,4,policy,4,.25)


def run(record=False):
    data=[(x,y) for x,y in datasets() if y.platform=="gauge"]
    weights=json.loads((EVIDENCE/"nad_gauge.json").read_text())
    rows=[]
    detail=[]
    params={}
    for study in ("repeat","x","y","z"):
        train=[(x,y) for x,y in data if protocol(y,"gauge",study)=="fit"]
        free=push.free_prediction(train)
        for split in ("test","validation"):
            b=[(x,y) for x,y in data if y.split==split and
                   (study=="repeat" or y.job.startswith(study))]
            check(len(b)==(12 if study=="repeat" else 4),"wrong split size")
            check(not set(y.source for x,y in train)&set(y.source for x,y in b),"leak")
            def score(name,chosen,predictions):
                tag=split+"-"+name
                detail.extend(measures(chosen,study,"gauge",tag,predictions))
                for key in ("loaded","empty"):
                    row=average_row(key,"gauge",study,tag,train,chosen,predictions)
                    if row:
                        rows.append(row)
            for name in ("neural","current","linear"):
                fit=Head.load(weights[f"{study}/{name}"])
                score(name,b,[predict(x,fit,name,3) for x,y in b])
            for policy in ("estimate","replay"):
                samples=push.target(train,free,push.matched(train) if policy=="replay" else None)
                ref=push.matched(b) if policy=="replay" else None
                chosen=[(x,y) for x,y in b if not ref or not y.control]
                for mode,model in (("separate",push.estimate(samples,policy,4)),
                                   ("both",push.estimate(samples,policy,8)),
                                   ("pool",pooled(samples,policy))):
                    if mode=="pool":
                        params[study+"/"+policy]=model.pack()
                    pred=[model.predict(x,free,ref[y.source] if ref else None) for x,y in chosen]
                    score(policy+"-"+mode,chosen,pred)
    save(EVIDENCE/"share.csv",tab(rows),record)
    save(EVIDENCE/"share_detail.csv",tab(detail),record)
    save(EVIDENCE/"share.json",json.dumps(params,separators=(",",":"),
                             sort_keys=True,allow_nan=False)+"\n",record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    run(p.parse_args().record)
