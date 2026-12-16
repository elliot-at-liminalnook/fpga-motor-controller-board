"""Can a shared scale route a sensor to the right response curve?

Exploratory follow-up on already inspected outcomes. Separate the fitted
points, diagnostic presses and withheld later contacts. Reference observations
are used only at the station. Measurements from K. Haskell, CC BY 4.0.
"""
import argparse
import json
import numpy as np

from . import EVIDENCE, elastic_memory as em, pattern as pat, skin as s
from .learn import check,train, Head
from ..reference import rounded
from ...baseline import save,tab

STIFF=("I1","I2","I3","J1","J2")


def other():
    xs,ys=[],[]
    rng=np.random.default_rng(47320)
    for key in STIFF:
        c=s.capture(key)
        pool=np.flatnonzero(c.wanted())
        ix=rng.choice(pool,5400 if key.startswith("I") else 8100)
        xs.append(em.features(c.sensor,"spring")[ix])
        ys.append(c.load[ix])
    return train(np.vstack(xs),np.concatenate(ys),hidden=(24,12),cycles=32,seed=3230,
                 step=.006,batch=512,delta=1.5)


def rms(error):
    return np.sqrt(np.mean(error**2))


def identify(signals,truth):
    """For each sensor return mean error before fitting and bounded gain."""
    check(signals.shape==(len(truth),2),"two fixed templates")
    gain=np.clip((50000.+signals.T@truth)/(50000.+np.sum(signals**2,axis=0)),.5,2.)
    pre=np.sqrt(np.mean((signals-truth[:,None])**2,axis=0))
    return gain,pre


def schedule(c,order):
    points=pat.schedule(c)[order]
    pre=c.reset_ids()[:48]
    available=pre[~np.isin(pre,points)]
    reserve=[]
    for shape in s.SAME+s.NEW:
        possible=c.id[c.sensor.reset&(c.shape==shape)&np.isin(c.id,available)]
        check(len(possible)>=2,"check needs a second location")
        reserve.extend(possible[:2])
    mask=c.wanted()
    a=np.isin(c.id,points)&mask
    b=np.isin(c.id,reserve)&mask
    q=c.id>pre[-1]
    check(not np.any((a&b)|((a|b)&q)),"test leak")
    return a,b,q


def study():
    s.skin_files.verify()
    base=json.loads((EVIDENCE/"elastic_memory.json").read_text())
    models=[Head.load(base["spring"]),other()]
    rows=[]
    for k in ("d2","f","g","g2","g3","K"):
        c=s.capture(k)
        x=em.features(c.sensor,"spring")
        z=np.maximum(0.,np.column_stack([m(x)[:,0] for m in models]))
        for order in ("cross","mixed"):
            a,b,q=schedule(c,order)
            gain,pre=identify(z[a],c.load[a])
            choice=int(pre.argmin())
            # Reject at coarse 20 gf RMS. Other rows retain predictions even
            # on a rejected candidate for explicit counterfactual analysis.
            for name,selected,scale in [("one",0,1.),("gain",0,gain[0]),
                                        ("choose",choice,1.),("both",choice,gain[choice])]:
                pred=np.clip(z[:,selected]*scale,0.,350.)
                cv=rms(pred[b]-c.load[b])
                for stat in s.score(c,pred,q):
                    rows.append(rounded(dict(copy=k,order=order,strategy=name,selected=selected,
                         gain=scale,soft_fit_gf=pre[0],stiff_fit_gf=pre[1],check_gf=cv,
                         accept=int(cv<=20.),**stat)))
    return rows,models[-1].pack()


def run(record=False):
    rows,model=study()
    save(EVIDENCE/"material.csv",tab(rows),record)
    save(EVIDENCE/"stiff.json",json.dumps(model,separators=(",",":"),sort_keys=True,allow_nan=False)+"\n",record)
    for r in rows:
        if r["group"]=="all" and r["strategy"]=="both":
            print(r["copy"],r["order"],r["selected"],r["gain"],r["check_gf"],r["accept"],r["rms_gf"])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    run(p.parse_args().record)
