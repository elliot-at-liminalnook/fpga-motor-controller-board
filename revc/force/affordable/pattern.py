"""Compare the order of known calibration contacts and break step-history assumptions.

All measurements are from Haskell 2026, CC BY 4.0. Five *presses* provide
many labeled steps, never just five labels. The jig can arrange the contact
and select a few of its planned points before any force is observed.
"""
import argparse
import csv
import json
import numpy as np
from scipy.optimize import linear_sum_assignment

from . import EVIDENCE, skin as s
from .learn import Head, check
from ..reference import rounded
from ...baseline import save, tab

# Three spherical points and two flat ones in a five-point cross. The
# common version uses normal load and four directions. These are aims,
# matched to the available early programmed points, not new observations.
CROSS=np.asarray([[0.,0.],[4.,0.],[-4.,0.],[0.,4.],[0.,-4.]])
CODES=("history_broad","static","polynomial_broad")


def sites(c):
    path=s.skin_files.FOLDER/"collect"/s.ROUNDS[c.name]/"steps.csv"
    table={}
    with path.open(newline="") as f:
        for r in csv.DictReader(f):
            if r["phase"]=="baseline":
                table[int(r["press"])]=(float(r["off_x_mm"]),float(r["off_y_mm"]))
                if len(table)==48:
                    break
    return table


def match(pool,xy,flat,need_flat):
    distance=np.sum((CROSS[:,None,:]-xy[None,:,:])**2,axis=2)
    cost=distance+1.e5*(flat[None,:]!=np.asarray(need_flat)[:,None])
    i,j=linear_sum_assignment(cost)
    check(len(i)==5 and cost[i,j].max()<1.e5,"no such station")
    return pool[j]


def schedule(c):
    table=sites(c)
    p=c.reset_ids()[:48]
    check(np.array_equal(list(table),p),"fixture sequence")
    xy=np.asarray([table[int(j)] for j in p])
    shapes=c.shape[c.sensor.reset][:48]
    a=np.isin(shapes,s.SAME)
    flat=shapes==s.NEW[1]
    sphere=match(p[a],xy[a],flat[a],[0]*5)
    mixed=match(p,xy,flat,[1,0,0,1,0])
    result={"first":c.supports()[:5],"cross":sphere,"mixed":mixed,"many":p[:20]}
    check(all(len(np.unique(v))==len(v) for v in result.values()),"repeated support")
    return result


def new_time(raw,factor):
    """Sample history faster or slower. A transformation of the measurements,
    not a simulation of mechanically pressing at the new rate."""
    if factor==2:
        return s.Raw(np.column_stack([raw.reset,np.zeros(len(raw.reset),bool)]).ravel(),
                     np.repeat(raw.field,2,axis=0)),np.arange(len(raw.reset))*2+1
    if factor==.5:
        i=np.arange(len(raw.reset))
        relative=i-np.maximum.accumulate(np.where(raw.reset,i,0))
        return s.Raw(raw.reset[relative%2==0],raw.field[relative%2==0]),np.flatnonzero(relative%2==0)
    return raw,np.arange(len(raw.reset))


def shifted(c,model,kind,experiment):
    mode=kind.split("_")[0]
    raw,ix=new_time(c.sensor,{"double":2,"thin":.5}.get(experiment,1))
    x=s.features(raw,mode,"old" if experiment=="old" else "new")
    pred=np.maximum(0.,model(x)[:,0])
    if experiment=="thin":
        # No future samples. Keep the latest delivered estimate.
        read=np.searchsorted(ix,np.arange(len(c.id)),side="right")-1
    else:
        read=ix
    return pred[read],s.adjustment(raw,pred,"old" if experiment=="old" else "new")[read]


def run(stage,record):
    s.skin_files.verify()
    encoded=json.loads((EVIDENCE/"skin_models.json").read_text())
    results=[]
    configs={}
    for key in s.DEVELOP if stage=="develop" else s.TEST:
        c=s.capture(key)
        later=key in ("g2","g3")
        query=np.ones(len(c.id),bool) if later else c.id>c.reset_ids()[47]
        if not later:
            plan=schedule(c)
        for kind in CODES:
            model=Head.load(encoded[kind])
            nominal,w=s.predictions(c,kind.split("_")[0],model)
            if not later:
                configs[kind]={}
                for ordering,refs in plan.items():
                    mask=c.wanted()&np.isin(c.id,refs)
                    check(not (mask&query).any(),"support leaked into test")
                    for method in ("scalar","residual"):
                        params=s.adapt(nominal,w,c.load[mask],mask,method)
                        configs[kind][ordering,method]=(params,int(mask.sum()),list(map(int,refs)))
            for change in (("same","old","double","thin") if kind=="history_broad" else ("same",)):
                if change=="same":
                    pred,control=nominal,w
                else:
                    pred,control=shifted(c,model,kind,change)
                for (order,law),(params,n,ids) in configs[kind].items():
                    y=s.calibrated(pred,control,params)
                    for result in s.score(c,y,query):
                        results.append(rounded(dict(copy=key,name=kind,ordering=order,law=law,
                            change=change,labels=n,presses_used=" ".join(map(str,ids)),**result)))
        print(key,len(results),flush=True)
    save(EVIDENCE/("pattern_"+stage+".csv"),tab(results),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage",choices=("develop","test"))
    p.add_argument("--record",action="store_true")
    args=p.parse_args()
    run(args.stage,args.record)
