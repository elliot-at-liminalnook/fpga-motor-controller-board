"""Repeat the moving contact with estimated masses and measured foil tolerances."""
import argparse
from dataclasses import replace
from pathlib import Path
import numpy as np

from ..held import digest,need
from . import foil_study as material,roll_panel as rp,balance_guide as b
from .reference import rounded

r,q=rp.r,b.q
s,h,o,f=r.s,r.h,r.o,r.f
SEED=921378

def design(i,seed=SEED):
    u=np.random.default_rng([seed,i,563]).uniform
    stock=material.NOMINAL
    # Only thickness of the rolled stainless is from the supplier.
    # Slit width, exposed length and effective modulus are spread tests.
    spring=replace(stock,thickness=stock.thickness*u(.95,1.05),
             width=u(.00095,.00105),length=u(.0094,.0096),pitch=u(.00395,.00405),
             E=stock.E*u(.95,1.05))
    return material.Platform(spring=spring,gage=u(.000116,.000138),
                effective=u(.0017,.0025),E=u(65.e9,73.e9),mount=u(.015,.2),
                glue=u(.000006,.000015),coating=u(.00015,.00025))


def face(frame,trial):
    p=frame.spring
    h=replace(trial,disk=frame.mass,skin=p.k,support=max(.000375,trial.support))
    return h


def prepare(i,seed=SEED,screen=True,rig=None):
    u=np.random.default_rng([seed,i,7,394]).uniform
    platform=design(i,seed) if rig is None else rig
    ref=q.p.sample(i,seed)
    model=face(platform,ref)
    a=h.unit(i,"warm",seed+1)
    a=replace(a,spring=model.skin)
    other=replace(h.unit(i,"warm",seed+2),spring=a.spring,warm_ratio=a.warm_ratio)
    # Assemble an upright carriage and estimate its required command.
    # The independent position veto is at the *centre* of the face.
    limit=o.Beam(beta=.025) if screen else None
    t=f.convert(f.a.settle(example=model,visc=1.4,depth=.75,clear_rate=.035),a,beam=limit)
    t,meta=b.fit(replace(t,head=replace(t.head,level=model.level)))
    info=platform.info("instrument")
    # Angular rate includes the two normal springs in the translation
    # model. Avoid charging their resistance to tilt twice.
    rad=.003
    prestiff=t.head.skin*rad*rad
    guide=platform.rates()[2]-prestiff
    need(guide>0.,"rotational support needs a nonnegative remainder")
    dx=u(.0015,.0029)*(1. if i%2 else -1.)
    pad=r.Pad(inertia=t.head.disk*platform.radius**2/4.*u(.8,1.4),
              guide=guide,viscous=u(.0000001,.0000004),radius=rad,start=dx,finish=-dx,
              left=u(.0028,.0032),right=u(.0028,.0032),width=u(.018,.062),
              begin=u(.512,.543))
    return t,other,pad,meta|dict(frame=info,hot=a.warm_ratio)


def centre(pad,i,seed=SEED,maximum=.00020):
    # Lateral mounting error, unknown to the servo. The mirrored sign of
    # the object offset is varied with the instrument number.
    x=np.random.default_rng([seed,i,199]).uniform(.000001,maximum)
    return replace(pad,left=x)


def trials():
    for i in range(72):
        t,g,pad,meta=prepare(i)
        near=centre(pad,i)
        for label,choice,test in (
            ("cross","bridge",pad),("cross","edge",pad),("cross","both",pad),
            ("axis","edge",near),("at_rest","edge",replace(near,start=0.,finish=0.)),
            ("fast","edge",replace(near,width=.003)),
            ("unbonded","edge",replace(near,guide=near.guide*.35))):
            yield label,choice,i,t,g,test,meta,48
        # Give a deliberately slow speed the same earlier contact
        # opportunity by starting nearer. It is a different reach task.
        if not t.head.onset:
            stationary=replace(t,head=replace(t.head,level=.000075),
                           regulator=replace(t.regulator,poke=.0004))
            yield "short","edge",i,stationary,g,near,meta,48


def source():
    return dict(panel=digest(Path(__file__)),frame=digest(Path(material.__file__)),
                spring=digest(Path(material.f.__file__)),seed=SEED)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    rp.study(trials(),"foil_stage",p.parse_args().record,source())
