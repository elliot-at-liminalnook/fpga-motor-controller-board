"""Test the bounded pressure damper on new objects, motors and sensor errors."""
import argparse

from .grip_panel import change
from .observer import design
from .delicate import evaluate
from .hold_search import modal
from .trim_damp import Stress

SEED=8237745
# Retain the search result as a reference. Increase the restoring gain
# slightly for dry friction. Cap the pressure to motion conversion.
BOUNDED=modal(i=610.)|dict(rate_limit=.00024)
ADAPT=BOUNDED|dict(rate_creep=5.e-6)


def law(f):
    return change(design(f,"motion"),**BOUNDED)


def comparisons():
    for load,group in ((4.,"range"),(10.5,"fixtures")):
        for code,settings in (("angle",{}),("bounded",BOUNDED),("adapt",ADAPT)):
            for error in ("nominal","combined","harsh"):
                q=change(design(load,"motion"),**settings)
                key=code+"_"+error+str(int(load))
                yield key,dict(object_set=group,q=q,inputs=Stress(error,seed=SEED))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    evaluate("trim_steady",comparisons(),SEED,32,p.parse_args().record)
