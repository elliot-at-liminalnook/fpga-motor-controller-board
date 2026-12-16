"""Compare physical balancing with prediction from measured base motion."""
import argparse
from dataclasses import replace

from .motion import Strategy,report,result

ADVANCE=dict(time_lead=.0023,sag_hz=45.)
PAIR=Strategy(source="pair")
DRIVE=Strategy(arm=1.,balance=.97,source="pair")
SPLIT=Strategy(arm=1.,balance=.97,split=True)


def choices():
    for name in ("raw","near","remote","gyro","exact","pair"):
        yield name,Strategy(source=name),{},{}
    yield "pair_slow",PAIR,dict(time_lead=0.,sag_hz=27.),{}
    yield "pair_friction_free",PAIR,{},dict(dry=0.,pre=0.,hard_share=0.,per_load=0.)
    yield "return_only",DRIVE,{},{}
    for name,ratio in (("short",.5),("equal",1.),("long",1.5)):
        q=replace(SPLIT,arm=ratio)
        yield name,q,{},{}
        yield name+"_rear",replace(q,rear=True),{},{}
        yield name+"_matched",replace(q,balance=1.,scatter=.001,source=""),{},{}
    for j in (1,5,10):
        yield f"miss_{j}mm",replace(SPLIT,delta_y=j*.001),{},{}
        yield f"drag_{j}mN",SPLIT,{},dict(output_dry=j*.001)


def trials(n=12):
    for name,q,opts,plant in choices():
        for i in range(n):
            yield result(i,"quick",name,q,opts=ADVANCE|opts,changes=plant)
        print(name,flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    report(trials(),"mirror",p.parse_args().record)
