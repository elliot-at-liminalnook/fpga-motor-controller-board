"""Challenge arm response away from the single 24 mm contact."""
from dataclasses import replace
import argparse

from .wrist_stage import LOCKED,YIELD,SHORT,SPRING,make,evaluate


def select(name,g=YIELD,height=24.,motion="fast",**changes):
    params=dict(retreat_mm=.5,trigger=.5)
    if name=="damped":params.update(damping=.35)
    elif name=="firm":params.update(primary=34000.,damping=.25)
    elif name=="stiff":params.update(primary=36000.)
    elif name=="limited":params.update(limit=18.)
    elif name=="stock":pass
    else:raise ValueError(name)
    return make(motion,g,height,**(params|changes))


def panel():
    # Same physical additions for all powered strategies.
    for name in ("stock","limited","damped","stiff","firm"):
        for height in (12.,18.,24.,30.,36.):
            yield name,select(name,height=height)
    for motion in ("sweep","slow"):
        for g in (LOCKED,SPRING,YIELD):
            for height in (12.,18.,24.,30.,36.):
                yield "stock",select("stock",g,height,motion)
    for option in ("limited","firm"):
        for key,test in (
           ("unreachable",dict(height=58.)),
           ("known",dict(load=.3)),
           ("missed",dict(load=.3,model_load=.05)),
           ("delayed",dict(delay=8)),
           ("blind",dict(multiplier=0.)),
           ("low_bias",dict(offset_N=-.2)),
           ("high_bias",dict(offset_N=.2)),
           ("trigger",dict(trigger=2.)),
           ("stiff_wall",dict(barrier=100000.)),
           ("soft_wall",dict(barrier=2500.)),
           ("small",dict(fingers=1,model_fingers=4)),
           ("loser",dict(damping=.07)),
           ("slack",dict(clearance=.12)),
           ("inside",dict(g=replace(YIELD,sensing=1))),
           ("short",dict(g=SHORT)),
           ("locked",dict(g=LOCKED)),
           ("half",dict(g=replace(YIELD,mass=.005))),
           ("double",dict(g=replace(YIELD,mass=.020))),
           ("weight",dict(g=replace(YIELD,mass=.045))),
           ("no_drag",dict(g=replace(YIELD,drag=0.))),
           ("long",dict(g=replace(YIELD,travel=.03))),
           ("power",dict(supply=21.6)),
           ("refined",dict(steps=2))):
            yield option+"_"+key,select(option,**test)


def skins():
    # Depth-dependent damping is a separate challenge. Changing the wall
    # model also changes the contact observation used by both calculations.
    for g in (YIELD,LOCKED):
        for k in (2500.,25000.,100000.):
            for drag,ramp in ((18.,0.),(0.,0.),(18.,.0001),(18.,.0005),(18.,.002),(36.,.0005)):
                part=replace(g,wall_drag=drag,length=ramp)
                yield "surface",select("firm",part,barrier=k)
    for rate in ("sweep","slow"):
        for g in (YIELD,LOCKED):
            for drag,ramp in ((18.,0.),(0.,0.),(18.,.0005)):
                part=replace(g,wall_drag=drag,length=ramp)
                yield "surface",select("stock",part,motion=rate)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    p.add_argument("--skins",action="store_true")
    args=p.parse_args()
    if args.skins:evaluate(skins(),"wrist_skins",args.record)
    else:evaluate(panel(),"wrist_grid",args.record)
