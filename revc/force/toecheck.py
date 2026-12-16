"""Replay the worst impacts at finer time steps and on new uneven contacts."""
import argparse
from dataclasses import replace
from ..baseline import tab,save
from ..held import need
from . import EVIDENCE
from .flange import RULE,ACTIVE,LOOSE,TALL,WIDE,EIGHT,FAIL,FEATHER,test,collect
from .ring_test import mixture

FRESH=44961401


def panel(i,model,seed=FRESH,**kw):
    pad=mixture(replace(RULE,name="mixed"),i,seed)
    t=replace(FEATHER,seed=seed+1121*i)
    return test(i,t,model=model,pad=pad,seed=seed,**kw)|dict(E_MPa=pad.elastic*1.e-6)


def main(record):
    detail=[]
    summary=[]
    for p in (None,ACTIVE,EIGHT,FAIL,TALL,WIDE):
        rows=[panel(i,p) for i in range(24)]
        detail+=rows
        a=collect(rows)
        a.update(changes="per finger")
        print(*(a[k] for k in ("shape","usable","motion_pass","open","post_count",
                        "worst_gf","peak_gf","actual_gf","initial_gf")),flush=True)
        summary.append(a)
    save(EVIDENCE/"toe_mixed.csv",tab(summary),record)
    save(EVIDENCE/"toe_mixed_cases.csv",tab(detail),record)
    checks=[]
    for p in (None,LOOSE,ACTIVE,EIGHT,TALL):
        for choice in (1,2,4):
            z=test(2,model=p,refine=choice)
            checks.append(z)
            need(z["balance_nJ"]<.5,"guide energy balance")
    save(EVIDENCE/"toe_refine.csv",tab(checks),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(p.parse_args().record)
