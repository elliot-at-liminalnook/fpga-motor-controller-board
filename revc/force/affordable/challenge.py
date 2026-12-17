"""Independent evaluation draw for the static station and paired rescue proposal."""
import argparse
import numpy as np
from . import integrate as I,station as S,pairs as P
from .integrate import J,B,lab

# Separate from every freeze, including the initial integration.
FRESH=842915657
STRESS=491205188
LATE=702591383


def compare(i,seed,delay):
    units=[]
    rows=[]
    for d in (2*i,2*i+1):
        a=J.sample(seed,d)
        q,info=S.own(a)
        q=q.modify(law=dict(hold_delay=delay))
        units.append((B.wrap(lab.reference(a)),q))
        for name,p in zip(("reference","guarded"),units[-1]):
            for k in J.PRESS:
                rows.append(dict(pair=i,device=d,design=name,job=k,**I.one(p,k),
                                 **(info if name=="guarded" else {})))
    return rows+P.evaluate(i,seed,devices=units,rate=240.)


def challenger(i):
    return compare(i,FRESH,.20)


def late(i):
    return compare(i,LATE,.80)


def delayed_tests(i):
    return tests(i,delay=.8)


def tests(i,delay=.2):
    a=J.sample(STRESS,i)
    p,info=S.own(a)
    p=p.modify(law=dict(hold_delay=delay))
    ref=B.wrap(lab.reference(a))
    rows=[]
    for name in ("reference","static","no_fit","tare_only","sensor","drift","backing",
                 "gear","wear","noise","compound"):
        for k in (1,3,5):
            if k!=3 and name=="no_fit": continue
            q=ref if name=="reference" else S.disturbances(p,name)
            d=I.one(q,k)
            rows.append(dict(device=i,arm=name,job=k,success=d["success"],trip=d["trip"],
                          error=d.get("relative_gf",d.get("tail_worst_gf")),guard=d["guard"]))
    return rows


if __name__=="__main__":
    cmd=argparse.ArgumentParser(description=__doc__)
    cmd.add_argument("--record",action="store_true")
    cmd.add_argument("--workers",type=int,default=5)
    cmd.add_argument("--stress",action="store_true")
    cmd.add_argument("--late",action="store_true")
    args=cmd.parse_args()
    I.build()
    fn,n=(delayed_tests if args.late else tests,96) if args.stress else (late if args.late else challenger,128)
    I.save(I.ROOT/(fn.__name__+".jsonl"),I.batch(fn,0,n,args.workers),args.record)
