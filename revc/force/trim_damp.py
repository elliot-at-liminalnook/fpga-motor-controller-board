"""Repeat the full pressure experiment with altered reversal behaviour."""
import argparse
from dataclasses import dataclass

from .adaptive import LOCAL
from ..held import need
from .damp import choices
from .grip_panel import change
from .observer import design
from .delicate import evaluate
from .reversal import challenge,disturbances

SEED=2578833


@dataclass(frozen=True)
class Stress:
    condition: str
    drag: float=1.
    route: object=LOCAL
    seed: int=SEED

    def __call__(self,w,u,moves,plan):
        self.route.physical(w)
        i=(int(w["seed"])-self.seed-37)//101
        need(self.seed+101*i+37==w["seed"] and 0<=i<64,"mismatched perturbation seed")
        w.update(challenge(i,dict(disturbances())[self.condition],self.seed))
        w["transfer"]*=self.drag


def comparisons():
    for f,group in ((4.,"range"),(10.5,"fixtures")):
        for law,mult in (("angle",1.),("slow",1.),("slow",2.)):
            q=change(design(f,"motion"),**choices()[law])
            for error in ("nominal","harsh"):
                tag=law+str(int(mult))+"_"+error+str(int(f))
                yield tag,dict(object_set=group,q=q,inputs=Stress(error,mult))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    evaluate("trim_damp",comparisons(),SEED,32,p.parse_args().record)
