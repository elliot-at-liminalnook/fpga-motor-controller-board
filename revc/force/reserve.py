"""Challenge the selected force law and spring on fresh matched load cases.

Retain every contact. Scramble the pairing between the transmission and
the motor populations so the material order cannot determine a particular
bearing or spring. Also run blank releases to expose unfinished motion.
"""
import argparse
from functools import lru_cache

import numpy as np

from ..baseline import save, tab
from ..held import need
from . import OUT,EVIDENCE
from .campaign import BASE,MODES,assessment,summarize,world
from .finger import run,schedule
from .hunt import CENTER,FIRST,best,settings
from .persistence import compare,aggregate
from .unseen import stimulus,spectrum,LEVELS,PADS

SEED=904113
SIZES=("one","gentle","pinch")


@lru_cache
def order(seed=SEED):
    return np.random.default_rng(53*seed+731).permutation(64)


def fixture(i,stage,style="mechanics",seed=SEED):
    k=int(order(seed)[i])
    # Start with i for electrical and contact parameters. Replace all
    # features involving the linkage. Recompute the mass ratio on i.
    joined=world(i,style,seed)
    link=world(k,style,seed) if stage is None else settings(k,stage,style,seed)
    for key in ("series","transfer","curve","knee","progressive","pre","hard_share",
                "sliding","stribeck","dry","per_load","gain","zero","gap","output_dry"):
        joined.pop(key,None)
        if key in link: joined[key]=link[key]
    joined["tip_mass"]=joined["load_mass"]*(link["tip_mass"]/link["load_mass"])
    return joined


def choices():
    stage,law=best()
    return [("prior",None,BASE,"mechanics"),("curve",CENTER,FIRST,"mechanics"),
            *((style,stage,law,style) for style in MODES)]


def evaluate(seed=SEED,n=64):
    rows,paired=[],[]
    plans=choices()
    for i in range(n):
        table=spectrum(i,True,seed)
        for label,stage,law,style in plans:
            w=fixture(i,stage,style,seed)
            for task,(load,step) in LEVELS.items():
                if task not in SIZES and style!="mechanics": continue
                u=stimulus(task)
                y=run(u,w,law,table)
                rows.append(dict(mode=label,task=task,i=i,pad=PADS[i%len(PADS)],
                                 **assessment(y,step)))
                if label=="mechanics":
                    other=schedule(.71,target=load)
                    ref=run(other,w,law,table)
                    paired.append(dict(i=i,material=PADS[i%len(PADS)],task=task,style=style,
                                       wait_s=.31,length_s=.2,change_gf=step,
                                       **compare(y,ref,.31,.2,step)))
        if i%8==7:
            print("evaluated",len(rows),"paired",len(paired),flush=True)
    need(len(rows)==24*n and len(paired)==5*n,"missing validation trials")
    return rows,paired


def main(record=False):
    rows,paired=evaluate()
    OUT.mkdir(parents=True,exist_ok=True)
    for name,items,combine in (("reserve",rows,summarize),("counterfactual",paired,aggregate)):
        (OUT/(name+"-all.csv")).write_text(tab(items))
        result=combine(items)
        save(EVIDENCE/(name+".csv"),tab(result),record)
        print(tab(result))


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--record",action="store_true")
    main(ap.parse_args().record)
