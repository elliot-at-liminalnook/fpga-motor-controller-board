"""Exercise the fast intervention between the original obstacle positions."""
from dataclasses import replace
import argparse

import numpy as np
from .brake_path import Shape,choose,evaluate
from .wrist_stage import YIELD,LOCKED,SHORT


def extra_cases():
    for key,test in (
         ("early",dict(height=8.)),
         ("late",dict(height=37.5)),
         ("free",dict(height=58.)),
         ("load",dict(load=.3)),
         ("unknown",dict(load=.3,model_load=.05)),
         ("lag",dict(delay=8)),
         ("blind",dict(multiplier=0.)),
         ("gear",dict(primary=16000.)),
         ("slack",dict(clearance=.12)),
         ("drag",dict(damping=.07)),
         ("rigid",dict(barrier=100000.)),
         ("soft",dict(barrier=2500.)),
         ("finger",dict(fingers=1,model_fingers=4)),
         ("inside",dict(g=replace(YIELD,sensing=1))),
         ("tube",dict(g=SHORT)),
         ("locked",dict(g=LOCKED)),
         ("steel",dict(g=replace(YIELD,mass=.045))),
         ("power",dict(supply=21.6)),
         ("refine",dict(steps=2))):
        yield key,choose(Shape(rate_h=2.),**test)


def variation(n=32):
    # Paired synthetic challenges, not a production probability model.
    rng=np.random.default_rng(170315)
    for i in range(n):
        height=rng.uniform(10.,36.)
        load=rng.uniform(.05,.25)
        k=rng.uniform(19000.,25000.)
        g=replace(YIELD,mass=rng.uniform(.008,.025),travel=.008,
                  k=rng.uniform(1200.,1800.),drag=rng.uniform(5.,7.),
                  plateau=rng.uniform(1.5,2.5),max_drag=rng.uniform(.8,1.2),
                  length=rng.uniform(.00005,.0008),wall_drag=rng.uniform(5.,27.))
        values=dict(height=height,g=g,load=load,model_load=.15,
             barrier=np.exp(rng.uniform(np.log(5000.),np.log(75000.))),
             delay=int(rng.integers(0,4)),primary=k,clearance=rng.uniform(.035,.075),
             damping=rng.uniform(.07,.17),supply=rng.uniform(22.,26.),
             offset_N=rng.uniform(-.20,.20),multiplier=rng.uniform(.94,1.06))
        for name,rate in (("none",60.),("soft",2.),("slow",1.)):
            yield name+str(i),choose(Shape(rate_h=rate),**values)


def cases():
    yield from extra_cases()
    yield from variation()


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    evaluate(cases(),"brake_stress",p.parse_args().record)
