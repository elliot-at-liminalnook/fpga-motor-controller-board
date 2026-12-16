"""Give the time-only comparison the entire budget allowed for acquisition."""
from pathlib import Path
from dataclasses import replace
import argparse
from ..held import digest
from . import wait_for_touch as w

a=w.a


def cases():
    for name,t in w.batches()["touch_trigger"]:
        if name=="observed":yield "late",replace(t,quiet=0)


def source(wd):
    return w.source(wd)|dict(timer=digest(Path(__file__)))


if __name__=="__main__":
    opt=argparse.ArgumentParser(description=__doc__)
    opt.add_argument("--record",action="store_true")
    a.c.evaluate(cases(),"touch_late",opt.parse_args().record,a.install,a.answer,source)
