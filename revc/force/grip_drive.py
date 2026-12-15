"""Challenge the 4:1 reduction with a matched zeroed sensor and load cycle."""
import argparse

from .transition import CAUTIOUS,Cycle,FAST,record_suite,DEVELOP
from .plate import Support


MATCH=Cycle(shape=.45)
PLACE=.61
FLEX=Support()
FACE=FLEX.inputs()|dict(face_mass=.00006,face_dash=.16,face_visc=.3)
TRAVEL=FAST|dict(plan=1.,plan_drag=.8,boost=6.,boost_error=.004,
    plan_fit=20.,plan_span=44.,plan_lag=.00068,plan_surface=.00125,
    plan_release=.8,follow_hz=12.,follow_speed=.0013,
    plan_web=FLEX.web.cubic,plan_linear=FLEX.web.k,
    plan_stop=FLEX.gap,plan_support=FLEX.stiffness,plan_ramp=FLEX.ramp)


def gear(ratio=4.,damping=1.,control=TRAVEL):
    # Rescale motor angle and rotor inertia. Dry resistance, cable
    # flexibility and efficiency are left fixed for this comparison.
    g=ratio/4.
    r=ratio/.035
    c=control|dict(factor=.032909*r,kinematic=r,mass=.010+2.42e-6*r*r,
                   damping=35.*g**damping)
    return dict(law=c,place=PLACE,plan=MATCH,stage=FACE,extra=dict(ratio=ratio))


def screen():
    yield "plain",gear(control=CAUTIOUS)
    yield "speed",gear(control=TRAVEL|dict(plan=0.))
    yield "predicted",gear(control=TRAVEL|dict(plan_fit=0.))
    yield "soft",gear(control=TRAVEL|dict(plan_support=0.))|dict(
        stage=FACE|dict(face_knee=0.,face_stiff=0.,face_ramp=0.,face_visc=0.))
    for ratio in (3,4,6,8,10,12):
        yield str(ratio),gear(ratio)
    yield "weak_damping",gear(12.,.5)
    yield "fine_angle",gear()|dict(extra=dict(bits=18,sigma_deg=.003))


def main(record=False):
    record_suite("grip_drive",screen(),64,DEVELOP,record)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--record",action="store_true")
    main(**vars(p.parse_args()))
