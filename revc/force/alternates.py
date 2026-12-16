"""Test finite sensor stiffness and wider sensitivity tolerance in closed loop."""
import argparse
from dataclasses import replace
import numpy as np

from . import GF
from .calibrated import Readout,configure,diagnosis
from .carry_test import pairs,report
from .delicate import totals
from .finger import run,balance
from .stand import Spec,BUDGET
from .reference import rounded


# The thermal coefficient on the 1.5 kg part is ±0.1% per 10 K.
DIRECT=Spec("TAL221_1500",1500.*GF,5000.,.15,1.50*GF,.75*GF,.75*GF,.75*GF,
            .15*GF,.15*GF,.75*GF)
LARGE_SPREAD=replace(BUDGET["lever"],name="divided_early",tolerance=.1/.8)
SMALL_SPREAD=replace(BUDGET["small"],name="small_early",tolerance=.1/.8)
NEW=649054


def mount(w,beam,damping=.008,scale=1.,sense=0.):
    m=w["tip_mass"]
    reduced=m*(w["load_mass"]-m)/w["load_mass"]
    k=beam*scale
    w.update(beam_k=k,beam_b=2.*damping*np.sqrt(k*reduced),beam_read_b=sense)


def trial(i,f,s,beam,seed=NEW,moving=False,group="fixtures",scale=1.,tweak=None,**options):
    meta,legs,model=configure(i,f,s,seed=seed,moving=moving,group=group,**options)
    u,w,law,z=model
    # stiffness and span are not known to the force controller.
    rng=np.random.default_rng(meta["device"]+863)
    k=beam*scale*rng.uniform(.65,1.45)
    damp=rng.uniform(.003,.020)
    mount(w,k,damp)
    if tweak: tweak(meta,legs,model)
    y=run(*model)
    stats=diagnosis(y,legs[0])
    stats.update(beam_mm_N=1.e3/k if k else 0.,
        beam_loss_mJ=1.e3*y.beam_loss[-1],
        deflection_um=max(abs(y.carrier-y.foot))*1.e6,
        beam_max_N=max(abs(y.beam_force)),balance_nJ=max(abs(balance(y)))*1.e9)
    return y,rounded(meta|stats,9),legs,model


def candidates(f):
    yield "base",None,0.
    if f==4.: yield "once",Readout(SMALL_SPREAD),275000.
    yield "two",Readout(LARGE_SPREAD),1100000.
    yield "direct",Readout(DIRECT),205000.


def study(n=24,seed=NEW):
    for f in (4.,10.5):
        for moving in (False,True):
            for name,s,k in candidates(f):
                tag=name+("_turn" if moving else "_still")+str(int(f))
                data=[]
                for i in range(n):
                    y,meta,legs,model=trial(i,f,s,k,seed,moving)
                    data.extend(pairs(y,meta|dict(name=tag),legs,model))
                summary=list(totals(data))
                print(tag,*(r["both"] for r in summary),summary[0]["adjustments"],
                      summary[0]["all_force"],summary[0]["complete"],
                      round(max(r["balance_nJ"] for r in data),2),flush=True)
                yield data,summary


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    report("trim_beam",study(),p.parse_args().record)
