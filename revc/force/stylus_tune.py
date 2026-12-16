"""Translate desired real poles of the ideal pressure servo into an experiment."""
from dataclasses import replace
import numpy as np

from ..held import need
from .stylus import Regulator


def poles(rate,reference=1.,mass=.016,skin=60.,d=1.4,c=Regulator(),**changes):
    # Carrier force comes from the current servo, position compensation and
    # the exposed spring. Approximate residual electrical braking at DC.
    electrical=c.force_constant**2/(c.resistance+c.shunt_gain)
    weight=mass*rate**2/skin
    feedback=3.*weight-1.
    drag=3.*rate*mass-(d+electrical)
    need(rate>0. and min(drag,feedback)>=0.,"desired poles below passive damping")
    return replace(c,**(dict(kp=feedback,ki=weight*rate,reference=weight*reference,
                   speed_gain=drag)|changes))


def predicted(c,mass=.016,k=60.,viscous=1.4):
    d=viscous+c.force_constant**2/(c.resistance+c.shunt_gain)+c.speed_gain
    return np.roots([mass,d+k*c.derivative,k*(1.+c.kp),k*c.ki])
