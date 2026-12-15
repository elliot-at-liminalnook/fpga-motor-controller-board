"""Resolve changes of pass status under solver and measurement perturbations."""
import argparse

import numpy as np

from ..baseline import tab,save
from ..held import need
from . import GF,EVIDENCE
from .encounter import specimen
from .grip_panel import selected,physical
from .grip_edges import readback
from .strength import designs,replay
from .transition import cycle,PANEL
from .finger import FS
from .reference import rounded


def settings():
    for n in (1,2,4,8,16):
        yield "nominal",dict(refine=n)
    for n in (2,4,8):
        yield "switched",dict(refine=n,switched=1.,pole_nf=.8,sample_phase=0.)
    for k in range(6):
        yield "noise",dict(refine=4,seed=43287+379*k)


def cases():
    labels={t.name:t for t in designs()}
    for name,i in (("grip",60),("strong4",23),("strong10",11)):
        q=selected() if name=="grip" else labels[name].design()
        a,b,c,d,e,n=q["plan"].marks()
        for label,p in settings():
            design=physical(q,**p)
            if name=="grip":
                y=cycle(i,seed=PANEL,**design)
                readback(y)
                w=specimen(i,q["stage"],PANEL)[1]|p
            else:
                y,w=replay(i,design,refine=p["refine"])
            need(w["refine"]==p["refine"] and not np.any(y.over) and not np.any(y.digital),
                 "unmatched hold")
            error=(y.actual[b:c]-q["plan"].high)/GF
            width=round(.045*FS)
            residual=error[-width:]
            seal=np.mean(y.stuck[c-width:c])
            alone=abs(residual)
            yield rounded(dict(trial=name,i=i,style=label,seed=w["seed"],refine=p["refine"],
                  mean_gf=np.mean(residual),peak_gf=max(alone),rms_gf=np.sqrt(np.mean(residual**2)),
                  max_hold_gf=max(abs(error)),gap_gf=np.ptp(residual),
                  within_gf=int(max(alone)<=.25),fraction_out=np.mean(alone>.25),
                  stopped=seal,motion_um=1.e6*np.ptp(y.x[c-width:c]),
                  indication_gf=np.mean(y.estimated[c-width:c]-y.actual[c-width:c])/GF),8)
        print(name,flush=True)


def main(record=False):
    save(EVIDENCE/"sensitivity_hold.csv",tab(list(cases())),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
