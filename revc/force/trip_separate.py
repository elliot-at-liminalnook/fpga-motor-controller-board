"""Remove each supplemental path and inject common failure of the command tap."""
from dataclasses import replace
from pathlib import Path
import argparse
from ..held import digest
from . import current_stop as c


def trials():
    series=list(c.cases())
    for i in (3,10):
        _,t=series[i]
        yield "only_voltage",replace(t,point=0.)
        yield "only_current",replace(t,average=0)
        yield "shared",replace(t,observation=replace(t.observation,fault=1,when=9170))
        yield "neither_new",replace(t,point=0.,average=0,
                                 observation=replace(t.observation,fault=1,when=9170))
        yield "resistor",replace(t,shunt=6.)
    for i in (15,16):
        _,t=series[i]
        for ratio,offset in ((.992,-.006),(1.008,.006)):
            yield "tolerance",replace(t,observation=replace(t.observation,gain=ratio,offset=offset))


def inputs(wd):
    return c.inputs(wd)|dict(independence=digest(Path(__file__)))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    c.m.c.evaluate(trials(),"trip_separate",cli.parse_args().record,c.install,c.score,inputs)
