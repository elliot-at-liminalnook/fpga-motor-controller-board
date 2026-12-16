"""Test unloaded guide identification, optical feedback and an independent veto."""
import argparse
from dataclasses import replace
from pathlib import Path
import numpy as np
from ..held import digest
from . import GF
from . import shadow as f,shadow_table as h,balance_guide as b
from .reference import rounded

p,s,a,o,c=f.panel,f.s,f.a,f.o,f.c
DEFAULT=o.Beam(beta=.025)
SAMPLE=(1,2,7,13,19,31,32,33,35,37,38,40)
SEED=341966


def calibration(i,light,calibrate=True):
    v=p.sample(i,p.FRESH)
    k=h.unit(i,"warm",SEED)
    raw=a.settle(example=v)
    t=f.convert(raw,k,beam=DEFAULT)
    if calibrate:t,info=b.fit(t)
    base=replace(raw,head=t.head,trim=t.trim,regulator=t.regulator)
    return t if light else o.with_beam(base,DEFAULT)


def cases(light):
    for i in SAMPLE:
        yield "test"+str(i),calibration(i,light)
    if light:
        for i in SAMPLE[:6]:yield "nominal"+str(i),calibration(i,True,False)


def protection():
    # Same common 1 gf interval across faults. Preserve all failures.
    k=f.Optical()
    u=f.convert(a.settle(),k,beam=DEFAULT)
    yield "ordinary",u
    for i in range(1,9):
        yield "input",replace(u,fault=i,first_fault=9200)
    for t in (replace(u,kind="expired",when=8000),replace(u,kind="expired",when=9100),
              replace(u,kind="plus_one",when=9000),replace(u,delivered=1837)):
        yield "grant",t
    for k in (2,3,4):
        for attr in (dict(enabled=0),dict(delay=12),dict(when=9170,broken=2),
                     dict(threshold=.00031,fall=.00015,rise=.00015,delay=2)):
            yield "safeguard",replace(u,fault=k,first_fault=9200,beam=replace(DEFAULT,**attr))
    for gain in (0.,.25,.5,.75,1.22,1.5,2.):
        yield "light",replace(u,model=replace(u.model,when=.460,jump=gain))
    for item in (dict(arm=dict(steps=2)),dict(arm=dict(clearance=.1)),
            dict(arm=dict(clearance=.12)),dict(example=s.Head(onset=0.))):
        yield "challenge",f.convert(a.settle(**item),f.Optical(),beam=DEFAULT)


def trace(t,data,z):
    fault=t.first_fault
    first=t.segments[0][0]
    active=z["target"]>0.
    if fault<0:fault=9200
    start=max(fault-360,first)
    latched=int(z["trip"][-1])
    return rounded(a.answer(t,data,z)|o.evaluate(t,z)|dict(
            stiffness=t.head.skin,calibrated=t.regulator.suspension,
            trigger_um=t.beam.threshold*1.e6,reader=int(isinstance(t,f.Device)),
            flash=t.model.jump if isinstance(t,f.Device) else None,
            max_active_gf=max(z["estimate"][active])/GF,
            top_word=round(max(z["indicated"][active])/GF,5),warning=int(max(z["warning"])),
            valid_before=int(max(abs(z["force"][start:fault]/GF-1.))<=.25 and
                    z["arrived"][fault-1]>=first and z["trip"][fault-1]<0),
            worst_late_gf=max(z["peak"][fault:])/GF,
            trip_delay_ms=(latched-fault)*.05 if latched>=0 else None))


def extra(wd):
    return f.sources(wd)|dict(test=digest(Path(__file__)),calibration=digest(Path(b.__file__)),
                             setting=digest(Path(h.__file__)))


def tasks():
    return dict(shadow_bridge=(cases(False),o.long),shadow_arm=(cases(True),f.coupled),
                shadow_fault=(protection(),f.coupled))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--record",action="store_true")
    cli.add_argument("--only",choices=list(tasks()))
    opt=cli.parse_args()
    for name,(group,link) in tasks().items():
        if opt.only and name!=opt.only:continue
        print(name,flush=True)
        c.evaluate(group,name,opt.record,link,trace,extra)
