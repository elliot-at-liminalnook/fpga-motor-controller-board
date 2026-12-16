"""Resolve the centring and delicate squeeze conflict, then try a sideways push."""
import argparse
import numpy as np

from ..baseline import save,tab
from ..held import need
from . import EVIDENCE,OUT,GF
from .finger import FS
from .flight import rows
from .hoist import setup,sets,SEED
from .pinch import MOTION
from .reference import rounded
from .transfer import smooth

OTHER=5851843
CAP=dict(low_share=.02)
FIXED=dict(balance_fraction=.02)


def tune(i,seed=OTHER,law=CAP,adjust=None):
    s=setup(i,"staged",seed=seed)
    s.rule|=law
    if adjust: adjust(s)
    return s


def paired(seed,law,label,n=30):
    all_rows=[]
    for i in range(n):
        s=tune(i,seed,law)
        s.meta["method"]=label
        r=rows(s)
        for x in r:
            x["touch_ok"]=int(not x["premature"])
        all_rows+=r
    return all_rows,list(sets(all_rows))


def push(i,law=CAP,seed=OTHER,side=.20):
    # Apply a lateral load after lifting finishes. No change in mean
    # requested grip. The external step is omitted during the push.
    s=tune(i,seed,law)
    m=s.moves[1]
    k=m["at"]
    n=m["count"]
    e=k+2*n
    for u in s.commands:
        u[k:k+n,0]=u[k-1,0]
    t=(np.arange(len(s.path))-k)/FS
    w=side*(smooth(t/.035,5)-smooth((t-.2)/.035,5))
    s.path[:,list(MOTION).index("side")]=w
    a,b,z=s.run(e)
    reference=np.mean(z.center[k-900:k])
    shift=z.center[k:e]-reference
    mid=slice(k+n-900,k+n)
    p=.5*(a.actual+b.actual)
    h=z.height[k:e]
    def mean(x): return np.mean(x[mid])
    reach=max(max(abs(y.x)) for y in (a,b))
    return rounded(dict(i=i,seed=seed,mass_g=s.block["mass"]*1000.,side_N=side,
        method="scaled" if law==CAP else "fixed",height_mm=min(h)*1000.,
        carried=int(min(h)>.018 and reach<.008 and not z.denied[-1]),
        travel_mm=reach*1000.,peak_mm=max(abs(shift))*1000.,
        final_mm=np.mean(shift[-900:])*1.e3,
        imbalance_N=mean(b.actual-a.actual),bias_N=mean(z.split_N),
        highest_N=max(abs(z.split_N[k:e])),
        residual_mN=(side-mean(b.actual-a.actual))*1.e3,
        mean_gf=(mean(p)-4.)/GF,return_gf=(np.mean(p[e-900:e])-4.)/GF),8)


def main(record):
    examples=[]
    table=[]
    for seed,label,law in ((SEED,"scaled",CAP),(OTHER,"new",CAP),(OTHER,"wide",{})):
        group,total=paired(seed,law,label)
        examples+=group
        table+=total
        print(label,*(r["each"] for r in total),*(total[0][k] for k in
              ("height","entry","early","denied","work","mean_all","total")),flush=True)
    need(sum(r["n"] for r in table)==len(examples),"grip score coverage")
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"share_all.csv").write_text(tab(examples))
    save(EVIDENCE/"share.csv",tab(table),record)
    stress=[push(i,law=law) for i in range(10) for law in (CAP,FIXED)]
    save(EVIDENCE/"push.csv",tab(stress),record)
    for k in ("scaled","fixed"):
        a=[r for r in stress if r["method"]==k]
        print(k,sum(r["carried"] for r in a),
              *(round(max(abs(r[key]) for r in a),4) for key in
                ("residual_mN","peak_mm","final_mm","mean_gf")))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
