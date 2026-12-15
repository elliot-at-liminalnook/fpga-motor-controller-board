"""Select spring and sensing locations together. Preserve counterexamples."""
import argparse

import numpy as np

from ..baseline import save, tab
from ..held import need
from . import EVIDENCE, OUT, GF
from .admittance import ANCHOR, SOFT, HIGH, OBS, SPRING, endpoint, mode
from .routing import ROUTES, summary
from .unseen import spectrum, stimulus, trial, PADS
from .finger import run, FS
from .reference import rounded

# Numbers in SI units. Placement is the fraction of equivalent tip mass
# beyond the transducer. It does not add a mass or a new actuator.
OPTIONS = {
    "regular":(SPRING,OBS),
    "high":(SPRING,HIGH),
    "anchor":(SOFT,ANCHOR),
    "fast":(dict(series=650.,transfer=2.),ANCHOR|dict(integrate=4100.,push=1.5)),
    "firmer":(dict(series=1250.,transfer=2.7),ANCHOR|dict(integrate=3350.,push=.35)),
}


def at(w,fraction):
    return w|dict(tip_mass=fraction*w["load_mass"])


def restrict(z0,z1,requirement=0.):
    """Intersect the allowed placement intervals, allowing no solution."""
    z0,z1=np.broadcast_arrays(z0,z1)
    slope=z1-z0
    a,b=0.,1.
    for mask in (slope>0.,slope<0.):
        if np.any(mask):
            roots=(requirement-z0[mask])/slope[mask]
            if np.all(slope[mask]>0.): a=max(a,float(max(roots)))
            else: b=min(b,float(min(roots)))
    if np.any((slope==0.)&(z0<requirement)):
        return None,None
    return (a,b) if b>=a else (None,None)


def study():
    grid=np.geomspace(.1,4000.,1401)
    rows=[]
    for name,(stage,law) in OPTIONS.items():
        for k,b in ((stage["series"],stage["transfer"]),(800.,1.),
                    (1800.,3.),(6500.,2.),(10000.,2.),(16000.,2.)):
            series=dict(stage,series=k,transfer=b)
            worlds=[trial(i,True)|series for i in (5,13,21,29)]
            zero=np.array([1./endpoint(grid,at(w,0.),law)[0] for w in worlds])
            full=np.array([1./endpoint(grid,at(w,1.),law)[0] for w in worlds])
            check=np.array([1./endpoint(grid,at(w,.85),law)[0] for w in worlds])
            error=np.max(abs(.15*zero+.85*full-check))
            lo,hi=restrict(zero.real,full.real)
            a,d=restrict(zero.real,full.real,.25)
            weak=min((mode(at(w,.85),law,1.)[0],j) for j,w in enumerate(worlds))
            strong=max((mode(at(w,.85),law,1.)[0],j) for j,w in enumerate(worlds))
            rows.append(rounded(dict(law=name,k_N_m=k,b_Ns_m=b,
                low=lo,high=hi,low_margin=a,high_margin=d,
                min_external_Ns_m=np.min(zero.real),min_internal_Ns_m=np.min(full.real),
                min_at85_Ns_m=np.min(check.real),identity_error=error,
                fastest_decay_growth_at_1_N_m=weak[0],worst_growth_at_1_N_m=strong[0]),7))
    return rows


def cases():
    rows=[]
    u=stimulus("gentle")
    for i in range(32):
        w=trial(i,True)|ROUTES["small"]
        table=spectrum(i,True)
        for name,(stage,law) in OPTIONS.items():
            for fraction in (0.,.5,.85,1.):
                y=run(u,at(w|stage,fraction),law,table)
                m=summary(y)
                rows.append(dict(sample=i,material=PADS[i%len(PADS)],law=name,fraction=fraction,
                         **rounded(dict(early_peak_gap_gf=max(abs(
                              y.actual[:FS//10]-y.estimated[:FS//10]))/GF,
                              last_free=np.mean(y.actual[-FS//5:]<=0.)),7),**m))
    return rows


def compare(rows):
    result=[]
    for name in OPTIONS:
        for x in (0.,.5,.85,1.):
            selected=[r for r in rows if r["law"]==name and r["fraction"]==x]
            need(len({v["sample"] for v in selected})==len(selected)==32,"placement coverage")
            def col(k):
                return np.array([v[k] for v in selected])
            both=col("both")>0
            result.append(rounded(dict(law=name,fraction=x,n=len(selected),both=int(both.sum()),
                invalid=int(sum(col("valid")==0)),steps=int(sum(col("step"))),
                held=int(sum(col("hold"))),worst_error_gf=max(col("peak_error_gf")),
                worst_overshoot_gf=max(col("overshoot_gf")),
                largest_est_gap_gf=max(col("early_peak_gap_gf")),
                largest_static_gap_gf=max(col("estimate_gf")),
                median_settle_ms=np.median(col("settle_ms")[both]) if any(both) else None,
                max_free=max(col("last_free")),worst_id=int(np.argmax(col("peak_error_gf")))),7))
    return result


def main(record=False):
    bounds=study()
    need(max(x["identity_error"] for x in bounds)<1.e-8,"placement law inconsistency")
    rows=cases()
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"placement-all.csv").write_text(tab(rows))
    results=compare(rows)
    save(EVIDENCE/"locations.csv",tab(bounds),record)
    save(EVIDENCE/"placement.csv",tab(results),record)
    for r in results:
        print(r["law"],r["fraction"],r["both"],r["worst_error_gf"],r["worst_overshoot_gf"])


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
