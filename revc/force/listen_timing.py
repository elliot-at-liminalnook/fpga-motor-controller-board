"""Allow pressure to settle before accepting a fine adjustment on the arm."""
import argparse
from dataclasses import replace
from pathlib import Path
import numpy as np
from ..held import digest
from . import listen as m
from . import GF

FRESH=range(41,59)


def varied(i):
    u=np.random.default_rng([i,7722]).uniform
    v=m.Checks(gain=u(.992,1.008),offset=u(-.006,.006),seed=i+19927)
    return m.extra(m.arm.calibration(i,True),v)


def cases():
    for i in m.arm.SAMPLE:yield "test"+str(i),replace(varied(i),minimum=1280)
    for i in FRESH:
        u=varied(i)
        yield "fresh"+str(i),u
        yield "fresh"+str(i),replace(u,minimum=1280)
    for i in (2,37,38,40):
        u=varied(i)
        yield "double"+str(i),replace(u,minimum=1280,spec=replace(u.spec,steps=2))


def rating(t,data,z):
    row=m.score(t,data,z)
    j=row["raise_frame"]
    w=slice(j-t.quiet,j)
    return m.rounded(row|dict(minimum_ms=t.minimum*.05,surface="smooth" if t.head.onset else "abrupt",
                     force_before_gf=np.mean(z["force"][w])/GF if j>=0 else None,
                     word_before_gf=np.mean(z["estimate"][w])/GF if j>=0 else None))


def files(wd):
    return m.inputs(wd)|dict(test_timing=digest(Path(__file__)))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    m.c.evaluate(cases(),"listen_timing",cli.parse_args().record,m.adapt,rating,files)
