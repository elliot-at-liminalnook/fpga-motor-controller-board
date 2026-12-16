"""Can a local pressure change reveal motion hidden from the encoder?"""
import argparse

from ..baseline import save,tab
from . import EVIDENCE,OUT
from .adaptive import LOCAL
from .grip_panel import change
from .observer import design
from .reversal import TEST,disturbances,trial,totals


def mix(share=.9,cutoff=210.,scale=.74,stroke=1.):
    return dict(rate_share=share,rate_cutoff=cutoff,rate_scale=scale,rate_stroke=stroke)


def choices():
    return dict(
        angle={},velocity=mix(.75,440.,1.,0.),
        broad=mix(.75,440.,1.),fast=mix(.9,960.,1.),
        narrow=mix(.75,210.,1.),slow=mix(),middle=mix(.90,380.,.74),
        mild=mix(.75,290.,.84),strong=mix(.94,270.,.91))


def cells():
    defects=dict(disturbances())
    for name,tuning in choices().items():
        q=change(design(10.5,"motion"),**tuning)
        for label in ("nominal","harsh","combined"):
            values=defects[label]
            group=[trial(q,i,LOCAL,label,values,seed=TEST) for i in range(24)]
            info=dict(name=name,**(mix(0.)|tuning))
            row=info|totals(group)
            print(name,label,row["screen"],row["worst_gf"],row["worst_change_gf"],flush=True)
            yield row,[info|x for x in group]


def main(record=False):
    OUT.mkdir(parents=True,exist_ok=True)
    rows=list(cells())
    (OUT/"damp.csv").write_text(tab([x for s,a in rows for x in a]))
    save(EVIDENCE/"damp.csv",tab([s for s,a in rows]),record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
