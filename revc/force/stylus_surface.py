"""Change only the contact damping onset on each previously unseen fixture."""
import argparse
from dataclasses import replace

from .stylus_confirm import FRESH,goal,method
from .stylus_panel import sample,store,summarize
from ..baseline import tab,save
from . import EVIDENCE


def cases():
    for tag,depth in (("jump",0.),("tiny",.000001),("short",.00001),("deep",.0001)):
        for i in range(72):
            yield tag,i,replace(sample(i,FRESH),onset=depth),method(),goal(),{}


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    update=cli.parse_args().record
    out=store(cases(),"stylus_surface",update,[0,72,144,216,19,91,163,235])
    save(EVIDENCE/"stylus_depth.csv",tab(summarize(out)),update)
