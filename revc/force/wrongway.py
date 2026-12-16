"""Challenge reversed position near zero and an independent output disconnect."""
from dataclasses import dataclass,replace,astuple
import argparse
from pathlib import Path
from ..held import digest,need
from . import listen as m
from .reference import rounded

LIMIT=.00003


@dataclass(frozen=True)
class Stop:
    back:float=LIMIT
    terminal:float=.080
    delay:int=3


@dataclass(frozen=True)
class Drive(m.Guarded):
    stop:Stop=Stop()

    def line(self):
        line=super().line()
        start=self.observation.data()+" "+str(self.frames)
        need(line.count(start)==1,"unique monitor entry")
        return line.replace(start," ".join((self.observation.data(),*map(str,astuple(self.stop)),
                                            str(self.frames))))


def change(t,**op):return Drive(**vars(t),stop=Stop(**op))


def install(wd):
    m.adapt(wd)
    name="approach_check.hpp"
    (wd/("force/wrist/"+name)).write_bytes((m.f.s.HD/name).read_bytes())
    m.f.m.p.arm_bench.patch(wd,"../force/wrist/stylus.hpp",
        ("struct Tool {",'#include "approach_check.hpp"\nstruct Tool {\n    ApproachCheck search{};'),
        ("        monitor.read(in);","        monitor.read(in);\n        search.load(in);"),
        ("        if(reason && guard.denied<0) {","""        if(search.reverse(reading,command.target))reason|=32768;
        if(reason && guard.denied<0) {"""),
        ("if(action.fault==8)applied+=.08;",
         "if(action.fault==8)applied+=search.drive(j,guard.denied);"))


def tests():
    old=list(m.challenge())
    first=old[29][1]
    yield "original",change(first,back=0.)
    for at in (6220,6250,6290,6320,6400,6480,6560,6800,8100):
        yield "position",change(replace(first,first_fault=at,
                                  beam=replace(first.beam,when=at-30)))
    voltage=old[16][1]
    for limit in (-1,0,3,10,40,100):
        yield "isolation",change(voltage,delay=limit)
    for v in (.015,.040,.15,.4,1.,5.,-1.,-5.):
        yield "power",change(voltage,terminal=v)
    yield "repeat_command",change(old[32][1])
    for i,(_,t) in enumerate(m.normal()):
        if i in (0,1,7,11,16,17):yield "check"+str(i),change(t)


def score(t,data,z):
    item=m.score(t,data,z)
    v=t.stop
    end=int(z["trip"][-1])
    extra=end+v.delay if v.delay>=0 and end>=0 else -1
    active=t.fault==8
    return rounded(item|dict(travel_limit_um=v.back*1.e6,fault_V=v.terminal if active else None,
             secondary_ms=.05*v.delay if active and v.delay>=0 else None,
             open_step=extra if active else -1,post_V=max(abs(z["voltage"][extra:]))
                   if active and 0<=extra<t.frames else None,
             nominal_us=50.*(end-t.first_fault) if end>=0 and t.first_fault>=0 else None))


def inputs(wd):
    return m.inputs(wd)|dict(case_file=digest(Path(__file__)),
                             safety=digest(m.f.s.HD/"approach_check.hpp"))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    m.c.evaluate(tests(),"wrongway",cli.parse_args().record,install,score,inputs)
