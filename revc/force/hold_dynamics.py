"""Compare active damping and physical damping with incremental friction."""
import argparse

import numpy as np

from ..baseline import save,tab
from . import GF,EVIDENCE,OUT
from .delicate import sequence,complete
from .drive_damping import SOFT
from .finger import run
from .hold_margin import SEED,sample,variation
from .pressure_modes import hold_tone,fixture
from .reference import rounded
from .steady import BOUNDED
from .unseen import spectrum

CALC=SOFT|dict(current_corner=3.85,rate_share=.875,rate_cutoff=173.,rate_scale=.336,
               rate_stroke=.949,hold_i=1050.,hold_p=.607,hold_b=60.,rate_limit=.000288)
LESS=CALC|dict(rate_share=.63,hold_b=78.,rate_scale=.31)
METHODS={"bounded":(BOUNDED,1.),"electric":(LESS,1.),"viscous":(BOUNDED,2.)}
TESTS=(2,9,19,35,41,43,54,61)


def setup(i,load,h,name,changes=None):
    ld,law,scale,route=sample(i,load,variation()[i])
    q,_,gap=fixture(i,load,route,SEED)
    w=vars(ld.w).copy()
    w["hyst_deg"]=h
    opts,factor=name if isinstance(name,tuple) else METHODS[name]
    w["transfer"]*=factor
    if changes: w.update(changes)
    u,moves,plan=sequence(q,gap)
    return u,w,law|opts,spectrum(i,True,SEED),moves,plan


def evaluate(i,load,h,name,changes=None):
    u,w,law,table,moves,plan=setup(i,load,h,name,changes)
    y=run(u,w,law,table)
    info=complete(y,plan,moves)
    m=hold_tone(y,plan,moves)
    a,b,c,d,e,n=plan.marks()
    stops=[moves[1]["at"],moves[1]["at"]+moves[1]["count"],c]
    tail=np.concatenate([np.arange(k-900,k) for k in stops])
    peak=np.max(abs(y.actual[tail]-y.request[tail]))/GF
    return rounded(dict(method=name if isinstance(name,str) else "custom",load_N=load,hyst_deg=h,i=i,seed=SEED,
        explored=int(i in TESTS),contact_N_m=1./w["pad"],link_Ns_m=w["transfer"],
        switched=int(w["switched"]),sample_phase=w["sample_phase"],refine=w["refine"],
        error_gf=peak,hold=int(peak<=.25 and info["instrument"] and info["contact"]),
        peak_A=np.max(y.max_amp),mean_q_A=np.mean(y.q[tail]),peak_request_A=np.max(abs(y.amps)),
        margin_ns=min(y.edge_margin_ns) if w["switched"] else None,
        **info,**m),8)


def details():
    for name in METHODS:
        for load in (4.,10.5):
            for h in (0.,.06):
                for i in range(64):
                    yield evaluate(i,load,h,name)
                print(name,load,h,flush=True)


def summary(rows):
    for name,load,h in dict.fromkeys((r["method"],r["load_N"],r["hyst_deg"]) for r in rows):
        g=[r for r in rows if (r["method"],r["load_N"],r["hyst_deg"])==(name,load,h)]
        left=[r for r in g if not r["explored"]]
        worst=max(g,key=lambda r:r["error_gf"])
        reach=[r for r in left if r["space"]]
        yield rounded(dict(method=name,load_N=load,hyst_deg=h,seed=SEED,n=len(g),
            all_holds=sum(r["hold"] for r in g),outside_eight=len(left),
            holds=sum(r["hold"] for r in left),travel_ok=len(reach),
            holds_in_travel=sum(r["hold"] for r in reach),
            holds_cycle_travel=sum(r["hold"] and r["cycle_ok"] for r in reach),
            sensor_or_trip=sum(1-r["instrument"] for r in g),
            median_gf=np.median([r["error_gf"] for r in g]),
            p95_gf=np.percentile([r["error_gf"] for r in g],95),
            worst_gf=worst["error_gf"],worst_i=worst["i"],
            worst_A=max(r["peak_A"] for r in g)),8)


def main(record=False):
    rows=list(details())
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"hold_dynamics.csv").write_text(tab(rows))
    save(EVIDENCE/"hold_dynamics.csv",tab(list(summary(rows))),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
