"""Separate numerical, load-path and measurement uncertainty on first contact."""
import argparse

import numpy as np

from . import EVIDENCE,OUT
from .landing import ARRIVE,SPRING,drop,summary,draw,setting
from .coating import Layer
from .reference import rounded
from ..baseline import tab,save

FRESH=308415
PLACE=.1


def guarded(i,style="base",seed=FRESH,law=ARRIVE,stage=SPRING,end=.52,**params):
    u=draw(seed)[i]
    scale=PLACE*(.7+.6*u[4])
    layer=setting(i,seed)
    extra=dict(dissipation=2.*u[5])
    kind="mechanics"
    if style in ("drift","wide","bearing"):
        kind=style
    elif style=="fixed": layer=Layer(layer.radius,layer.thickness,layer.young,2)
    elif style=="sliding": layer=Layer(layer.radius,layer.thickness,layer.young,3)
    elif style=="thin": layer=Layer(.020,.0001,850000.,2)
    elif style=="heavy":
        stage=stage|dict(face_dash=.05)
        extra.update(face_mass=.0006)
    elif style=="delay":
        law=law|dict(delay=10.)
    elif style!="base": raise ValueError(style)
    extra.update(params)
    return drop(i,stage,scale,law,seed,layer,end=end,style=kind,extra=extra)


def ranges(n=64):
    for i in range(n):
        for key in ("base","drift","wide","bearing","fixed","sliding","heavy","delay","thin"):
            if i>=16 and key not in ("base","drift","bearing"): continue
            r,d=guarded(i,key)
            yield dict(variant=key,**d)
        if i%8==7: print("loaded",i+1,flush=True)


def exact(key,idx,seed=FRESH):
    variants=[("core",{}),("half",dict(refine=2.)),("fine",dict(refine=4.)),
              ("edges",dict(switched=1.,sample_phase=0.,pole_nf=.8,refine=2.)),
              ("phase",dict(switched=1.,sample_phase=.5,pole_nf=.8,refine=2.))]
    for label,p in variants:
        r,d=guarded(idx,key,seed,**p)
        yield rounded(dict(variant=key,version=label,i=idx,peak_gf=d["worst_gf"],
          estimate_gf=d["estimated_gf"],first_ms=d["first_ms"],settle_ms=d["settle_ms"],
          last_gf=d["late_gf"],complete=d["complete"],small=d["small"],
          phase_A=d["worst_phase_A"],close_pct=np.mean(r.close_samples)/6.*100.,
          min_edge_ns=np.min(r.edge_margin_ns) if label in ("edges","phase") else None,
          pp_A=max(r.current_pp),energy_nJ=d["numeric_nJ"]),8)


def main(record=False):
    data=list(ranges())
    (OUT/"collision.csv").write_text(tab(data))
    review=list(summary(data))
    save(EVIDENCE/"collision.csv",tab(review),record)
    print(tab(review),flush=True)
    checks=[]
    for name in ("base","bearing","drift","thin"):
        rows=[r for r in data if r["variant"]==name]
        for field in ("worst_gf","late_gf"):
            idx=max(rows,key=lambda r:r[field])["i"]
            if any(c["variant"]==name and c["i"]==idx for c in checks):
                continue
            checks.extend(exact(name,idx))
            print(name,idx,checks[-2]["peak_gf"],flush=True)
    save(EVIDENCE/"impact_edges.csv",tab(checks),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
