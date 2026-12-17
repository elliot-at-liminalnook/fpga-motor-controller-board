"""How dependent is the learned result on the assumed installed gain spread?"""
import argparse,json
import numpy as np
from . import personalize as L,integrate as I,station as S

SEED=819286791


def compare(i):
    rng=np.random.default_rng([6392,SEED,i])
    base=I.J.sample(SEED,i)
    # Idealized mounted cell. The specified errors are limits, not a distribution.
    # The second population adds 1% rms installation scatter on the same draws.
    cell=dict(beta=1.+.001*rng.uniform(-1,1),nonlin=.390*I.GF*rng.uniform(-1,1))
    rows=[]
    models={k:L.learn.Head.load(v) for k,v in json.loads((I.ROOT/"trained.json").read_text()).items()}
    for name,spec in (("tight",cell),("mounted",cell|dict(beta=cell["beta"]*(1.+.01*rng.normal()))),
                      ("wide",None)):
        for unscaled in (True,False):
            q,info=S.own(base,spec,unscaled)
            q=q.modify(law=dict(hold_delay=.80))
            for arm in (["nominal"] if unscaled else ["personal","network"]):
                p=L.controller(models,q,arm)
                for k in (3,5):
                    d=I.one(p,k)
                    rows.append(dict(device=i,arm=arm,scenario=name,job=k,success=d["success"],
                              trip=d["trip"],absolute_N=d.get("absolute_N"),pick=info["pick"]))
    return rows


def summary(rows):
    for name in ("tight","mounted","wide"):
        for k in (3,5):
            counts=[]
            for arm in ("nominal","personal","network"):
                q=[x for x in rows if x["job"]==k and x["scenario"]==name and x["arm"]==arm]
                I.check([x["device"] for x in q]==list(range(96)),"missing trial")
                counts.append((sum(x["success"] for x in q),sum(x["trip"] for x in q)))
            print(name,k,counts)


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--record",action="store_true")
    args=cmd.parse_args()
    I.build()
    rows=I.batch(compare,0,96,5)
    summary(rows)
    I.save(I.ROOT/"span.jsonl",rows,args.record)
