"""Couple the independent optical stop back into both joints, including failures."""
from dataclasses import replace
from pathlib import Path
import argparse
from ..held import digest
from . import optical as o
from .reference import rounded

c,m=o.c,o.m


def apply(b,k,load=.318,steps=1,at=5710):
    t=c.apply(c.f.staged(steps=steps),weight=False,added=load)
    return o.with_beam(replace(t,fault=k,first_fault=at if k else -1),b)


def cases():
    for load in (0.,.318):
        for name,beam in (("control",o.Beam(enabled=0)),("fixed",o.Beam()),
                          ("rate",o.Beam(beta=.025))):
            for i in (0,2,3,4):yield name,apply(beam,i,load)
    b=o.Beam(beta=.025)
    for i in (1,5,6,7,8):
        yield "other",apply(b,i)
    for kw in (dict(threshold=.00031,rise=150.e-6,fall=150.e-6,delay=2),
              dict(gain=.70),dict(gain=1.25,leak=.10),dict(delay=12),
              dict(when=5600,broken=1),dict(when=5600,broken=2)):
        for i in (0,3,4):
            yield "channel",apply(replace(b,**kw),i)
    for i in (2,3,4):
        yield "fine",apply(b,i,steps=2)
    for i in (2,3,4):
        for when in (4700,5050,6150,6830):
            yield "phase",apply(b,i,at=when)


def extra(wd):
    return o.hashes(wd)|dict(intervention=digest(Path(__file__)))


def result(t,data,z):
    return rounded(c.standard(t,data,z)|o.evaluate(t,z))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    c.evaluate(cases(),"optical_arm",cli.parse_args().record,o.short,result,extra)
