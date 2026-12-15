"""Replay the same 64 squeezes with corrected nominal suspension travel.

The original defective controller is preserved in commit 6d8bd16.
These two small hash-checked snapshots keep comparison independent
of subsequent gain tuning and accessible in an offline source bundle.
"""
import argparse
import csv

import numpy as np
from scipy.optimize import brentq

from ..baseline import save,tab
from ..held import digest,need
from . import HERE,EVIDENCE,GF
from .grip_drive import gear,FLEX
from .grip_panel import report
from .grip_search import INITIAL,LIMITS
from .reference import rounded
from .strength import HARD
from .transition import PANEL,summarize

BAD="6d8bd16300abe17bffd3554c1ee834d10cabb1a0"
BASE=HERE/"history"/BAD[:7]
HASH={"grip_search":"6cd58f8b118247b0ca3d43d68cbdc31a933ac284aa71ebba1b48a546e9d9d5f0",
      "grip_examples":"1dab6c07ce8c43682d3966c375df8b2e128cb031b5a90ffa264577608d2ef9a7"}


def archived(name):
    path=BASE/(name+".csv")
    need(digest(path)==HASH[name],"changed comparison inputs")
    with path.open() as f:
        return list(csv.DictReader(f))


def historical():
    q=gear(8)
    old=archived("grip_search")[-1]
    q["law"].update(INITIAL|{k:float(old[k]) for k in LIMITS})
    return q


def issue():
    # Before first contact with the backing, the old transform solves
    # the controller's nominal force curve at one third of target load.
    for label,s in (("early",FLEX),("strong",HARD)):
        a,b=s.web.k,s.web.cubic
        def curve(x): return x*(a+b*x*x)
        for f in (.003,GF,curve(s.gap)):
            u=brentq(lambda x:curve(x)-f,0.,s.gap+1.e-11,xtol=1.e-15)
            q=np.sqrt(a/(3.*b))
            old=2.*q*np.sinh(np.arcsinh(f/(2.*a*q))/3.)
            need(abs(curve(old)-f/3.)<1.e-14,"old inverse signature")
            yield rounded(dict(support=label,nominal_N=f,ratio=curve(old)/f,
                old_um=1.e6*old,solved_um=1.e6*u,missing_um=(u-old)*1.e6,
                implied_speed_mm_s=2.e7*(u-old)),9)


def parse(r):
    return {k:v if k=="material" else float(v) if v else None
            for k,v in r.items() if k!="experiment"}


def paired():
    q=historical()
    old=archived("grip_examples")
    need(len(old)==64,"missing original comparison")
    for i,r in enumerate(old):
        need(int(r["seed"])==PANEL and int(r["i"])==i,"unmatched holdout")
        yield dict(experiment="before",**parse(r))
        yield report(i,q,"corrected")


def main(record=False):
    save(EVIDENCE/"inverse_curve.csv",tab(list(issue())),record)
    rows=list(paired())
    stats=list(summarize(rows))
    save(EVIDENCE/"inverse.csv",tab(stats),record)
    save(EVIDENCE/"inverse_fixed.csv",tab([r for r in rows if r["experiment"]=="corrected"]),record)
    print(tab(stats))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
