"""New hands with stiffness variation and less traction."""
import argparse
import numpy as np

from ..baseline import save,tab
from . import EVIDENCE
from .reference import rounded
from .take_weight import DRIFT,STEADY,compare

FRESH=6305941


def conditions():
    rng=np.random.default_rng(FRESH)
    for n in range(12):
        k=float(np.exp(rng.uniform(np.log(1050.),np.log(5000.))))
        shape=rng.uniform(.92,1.08)
        i=5*n+4
        for mu in (.55,.50):
            yield i,k,mu,shape


def summarize(rows):
    k=np.array([v["inferred"] or 0. for v in rows])
    ref=np.array([v["expected"] for v in rows])
    dt=[v["extra_ms"] for v in rows]
    def total(field):return sum(v[field] for v in rows)
    return rounded(dict(sensor=rows[0]["sensor"],method=rows[0]["method"],seed=FRESH,
        mu=rows[0]["mu"],n=len(rows),carried=total("carried"),height=total("lift"),
        refused=total("declined"),unmoved=total("down"),
        median_ms=np.median(dt),max_ms=max(dt),
        max_slip_mm=max(v["slip_um"] for v in rows)*.001,
        least_mm=min(v["clearance_mm"] for v in rows),largest_error_N=max(v["worst_N"] for v in rows),
        estimate95_pct=np.percentile(abs(k/ref-1.)*100.,95)),8)


def main(record):
    data=[]
    for q in DRIFT,STEADY:
        for i,k,mu,shape in conditions():
            data+=compare(i,k,q,FRESH,mu,shape)
    summary=[]
    for q in DRIFT,STEADY:
        for mu in (.55,.50):
            for m in ("staged","long","measured"):
                rows=[v for v in data if v["sensor"]==q.name and v["method"]==m and v["mu"]==mu]
                summary.append(summarize(rows))
                print(q.name,mu,m,summary[-1]["carried"],flush=True)
    save(EVIDENCE/"take_cases.csv",tab(data),record)
    save(EVIDENCE/"take_summary.csv",tab(summary),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
