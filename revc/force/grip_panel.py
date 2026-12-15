"""Fresh paired squeeze trials. Preserve a fixed baseline and negative controls."""
import argparse
from dataclasses import replace

import numpy as np

from ..baseline import save,tab
from . import EVIDENCE,OUT,GF
from .encounter import specimen
from .grip_drive import gear,MATCH
from .grip_search import candidate
from .transition import PANEL,cycle,measure,summarize,PADS
from .reference import rounded


def selected():
    q=gear(8)
    q["law"].update(candidate())
    return q


def change(q,**k):
    return q|dict(law=q["law"]|k)


def physical(q,**k):
    return q|dict(extra=q["extra"]|k)


def choices():
    q=selected()
    yield "original",gear(4)
    yield "earlier",gear(8)
    yield "search",q
    yield "blind",change(q,plan_light=0.)
    yield "fixed",change(q,plan_light=0.,plan_fit=0.)
    yield "drift",q|dict(style="drift")
    yield "bearing",q|dict(style="bearing")
    yield "quieter",physical(q,sigma_deg=.003,bits=18)
    yield "rapid",q|dict(plan=replace(MATCH,rise=.075,fall=.075))
    yield "long",q|dict(plan=replace(MATCH,rise=.30,fall=.30))


def report(i,q,name,seed=PANEL):
    a,b,c,d,e,n=q["plan"].marks()
    y=cycle(i,seed=seed,**q)
    m=measure(y,q["plan"])
    # Save simultaneous independent indication and mechanical values.
    k=np.argmax(abs(y.actual[a:e]-y.request[a:e]))+a
    gap,_=specimen(i,q["stage"],seed,q.get("style","mechanics"))
    pos=max(abs(y.carrier).max(),abs(y.finger).max())
    extra=dict(initial_scale=y.scale[a-1],observed_um=y.probe[a-1]*1.e6,
        grip_scale=y.scale[c-1],gap_mm=gap*1000.,distal_mm=pos*1000.,
        settled_N=np.mean(y.actual[c-900:c]),drive_angle_deg=np.rad2deg(np.max(abs(y.x))*
            q["extra"]["ratio"]/.035),error_time_ms=k/20.,
        target_N=y.request[k],indicated_N=y.estimated[k],actual_N=y.actual[k],
        minimum_N=np.min(y.actual[a:e]),max_cmd_A=np.max(abs(y.amps)),
        max_q_A=np.max(abs(y.q)),actual_4N_gf=(np.mean(y.actual[c-900:c])-4.)/GF,
        estimated_4N_gf=(np.mean(y.estimated[c-900:c])-4.)/GF,
        early_departure_gf=max(abs(y.actual[d+1200:e]-q["plan"].low))/GF)
    return rounded(dict(experiment=name,i=i,material=PADS[i%8],seed=seed,**m,**extra),8)


def panels(seed=PANEL):
    options=list(choices())
    for i in range(64):
        for name,q in options:
            yield report(i,q,name,seed)
        if i%8==7: print("panel",i+1,flush=True)


def main(record=False):
    OUT.mkdir(parents=True,exist_ok=True)
    rows=list(panels())
    a=list(summarize(rows))
    (OUT/"grip_panel_all.csv").write_text(tab(rows))
    save(EVIDENCE/"grip_panel.csv",tab(a),record)
    save(EVIDENCE/"grip_examples.csv",tab([r for r in rows if r["experiment"]=="search"]),record)
    print(tab(a))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
