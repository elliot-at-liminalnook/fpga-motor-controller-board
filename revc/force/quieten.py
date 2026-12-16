"""Do attached, two-way arm tests agree with motion replay?"""
import argparse
from pathlib import Path
from ..held import digest
from . import attenuate as a
q=a.q
NAMES=(1,0,6,5)


def develop():
    # Switch off the new sensor correction while preserving instrument
    # sampling in both the geometric and moving implementations.
    for tag,edit in (
           ("plain",dict(gain=0.)),
           ("compensate",dict(gain=.068,cutoff=47.)),
           ("launch",dict(gain=0.,smooth=.010)),
           ("wait",dict(gain=0.,begin=428.)),
           ("both",dict(gain=.068,cutoff=47.,smooth=.010,begin=428.)),
           ("wheel",dict(gain=0.,style="equal",damp=.25)),
           ("low_loss",dict(gain=0.,style="equal")),
           ("hard",dict(gain=0.,style="late",damp=.25)),
           ("margin",dict(gain=0.,goal=.05,damp=.25))):
        for i in NAMES:
            yield tag,i,a.setup(i,**edit)
    for error in range(1,6):
        yield "instrument"+str(error),1,a.setup(1,gain=.068,cutoff=47.,error=error,when=12400)
    yield "fault",1,a.setup(1,gain=.068,cutoff=47.,fault=8,terminal=5.,at=12400)


def build(wd,info):
    return a.sources(wd,info)|dict(development=digest(Path(__file__)))


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    q.record_suite(develop(),"quieten",p.parse_args().record,a.install,build)
